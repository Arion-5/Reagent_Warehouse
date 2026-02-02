"""
Модуль ThemeManager - управление темами оформления приложения
Обеспечивает смену цветовых схем, шрифтов и размеров элементов интерфейса
"""

from PyQt5.QtGui import QPalette, QColor, QFont  # Импорт классов для работы с цветами и шрифтами
from PyQt5.QtCore import Qt  # Импорт констант Qt


class ThemeManager:
    """Класс для управления темами оформления приложения"""
    
    @staticmethod
    def apply_theme(app, settings_manager):
        """
        Основной метод применения темы
        Args:
            app: экземпляр QApplication
            settings_manager: менеджер настроек для получения параметров темы
        """
        # Получаем настройки из менеджера настроек
        theme = settings_manager.get_setting("theme")  # Тема: dark, light или shield
        shape = settings_manager.get_setting("shape")  # Форма элементов: rectangular или rounded
        font_size = settings_manager.get_setting("font_size")  # Размер шрифта
        button_size = settings_manager.get_setting("button_size")  # Размер кнопок
        # Преобразуем строку в булево значение для высокой контрастности
        high_contrast = settings_manager.get_setting("high_contrast") == "true"
        
        # Выбор и применение соответствующей темы
        if theme == "light":
            ThemeManager.apply_light_theme(app, shape, high_contrast)
        elif theme == "shield":
            ThemeManager.apply_shield_theme(app, shape, high_contrast)
        else:  # Темная тема по умолчанию
            ThemeManager.apply_dark_theme(app, shape, high_contrast)
        
        # Применение размеров шрифта и кнопок
        ThemeManager.apply_sizes(app, font_size, button_size)
    
    @staticmethod
    def apply_dark_theme(app, shape, high_contrast):
        """
        Применение темной темы
        Args:
            app: экземпляр QApplication
            shape: форма элементов интерфейса
            high_contrast: флаг высокой контрастности
        """
        palette = QPalette()  # Создание палитры цветов для темы
        
        if high_contrast:
            # Цвета для режима высокой контрастности
            palette.setColor(QPalette.Window, QColor(0, 0, 0))  # Цвет фона окон
            palette.setColor(QPalette.WindowText, QColor(255, 255, 255))  # Цвет текста окон
            palette.setColor(QPalette.Base, QColor(0, 0, 0))  # Цвет фона виджетов ввода
            palette.setColor(QPalette.AlternateBase, QColor(20, 20, 20))  # Альтернативный цвет фона
            palette.setColor(QPalette.Text, QColor(255, 255, 255))  # Цвет основного текста
            palette.setColor(QPalette.Button, QColor(0, 0, 0))  # Цвет фона кнопок
            palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))  # Цвет текста кнопок
            palette.setColor(QPalette.Highlight, QColor(255, 255, 0))  # Цвет выделения (желтый)
        else:
            # Стандартные цвета темной темы
            palette.setColor(QPalette.Window, QColor(53, 53, 53))  # Темно-серый фон
            palette.setColor(QPalette.WindowText, Qt.white)  # Белый текст
            palette.setColor(QPalette.Base, QColor(35, 35, 35))  # Еще более темный фон
            palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))  # Альтернативный фон
            palette.setColor(QPalette.Text, Qt.white)  # Белый текст
            palette.setColor(QPalette.Button, QColor(53, 53, 53))  # Цвет кнопок
            palette.setColor(QPalette.ButtonText, Qt.white)  # Текст кнопок
            palette.setColor(QPalette.Highlight, QColor(42, 130, 218))  # Синий цвет выделения
        
        # Дополнительные цвета для различных элементов интерфейса
        palette.setColor(QPalette.BrightText, Qt.red)  # Яркий текст (красный)
        palette.setColor(QPalette.Link, QColor(42, 130, 218))  # Цвет ссылок
        palette.setColor(QPalette.HighlightedText, Qt.black)  # Текст на выделенном фоне
        palette.setColor(QPalette.ToolTipBase, Qt.white)  # Фон подсказок
        palette.setColor(QPalette.ToolTipText, Qt.black)  # Текст подсказок
        
        # Применение палитры к приложению
        app.setPalette(palette)
        # Генерация и применение CSS стилей
        app.setStyleSheet(ThemeManager.generate_stylesheet("dark", shape, high_contrast))
    
    @staticmethod
    def apply_light_theme(app, shape, high_contrast):
        """
        Применение светлой темы
        Args:
            app: экземпляр QApplication
            shape: форма элементов интерфейса
            high_contrast: флаг высокой контрастности
        """
        palette = QPalette()  # Создание новой палитры
        
        if high_contrast:
            # Высококонтрастная светлая тема
            palette.setColor(QPalette.Window, QColor(255, 255, 255))  # Белый фон
            palette.setColor(QPalette.WindowText, QColor(0, 0, 0))  # Черный текст
            palette.setColor(QPalette.Base, QColor(255, 255, 255))  # Белый фон виджетов
            palette.setColor(QPalette.AlternateBase, QColor(240, 240, 240))  # Светло-серый фон
            palette.setColor(QPalette.Text, QColor(0, 0, 0))  # Черный текст
            palette.setColor(QPalette.Button, QColor(255, 255, 255))  # Белые кнопки
            palette.setColor(QPalette.ButtonText, QColor(0, 0, 0))  # Черный текст кнопок
            palette.setColor(QPalette.Highlight, QColor(0, 0, 255))  # Синее выделение
        else:
            # Стандартная светлая тема
            palette.setColor(QPalette.Window, QColor(240, 240, 240))  # Светло-серый фон
            palette.setColor(QPalette.WindowText, Qt.black)  # Черный текст
            palette.setColor(QPalette.Base, QColor(255, 255, 255))  # Белый фон
            palette.setColor(QPalette.AlternateBase, QColor(233, 231, 227))  # Бежевый фон
            palette.setColor(QPalette.Text, Qt.black)  # Черный текст
            palette.setColor(QPalette.Button, QColor(240, 240, 240))  # Светло-серые кнопки
            palette.setColor(QPalette.ButtonText, Qt.black)  # Черный текст кнопок
            palette.setColor(QPalette.Highlight, QColor(0, 120, 215))  # Синее выделение
        
        # Дополнительные настройки цветов
        palette.setColor(QPalette.BrightText, Qt.red)  # Красный для яркого текста
        palette.setColor(QPalette.Link, QColor(0, 0, 255))  # Синие ссылки
        palette.setColor(QPalette.HighlightedText, Qt.white)  # Белый текст на выделении
        palette.setColor(QPalette.ToolTipBase, Qt.white)  # Белый фон подсказок
        palette.setColor(QPalette.ToolTipText, Qt.black)  # Черный текст подсказок
        
        # Применение настроек
        app.setPalette(palette)
        app.setStyleSheet(ThemeManager.generate_stylesheet("light", shape, high_contrast))
    
    @staticmethod
    def apply_shield_theme(app, shape, high_contrast):
        """
        Применение темы Shield (сине-голубая тема)
        Args:
            app: экземпляр QApplication
            shape: форма элементов интерфейса
            high_contrast: флаг высокой контрастности (не используется в этой теме)
        """
        palette = QPalette()  # Создание палитры для темы Shield
        
        # Установка цветов для темы Shield (сине-голубая палитра)
        palette.setColor(QPalette.Window, QColor(10, 10, 22))  # Темно-синий фон
        palette.setColor(QPalette.WindowText, QColor(0, 255, 255))  # Голубой текст
        palette.setColor(QPalette.Base, QColor(15, 15, 30))  # Темный фон виджетов
        palette.setColor(QPalette.AlternateBase, QColor(20, 20, 40))  # Альтернативный фон
        palette.setColor(QPalette.ToolTipBase, QColor(0, 255, 255))  # Голубой фон подсказок
        palette.setColor(QPalette.ToolTipText, QColor(10, 10, 22))  # Темный текст подсказок
        palette.setColor(QPalette.Text, QColor(0, 255, 255))  # Голубой текст
        palette.setColor(QPalette.Button, QColor(0, 40, 80))  # Темно-синие кнопки
        palette.setColor(QPalette.ButtonText, QColor(0, 255, 255))  # Голубой текст кнопок
        palette.setColor(QPalette.BrightText, Qt.red)  # Красный для яркого текста
        palette.setColor(QPalette.Link, QColor(0, 170, 255))  # Светло-синие ссылки
        palette.setColor(QPalette.Highlight, QColor(0, 102, 255))  # Синее выделение
        palette.setColor(QPalette.HighlightedText, Qt.black)  # Черный текст на выделении
        
        # Применение палитры и стилей
        app.setPalette(palette)
        app.setStyleSheet(ThemeManager.generate_stylesheet("shield", shape, high_contrast))
    
    @staticmethod
    def generate_stylesheet(theme, shape, high_contrast):
        """
        Генерация CSS-стилей для темы
        Args:
            theme: название темы
            shape: форма элементов (влияет на скругление углов)
            high_contrast: флаг высокой контрастности
        Returns:
            Строка с CSS-стилями для приложения
        """
        # Определение радиуса скругления углов в зависимости от формы
        border_radius = "0px" if shape == "rectangular" else "4px"
        
        # Генерация стилей для темной темы
        if theme == "dark":
            if high_contrast:
                # Высококонтрастная темная тема
                return f"""
                QMainWindow {{ background-color: black; }}
                QWidget {{ background-color: black; color: white; }}
                QTabWidget::pane {{ border: 2px solid white; background: black; }}
                QTabBar::tab {{ background: black; color: white; border: 1px solid white; padding: 8px; border-radius: {border_radius}; }}
                QTabBar::tab:selected {{ background: yellow; color: black; }}
                QPushButton {{ background-color: black; color: white; border: 2px solid white; padding: 8px; border-radius: {border_radius}; font-weight: bold; }}
                QPushButton:hover {{ background-color: #333; }}
                QPushButton:pressed {{ background-color: #555; }}
                QTableWidget {{ background-color: black; gridline-color: white; border: 2px solid white; }}
                QHeaderView::section {{ background-color: #222; color: white; padding: 8px; border: 1px solid white; font-weight: bold; }}
                QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ 
                    background-color: black; color: white; border: 2px solid white; padding: 6px; border-radius: {border_radius}; 
                }}
                QGroupBox {{ font-weight: bold; border: 2px solid white; border-radius: {border_radius}; margin-top: 16px; padding-top: 10px; color: white; }}
                QLabel {{ color: white; font-weight: bold; }}
                QMenu {{ background-color: black; color: white; border: 2px solid white; }}
                QMenu::item:selected {{ background-color: yellow; color: black; }}
                """
            else:
                # Стандартная темная тема
                return f"""
                QMainWindow {{ background-color: #353535; }}
                QWidget {{ background-color: #353535; color: white; }}
                QTabWidget::pane {{ border: 1px solid #555; background: #2b2b2b; }}
                QTabBar::tab {{ background: #444; color: white; padding: 8px; border-radius: {border_radius}; }}
                QTabBar::tab:selected {{ background: #2a82da; }}
                QPushButton {{ background-color: #555; color: white; border: none; padding: 8px; border-radius: {border_radius}; }}
                QPushButton:hover {{ background-color: #666; }}
                QPushButton:pressed {{ background-color: #777; }}
                QTableWidget {{ background-color: #2b2b2b; gridline-color: #555; border: 1px solid #555; }}
                QHeaderView::section {{ background-color: #444; color: white; padding: 8px; border: none; font-weight: bold; }}
                QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ 
                    background-color: #2b2b2b; color: white; border: 1px solid #555; padding: 6px; border-radius: {border_radius}; 
                }}
                QGroupBox {{ font-weight: bold; border: 1px solid #555; border-radius: {border_radius}; margin-top: 16px; padding-top: 10px; color: white; }}
                QLabel {{ color: white; }}
                QMenu {{ background-color: #444; color: white; border: 1px solid #555; }}
                QMenu::item:selected {{ background-color: #2a82da; }}
                """
        
        # Генерация стилей для светлой темы
        elif theme == "light":
            if high_contrast:
                # Высококонтрастная светлая тема
                return f"""
                QMainWindow {{ background-color: white; }}
                QWidget {{ background-color: white; color: black; }}
                QTabWidget::pane {{ border: 2px solid black; background: white; }}
                QTabBar::tab {{ background: white; color: black; border: 1px solid black; padding: 8px; border-radius: {border_radius}; }}
                QTabBar::tab:selected {{ background: blue; color: white; }}
                QPushButton {{ background-color: white; color: black; border: 2px solid black; padding: 8px; border-radius: {border_radius}; font-weight: bold; }}
                QPushButton:hover {{ background-color: #eee; }}
                QPushButton:pressed {{ background-color: #ddd; }}
                QTableWidget {{ background-color: white; gridline-color: black; border: 2px solid black; }}
                QHeaderView::section {{ background-color: #f0f0f0; color: black; padding: 8px; border: 1px solid black; font-weight: bold; }}
                QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ 
                    background-color: white; color: black; border: 2px solid black; padding: 6px; border-radius: {border_radius}; 
                }}
                QGroupBox {{ font-weight: bold; border: 2px solid black; border-radius: {border_radius}; margin-top: 16px; padding-top: 10px; color: black; }}
                QLabel {{ color: black; font-weight: bold; }}
                QMenu {{ background-color: white; color: black; border: 2px solid black; }}
                QMenu::item:selected {{ background-color: blue; color: white; }}
                """
            else:
                # Стандартная светлая тема
                return f"""
                QMainWindow {{ background-color: #f0f0f0; }}
                QWidget {{ background-color: #f0f0f0; color: #333; }}
                QTabWidget::pane {{ border: 1px solid #ccc; background: white; }}
                QTabBar::tab {{ background: #e0e0e0; color: #333; padding: 8px; border-radius: {border_radius}; }}
                QTabBar::tab:selected {{ background: white; }}
                QPushButton {{ background-color: #4a86e8; color: white; border: none; padding: 8px; border-radius: {border_radius}; }}
                QPushButton:hover {{ background-color: #3a76d8; }}
                QPushButton:pressed {{ background-color: #2a66c8; }}
                QTableWidget {{ background-color: white; gridline-color: #ddd; border: 1px solid #ccc; }}
                QHeaderView::section {{ background-color: #e8e8e8; color: #333; padding: 8px; border: none; font-weight: bold; }}
                QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ 
                    background-color: white; color: #333; border: 1px solid #ccc; padding: 6px; border-radius: {border_radius}; 
                }}
                QGroupBox {{ font-weight: bold; border: 1px solid #ccc; border-radius: {border_radius}; margin-top: 16px; padding-top: 10px; color: #333; }}
                QLabel {{ color: #333; }}
                QMenu {{ background-color: white; color: #333; border: 1px solid #ccc; }}
                QMenu::item:selected {{ background-color: #4a86e8; color: white; }}
                """
        
        # Генерация стилей для темы Shield
        else:  # shield theme
            return f"""
            QMainWindow {{ background-color: #0a0a16; }}
            QWidget {{ background-color: #0a0a16; color: #00ffff; }}
            QTabWidget::pane {{ border: 1px solid #0066ff; background: #0f0f1e; }}
            QTabBar::tab {{ background: #002850; color: #00ffff; padding: 8px; border-radius: {border_radius}; }}
            QTabBar::tab:selected {{ background: #0066ff; }}
            QPushButton {{ background-color: #002850; color: #00ffff; border: 1px solid #00aaff; padding: 8px; border-radius: {border_radius}; }}
            QPushButton:hover {{ background-color: #003870; }}
            QPushButton:pressed {{ background-color: #004890; }}
            QTableWidget {{ background-color: #0f0f1e; gridline-color: #0066ff; border: 1px solid #0066ff; }}
            QHeaderView::section {{ background-color: #002850; color: #00ffff; padding: 8px; border: none; font-weight: bold; }}
            QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ 
                background-color: #0f0f1e; color: #00ffff; border: 1px solid #00aaff; padding: 6px; border-radius: {border_radius}; 
            }}
            QGroupBox {{ font-weight: bold; border: 1px solid #0066ff; border-radius: {border_radius}; margin-top: 16px; padding-top: 10px; color: #00ffff; }}
            QLabel {{ color: #00ffff; }}
            QMenu {{ background-color: #0f0f1e; color: #00ffff; border: 1px solid #0066ff; }}
            QMenu::item:selected {{ background-color: #0066ff; }}
            """
    
    @staticmethod
    def apply_sizes(app, font_size, button_size):
        """
        Применение настроек размеров шрифта и кнопок
        Args:
            app: экземпляр QApplication
            font_size: размер шрифта (small, medium, large, x-large)
            button_size: размер кнопок (small, medium, large, x-large)
        """
        # Словарь соответствия размеров шрифта в пунктах
        font_sizes = {
            "small": 9,    # Маленький шрифт
            "medium": 11,  # Средний шрифт (по умолчанию)
            "large": 13,   # Большой шрифт
            "x-large": 16  # Очень большой шрифт
        }
        
        # Словарь отступов для кнопок (верх/низ и лево/право)
        button_paddings = {
            "small": "4px 8px",     # Маленькие кнопки
            "medium": "8px 16px",   # Средние кнопки
            "large": "12px 24px",   # Большие кнопки
            "x-large": "16px 32px"  # Очень большие кнопки
        }
        
        # Получение значений размеров из словарей, или значений по умолчанию
        base_font_size = font_sizes.get(font_size, 11)  # По умолчанию 11
        button_padding = button_paddings.get(button_size, "8px 16px")  # По умолчанию средние
        
        # Обновление шрифта приложения
        font = app.font()  # Получение текущего шрифта
        font.setPointSize(base_font_size)  # Установка нового размера
        app.setFont(font)  # Применение шрифта ко всему приложению
        
        # Обновление размера кнопок в таблице стилей
        current_stylesheet = app.styleSheet()  # Получение текущих стилей
        # Замена стилей кнопок для добавления отступов
        new_stylesheet = current_stylesheet.replace(
            "QPushButton {", 
            f"QPushButton {{ padding: {button_padding}; }} QPushButton {{"
        )
        app.setStyleSheet(new_stylesheet)  # Применение обновленных стилей