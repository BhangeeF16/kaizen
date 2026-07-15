[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)][string]$Root,
    [Parameter(Mandatory = $true)][string]$Pattern,
    [ValidateSet('Line', 'Substring', 'Sentence', 'Paragraph', 'Section', 'TableRow', 'YamlProperty')]
    [string]$Mode = 'Line',
    [string[]]$Extensions = @(".md", ".yaml"),
    [string[]]$ExcludedSegments = @("\.git\", "\.obsidian\"),
    [switch]$IncludeCodeBlocks,
    [switch]$IncludeFrontMatter,
    [switch]$Preview,
    [switch]$AllowDirty
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# This script is portable: it has no knowledge of any specific project's terms or folder layout.
# Callers supply -Root (folder to scan) and -Pattern (a regex matched against each file's content,
# scoped by -Mode). Use -WhatIf to skip writing, -Preview to see a per-line diff before it applies.
#
# Modes:
#   Line          Delete every whole line that matches (default; original behavior).
#   Substring     Delete only the matched text within a line, leaving the rest intact.
#   Sentence      Delete only the sentence(s) within a line that match (naive .!? splitting).
#   Paragraph     Delete the whole blank-line-delimited paragraph if any line in it matches.
#   Section       Delete a Markdown heading and its whole body if the heading or body matches.
#   TableRow      Delete only matching data rows from a Markdown table; header/separator kept.
#   YamlProperty  Delete a matching YAML key (and its nested block) from front matter or .yaml files.
#
# Safeguards: YAML front matter and fenced code blocks are never touched by any mode unless
# -IncludeFrontMatter / -IncludeCodeBlocks is passed. Paragraph mode skips (and warns on) any
# paragraph that overlaps a protected region rather than partially deleting it. TableRow mode
# warns if a table would be left with zero data rows. YamlProperty mode still splices out lines
# textually (so comments/formatting elsewhere in the file are preserved, unlike a parse-and-
# re-serialize round trip) but, when the powershell-yaml module is installed, validates the
# affected YAML block both before and after the edit and refuses to write a file whose result
# would no longer parse. Writing (not -WhatIf/-Preview) requires a clean git working tree under
# -Root unless -AllowDirty is passed, so a bad run is one `git checkout` away from undone.
#
# Always review affected files afterward for structural residue this tool cannot detect on its
# own, e.g. a table row referencing a row this run just deleted, or a now-empty section.

if (-not (Test-Path -LiteralPath $Root)) {
    throw "Root not found: $Root"
}

Import-Module powershell-yaml -ErrorAction SilentlyContinue
$script:YamlModuleAvailable = [bool](Get-Command ConvertFrom-Yaml -ErrorAction SilentlyContinue)
if ($Mode -eq 'YamlProperty' -and -not $YamlModuleAvailable) {
    Write-Warning "powershell-yaml module not found - YamlProperty edits will not be structurally validated; results rely on indentation heuristics only."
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

function Test-GitCleanOrAllowed {
    param([Parameter(Mandatory = $true)][string]$Root, [switch]$AllowDirty)

    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        return
    }

    # A native command's stderr, even redirected, is escalated to a terminating error under
    # $ErrorActionPreference = 'Stop' - relax it locally so "not a git repo" (expected, common)
    # doesn't abort the whole script.
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = 'SilentlyContinue'
    try {
        & git -C $Root rev-parse --is-inside-work-tree 2>$null | Out-Null
        $isRepo = ($LASTEXITCODE -eq 0)
        $status = if ($isRepo) { & git -C $Root status --porcelain -- . 2>$null } else { $null }
    }
    finally {
        $ErrorActionPreference = $prevEap
    }

    if (-not $isRepo -or $AllowDirty) {
        return
    }

    if ($status) {
        throw "Root '$Root' has uncommitted changes in its git working tree. Commit or stash first, or re-run with -AllowDirty (recommended only alongside -WhatIf/-Preview) to proceed anyway."
    }
}

function Get-LineContext {
    # Not Mandatory: a Mandatory [string[]] parameter in Windows PowerShell 5.1 rejects
    # array elements that are empty strings, and blank lines are normal file content.
    param([string[]]$Lines)

    $n = $Lines.Count
    $contexts = for ($i = 0; $i -lt $n; $i++) {
        [pscustomobject]@{
            Text             = $Lines[$i]
            InFrontMatter    = $false
            InFence          = $false
            HeadingLevel     = 0
            IsTableHeader    = $false
            IsTableSeparator = $false
            IsTableDataRow   = $false
        }
    }
    $contexts = @($contexts)

    $i = 0
    if ($n -gt 0 -and $Lines[0].Trim() -eq '---') {
        $contexts[0].InFrontMatter = $true
        $i = 1
        while ($i -lt $n -and $Lines[$i].Trim() -ne '---' -and $Lines[$i].Trim() -ne '...') {
            $contexts[$i].InFrontMatter = $true
            $i++
        }
        if ($i -lt $n) {
            $contexts[$i].InFrontMatter = $true
            $i++
        }
    }

    $inFence = $false
    $fenceChar = $null
    $fenceLen = 0
    for (; $i -lt $n; $i++) {
        $line = $Lines[$i]
        $trimmed = $line.TrimStart()
        $fenceMatch = [regex]::Match($trimmed, '^(`{3,}|~{3,})')
        if ($fenceMatch.Success) {
            $marker = $fenceMatch.Value
            if (-not $inFence) {
                $inFence = $true
                $fenceChar = $marker[0]
                $fenceLen = $marker.Length
                $contexts[$i].InFence = $true
                continue
            }
            elseif ($marker[0] -eq $fenceChar -and $marker.Length -ge $fenceLen) {
                $contexts[$i].InFence = $true
                $inFence = $false
                $fenceChar = $null
                $fenceLen = 0
                continue
            }
        }
        if ($inFence) {
            $contexts[$i].InFence = $true
            continue
        }
        if ($line -match '^(#{1,6})\s+') {
            $contexts[$i].HeadingLevel = $Matches[1].Length
        }
    }

    $sepPattern = '^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$'
    for ($k = 0; $k -lt ($n - 1); $k++) {
        if ($contexts[$k].InFence -or $contexts[$k].InFrontMatter -or $contexts[$k + 1].InFence) {
            continue
        }
        $line = $Lines[$k]
        $nextTrim = $Lines[$k + 1].Trim()
        if ($line.Contains('|') -and ($nextTrim -match $sepPattern)) {
            $contexts[$k].IsTableHeader = $true
            $contexts[$k + 1].IsTableSeparator = $true
            $m = $k + 2
            while ($m -lt $n -and $Lines[$m].Contains('|') -and -not [string]::IsNullOrWhiteSpace($Lines[$m]) -and -not $contexts[$m].InFence) {
                $contexts[$m].IsTableDataRow = $true
                $m++
            }
        }
    }

    return , $contexts
}

function Get-ProtectedMask {
    param($Contexts, [bool]$IncludeCode, [bool]$IncludeFrontMatter)

    $mask = for ($i = 0; $i -lt $Contexts.Count; $i++) {
        $fm = $Contexts[$i].InFrontMatter -and -not $IncludeFrontMatter
        $fence = $Contexts[$i].InFence -and -not $IncludeCode
        ($fm -or $fence)
    }
    return , @($mask)
}

function New-Annotations {
    param([int]$Count)
    $arr = for ($i = 0; $i -lt $Count; $i++) {
        [pscustomobject]@{ Status = 'Unchanged'; NewText = $null }
    }
    return , @($arr)
}

function Invoke-LineMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $annotations = New-Annotations -Count $Contexts.Count
    for ($i = 0; $i -lt $Contexts.Count; $i++) {
        if (-not $Protected[$i] -and $Regex.IsMatch($Contexts[$i].Text)) {
            $annotations[$i].Status = 'Removed'
        }
    }
    return @{ Annotations = $annotations; Warnings = @() }
}

function Remove-ProtectedSubstring {
    param([string]$Line, [regex]$Regex)

    $segments = [regex]::Split($Line, '(`[^`]*`)')
    $changed = $false
    for ($s = 0; $s -lt $segments.Count; $s++) {
        if ($segments[$s].StartsWith('`')) {
            continue
        }
        $new = $Regex.Replace($segments[$s], '')
        if ($new -ne $segments[$s]) {
            $changed = $true
            $segments[$s] = $new
        }
    }
    return @{ Text = ($segments -join ''); Changed = $changed }
}

function Invoke-SubstringMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $annotations = New-Annotations -Count $Contexts.Count
    for ($i = 0; $i -lt $Contexts.Count; $i++) {
        if ($Protected[$i]) {
            continue
        }
        $r = Remove-ProtectedSubstring -Line $Contexts[$i].Text -Regex $Regex
        if ($r.Changed) {
            $annotations[$i].Status = 'Changed'
            $annotations[$i].NewText = $r.Text
        }
    }
    return @{ Annotations = $annotations; Warnings = @() }
}

function Invoke-SentenceMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $annotations = New-Annotations -Count $Contexts.Count
    for ($i = 0; $i -lt $Contexts.Count; $i++) {
        if ($Protected[$i] -or [string]::IsNullOrWhiteSpace($Contexts[$i].Text)) {
            continue
        }
        $text = $Contexts[$i].Text
        $codeSegments = [regex]::Split($text, '(`[^`]*`)')
        $changed = $false
        for ($s = 0; $s -lt $codeSegments.Count; $s++) {
            if ($codeSegments[$s].StartsWith('`')) {
                continue
            }
            $sentences = [regex]::Split($codeSegments[$s], '(?<=[\.\!\?])\s+(?=[A-Z0-9"''(\[])')
            $kept = @($sentences | Where-Object { -not $Regex.IsMatch($_) })
            $newSeg = ($kept -join ' ')
            if ($newSeg -ne $codeSegments[$s]) {
                $changed = $true
                $codeSegments[$s] = $newSeg
            }
        }
        if ($changed) {
            $annotations[$i].Status = 'Changed'
            $annotations[$i].NewText = ($codeSegments -join '')
        }
    }
    return @{ Annotations = $annotations; Warnings = @() }
}

function Invoke-ParagraphMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $n = $Contexts.Count
    $annotations = New-Annotations -Count $n
    $warnings = New-Object System.Collections.Generic.List[string]

    $i = 0
    while ($i -lt $n) {
        if ([string]::IsNullOrWhiteSpace($Contexts[$i].Text)) {
            $i++
            continue
        }
        $start = $i
        while ($i -lt $n -and -not [string]::IsNullOrWhiteSpace($Contexts[$i].Text)) {
            $i++
        }
        $end = $i

        $hasProtected = $false
        $matches = $false
        for ($k = $start; $k -lt $end; $k++) {
            if ($Protected[$k]) {
                $hasProtected = $true
            }
            elseif ($Regex.IsMatch($Contexts[$k].Text)) {
                $matches = $true
            }
        }

        if ($matches -and $hasProtected) {
            $warnings.Add("Paragraph at line $($start + 1) matches but overlaps a protected region (front matter/code fence) - skipped, review manually.")
        }
        elseif ($matches) {
            for ($k = $start; $k -lt $end; $k++) {
                $annotations[$k].Status = 'Removed'
            }
        }
    }

    return @{ Annotations = $annotations; Warnings = @($warnings) }
}

function Invoke-SectionMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $n = $Contexts.Count
    $annotations = New-Annotations -Count $n
    $warnings = @()

    $headings = @()
    for ($i = 0; $i -lt $n; $i++) {
        if ($Contexts[$i].HeadingLevel -gt 0) {
            $headings += $i
        }
    }

    for ($h = 0; $h -lt $headings.Count; $h++) {
        $start = $headings[$h]
        $level = $Contexts[$start].HeadingLevel

        # fullEnd bounds this heading's whole subtree (used when actually deleting).
        $fullEnd = $n
        for ($k = $h + 1; $k -lt $headings.Count; $k++) {
            if ($Contexts[$headings[$k]].HeadingLevel -le $level) {
                $fullEnd = $headings[$k]
                break
            }
        }

        # directEnd bounds only this heading's own text, stopping at the next heading of
        # ANY level - a match inside a nested subsection must not delete an ancestor
        # section (and, transitively, unrelated sibling subsections under it).
        $directEnd = if ($h + 1 -lt $headings.Count) { $headings[$h + 1] } else { $n }

        $matches = $false
        for ($i = $start; $i -lt $directEnd; $i++) {
            if ($Protected[$i]) {
                continue
            }
            if ($Regex.IsMatch($Contexts[$i].Text)) {
                $matches = $true
                break
            }
        }

        if ($matches) {
            for ($i = $start; $i -lt $fullEnd; $i++) {
                $annotations[$i].Status = 'Removed'
            }
        }
    }

    return @{ Annotations = $annotations; Warnings = $warnings }
}

function Invoke-TableRowMode {
    param($Contexts, [bool[]]$Protected, [regex]$Regex)

    $n = $Contexts.Count
    $annotations = New-Annotations -Count $n
    $warnings = New-Object System.Collections.Generic.List[string]

    $i = 0
    while ($i -lt $n) {
        if ($Contexts[$i].IsTableHeader -and ($i + 1) -lt $n -and $Contexts[$i + 1].IsTableSeparator) {
            $headerIdx = $i
            $j = $i + 2
            $dataIndices = @()
            while ($j -lt $n -and $Contexts[$j].IsTableDataRow) {
                $dataIndices += $j
                $j++
            }

            $keptCount = 0
            foreach ($di in $dataIndices) {
                if (-not $Protected[$di] -and $Regex.IsMatch($Contexts[$di].Text)) {
                    $annotations[$di].Status = 'Removed'
                }
                else {
                    $keptCount++
                }
            }

            if ($dataIndices.Count -gt 0 -and $keptCount -eq 0) {
                $warnings.Add("Table at line $($headerIdx + 1) would have 0 data rows remaining - all rows matched. Review before relying on this table.")
            }

            $i = $j
        }
        else {
            $i++
        }
    }

    return @{ Annotations = $annotations; Warnings = @($warnings) }
}

function Remove-YamlKeysInRange {
    param($Contexts, [regex]$Regex, $Annotations, [int]$Start, [int]$EndExclusive)

    $i = $Start
    while ($i -lt $EndExclusive) {
        $line = $Contexts[$i].Text
        if ($line -match '^(?<indent>\s*)(?<key>[\w\-\.]+)\s*:') {
            $indent = $Matches['indent'].Length
            $key = $Matches['key']
            if ($Regex.IsMatch($key) -or $Regex.IsMatch($line)) {
                $Annotations[$i].Status = 'Removed'
                $j = $i + 1
                while ($j -lt $EndExclusive) {
                    $next = $Contexts[$j].Text
                    if ([string]::IsNullOrWhiteSpace($next)) {
                        break
                    }
                    $nextIndent = $next.Length - $next.TrimStart().Length
                    if ($nextIndent -gt $indent) {
                        $Annotations[$j].Status = 'Removed'
                        $j++
                    }
                    else {
                        break
                    }
                }
                $i = $j
                continue
            }
        }
        $i++
    }
}

function Invoke-YamlPropertyMode {
    param($Contexts, [regex]$Regex, [bool]$IsYamlFile)

    $n = $Contexts.Count
    $annotations = New-Annotations -Count $n
    $warnings = New-Object System.Collections.Generic.List[string]

    if ($IsYamlFile) {
        Remove-YamlKeysInRange -Contexts $Contexts -Regex $Regex -Annotations $annotations -Start 0 -EndExclusive $n
    }
    else {
        $fmIndices = @(for ($i = 0; $i -lt $n; $i++) { if ($Contexts[$i].InFrontMatter) { $i } })
        if ($fmIndices.Count -gt 0) {
            $start = ($fmIndices | Measure-Object -Minimum).Minimum
            $end = ($fmIndices | Measure-Object -Maximum).Maximum + 1
            Remove-YamlKeysInRange -Contexts $Contexts -Regex $Regex -Annotations $annotations -Start $start -EndExclusive $end
        }
    }

    return @{ Annotations = $annotations; Warnings = @($warnings) }
}

function Get-FrontMatterBlockText {
    param([string[]]$Lines)

    if ($Lines.Count -eq 0 -or $Lines[0].Trim() -ne '---') {
        return $null
    }
    for ($i = 1; $i -lt $Lines.Count; $i++) {
        $trimmed = $Lines[$i].Trim()
        if ($trimmed -eq '---' -or $trimmed -eq '...') {
            if ($i -eq 1) {
                return ''
            }
            return ($Lines[1..($i - 1)] -join "`n")
        }
    }
    return $null
}

function Test-YamlBlockValid {
    param([string]$YamlText)

    if ([string]::IsNullOrWhiteSpace($YamlText)) {
        return $true
    }
    try {
        $null = ConvertFrom-Yaml -Yaml $YamlText -Ordered
        return $true
    }
    catch {
        return $false
    }
}

function Invoke-ModeDispatch {
    param([string]$Mode, $Contexts, [bool[]]$Protected, [regex]$Regex, [bool]$IsYamlFile)

    switch ($Mode) {
        'Line' { Invoke-LineMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'Substring' { Invoke-SubstringMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'Sentence' { Invoke-SentenceMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'Paragraph' { Invoke-ParagraphMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'Section' { Invoke-SectionMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'TableRow' { Invoke-TableRowMode -Contexts $Contexts -Protected $Protected -Regex $Regex }
        'YamlProperty' { Invoke-YamlPropertyMode -Contexts $Contexts -Regex $Regex -IsYamlFile $IsYamlFile }
    }
}

if (-not $WhatIfPreference) {
    Test-GitCleanOrAllowed -Root $Root -AllowDirty:$AllowDirty
}

$regex = New-Object System.Text.RegularExpressions.Regex($Pattern, [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)

$files = Get-ChildItem -LiteralPath $Root -Recurse -File |
Where-Object { $Extensions -contains $_.Extension.ToLowerInvariant() -and -not (Test-IsExcluded $_.FullName) }

$rootResolved = (Resolve-Path -LiteralPath $Root).Path
$totalRemoved = 0
$totalChanged = 0
$changedFiles = New-Object System.Collections.Generic.List[object]

foreach ($file in $files) {
    $lines = @(Get-Content -LiteralPath $file.FullName -Encoding UTF8)
    if ($lines.Count -eq 0) {
        continue
    }

    $contexts = Get-LineContext -Lines $lines
    $protectedMask = Get-ProtectedMask -Contexts $contexts -IncludeCode $IncludeCodeBlocks.IsPresent -IncludeFrontMatter $IncludeFrontMatter.IsPresent
    $extLower = $file.Extension.ToLowerInvariant()
    $isYamlFile = ($extLower -eq '.yaml' -or $extLower -eq '.yml')

    $result = Invoke-ModeDispatch -Mode $Mode -Contexts $contexts -Protected $protectedMask -Regex $regex -IsYamlFile $isYamlFile
    $annotations = $result.Annotations
    $relative = $file.FullName.Substring($rootResolved.Length).TrimStart("\", "/")

    foreach ($w in $result.Warnings) {
        Write-Warning "${relative}: $w"
    }

    $removedCount = @($annotations | Where-Object { $_.Status -eq 'Removed' }).Count
    $changedCount = @($annotations | Where-Object { $_.Status -eq 'Changed' }).Count

    if ($removedCount -eq 0 -and $changedCount -eq 0) {
        continue
    }

    if ($Preview) {
        Write-Output "== $relative =="
        for ($i = 0; $i -lt $lines.Count; $i++) {
            if ($annotations[$i].Status -eq 'Removed') {
                Write-Output ("  {0,5} - {1}" -f ($i + 1), $lines[$i])
            }
            elseif ($annotations[$i].Status -eq 'Changed') {
                Write-Output ("  {0,5} - {1}" -f ($i + 1), $lines[$i])
                Write-Output ("  {0,5} + {1}" -f ($i + 1), $annotations[$i].NewText)
            }
        }
        Write-Output ""
    }

    $newLines = @(for ($i = 0; $i -lt $lines.Count; $i++) {
            if ($annotations[$i].Status -eq 'Removed') {
                continue
            }
            elseif ($annotations[$i].Status -eq 'Changed') {
                $annotations[$i].NewText
            }
            else {
                $lines[$i]
            }
        })

    if ($Mode -eq 'YamlProperty' -and $YamlModuleAvailable) {
        $validationText = if ($isYamlFile) { ($newLines -join "`n") } else { Get-FrontMatterBlockText -Lines $newLines }
        if ($validationText -and -not (Test-YamlBlockValid -YamlText $validationText)) {
            Write-Warning "${relative}: resulting YAML failed to parse after removal - skipping changes to this file. Review pattern '$Pattern' manually."
            continue
        }
    }

    $changedFiles.Add([pscustomobject][ordered]@{
            File    = $relative
            Removed = $removedCount
            Changed = $changedCount
        })
    $totalRemoved += $removedCount
    $totalChanged += $changedCount

    if ($PSCmdlet.ShouldProcess($file.FullName, "Apply $Mode changes ($removedCount removed, $changedCount changed)")) {
        Set-Content -LiteralPath $file.FullName -Value $newLines -Encoding UTF8
    }
}

if ($changedFiles.Count -eq 0) {
    Write-Output "No changes for pattern: $Pattern (mode: $Mode)"
    exit 0
}

Write-Output "Removed $totalRemoved line(s), changed $totalChanged line(s) across $($changedFiles.Count) file(s) [mode: $Mode]:"
Write-Output ""

foreach ($entry in $changedFiles) {
    Write-Output ("  {0}: {1} removed, {2} changed" -f $entry.File, $entry.Removed, $entry.Changed)
}
