# Импорт необходимых модулей из PyQt5
from PyQt5.QtWidgets import QWidget  # Базовый класс для виджетов
from PyQt5.QtGui import QPainter, QColor, QPen  # Классы для рисования, работы с цветом и пером
from PyQt5.QtCore import Qt, QTimer, QPointF  # Основные классы Qt: флаги, таймер, точка с плавающей точкой
import random  # Модуль для генерации случайных чисел
import math  # Математический модуль

class AnimatedBackground(QWidget):
    def __init__(self, parent=None):
        """Инициализация виджета: создание таймера и начальных частиц"""
        super().__init__(parent)  # Вызов конструктора родительского класса QWidget
        self.particles = []  # Инициализация пустого списка для хранения частиц
        self.timer = QTimer(self)  # Создание таймера, привязанного к этому виджету
        self.timer.timeout.connect(self.update_particles)  # Подключение сигнала таймера к методу обновления частиц
        self.timer.start(50)  # Запуск таймера с интервалом 50 мс (20 кадров/сек)
        
        self.init_particles()  # Инициализация начального набора частиц
    
    def init_particles(self):
        """Создание 50 частиц со случайными характеристиками"""
        self.particles = []  # Очистка списка частиц
        for _ in range(50):  # Создание 50 частиц
            self.particles.append({
                'pos': QPointF(random.randint(0, self.width()), random.randint(0, self.height())),  # Случайная позиция в пределах виджета
                'speed': random.uniform(0.5, 2.0),  # Случайная скорость от 0.5 до 2.0
                'direction': random.uniform(0, 2 * math.pi),  # Случайное направление (0-360°)
                'size': random.randint(1, 3),  # Случайный размер от 1 до 3 пикселей
                'color': QColor(0, random.randint(100, 255), random.randint(200, 255), random.randint(20, 100))  # Полупрозрачный голубой/бирюзовый цвет
            })
    
    def resizeEvent(self, event):
        """Пересоздание частиц при изменении размера окна"""
        self.init_particles()  # При изменении размера виджета пересоздаем частицы
        super().resizeEvent(event)  # Вызов родительского метода для обработки события изменения размера
    
    def update_particles(self):
        """Обновление позиций частиц и проверка границ экрана"""
        for p in self.particles:  # Обновление каждой частицы в списке
            # Перемещение частицы по направлению с учетом скорости
            p['pos'].setX(p['pos'].x() + math.cos(p['direction']) * p['speed'])
            p['pos'].setY(p['pos'].y() + math.sin(p['direction']) * p['speed'])
            
            # Если частица вышла за границы виджета
            if (p['pos'].x() < 0 or p['pos'].x() > self.width() or 
                p['pos'].y() < 0 or p['pos'].y() > self.height()):
                p['pos'] = QPointF(random.randint(0, self.width()), random.randint(0, self.height()))  # Новые случайные координаты
                p['direction'] = random.uniform(0, 2 * math.pi)  # Новое случайное направление
        
        self.update()  # Запрос на перерисовку виджета (вызов paintEvent)
    
    def paintEvent(self, event):
        """Отрисовка всех частиц на виджете"""
        painter = QPainter(self)  # Создание объекта "художника" для этого виджета
        painter.setRenderHint(QPainter.Antialiasing)  # Включение сглаживания
        
        for p in self.particles:  # Отрисовка каждой частицы
            painter.setPen(QPen(p['color'], p['size']))  # Настройка пера: цвет и толщина = размер частицы
            painter.drawPoint(p['pos'])  # Рисование точки в позиции частицы