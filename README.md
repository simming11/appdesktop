# System Monitor Desktop App

แอพพลิเคชัน Native Desktop สำหรับติดตามสถานะระบบแบบเรียลไทม์

## ฟีเจอร์

- 📊 แสดงการใช้งาน CPU แบบเรียลไทม์ (เปอร์เซ็นต์, cores, threads, speed)
- 💾 ติดตาม RAM usage พร้อมแสดงพื้นที่ว่าง
- 💿 แสดงพื้นที่ Disk ทุก drive พร้อม progress bar
- 🌐 แสดงข้อมูล Network (ส่ง/รับ data)
- 🎨 UI สวยงาม Native GUI ไม่ใช่เว็บ
- ⚡ อัพเดทข้อมูลทุก 1 วินาที
- 🎨 สีเปลี่ยนตามการใช้งาน (เขียว → ส้ม → แดง)

## ความต้องการระบบ

- Python 3.8 หรือสูงกว่า
- Windows / macOS / Linux

## การติดตั้ง

1. ติดตั้ง Python dependencies:
```bash
pip install -r requirements.txt
```

## การรันแอพ

```bash
python main.py
```

## เทคโนโลยีที่ใช้

- **PyQt6** - Native GUI Framework
- **psutil** - ดึงข้อมูลระบบ (CPU, RAM, Disk, Network)
- **Python** - ภาษาหลัก

## การสร้างไฟล์ .exe (Windows)

ถ้าต้องการสร้างไฟล์ .exe ที่รันได้โดยไม่ต้องติดตั้ง Python:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="SystemMonitor" main.py
```

ไฟล์ .exe จะอยู่ในโฟลเดอร์ `dist/`

## การพัฒนาต่อ

สามารถเพิ่มฟีเจอร์เพิ่มเติมได้:
- แสดงกราฟประวัติการใช้งาน
- แจ้งเตือนเมื่อใช้ทรัพยากรสูง
- แสดงรายละเอียด Process ที่กิน CPU/RAM สูง
- Export ข้อมูลเป็น CSV
- System tray icon
