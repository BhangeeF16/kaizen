[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Root,
    [Parameter(Mandatory = $true)][string[]]$Terms,
    [string[]]$Extensions = @(".md", ".yaml"),
    [string[]]$ExcludedSegments = @("\.git\", "\.obsidian\")
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# This script is portable: it has no knowledge of any specific project's terms or folder layout.
# Callers supply -Root (the folder to scan) and -Terms (literal strings to find). Use it to
# locate leftover references to a deleted file, a retired concept, or a hardcoded sibling-repo
# name/path before removing them — e.g. confirming a repo split left no dangling mentions.

if (-not (Test-Path -LiteralPath $Root)) {
    throw "Root not found: $Root"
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

$pattern = ($Terms | ForEach-Object { [regex]::Escape($_) }) -join "|"
$regex = New-Object System.Text.RegularExpressions.Regex($pattern, [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)

$rootResolved = (Resolve-Path -LiteralPath $Root).Path

$files = Get-ChildItem -LiteralPath $Root -Recurse -File |
Where-Object { $Extensions -contains $_.Extension.ToLowerInvariant() -and -not (Test-IsExcluded $_.FullName) }

$results = New-Object System.Collections.Generic.List[object]

foreach ($file in $files) {
    $lines = Get-Content -LiteralPath $file.FullName -Encoding UTF8
    for ($i = 0; $i -lt $lines.Count; $i++) {
        $match = $regex.Match($lines[$i])
        if ($match.Success) {
            $relative = $file.FullName.Substring($rootResolved.Length).TrimStart("\", "/")
            $results.Add([pscustomobject][ordered]@{
                    File = $relative
                    Line = $i + 1
                    Term = $match.Value
                    Text = $lines[$i].Trim()
                })
        }
    }
}

if ($results.Count -eq 0) {
    Write-Output "No references found for: $($Terms -join ', ')"
    exit 0
}

$grouped = $results | Group-Object -Property File | Sort-Object -Property Name

Write-Output "Found $($results.Count) reference(s) across $($grouped.Count) file(s):"
Write-Output ""

foreach ($group in $grouped) {
    Write-Output $group.Name
    foreach ($hit in $group.Group) {
        Write-Output ("  {0}: {1}" -f $hit.Line, $hit.Text)
    }
    Write-Output ""
}
