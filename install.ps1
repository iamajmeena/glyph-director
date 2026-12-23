param([string]$Sounds = "$PSScriptRoot\sounds", [string]$Pictures = "$PSScriptRoot\pictures")
$ErrorActionPreference = 'Stop'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { throw 'FFmpeg is missing. Install it first (winget install Gyan.FFmpeg), then run this again.' }
if (-not (Test-Path "$PSScriptRoot\.venv")) { py -3.10 -m venv "$PSScriptRoot\.venv" }
& "$PSScriptRoot\.venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check -r "$PSScriptRoot\requirements.txt"
if ($LASTEXITCODE -ne 0) { throw 'Installing the Python packages failed. Check the internet connection and run this again.' }
$target = Join-Path $HOME '.claude\skills\glyph-director'
New-Item -ItemType Directory -Force $target, $Sounds, $Pictures | Out-Null
$text = [IO.File]::ReadAllText("$PSScriptRoot\skill\SKILL.md")
$text = $text.Replace('{ENGINE}', $PSScriptRoot).Replace('{SOUNDS}', $Sounds.Replace('\', '/')).Replace('{PICTURES}', $Pictures.Replace('\', '/'))
[IO.File]::WriteAllText("$target\SKILL.md", $text, (New-Object Text.UTF8Encoding $false))
& "$PSScriptRoot\.venv\Scripts\python.exe" -X utf8 -m glyph_auto.reel styles
Write-Host "Glyph Director is ready. In Claude Code say: edit this reel in Night Signal."
