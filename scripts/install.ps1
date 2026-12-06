# Installs the skills and agents into your Claude Code user folder (~/.claude).
# Usage: powershell -File scripts/install.ps1
$root = Split-Path -Parent $PSScriptRoot
$dest = Join-Path $HOME ".claude"
New-Item -ItemType Directory -Force "$dest\skills", "$dest\agents" | Out-Null
Copy-Item "$root\skills\*" "$dest\skills" -Recurse -Force
Copy-Item "$root\agents\*.md" "$dest\agents" -Force
Write-Host "Installed skills and agents to $dest"
Write-Host "Register the MCP server (run once):"
Write-Host "  claude mcp add chamsys-docs -- `"$root\.venv\Scripts\python.exe`" -m chamsys_kb serve"
Write-Host "NOTE: run python -m chamsys_kb from $root (or set CHAMSYS_KB_DATA) so the index is found."
