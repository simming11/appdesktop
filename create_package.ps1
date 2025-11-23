# Fun System Monitor - Package Creator
# สคริปต์สำหรับสร้าง package พร้อมแจกจ่าย

Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                                                              ║" -ForegroundColor Cyan
Write-Host "║      🎮 Fun System Monitor - Package Creator 🎮             ║" -ForegroundColor Cyan
Write-Host "║                                                              ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# สร้างโฟลเดอร์ package
$packageDir = "FunSystemMonitor_Package"
Write-Host "📦 กำลังสร้างโฟลเดอร์ package..." -ForegroundColor Yellow

if (Test-Path $packageDir) {
    Remove-Item $packageDir -Recurse -Force
}
New-Item -ItemType Directory -Path $packageDir | Out-Null

# Copy ไฟล์ที่จำเป็น
Write-Host "📋 กำลัง copy ไฟล์..." -ForegroundColor Yellow

Copy-Item "dist\FunSystemMonitor.exe" -Destination "$packageDir\" -Force
Copy-Item "FunSystemMonitor_README.txt" -Destination "$packageDir\README.txt" -Force

# สร้างไฟล์ Quick Start
Write-Host "📝 กำลังสร้างไฟล์ Quick Start..." -ForegroundColor Yellow

$quickStart = @"
FUN SYSTEM MONITOR - QUICK START

How to use:
1. Double click "FunSystemMonitor.exe"
2. Wait a moment (first time may take 5-10 seconds)
3. Enjoy!

Note: 
   - No installation required
   - Run immediately
   - 100% Safe

Things to try:
1. Click "RAINBOW MODE" button
2. Click "BOOST SCORE" button
3. Click "ACHIEVEMENTS" button
4. Watch the live charts
5. Try to unlock all achievements!

Read full manual: README.txt

Made with love by Antigravity AI
Version 1.0 - November 2025
"@

$quickStart | Out-File -FilePath "$packageDir\QUICK_START.txt" -Encoding UTF8

# Create batch file for running the program
Write-Host "Creating shortcut..." -ForegroundColor Yellow

$batchContent = @"
@echo off
title Fun System Monitor
echo Starting Fun System Monitor...
start "" "%~dp0FunSystemMonitor.exe"
timeout /t 2 >nul
exit
"@

$batchContent | Out-File -FilePath "$packageDir\Start_FunSystemMonitor.bat" -Encoding ASCII

# แสดงข้อมูลไฟล์
Write-Host ""
Write-Host "✅ สร้าง package สำเร็จ!" -ForegroundColor Green
Write-Host ""
Write-Host "📁 ไฟล์ใน package:" -ForegroundColor Cyan
Get-ChildItem $packageDir | ForEach-Object {
    $size = if ($_.PSIsContainer) { "โฟลเดอร์" } else { "{0:N2} MB" -f ($_.Length / 1MB) }
    Write-Host "   • $($_.Name) - $size" -ForegroundColor White
}

Write-Host ""
Write-Host "📦 Package อยู่ที่: $(Resolve-Path $packageDir)" -ForegroundColor Yellow
Write-Host ""

# ถามว่าต้องการ zip ไหม
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
$compress = Read-Host "ต้องการสร้างไฟล์ ZIP สำหรับแจกจ่ายไหม? (Y/N)"

if ($compress -eq "Y" -or $compress -eq "y") {
    $zipFile = "FunSystemMonitor_v1.0.zip"
    
    Write-Host ""
    Write-Host "🗜️  กำลังสร้างไฟล์ ZIP..." -ForegroundColor Yellow
    
    if (Test-Path $zipFile) {
        Remove-Item $zipFile -Force
    }
    
    Compress-Archive -Path "$packageDir\*" -DestinationPath $zipFile -Force
    
    $zipSize = (Get-Item $zipFile).Length / 1MB
    
    Write-Host ""
    Write-Host "✅ สร้างไฟล์ ZIP สำเร็จ!" -ForegroundColor Green
    Write-Host "   📦 ไฟล์: $zipFile" -ForegroundColor White
    Write-Host "   📊 ขนาด: $("{0:N2}" -f $zipSize) MB" -ForegroundColor White
    Write-Host ""
    Write-Host "🎉 พร้อมแจกจ่ายแล้ว! ส่งไฟล์ ZIP นี้ให้เพื่อนได้เลย!" -ForegroundColor Green
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "🎮 ขอให้สนุกกับ Fun System Monitor! 🎮" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# เปิด folder
$openFolder = Read-Host "ต้องการเปิดโฟลเดอร์ package ไหม? (Y/N)"
if ($openFolder -eq "Y" -or $openFolder -eq "y") {
    explorer $packageDir
}
