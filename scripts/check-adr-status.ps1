[CmdletBinding()]
param(
    [string]$AdrDirectory = (Join-Path $PSScriptRoot "..\..\product-knowledge\decisions")
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Detects drift between an ADR's frontmatter `status` field and its body text: some ADRs
# carry a `## Status` section reading "Superseded by ADR-###" while frontmatter still says
# `Approved` (or vice versa) because nothing enforces the two staying in sync. Governance
# (../governance/documentation-governance.md, "Lifecycle Rules") defines `Superseded` as the
# status specifically for ADRs a later decision has replaced.
#
# -AdrDirectory defaults to the sibling product-knowledge repo's decisions/ folder, assuming
# this repo's standard sibling-repo workspace layout ($root/ai-orchestration, $root/product-
# knowledge); pass an explicit path to point at a different checkout or location.

if (-not (Test-Path -LiteralPath $AdrDirectory)) {
    throw "ADR directory not found: $AdrDirectory"
}

function Get-FrontmatterStatus {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [AllowEmptyString()]
        [string[]]$Lines
    )

    if ($Lines.Count -eq 0 -or $Lines[0].Trim() -ne "---") {
        return $null
    }

    for ($i = 1; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i].Trim() -eq "---") {
            return $null
        }

        if ($Lines[$i] -match '^\s*status\s*:\s*(.*)$') {
            return $Matches[1].Trim().Trim('"').Trim("'")
        }
    }

    return $null
}

function Get-BodyLines {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [AllowEmptyString()]
        [string[]]$Lines
    )

    if ($Lines.Count -eq 0 -or $Lines[0].Trim() -ne "---") {
        return $Lines
    }

    for ($i = 1; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i].Trim() -eq "---") {
            if ($i + 1 -gt $Lines.Count - 1) {
                return @()
            }
            return $Lines[($i + 1)..($Lines.Count - 1)]
        }
    }

    return @()
}

$files = @(Get-ChildItem -LiteralPath $AdrDirectory -Filter "ADR-*.md" -File | Sort-Object -Property Name)

if ($files.Count -eq 0) {
    Write-Output "No ADR-*.md files found under: $AdrDirectory"
    exit 0
}

$supersededPattern = "Superseded by ADR-\d+"
$errors = New-Object System.Collections.Generic.List[string]

foreach ($file in $files) {
    $lines = @(Get-Content -LiteralPath $file.FullName -Encoding UTF8)
    $status = Get-FrontmatterStatus -Lines $lines
    $bodyLines = @(Get-BodyLines -Lines $lines)

    if ($null -eq $status) {
        $errors.Add("$($file.Name): could not find a frontmatter 'status' field")
        continue
    }

    $bodyClaimsSuperseded = $false
    foreach ($line in $bodyLines) {
        if ($line -match $supersededPattern) {
            $bodyClaimsSuperseded = $true
            break
        }
    }

    $statusIsSuperseded = ($status -eq "Superseded")

    if ($bodyClaimsSuperseded -and -not $statusIsSuperseded) {
        $errors.Add("$($file.Name): body says 'Superseded by ADR-###' but frontmatter status is '$status', not 'Superseded'")
    }
    elseif ($statusIsSuperseded -and -not $bodyClaimsSuperseded) {
        $errors.Add("$($file.Name): frontmatter status is 'Superseded' but body has no line matching 'Superseded by ADR-###'")
    }
}

if ($errors.Count -eq 0) {
    Write-Output "OK: $($files.Count) ADR file(s) checked under '$AdrDirectory', frontmatter status agrees with body text in every file."
    exit 0
}

Write-Output "Found $($errors.Count) ADR status mismatch(es) under '$AdrDirectory':"
Write-Output ""
foreach ($errorMessage in $errors) {
    Write-Output "  - $errorMessage"
}

exit 1
