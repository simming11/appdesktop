import sys
import psutil
import random
from datetime import datetime
from collections import deque
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QProgressBar, QGroupBox, 
                             QGridLayout, QPushButton, QFrame)
from PyQt6.QtCore import QTimer, Qt, QPropertyAnimation, QEasingCurve, QRect, pyqtProperty
from PyQt6.QtGui import QFont, QPalette, QColor, QPainter, QPen, QLinearGradient, QBrush

class AnimatedProgressBar(QProgressBar):
    def __init__(self):
        super().__init__()
        self._hue = 0
        self.rainbow_mode = False
        
    def get_hue(self):
        return self._hue
    
    def set_hue(self, value):
        self._hue = value
        self.update()
    
    hue = pyqtProperty(int, get_hue, set_hue)
    
    def paintEvent(self, event):
        if self.rainbow_mode:
            # Rainbow effect
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Background
            painter.setBrush(QColor(15, 52, 96))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(self.rect(), 8, 8)
            
            # Progress with rainbow
            if self.value() > 0:
                progress_width = int(self.width() * self.value() / 100)
                gradient = QLinearGradient(0, 0, progress_width, 0)
                
                for i in range(5):
                    pos = i / 4
                    hue = (self._hue + i * 60) % 360
                    gradient.setColorAt(pos, QColor.fromHsv(hue, 255, 255))
                
                painter.setBrush(gradient)
                painter.drawRoundedRect(0, 0, progress_width, self.height(), 6, 6)
            
            # Text
            painter.setPen(QColor(255, 255, 255))
            painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"{self.value()}%")
        else:
            super().paintEvent(event)

class LiveChart(QWidget):
    def __init__(self, title, max_points=50):
        super().__init__()
        self.title = title
        self.data = deque([0] * max_points, maxlen=max_points)
        self.max_points = max_points
        self.setMinimumHeight(150)
        
    def add_data(self, value):
        self.data.append(value)
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), QColor(22, 33, 62))
        
        # Title
        painter.setPen(QColor(0, 212, 255))
        painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        painter.drawText(10, 20, self.title)
        
        # Draw grid
        painter.setPen(QPen(QColor(50, 50, 80), 1, Qt.PenStyle.DotLine))
        for i in range(5):
            y = 40 + (self.height() - 50) * i / 4
            painter.drawLine(10, int(y), self.width() - 10, int(y))
        
        # Draw chart
        if len(self.data) > 1:
            points = []
            width = self.width() - 20
            height = self.height() - 50
            
            for i, value in enumerate(self.data):
                x = 10 + (width * i / (self.max_points - 1))
                y = 40 + height - (height * value / 100)
                points.append((x, y))
            
            # Draw gradient fill
            gradient = QLinearGradient(0, 40, 0, self.height() - 10)
            gradient.setColorAt(0, QColor(0, 212, 255, 100))
            gradient.setColorAt(1, QColor(0, 212, 255, 0))
            
            painter.setBrush(gradient)
            painter.setPen(Qt.PenStyle.NoPen)
            
            # Create polygon for fill
            from PyQt6.QtCore import QPointF
            polygon = [QPointF(points[0][0], self.height() - 10)]
            for x, y in points:
                polygon.append(QPointF(x, y))
            polygon.append(QPointF(points[-1][0], self.height() - 10))
            
            from PyQt6.QtGui import QPolygonF
            painter.drawPolygon(QPolygonF(polygon))
            
            # Draw line
            painter.setPen(QPen(QColor(0, 212, 255), 2))
            for i in range(len(points) - 1):
                painter.drawLine(int(points[i][0]), int(points[i][1]), 
                               int(points[i+1][0]), int(points[i+1][1]))
            
            # Draw current value
            if points:
                last_x, last_y = points[-1]
                painter.setBrush(QColor(0, 212, 255))
                painter.drawEllipse(int(last_x - 4), int(last_y - 4), 8, 8)
                
                # Value label
                painter.setPen(QColor(255, 255, 255))
                painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                value_text = f"{self.data[-1]:.1f}%"
                painter.drawText(int(last_x + 10), int(last_y + 5), value_text)

class AchievementPopup(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #FFD700, stop:1 #FFA500);
            color: #000;
            padding: 15px 25px;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            border: 3px solid #FFD700;
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(3000)
        self.animation.setEasingCurve(QEasingCurve.Type.OutBounce)

class FunSystemMonitor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎮 Fun System Monitor - สนุกกับการดูระบบ!")
        self.setGeometry(100, 100, 1000, 800)
        
        # Achievement tracking
        self.achievements = {
            'first_run': False,
            'high_cpu': False,
            'low_memory': False,
            'rainbow_activated': False,
            'speed_demon': False
        }
        
        self.rainbow_mode = False
        self.score = 0
        self.combo = 0
        
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0f0c29, stop:0.5 #302b63, stop:1 #24243e);
            }
            QGroupBox {
                background-color: rgba(22, 33, 62, 0.8);
                border: 2px solid #00d4ff;
                border-radius: 15px;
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
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00d4ff, stop:1 #0099cc);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ffff, stop:1 #00ccff);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0099cc, stop:1 #007799);
            }
        """)
        
        self.init_ui()
        
        # Timer for updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)
        
        # Rainbow animation timer
        self.rainbow_timer = QTimer()
        self.rainbow_timer.timeout.connect(self.update_rainbow)
        
        # First run achievement
        self.show_achievement("🎉 ยินดีต้อนรับ!", "เริ่มต้นการผจญภัย!")
        self.achievements['first_run'] = True
        
        self.update_stats()
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with score
        header_layout = QHBoxLayout()
        
        title = QLabel("🎮 FUN SYSTEM MONITOR")
        title.setStyleSheet("""
            font-size: 32px; 
            font-weight: bold; 
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #00d4ff, stop:0.5 #ff00ff, stop:1 #00d4ff);
            -webkit-background-clip: text;
            color: #00d4ff;
            padding: 10px;
        """)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        self.score_label = QLabel("🏆 Score: 0")
        self.score_label.setStyleSheet("font-size: 20px; color: #FFD700; font-weight: bold;")
        header_layout.addWidget(self.score_label)
        
        main_layout.addLayout(header_layout)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.rainbow_btn = QPushButton("🌈 RAINBOW MODE")
        self.rainbow_btn.clicked.connect(self.toggle_rainbow)
        button_layout.addWidget(self.rainbow_btn)
        
        self.boost_btn = QPushButton("⚡ BOOST SCORE")
        self.boost_btn.clicked.connect(self.boost_score)
        button_layout.addWidget(self.boost_btn)
        
        self.achievement_btn = QPushButton("🏆 ACHIEVEMENTS")
        self.achievement_btn.clicked.connect(self.show_achievements)
        button_layout.addWidget(self.achievement_btn)
        
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        # Performance Score
        perf_group = QGroupBox("⚡ PERFORMANCE SCORE")
        perf_layout = QVBoxLayout()
        
        self.perf_label = QLabel("กำลังคำนวณ...")
        self.perf_label.setStyleSheet("font-size: 24px; color: #00ff00; font-weight: bold;")
        self.perf_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        perf_layout.addWidget(self.perf_label)
        
        self.combo_label = QLabel("COMBO: x1")
        self.combo_label.setStyleSheet("font-size: 16px; color: #ff00ff;")
        self.combo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        perf_layout.addWidget(self.combo_label)
        
        perf_group.setLayout(perf_layout)
        main_layout.addWidget(perf_group)
        
        # Charts row
        charts_layout = QHBoxLayout()
        
        self.cpu_chart = LiveChart("📊 CPU History")
        charts_layout.addWidget(self.cpu_chart)
        
        self.mem_chart = LiveChart("💾 RAM History")
        charts_layout.addWidget(self.mem_chart)
        
        main_layout.addLayout(charts_layout)
        
        # CPU Section with animated bar
        cpu_group = QGroupBox("⚡ CPU - POWER LEVEL")
        cpu_layout = QVBoxLayout()
        
        self.cpu_label = QLabel("การใช้งาน: 0%")
        self.cpu_label.setStyleSheet("font-size: 18px; color: white; font-weight: bold;")
        cpu_layout.addWidget(self.cpu_label)
        
        self.cpu_bar = AnimatedProgressBar()
        self.cpu_bar.setMinimumHeight(35)
        cpu_layout.addWidget(self.cpu_bar)
        
        cpu_count = psutil.cpu_count(logical=False)
        cpu_threads = psutil.cpu_count(logical=True)
        self.cpu_info = QLabel(f"⚙️ Cores: {cpu_count} | 🧵 Threads: {cpu_threads}")
        self.cpu_info.setStyleSheet("color: #aaa; font-size: 12px;")
        cpu_layout.addWidget(self.cpu_info)
        
        cpu_group.setLayout(cpu_layout)
        main_layout.addWidget(cpu_group)
        
        # Memory Section
        mem_group = QGroupBox("💾 RAM - MEMORY POWER")
        mem_layout = QVBoxLayout()
        
        self.mem_label = QLabel("การใช้งาน: 0%")
        self.mem_label.setStyleSheet("font-size: 18px; color: white; font-weight: bold;")
        mem_layout.addWidget(self.mem_label)
        
        self.mem_bar = AnimatedProgressBar()
        self.mem_bar.setMinimumHeight(35)
        mem_layout.addWidget(self.mem_bar)
        
        self.mem_info = QLabel("ใช้ไป: 0 GB / ทั้งหมด: 0 GB")
        self.mem_info.setStyleSheet("color: #aaa; font-size: 12px;")
        mem_layout.addWidget(self.mem_info)
        
        mem_group.setLayout(mem_layout)
        main_layout.addWidget(mem_group)
        
        # Network with fun stats
        net_group = QGroupBox("🌐 NETWORK - DATA FLOW")
        net_layout = QVBoxLayout()
        
        self.net_label = QLabel("กำลังโหลดข้อมูล...")
        self.net_label.setStyleSheet("color: #00ff00; font-size: 13px; font-weight: bold;")
        net_layout.addWidget(self.net_label)
        
        net_group.setLayout(net_layout)
        main_layout.addWidget(net_group)
        
        main_layout.addStretch()
    
    def update_stats(self):
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        self.cpu_label.setText(f"⚡ POWER: {cpu_percent:.1f}%")
        self.cpu_bar.setValue(int(cpu_percent))
        self.cpu_chart.add_data(cpu_percent)
        
        # Check for high CPU achievement
        if cpu_percent > 80 and not self.achievements['high_cpu']:
            self.show_achievement("🔥 HIGH POWER!", "CPU ทำงานหนักมาก!")
            self.achievements['high_cpu'] = True
            self.score += 100
        
        # Memory
        mem = psutil.virtual_memory()
        mem_percent = mem.percent
        mem_used = mem.used / (1024**3)
        mem_total = mem.total / (1024**3)
        
        self.mem_label.setText(f"💾 MEMORY: {mem_percent:.1f}%")
        self.mem_bar.setValue(int(mem_percent))
        self.mem_chart.add_data(mem_percent)
        self.mem_info.setText(f"ใช้ไป: {mem_used:.2f} GB / ทั้งหมด: {mem_total:.2f} GB")
        
        # Check for low memory achievement
        if mem_percent < 30 and not self.achievements['low_memory']:
            self.show_achievement("✨ EFFICIENT!", "ใช้ RAM น้อยมาก!")
            self.achievements['low_memory'] = True
            self.score += 50
        
        # Network
        net_io = psutil.net_io_counters()
        sent_mb = net_io.bytes_sent / (1024**2)
        recv_mb = net_io.bytes_recv / (1024**2)
        
        self.net_label.setText(
            f"📤 ส่ง: {sent_mb:.2f} MB | 📥 รับ: {recv_mb:.2f} MB | "
            f"📦 Packets: {net_io.packets_sent + net_io.packets_recv:,}"
        )
        
        # Calculate performance score
        perf_score = self.calculate_performance_score(cpu_percent, mem_percent)
        self.perf_label.setText(f"🎯 {perf_score}/100")
        
        # Update combo
        if perf_score > 80:
            self.combo += 1
            self.score += self.combo
        else:
            self.combo = max(1, self.combo - 1)
        
        self.combo_label.setText(f"COMBO: x{self.combo}")
        self.score_label.setText(f"🏆 Score: {self.score}")
        
        # Update score
        self.score += 1
    
    def calculate_performance_score(self, cpu, mem):
        # Lower usage = better performance
        cpu_score = max(0, 100 - cpu)
        mem_score = max(0, 100 - mem)
        return int((cpu_score + mem_score) / 2)
    
    def toggle_rainbow(self):
        self.rainbow_mode = not self.rainbow_mode
        
        if self.rainbow_mode:
            self.rainbow_btn.setText("🌈 RAINBOW: ON")
            self.rainbow_timer.start(50)
            self.cpu_bar.rainbow_mode = True
            self.mem_bar.rainbow_mode = True
            
            if not self.achievements['rainbow_activated']:
                self.show_achievement("🌈 FABULOUS!", "Rainbow Mode ถูกเปิดใช้งาน!")
                self.achievements['rainbow_activated'] = True
                self.score += 200
        else:
            self.rainbow_btn.setText("🌈 RAINBOW MODE")
            self.rainbow_timer.stop()
            self.cpu_bar.rainbow_mode = False
            self.mem_bar.rainbow_mode = False
    
    def update_rainbow(self):
        current_hue = self.cpu_bar.hue
        new_hue = (current_hue + 5) % 360
        self.cpu_bar.hue = new_hue
        self.mem_bar.hue = new_hue
    
    def boost_score(self):
        boost = random.randint(50, 200)
        self.score += boost
        self.score_label.setText(f"🏆 Score: {self.score}")
        
        # Show temporary boost message
        self.show_achievement(f"⚡ BOOST!", f"+{boost} คะแนน!")
    
    def show_achievements(self):
        achieved = sum(1 for v in self.achievements.values() if v)
        total = len(self.achievements)
        
        msg = f"🏆 ความสำเร็จ: {achieved}/{total}\n\n"
        
        achievement_names = {
            'first_run': '🎉 First Run',
            'high_cpu': '🔥 High Power',
            'low_memory': '✨ Efficient',
            'rainbow_activated': '🌈 Fabulous',
            'speed_demon': '⚡ Speed Demon'
        }
        
        for key, name in achievement_names.items():
            status = "✅" if self.achievements[key] else "❌"
            msg += f"{status} {name}\n"
        
        self.show_achievement("🏆 ACHIEVEMENTS", msg)
    
    def show_achievement(self, title, message):
        popup = AchievementPopup(f"{title}\n{message}", self)
        popup.setGeometry(self.width() - 350, -100, 300, 100)
        popup.show()
        
        # Animate in
        popup.animation.setStartValue(QRect(self.width() - 350, -100, 300, 100))
        popup.animation.setEndValue(QRect(self.width() - 350, 20, 300, 100))
        popup.animation.start()
        
        # Auto hide after 3 seconds
        QTimer.singleShot(3000, popup.deleteLater)

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = FunSystemMonitor()
    window.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
