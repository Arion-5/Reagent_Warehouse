"""
Модуль QRCodeDialog - генератор и отображение QR-кодов
Создает QR-код для инвентарных номеров и отображает в диалоговом окне
"""

import qrcode  # Импорт библиотеки для генерации QR-кодов
from io import BytesIO  # Импорт для работы с байтовыми потоками в памяти
from PyQt5.QtGui import QPixmap  # Класс для работы с изображениями в PyQt5
from PyQt5.QtWidgets import QLabel, QVBoxLayout, QDialog, QPushButton  # Виджеты PyQt5
from PyQt5.QtCore import Qt  # Константы Qt для выравнивания и других настроек

class QRCodeDialog(QDialog):
    """Диалоговое окно для отображения QR-кода инвентарного номера"""
    
    def __init__(self, inventory_number, parent=None):
        """
        Инициализация диалога с QR-кодом
        Args:
            inventory_number: инвентарный номер для кодирования в QR-код
            parent: родительское окно
        """
        super().__init__(parent)  # Вызов конструктора родительского класса QDialog
        self.setWindowTitle("QR-код инвентарного номера")  # Установка заголовка окна
        self.setFixedSize(300, 350)  # Установка фиксированного размера окна
        
        layout = QVBoxLayout()  # Создание вертикального макета для размещения элементов
        
        # Генерация QR-кода
        qr = qrcode.QRCode(
            version=1,  # Версия QR-кода (1 - самый маленький, 40 - самый большой)
            error_correction=qrcode.constants.ERROR_CORRECT_L,  # Уровень коррекции ошибок (L - 7%)
            box_size=10,  # Размер каждого квадрата QR-кода в пикселях
            border=4,  # Толщина границы (в квадратах)
        )
        qr.add_data(inventory_number)  # Добавление данных (инвентарного номера) в QR-код
        qr.make(fit=True)  # Автоматическая настройка размера QR-кода под данные
        
        # Создание изображения QR-кода
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Конвертация изображения PIL в QPixmap через байтовый поток
        buffer = BytesIO()  # Создание буфера в памяти
        img.save(buffer, format="PNG")  # Сохранение изображения в буфер в формате PNG
        
        pixmap = QPixmap()  # Создание объекта QPixmap для отображения в Qt
        pixmap.loadFromData(buffer.getvalue())  # Загрузка изображения из буфера
        
        # Создание метки для отображения QR-кода
        qr_label = QLabel()
        qr_label.setPixmap(pixmap)  # Установка изображения QR-кода в метку
        qr_label.setAlignment(Qt.AlignCenter)  # Выравнивание по центру
        
        # Создание текстовой метки с инвентарным номером
        text_label = QLabel(inventory_number)
        text_label.setAlignment(Qt.AlignCenter)  # Выравнивание по центру
        text_label.setStyleSheet("font-size: 16px; font-weight: bold;")  # Стиль текста
        
        # Создание кнопки закрытия окна
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.accept)  # Подключение обработчика нажатия (закрытие окна)
        
        # Добавление виджетов в макет
        layout.addWidget(qr_label)  # QR-код
        layout.addWidget(text_label)  # Текст с номером
        layout.addWidget(close_btn)  # Кнопка закрытия
        
        self.setLayout(layout)  # Установка макета для диалогового окна