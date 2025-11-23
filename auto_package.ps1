# Auto Package Creator - No Interaction
Write-Host "Creating Fun System Monitor Package..." -ForegroundColor Cyan

$packageDir = "FunSystemMonitor_Package"

if (Test-Path $packageDir) {
    Remove-Item $packageDir -Recurse -Force
}
New-Item -ItemType Directory -Path $packageDir | Out-Null

# Copy files
Copy-Item "dist\FunSystemMonitor.exe" -Destination "$packageDir\" -Force
Copy-Item "FunSystemMonitor_README.txt" -Destination "$packageDir\README.txt" -Force

# Create Quick Start
$quickStart = @"
FUN SYSTEM MONITOR - QUICK START

How to use:
1. Double click "FunSystemMonitor.exe"
2. Wait a moment (first time may take 5-10 seconds)
3. Enjoy!

Things to try:
- Click RAINBOW MODE button
- Click BOOST SCORE button
- Click ACHIEVEMENTS button
- Watch the live charts
- Try to unlock all achievements!

Read full manual: README.txt
Made with love by Antigravity AI
"@

$quickStart | Out-File -FilePath "$packageDir\QUICK_START.txt" -Encoding UTF8

# Create batch file
$batchContent = @"
@echo off
echo Starting Fun System Monitor...
start "" "%~dp0FunSystemMonitor.exe"
exit
"@

$batchContent | Out-File -FilePath "$packageDir\Start_FunSystemMonitor.bat" -Encoding ASCII

Write-Host "Package created successfully!" -ForegroundColor Green
Write-Host "Location: $packageDir" -ForegroundColor Yellow

# Create ZIP
$zipFile = "FunSystemMonitor_v1.0.zip"
if (Test-Path $zipFile) {
    Remove-Item $zipFile -Force
}

Write-Host "Creating ZIP file..." -ForegroundColor Yellow
Compress-Archive -Path "$packageDir\*" -DestinationPath $zipFile -Force

$zipSize = (Get-Item $zipFile).Length / 1MB
Write-Host "ZIP created: $zipFile ($("{0:N2}" -f $zipSize) MB)" -ForegroundColor Green

# List files
Write-Host "`nPackage contents:" -ForegroundColor Cyan
Get-ChildItem $packageDir | ForEach-Object {
    $size = if ($_.PSIsContainer) { "Folder" } else { "{0:N2} MB" -f ($_.Length / 1MB) }
    Write-Host "  - $($_.Name) ($size)" -ForegroundColor White
}

Write-Host "`nDone! Ready to share!" -ForegroundColor Green
