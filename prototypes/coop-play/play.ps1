param(
    [ValidateSet('relay', 'dash_teleport', 'dash_spark', 'teleport_spark')]
    [string]$Kit = 'relay'
)
$ErrorActionPreference = 'Stop'
$game = Join-Path $PSScriptRoot '../../../companions-loop/build/Release/companions_loop.exe'
if (!(Test-Path -LiteralPath $game)) { throw "Missing game executable at $game" }
node (Join-Path $PSScriptRoot 'gate/build.js')
if ($LASTEXITCODE -ne 0) { throw 'Level build failed' }
& $game --assets-dir (Join-Path $PSScriptRoot 'gate/assets') --level $Kit
