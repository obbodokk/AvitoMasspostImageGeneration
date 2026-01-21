import sys
import os
import random
import hashlib
from datetime import datetime
from PIL import Image, ImageEnhance
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class ImageGenerator:
    def __init__(self):
        self.supported_formats = ('.jpg', '.jpeg', '.png')
    
    def generate_unique_params(self):
        """Генерирует СЛЕГКА измененные параметры"""
        return {
            'rotate': random.uniform(-2.0, 2.0),           # ±2°
            'crop_percent': random.uniform(1.0, 5.0),      # 1-5%
            'saturation': random.uniform(0.9, 1.1),        # 90-110%
            'brightness': random.uniform(0.9, 1.1),        # 90-110%
            'contrast': random.uniform(0.9, 1.1),          # 90-110%
        }
    
    def process_image(self, image_path, output_folder, filename):
        """Обработка с минимальными изменениями"""
        try:
            img = Image.open(image_path)
            
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            params = self.generate_unique_params()
            result = img.copy()
            
            if abs(params['rotate']) > 0.05:
                result = result.rotate(params['rotate'], expand=False, 
                                     resample=Image.Resampling.BICUBIC)
            
            w, h = result.size
            crop = params['crop_percent'] / 100
            left = int(w * crop)
            top = int(h * crop)
            right = w - int(w * crop)
            bottom = h - int(h * crop)
            
            if left > 0 or top > 0:
                result = result.crop((left, top, right, bottom))
                result = result.resize((w, h), Image.Resampling.LANCZOS)
            
            if abs(params['saturation'] - 1.0) > 0.001:
                result = ImageEnhance.Color(result).enhance(params['saturation'])
            
            if abs(params['brightness'] - 1.0) > 0.001:
                result = ImageEnhance.Brightness(result).enhance(params['brightness'])
            
            if abs(params['contrast'] - 1.0) > 0.001:
                result = ImageEnhance.Contrast(result).enhance(params['contrast'])
            
            data = list(result.getdata())
            result = Image.new('RGB', result.size)
            result.putdata(data)
            
            output_path = os.path.join(output_folder, f"{filename}.jpg")
            result.save(output_path, 'JPEG', quality=100, optimize=True)
            
            return True
            
        except Exception as e:
            print(f"Ошибка: {e}")
            return False

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.generator = ImageGenerator()
        self.image_paths = []
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle('Генератор изображений')
        self.setGeometry(100, 100, 600, 400)
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Информационная панель
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background: #f0f0f0;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        info_layout = QVBoxLayout(info_frame)
        
        title = QLabel('Генератор уникальных изображений')
        title.setStyleSheet('font-size: 18px; font-weight: bold; color: #333;')
        title.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(title)
        
        desc = QLabel('Загрузите изображения и укажите количество наборов')
        desc.setStyleSheet('font-size: 12px; color: #666;')
        desc.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(desc)
        
        layout.addWidget(info_frame)
        
        # Основные элементы управления
        control_frame = QFrame()
        control_layout = QGridLayout(control_frame)
        control_layout.setSpacing(15)
        
        # Загрузка файлов
        file_group = QGroupBox("Файлы")
        file_layout = QVBoxLayout(file_group)
        
        file_top = QHBoxLayout()
        self.btn_load = QPushButton('📁 Загрузить изображения')
        self.btn_load.setFixedHeight(35)
        self.btn_load.clicked.connect(self.safe_load_images)
        file_top.addWidget(self.btn_load)
        
        self.file_count_label = QLabel('Загружено: 0')
        self.file_count_label.setStyleSheet('color: #666; font-size: 12px;')
        file_top.addWidget(self.file_count_label)
        file_layout.addLayout(file_top)
        
        self.file_list = QListWidget()
        self.file_list.setMaximumHeight(100)
        file_layout.addWidget(self.file_list)
        
        control_layout.addWidget(file_group, 0, 0, 1, 2)
        
        # Параметры
        params_group = QGroupBox("Параметры генерации")
        params_layout = QGridLayout(params_group)
        params_layout.setSpacing(10)
        
        # Только одна строка с количеством наборов
        params_layout.addWidget(QLabel('Количество наборов:'), 0, 0)
        self.packs_spin = QSpinBox()
        self.packs_spin.setRange(1, 50)
        self.packs_spin.setValue(3)
        self.packs_spin.setFixedWidth(100)
        params_layout.addWidget(self.packs_spin, 0, 1)
        
        control_layout.addWidget(params_group, 1, 0, 1, 2)
        
        # Прогресс
        self.progress = QProgressBar()
        self.progress.setTextVisible(True)
        control_layout.addWidget(self.progress, 2, 0, 1, 2)
        
        layout.addWidget(control_frame)
        
        # Статус и кнопка
        bottom_layout = QHBoxLayout()
        
        self.status = QLabel('Готов к работе')
        self.status.setStyleSheet('color: #666;')
        bottom_layout.addWidget(self.status)
        
        bottom_layout.addStretch()
        
        self.btn_generate = QPushButton('🚀 Сгенерировать')
        self.btn_generate.setFixedSize(150, 40)
        self.btn_generate.setStyleSheet("""
            QPushButton {
                background: #4CAF50;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background: #45a049;
            }
            QPushButton:disabled {
                background: #cccccc;
            }
        """)
        self.btn_generate.clicked.connect(self.generate)
        bottom_layout.addWidget(self.btn_generate)
        
        layout.addLayout(bottom_layout)
    
    def safe_load_images(self):
        try:
            files, _ = QFileDialog.getOpenFileNames(
                self, 
                'Выберите изображения',
                '',  
                'Images (*.png *.jpg *.jpeg);;Все файлы (*.*)'
            )
            
            if files:
                self.image_paths = files[:100]
                self.file_list.clear()
                
                for file in self.image_paths[:20]:
                    self.file_list.addItem(os.path.basename(file))
                
                if len(self.image_paths) > 20:
                    self.file_list.addItem(f"... и еще {len(self.image_paths) - 20} файлов")
                
                self.file_count_label.setText(f'Загружено: {len(self.image_paths)}')
                self.status.setText(f'Загружено {len(self.image_paths)} изображений')
            else:
                self.status.setText('Файлы не выбраны')
                
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить файлы: {str(e)}')
            self.status.setText('Ошибка загрузки')
    
    def generate(self):
        if not self.image_paths:
            QMessageBox.warning(self, 'Ошибка', 'Сначала загрузите изображения')
            return
        
        try:
            num_packs = self.packs_spin.value()
            num_images = len(self.image_paths)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_folder = f"generated_{timestamp}"
            os.makedirs(output_folder, exist_ok=True)
            
            self.progress.setMaximum(num_packs * num_images)
            self.btn_generate.setEnabled(False)
            
            processed = 0
            success = 0
            
            for pack in range(num_packs):
                pack_folder = os.path.join(output_folder, f"pack_{pack+1:03d}")
                os.makedirs(pack_folder, exist_ok=True)
                
                for i in range(num_images):
                    name = hashlib.md5(f"{pack}_{i}_{random.random()}".encode()).hexdigest()[:20]
                    
                    if self.generator.process_image(self.image_paths[i], pack_folder, name):
                        success += 1
                    
                    processed += 1
                    self.progress.setValue(processed)
                    self.status.setText(f'Обработано {processed} из {num_packs * num_images}')
                    QApplication.processEvents()
            
            self.btn_generate.setEnabled(True)
            self.status.setText(f'Готово! Создано {success} изображений')
            
            if os.path.exists(output_folder):
                os.startfile(output_folder)
            
            QMessageBox.information(self, 'Успех', 
                f'Создано {num_packs} наборов\n'
                f'Всего изображений: {success}'
            )
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка генерации: {str(e)}')
            self.btn_generate.setEnabled(True)

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()