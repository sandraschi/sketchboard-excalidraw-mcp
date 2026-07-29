# VENDORED from mcp-central-docs/scripts/check-unicode-safe.ps1 - do not edit
# the logic here; fix upstream and re-vendor. Refresh with:
#   Copy-Item D:\Dev\repos\mcp-central-docs\scripts\check-unicode-safe.ps1 scripts\check-fleet-hygiene.ps1 -Force
#
# Fleet Unicode + shell-syntax safety checker.
# EM DASH (and other smart-typography chars) are never allowed anywhere in
# the fleet, any filetype - see standards/patterns/unicode_safety.md.
# Also flags PowerShell `&&`/`||` chaining, which fails outside pwsh 7+
# call-operator context and burns real debugging time on this fleet.
#
# Usage:
#   powershell.exe -NoProfile -File check-unicode-safe.ps1 [-RepoPath .] [-StagedOnly]
#
# -StagedOnly: only check files staged in git (git diff --cached --name-only).
#              This is the mode the pre-commit hook uses - fast, and only
#              flags what the commit is actually about to introduce.
param(
    [string]$RepoPath = (Get-Location).Path,
    [switch]$StagedOnly
)

$RepoPath = (Resolve-Path -LiteralPath $RepoPath).Path
$utf8 = [System.Text.UTF8Encoding]::new($false)

$badChars = @(
    @{ Char = [char]0x2013; Name = 'EN DASH' }
    @{ Char = [char]0x2014; Name = 'EM DASH' }
    @{ Char = [char]0x2018; Name = 'LEFT SINGLE QUOTE' }
    @{ Char = [char]0x2019; Name = 'RIGHT SINGLE QUOTE' }
    @{ Char = [char]0x201C; Name = 'LEFT DOUBLE QUOTE' }
    @{ Char = [char]0x201D; Name = 'RIGHT DOUBLE QUOTE' }
)

# Broadened 2026-07-17: no filetype gate. Every text file in the fleet is in
# scope - this used to require -IncludeMarkdown for .md; that gate is gone
# because it let em dashes through in docs, which is most of where they land.
$skipExtensions = @('.exe', '.dll', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf',
    '.zip', '.mcpb', '.woff', '.woff2', '.ttf', '.otf', '.ico', '.svg', '.lock', '.bak')

$skipDirNames = @(
    'node_modules', '.venv', 'venv', 'dist', 'build', '.git', '__pycache__',
    '.pytest_cache', 'htmlcov', 'target', '.ruff_cache'
)

# This checker's own source has to mention the && sequence in comments,
# messages, and its detection regex in order to describe/implement the
# rule - that's not the same as a script using && as a command separator.
# Self-exclude by filename from the && check only (still scanned for
# em dash like everything else).
$selfExcludeNames = @('check-unicode-safe.ps1', 'check-fleet-hygiene.ps1', 'vendor-fleet-hygiene-hook.ps1')

function Get-CandidateFiles {
    if ($StagedOnly) {
        Push-Location $RepoPath
        try {
            $staged = & git diff --cached --name-only --diff-filter=ACM 2>$null
        } finally {
            Pop-Location
        }
        return $staged | Where-Object { $_ } | ForEach-Object { Join-Path $RepoPath $_ } | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf }
    }

    Get-ChildItem -LiteralPath $RepoPath -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
        $rel = $_.FullName.Substring($RepoPath.Length).TrimStart('\', '/')
        $parts = $rel -split '[\\/]'
        $skip = $false
        foreach ($p in $parts) {
            if ($skipDirNames -contains $p) { $skip = $true; break }
        }
        if (-not $skip) { $_.FullName }
    }
}

$files = Get-CandidateFiles | Where-Object {
    $skipExtensions -notcontains ([System.IO.Path]::GetExtension($_).ToLowerInvariant())
}

$bad = [System.Collections.Generic.List[string]]::new()

foreach ($path in $files) {
    try {
        $content = [System.IO.File]::ReadAllText($path, $utf8)
    } catch {
        continue
    }
    if (-not $content) { continue }
    $rel = $path.Substring($RepoPath.Length).TrimStart('\', '/')
    $ext = [System.IO.Path]::GetExtension($path).ToLowerInvariant()
    $lines = $content -split "`r?`n"

    for ($i = 0; $i -lt $lines.Count; $i++) {
        foreach ($bc in $badChars) {
            $idx = $lines[$i].IndexOf($bc.Char)
            if ($idx -ge 0) {
                $start = [Math]::Max(0, $idx - 12)
                $len = [Math]::Min(40, $lines[$i].Length - $start)
                $context = $lines[$i].Substring($start, $len).Trim()
                $code = 'U+' + ([int]$bc.Char).ToString('X4')
                [void]$bad.Add("  ${rel}:$($i + 1):$idx $($bc.Name) ($code) ...$context...")
            }
        }

        if ($ext -in @('.ps1', '.psm1', '.bat', '.cmd') -and $selfExcludeNames -notcontains (Split-Path -Leaf $path)) {
            if ($lines[$i] -match '(?<!\|)&&(?!\|)') {
                $idx = $lines[$i].IndexOf('&&')
                $start = [Math]::Max(0, $idx - 12)
                $len = [Math]::Min(40, $lines[$i].Length - $start)
                $context = $lines[$i].Substring($start, $len).Trim()
                [void]$bad.Add("  ${rel}:$($i + 1):$idx POWERSHELL && (use ; or separate statements) ...$context...")
            }
        }
    }
}

if ($bad.Count -gt 0) {
    Write-Host "FLEET SAFETY CHECK: $($bad.Count) violation(s) in $RepoPath" -ForegroundColor Red
    Write-Host "EM DASH is never allowed, anywhere, any filetype. PowerShell && is never allowed - use ; or separate statements." -ForegroundColor Yellow
    Write-Host "See standards/patterns/unicode_safety.md and standards/POWERSHELL_STANDARDS.md" -ForegroundColor DarkGray
    $bad | ForEach-Object { Write-Host $_ -ForegroundColor Yellow }
    exit 1
}

Write-Host "FLEET SAFETY CHECK: Clean ($RepoPath)" -ForegroundColor Green
exit 0
