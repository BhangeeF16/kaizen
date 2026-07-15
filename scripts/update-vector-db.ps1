[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$IndexDir,
    [Parameter(Mandatory = $true)][string]$SourcesConfig,
    [int]$ChunkSize = 2400,
    [int]$Overlap = 300
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# This script is portable: it has no knowledge of any specific project's folder layout.
# Callers supply -SourcesConfig (a JSON file listing source roots to index) and -IndexDir
# (where to write the generated index). See scripts/README.md for the config file shape.

if (-not (Test-Path -LiteralPath $SourcesConfig)) {
    throw "Sources config not found: $SourcesConfig"
}

$config = Get-Content -Raw -LiteralPath $SourcesConfig -Encoding UTF8 | ConvertFrom-Json

New-Item -ItemType Directory -Force -Path $IndexDir | Out-Null

$ExcludedSegments = @("\bin\", "\obj\")
if ($config.PSObject.Properties["excludedSegments"]) {
    $ExcludedSegments = @($config.excludedSegments)
}

$StopWords = @{}
@(
    "the", "and", "for", "with", "that", "this", "from", "into", "will", "should",
    "would", "could", "when", "where", "what", "then", "than", "are", "was",
    "were", "has", "have", "had", "not", "but", "all", "any", "can", "its",
    "our", "you", "your", "use", "using", "used", "later", "phase", "current",
    "future", "planned", "plan", "file", "files"
) | ForEach-Object { $StopWords[$_] = $true }

function Get-RelativePathSafe {
    param(
        [Parameter(Mandatory = $true)][string]$Base,
        [Parameter(Mandatory = $true)][string]$Path
    )

    $baseResolved = (Resolve-Path -LiteralPath $Base).Path
    if (-not $baseResolved.EndsWith([System.IO.Path]::DirectorySeparatorChar)) {
        $baseResolved += [System.IO.Path]::DirectorySeparatorChar
    }

    $pathResolved = (Resolve-Path -LiteralPath $Path).Path
    $baseUri = [Uri]$baseResolved
    $pathUri = [Uri]$pathResolved

    return [Uri]::UnescapeDataString($baseUri.MakeRelativeUri($pathUri).ToString()).Replace("/", "\")
}

function Test-IsExcluded {
    param([Parameter(Mandatory = $true)][string]$Path)

    $normalized = $Path.ToLowerInvariant()
    foreach ($segment in $ExcludedSegments) {
        if ($normalized.Contains($segment.ToLowerInvariant())) {
            return $true
        }
    }

    return $false
}

function Read-TextFile {
    param([Parameter(Mandatory = $true)][string]$Path)

    $text = Get-Content -Raw -LiteralPath $Path -Encoding UTF8

    $text = $text -replace '(?i)(password\s*=\s*)[^;,"\s]+', '${1}<redacted>'
    $text = $text -replace '(?i)("?(password|clientsecret|client_secret|secret|accesskey|accountkey|sharedaccesskey)"?\s*[:=]\s*")[^"]+', '${1}<redacted>'
    $text = $text -replace '(?i)(WithPassword\(\s*")[^"]+', '${1}<redacted>'

    return $text
}

function Get-Title {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][string]$Path
    )

    $heading = [regex]::Match($Text, "(?m)^\s*#\s+(.+?)\s*$")
    if ($heading.Success) {
        return $heading.Groups[1].Value.Trim()
    }

    $class = [regex]::Match($Text, "(?m)^\s*(public\s+)?(sealed\s+|abstract\s+|static\s+)?(class|record|interface|enum)\s+([A-Za-z0-9_]+)")
    if ($class.Success) {
        return $class.Groups[4].Value.Trim()
    }

    return [System.IO.Path]::GetFileName($Path)
}

function Get-LineNumber {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [int]$Offset
    )

    if ($Offset -le 0) {
        return 1
    }

    $length = [Math]::Min($Offset, $Text.Length)
    if ($length -le 0) {
        return 1
    }

    return ([regex]::Matches($Text.Substring(0, $length), "`n")).Count + 1
}

function Split-IntoChunks {
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text,
        [int]$Size,
        [int]$ChunkOverlap
    )

    $chunks = New-Object System.Collections.Generic.List[object]

    if ($Text.Length -eq 0) {
        $chunks.Add([pscustomobject]@{
                Start = 0
                End   = 0
                Text  = ""
            })
        return $chunks.ToArray()
    }

    $start = 0
    while ($start -lt $Text.Length) {
        $end = [Math]::Min($start + $Size, $Text.Length)

        if ($end -lt $Text.Length) {
            $candidate = $Text.LastIndexOf("`n", $end - 1, $end - $start)
            $minimumBreak = $start + [int]($Size * 0.55)
            if ($candidate -gt $minimumBreak) {
                $end = $candidate + 1
            }
        }

        $chunkText = $Text.Substring($start, $end - $start)
        $chunks.Add([pscustomobject]@{
                Start = $start
                End   = $end
                Text  = $chunkText
            })

        if ($end -ge $Text.Length) {
            break
        }

        $nextStart = $end - $ChunkOverlap
        if ($nextStart -le $start) {
            $nextStart = $end
        }

        $start = $nextStart
    }

    return $chunks.ToArray()
}

function Get-Tokens {
    param([AllowEmptyString()][string]$Text)

    if ([string]::IsNullOrWhiteSpace($Text)) {
        return @()
    }

    $tokens = New-Object System.Collections.Generic.List[string]
    $matches = [regex]::Matches($Text.ToLowerInvariant(), "[a-z0-9][a-z0-9_.-]{1,}")

    foreach ($match in $matches) {
        $token = $match.Value.Trim(("._-").ToCharArray())
        if ($token.Length -lt 2) {
            continue
        }

        if ($StopWords.ContainsKey($token)) {
            continue
        }

        $tokens.Add($token)
    }

    return $tokens.ToArray()
}

function Add-Count {
    param(
        [Parameter(Mandatory = $true)][hashtable]$Table,
        [Parameter(Mandatory = $true)][string]$Key
    )

    if ($Table.ContainsKey($Key)) {
        $Table[$Key] = [int]$Table[$Key] + 1
    }
    else {
        $Table[$Key] = 1
    }
}

if (-not $config.PSObject.Properties["sources"] -or @($config.sources).Count -eq 0) {
    throw "Sources config '$SourcesConfig' does not define any 'sources' entries."
}

$discovered = New-Object System.Collections.Generic.List[object]

foreach ($spec in $config.sources) {
    $specRoot = [string]$spec.root
    $alias = [string]$spec.alias
    $kind = [string]$spec.kind
    $extensions = @($spec.extensions)

    if (-not (Test-Path -LiteralPath $specRoot)) {
        Write-Warning "Source root not found, skipping: $specRoot"
        continue
    }

    Get-ChildItem -LiteralPath $specRoot -Recurse -File |
    Where-Object { $extensions -contains $_.Extension.ToLowerInvariant() } |
    ForEach-Object {
        if (-not (Test-IsExcluded $_.FullName)) {
            $relative = Get-RelativePathSafe -Base $specRoot -Path $_.FullName
            $discovered.Add([pscustomobject]@{
                    FullName      = $_.FullName
                    Kind          = $kind
                    KnowledgePath = "$alias\$relative"
                })
        }
    }
}

$files = $discovered |
Group-Object -Property FullName |
ForEach-Object { $_.Group[0] } |
Sort-Object -Property FullName

$chunks = New-Object System.Collections.Generic.List[object]
$fileRecords = New-Object System.Collections.Generic.List[object]
$chunkNumber = 0

foreach ($file in $files) {
    $content = Read-TextFile $file.FullName
    $relativePath = $file.KnowledgePath
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $file.FullName).Hash.ToLowerInvariant()
    $title = Get-Title -Text $content -Path $file.FullName
    $split = @(Split-IntoChunks -Text $content -Size $ChunkSize -ChunkOverlap $Overlap)

    $fileRecords.Add([ordered]@{
            path   = $relativePath
            kind   = $file.Kind
            sha256 = $hash
            bytes  = (Get-Item -LiteralPath $file.FullName).Length
            chunks = $split.Count
        })

    foreach ($part in $split) {
        $chunkNumber++
        $startLine = Get-LineNumber -Text $content -Offset $part.Start
        $endLine = Get-LineNumber -Text $content -Offset $part.End

        $chunks.Add([ordered]@{
                id        = "chunk-{0:D6}" -f $chunkNumber
                kind      = $file.Kind
                path      = $relativePath
                title     = $title
                startLine = $startLine
                endLine   = $endLine
                sha256    = $hash
                text      = $part.Text
            })
    }
}

$termFrequenciesByChunk = @{}
$documentFrequency = @{}
$lexicalIndex = @{}

foreach ($chunk in $chunks) {
    $tokens = @(Get-Tokens $chunk.text)
    $tf = @{}
    $seen = @{}

    foreach ($token in $tokens) {
        Add-Count -Table $tf -Key $token
        if (-not $seen.ContainsKey($token)) {
            Add-Count -Table $documentFrequency -Key $token
            $seen[$token] = $true
        }
    }

    foreach ($token in $seen.Keys) {
        if (-not $lexicalIndex.ContainsKey($token)) {
            $lexicalIndex[$token] = New-Object System.Collections.Generic.List[string]
        }

        $lexicalIndex[$token].Add($chunk.id)
    }

    $termFrequenciesByChunk[$chunk.id] = $tf
}

$chunkCount = $chunks.Count
$vectors = New-Object System.Collections.Generic.List[object]
$termStats = @{}

foreach ($chunk in $chunks) {
    $tf = $termFrequenciesByChunk[$chunk.id]
    $tokenTotal = 0
    foreach ($count in $tf.Values) {
        $tokenTotal += [int]$count
    }

    $weights = @{}
    $sumSquares = 0.0

    if ($tokenTotal -gt 0) {
        foreach ($term in $tf.Keys) {
            $df = [int]$documentFrequency[$term]
            $idf = [Math]::Log((1.0 + $chunkCount) / (1.0 + $df)) + 1.0
            $weight = ([double]$tf[$term] / [double]$tokenTotal) * $idf
            $weights[$term] = $weight
            $sumSquares += ($weight * $weight)
        }
    }

    $topTerms = New-Object System.Collections.Generic.List[object]
    $compactWeights = [ordered]@{}
    $sortedWeights = @($weights.GetEnumerator() | Sort-Object -Property Value -Descending | Select-Object -First 80)
    foreach ($entry in $sortedWeights) {
        $term = [string]$entry.Key
        if ([string]::IsNullOrWhiteSpace($term)) {
            continue
        }

        $roundedWeight = [Math]::Round([double]$entry.Value, 6)
        $topTerms.Add([ordered]@{
                term   = $term
                weight = $roundedWeight
            })
        $compactWeights[$term] = $roundedWeight
    }

    $vectors.Add([ordered]@{
            id      = $chunk.id
            norm    = [Math]::Round([Math]::Sqrt($sumSquares), 6)
            weights = $compactWeights
        })

    $termStats[$chunk.id] = [ordered]@{
        tokenCount = $tokenTotal
        topTerms   = $topTerms.ToArray()
    }
}

$manifest = [ordered]@{
    generatedAtUtc = (Get-Date).ToUniversalTime().ToString("o")
    generatedBy    = "ai-orchestration/scripts/update-vector-db.ps1"
    sourcesConfig  = (Resolve-Path -LiteralPath $SourcesConfig).Path
    chunkSize      = $ChunkSize
    overlap        = $Overlap
    indexedFiles   = $files.Count
    indexedChunks  = $chunkCount
    indexKind      = "local sparse TF-IDF vectors plus lexical inverted index"
    sources        = $fileRecords
}

$chunksPath = Join-Path $IndexDir "chunks.jsonl"
$vectorsPath = Join-Path $IndexDir "sparse-vectors.jsonl"
$lexicalPath = Join-Path $IndexDir "lexical-index.json"
$termStatsPath = Join-Path $IndexDir "term-stats.json"
$manifestPath = Join-Path $IndexDir "manifest.json"

$chunkLines = foreach ($chunk in $chunks) {
    $chunk | ConvertTo-Json -Depth 20 -Compress
}
Set-Content -LiteralPath $chunksPath -Value $chunkLines -Encoding UTF8

$vectorLines = foreach ($vector in $vectors) {
    $vector | ConvertTo-Json -Depth 20 -Compress
}
Set-Content -LiteralPath $vectorsPath -Value $vectorLines -Encoding UTF8

$lexicalRows = @(
    foreach ($term in ($lexicalIndex.Keys | Sort-Object)) {
        [ordered]@{
            term   = [string]$term
            chunks = $lexicalIndex[$term].ToArray()
        }
    }
)

$termStatsRows = @(
    foreach ($chunkId in ($termStats.Keys | Sort-Object)) {
        [ordered]@{
            id         = [string]$chunkId
            tokenCount = $termStats[$chunkId]["tokenCount"]
            topTerms   = $termStats[$chunkId]["topTerms"]
        }
    }
)

$lexicalRows | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $lexicalPath -Encoding UTF8
$termStatsRows | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $termStatsPath -Encoding UTF8
$manifest | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $manifestPath -Encoding UTF8

Write-Host "Vector context index updated."
Write-Host "Indexed files : $($files.Count)"
Write-Host "Indexed chunks: $chunkCount"
Write-Host "Index path    : $IndexDir"
