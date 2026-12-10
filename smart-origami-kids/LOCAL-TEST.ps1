$ErrorActionPreference = 'Stop'
$commit = '854330dcfb953e3074633f62410c1ee0d69fb762'
$root = Join-Path $env:USERPROFILE ('Downloads\Origami-QA-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $root | Out-Null
$archive = Join-Path $root 'source.zip'
Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/bppit23-hash/BPP23-AI-LIBRARY/archive/$commit.zip" -OutFile $archive
Expand-Archive -LiteralPath $archive -DestinationPath $root
$source = Join-Path $root "BPP23-AI-LIBRARY-$commit\smart-origami-kids"
$files = @('studio.html','index.html','folding-guide.html','beginner-guide.html','visual-qa.html','PRINT-QA.md','README.md')
$target = Join-Path $root 'Smart-Origami-Kids-Build04.3'
New-Item -ItemType Directory -Path $target | Out-Null
foreach ($file in $files) { Copy-Item -LiteralPath (Join-Path $source $file) -Destination $target }
$zip = Join-Path $root 'Smart-Origami-Kids-Build04.3.zip'
Compress-Archive -Path (Join-Path $target '*') -DestinationPath $zip
Get-FileHash -LiteralPath $zip -Algorithm SHA256
Start-Process (Join-Path $target 'studio.html')
Write-Host "LOCAL TEST ONLY: $zip"
