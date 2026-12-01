# Creates this week's devlog, opens it in Notepad, then publishes it to the GitHub profile.
# Usage: double-click "New devlog" on the Desktop (or run this file in PowerShell).
param(
    [string]$Title,
    [switch]$NoEdit,   # skip Notepad (for testing)
    [switch]$NoPush,   # skip git push (for testing)
    [datetime]$Date = (Get-Date)
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
Set-Location $repo

# ISO week number (the Thursday of this week decides the year/week)
$today = $Date
$thu = $today.Date.AddDays(3 - (([int]$today.DayOfWeek + 6) % 7))
$week = [int]([math]::Floor(($thu.DayOfYear - 1) / 7) + 1)
$year = $thu.Year
$name = '{0}-W{1:D2}.md' -f $year, $week
$file = Join-Path $repo "devlogs\$name"

Write-Host ''
Write-Host "  NEON SCRAP STUDIO  -  devlog week $week, $year" -ForegroundColor Cyan
Write-Host ''

if (-not (Test-Path $file)) {
    if (-not $Title) { $Title = Read-Host '  Headline for this week' }
    if (-not $Title) { $Title = "Week $week" }
    $stamp = $today.ToString('dd MMM yyyy', [Globalization.CultureInfo]::InvariantCulture).ToUpper()
    $body = @"
---
title: $Title
date: $($today.ToString('yyyy-MM-dd'))
---

<sub>DEVLOG · WEEK $week · $stamp</sub>

## $Title

One or two sentences on the week.

#### New
-

#### Updates
- **Game name** — what changed.

#### Fixes
-

#### Next
-

---
<sub><a href="README.md">← All entries</a></sub>
"@
    [IO.File]::WriteAllText($file, $body.Replace("`r`n", "`n"), (New-Object Text.UTF8Encoding $false))
    Write-Host "  Created devlogs\$name"
} else {
    Write-Host "  This week's devlog already exists - opening it."
}

if (-not $NoEdit) {
    Write-Host '  Write your update in Notepad, save (Ctrl+S) and close it to publish.'
    Start-Process notepad.exe $file -Wait
}

if ($NoPush) { Write-Host '  (test mode: not published)'; return }

git pull -q
git add devlogs
git diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Host '  Nothing changed - nothing to publish.'; return }
git commit -q -m "Devlog week $week, $year"
git push -q
Write-Host ''
Write-Host '  Published! Your profile updates in about a minute:' -ForegroundColor Green
Write-Host '  https://github.com/NeonScrapStudio'
