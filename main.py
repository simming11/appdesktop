import sys
import psutil
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QProgressBar, QGroupBox, QGridLayout)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QPalette, QColor

class SystemMonitor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("System Monitor - ติดตามสถานะระบบ")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a2e;
            }
            QGroupBox {
                background-color: #16213e;
                border: 2px solid #0f3460;
                border-radius: 10px;
                margin-top: 10px;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                color: #00d4ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLabel {
                color: #e0e0e0;
                font-size: 13px;
            }
            QProgressBar {
                border: 2px solid #0f3460;
                border-radius: 8px;
                text-align: center;
                background-color: #0f3460;
                color: white;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00d4ff, stop:1 #0099cc);
                border-radius: 6px;
            }
        """)
        
        self.init_ui()
        
        # ตั้งเวลาอัพเดททุก 1 วินาที
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)
        
        # อัพเดทครั้งแรก
        self.update_stats()
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # หัวข้อ
        title = QLabel("🖥️ System Monitor")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #00d4ff; margin-bottom: 10px;")
        main_layout.addWidget(title)
        
        subtitle = QLabel("ติดตามสถานะระบบแบบเรียลไทม์")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 14px; color: #aaa; margin-bottom: 20px;")
        main_layout.addWidget(subtitle)
        
        # CPU Section
        cpu_group = self.create_cpu_section()
        main_layout.addWidget(cpu_group)
        
        # Memory Section
        memory_group = self.create_memory_section()
        main_layout.addWidget(memory_group)
        
        # Disk Section
        disk_group = self.create_disk_section()
        main_layout.addWidget(disk_group)
        
        # Network Section
        network_group = self.create_network_section()
        main_layout.addWidget(network_group)
        
        main_layout.addStretch()
    
    def create_cpu_section(self):
        group = QGroupBox("⚡ CPU")
        layout = QVBoxLayout()
        
        # CPU Usage
        self.cpu_label = QLabel("การใช้งาน: 0%")
        self.cpu_label.setStyleSheet("font-size: 16px; color: white;")
        layout.addWidget(self.cpu_label)
        
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setMinimumHeight(30)
        layout.addWidget(self.cpu_bar)
        
        # CPU Info
        cpu_count = psutil.cpu_count(logical=False)
        cpu_threads = psutil.cpu_count(logical=True)
        cpu_freq = psutil.cpu_freq()
        
        info_layout = QHBoxLayout()
        self.cpu_info = QLabel(f"Cores: {cpu_count} | Threads: {cpu_threads} | Speed: {cpu_freq.current:.0f} MHz")
        self.cpu_info.setStyleSheet("color: #aaa; font-size: 12px;")
        info_layout.addWidget(self.cpu_info)
        layout.addLayout(info_layout)
        
        group.setLayout(layout)
        return group
    
    def create_memory_section(self):
        group = QGroupBox("💾 RAM")
        layout = QVBoxLayout()
        
        self.mem_label = QLabel("การใช้งาน: 0%")
        self.mem_label.setStyleSheet("font-size: 16px; color: white;")
        layout.addWidget(self.mem_label)
        
        self.mem_bar = QProgressBar()
        self.mem_bar.setMinimumHeight(30)
        layout.addWidget(self.mem_bar)
        
        self.mem_info = QLabel("ใช้ไป: 0 GB / ทั้งหมด: 0 GB | ว่าง: 0 GB")
        self.mem_info.setStyleSheet("color: #aaa; font-size: 12px;")
        layout.addWidget(self.mem_info)
        
        group.setLayout(layout)
        return group
    
    def create_disk_section(self):
        group = QGroupBox("💿 Disk Storage")
        self.disk_layout = QVBoxLayout()
        group.setLayout(self.disk_layout)
        return group
    
    def create_network_section(self):
        group = QGroupBox("🌐 Network")
        layout = QVBoxLayout()
        
        self.net_label = QLabel("กำลังโหลดข้อมูล...")
        self.net_label.setStyleSheet("color: #aaa; font-size: 12px;")
        layout.addWidget(self.net_label)
        
        group.setLayout(layout)
        return group
    
    def update_stats(self):
        # อัพเดท CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        self.cpu_label.setText(f"การใช้งาน: {cpu_percent:.1f}%")
        self.cpu_bar.setValue(int(cpu_percent))
        self.update_bar_color(self.cpu_bar, cpu_percent)
        
        # อัพเดท CPU Frequency
        cpu_freq = psutil.cpu_freq()
        cpu_count = psutil.cpu_count(logical=False)
        cpu_threads = psutil.cpu_count(logical=True)
        self.cpu_info.setText(f"Cores: {cpu_count} | Threads: {cpu_threads} | Speed: {cpu_freq.current:.0f} MHz")
        
        # อัพเดท Memory
        mem = psutil.virtual_memory()
        mem_percent = mem.percent
        mem_used = mem.used / (1024**3)
        mem_total = mem.total / (1024**3)
        mem_available = mem.available / (1024**3)
        
        self.mem_label.setText(f"การใช้งาน: {mem_percent:.1f}%")
        self.mem_bar.setValue(int(mem_percent))
        self.update_bar_color(self.mem_bar, mem_percent)
        self.mem_info.setText(f"ใช้ไป: {mem_used:.2f} GB / ทั้งหมด: {mem_total:.2f} GB | ว่าง: {mem_available:.2f} GB")
        
        # อัพเดท Disk
        self.update_disk_info()
        
        # อัพเดท Network
        self.update_network_info()
    
    def update_disk_info(self):
        # ลบ widgets เก่า
        while self.disk_layout.count():
            child = self.disk_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        partitions = psutil.disk_partitions()
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                
                disk_widget = QWidget()
                disk_layout = QVBoxLayout(disk_widget)
                disk_layout.setContentsMargins(0, 5, 0, 5)
                
                # ชื่อ drive
                name_label = QLabel(f"{partition.device} ({partition.mountpoint})")
                name_label.setStyleSheet("color: white; font-weight: bold;")
                disk_layout.addWidget(name_label)
                
                # Progress bar
                disk_bar = QProgressBar()
                disk_bar.setValue(int(usage.percent))
                disk_bar.setMinimumHeight(25)
                self.update_bar_color(disk_bar, usage.percent)
                disk_layout.addWidget(disk_bar)
                
                # ข้อมูล
                info_label = QLabel(
                    f"ใช้ไป: {usage.used / (1024**3):.2f} GB | "
                    f"ว่าง: {usage.free / (1024**3):.2f} GB | "
                    f"ทั้งหมด: {usage.total / (1024**3):.2f} GB ({usage.percent:.1f}%)"
                )
                info_label.setStyleSheet("color: #aaa; font-size: 11px;")
                disk_layout.addWidget(info_label)
                
                self.disk_layout.addWidget(disk_widget)
            except PermissionError:
                continue
    
    def update_network_info(self):
        net_io = psutil.net_io_counters()
        sent_mb = net_io.bytes_sent / (1024**2)
        recv_mb = net_io.bytes_recv / (1024**2)
        
        self.net_label.setText(
            f"ส่ง: {sent_mb:.2f} MB | รับ: {recv_mb:.2f} MB | "
            f"Packets ส่ง: {net_io.packets_sent:,} | รับ: {net_io.packets_recv:,}"
        )
    
    def update_bar_color(self, bar, percent):
        if percent > 80:
            bar.setStyleSheet(bar.styleSheet().replace(
                "stop:0 #00d4ff, stop:1 #0099cc",
                "stop:0 #ff4757, stop:1 #cc0000"
            ))
        elif percent > 60:
            bar.setStyleSheet(bar.styleSheet().replace(
                "stop:0 #00d4ff, stop:1 #0099cc",
                "stop:0 #ffa502, stop:1 #ff6348"
            ))

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = SystemMonitor()
    window.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
