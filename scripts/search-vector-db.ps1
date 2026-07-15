[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Query,
    [Parameter(Mandatory = $true)][string]$IndexDir,
    [int]$Top = 8,
    [string]$Kind = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# This script is portable: it has no knowledge of any specific project's folder layout.
# Callers supply -IndexDir (the folder previously written by update-vector-db.ps1).

$chunksPath = Join-Path $IndexDir "chunks.jsonl"
$vectorsPath = Join-Path $IndexDir "sparse-vectors.jsonl"
$lexicalPath = Join-Path $IndexDir "lexical-index.json"

if (-not (Test-Path -LiteralPath $chunksPath) -or -not (Test-Path -LiteralPath $vectorsPath)) {
    throw "Vector index is missing under '$IndexDir'. Run update-vector-db.ps1 first."
}

$StopWords = @{}
@(
    "the", "and", "for", "with", "that", "this", "from", "into", "will", "should",
    "would", "could", "when", "where", "what", "then", "than", "are", "was",
    "were", "has", "have", "had", "not", "but", "all", "any", "can", "its",
    "our", "you", "your", "use", "using", "used", "later", "phase", "current",
    "future", "planned", "plan", "file", "files"
) | ForEach-Object { $StopWords[$_] = $true }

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

function Get-PropertyValue {
    param(
        [Parameter(Mandatory = $true)]$Object,
        [Parameter(Mandatory = $true)][string]$Name
    )

    $property = $Object.PSObject.Properties[$Name]
    if ($null -eq $property) {
        return $null
    }

    return $property.Value
}

function Get-Excerpt {
    param(
        [AllowEmptyString()][string]$Text,
        [string[]]$Terms
    )

    if ([string]::IsNullOrEmpty($Text)) {
        return ""
    }

    $lower = $Text.ToLowerInvariant()
    $position = -1

    foreach ($term in $Terms) {
        $index = $lower.IndexOf($term.ToLowerInvariant())
        if ($index -ge 0 -and ($position -lt 0 -or $index -lt $position)) {
            $position = $index
        }
    }

    if ($position -lt 0) {
        $position = 0
    }

    $start = [Math]::Max(0, $position - 120)
    $length = [Math]::Min(360, $Text.Length - $start)
    $excerpt = $Text.Substring($start, $length) -replace "\s+", " "

    if ($start -gt 0) {
        $excerpt = "..." + $excerpt
    }

    if (($start + $length) -lt $Text.Length) {
        $excerpt += "..."
    }

    return $excerpt.Trim()
}

$chunks = @(
    Get-Content -LiteralPath $chunksPath -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        ForEach-Object { $_ | ConvertFrom-Json }
)

$vectors = @(
    Get-Content -LiteralPath $vectorsPath -Encoding UTF8 |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        ForEach-Object { $_ | ConvertFrom-Json }
)

$documentFrequency = @{}
if (Test-Path -LiteralPath $lexicalPath) {
    $lexicalRows = @(
        Get-Content -Raw -LiteralPath $lexicalPath -Encoding UTF8 | ConvertFrom-Json
    )

    foreach ($row in $lexicalRows) {
        if ($null -ne $row.term) {
            $documentFrequency[[string]$row.term] = @($row.chunks).Count
        }
    }
}

$vectorMap = @{}
foreach ($vector in $vectors) {
    $vectorMap[$vector.id] = $vector
}

$queryTokens = @(Get-Tokens $Query)
if ($queryTokens.Count -eq 0) {
    throw "Query did not contain searchable terms."
}

$queryTf = @{}
foreach ($token in $queryTokens) {
    Add-Count -Table $queryTf -Key $token
}

$chunkCount = $chunks.Count
$queryWeights = @{}
$queryNormSquares = 0.0

foreach ($term in $queryTf.Keys) {
    $df = 0
    if ($documentFrequency.ContainsKey($term)) {
        $df = [int]$documentFrequency[$term]
    }

    $idf = [Math]::Log((1.0 + $chunkCount) / (1.0 + $df)) + 1.0
    $weight = [double]$queryTf[$term] * $idf
    $queryWeights[$term] = $weight
    $queryNormSquares += ($weight * $weight)
}

$queryNorm = [Math]::Sqrt($queryNormSquares)
$results = New-Object System.Collections.Generic.List[object]

foreach ($chunk in $chunks) {
    if (-not [string]::IsNullOrWhiteSpace($Kind) -and $chunk.kind -ne $Kind) {
        continue
    }

    if (-not $vectorMap.ContainsKey($chunk.id)) {
        continue
    }

    $vector = $vectorMap[$chunk.id]
    $dot = 0.0

    foreach ($term in $queryWeights.Keys) {
        $chunkWeight = Get-PropertyValue -Object $vector.weights -Name $term
        if ($null -ne $chunkWeight) {
            $dot += ([double]$chunkWeight * [double]$queryWeights[$term])
        }
    }

    $score = 0.0
    if ([double]$vector.norm -gt 0 -and $queryNorm -gt 0) {
        $score = $dot / ([double]$vector.norm * $queryNorm)
    }

    if ($chunk.text.ToLowerInvariant().Contains($Query.ToLowerInvariant())) {
        $score += 0.15
    }

    if ($score -gt 0) {
        $results.Add([pscustomobject][ordered]@{
            score = $score
            id = $chunk.id
            kind = $chunk.kind
            path = $chunk.path
            title = $chunk.title
            startLine = $chunk.startLine
            endLine = $chunk.endLine
            excerpt = Get-Excerpt -Text $chunk.text -Terms $queryTokens
        })
    }
}

$ranked = @($results | Sort-Object -Property score -Descending | Select-Object -First $Top)

if ($ranked.Count -eq 0) {
    Write-Output "No matches for: $Query"
    exit 0
}

Write-Output "Matches for: $Query"
Write-Output ""

$index = 0
foreach ($result in $ranked) {
    $index++
    Write-Output ("{0}. score={1:N4} kind={2} {3}:{4}" -f $index, [double]$result.score, $result.kind, $result.path, $result.startLine)
    Write-Output ("   title: {0}" -f $result.title)
    Write-Output ("   {0}" -f $result.excerpt)
    Write-Output ""
}
