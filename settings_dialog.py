"""
Модуль SettingsDialog - диалоговое окно настроек приложения
Предоставляет графический интерфейс для изменения настроек темы, размеров и специальных возможностей
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                            QComboBox, QPushButton, QGroupBox, QFormLayout,
                            QCheckBox, QMessageBox, QButtonGroup, QRadioButton)
# Импорт необходимых виджетов PyQt5:
# QDialog - базовый класс диалогового окна
# QVBoxLayout, QHBoxLayout - вертикальное и горизонтальное размещение виджетов
# QLabel - текстовый ярлык
# QComboBox - выпадающий список
# QPushButton - кнопка
# QGroupBox - группа виджетов с рамкой и заголовком
# QFormLayout - размещение виджетов в форме (метка-значение)
# QCheckBox - флажок
# QMessageBox - окно сообщений
# QButtonGroup, QRadioButton - группа радиокнопок (не используется в текущем коде)

class SettingsDialog(QDialog):
    """Диалоговое окно настроек приложения"""
    
    def __init__(self, settings_manager, parent=None):
        """
        Инициализация диалогового окна настроек
        Args:
            settings_manager: экземпляр SettingsManager для работы с настройками
            parent: родительское окно (для позиционирования и доступа к родительским методам)
        """
        super().__init__(parent)  # Вызов конструктора родительского класса QDialog
        self.settings_manager = settings_manager  # Сохранение ссылки на менеджер настроек
        self.parent = parent  # Сохранение ссылки на родительское окно
        self.setWindowTitle("Настройки интерфейса")  # Установка заголовка окна
        self.setModal(True)  # Установка модального режима (блокирует родительское окно)
        self.setFixedSize(500, 500)  # Фиксированный размер окна (ширина, высота)
        self.initUI()  # Инициализация пользовательского интерфейса
        self.load_current_settings()  # Загрузка текущих настроек в элементы интерфейса
        
    def initUI(self):
        """Инициализация пользовательского интерфейса диалогового окна"""
        layout = QVBoxLayout()  # Создание вертикального макета для всего окна
        
        # Создание группы настроек темы
        theme_group = QGroupBox("Настройки темы")  # Группа с заголовком
        theme_layout = QFormLayout()  # Форма для размещения меток и полей ввода
        
        # Создание выпадающего списка для выбора темы
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Темная", "Светлая", "Щ.И.Т."])  # Добавление вариантов тем
        
        # Создание выпадающего списка для выбора формы элементов
        self.shape_combo = QComboBox()
        self.shape_combo.addItems(["Прямоугольные", "Закругленные"])  # Добавление вариантов форм
        
        # Добавление строк в форму: метка и соответствующий виджет
        theme_layout.addRow("Тема:", self.theme_combo)
        theme_layout.addRow("Форма элементов:", self.shape_combo)
        
        theme_group.setLayout(theme_layout)  # Установка макета для группы
        layout.addWidget(theme_group)  # Добавление группы в основной макет
        
        # Создание группы настроек размеров
        size_group = QGroupBox("Настройки размеров")
        size_layout = QFormLayout()  # Форма для настроек размеров
        
        # Создание выпадающего списка для выбора размера шрифта
        self.font_size_combo = QComboBox()
        self.font_size_combo.addItems(["Маленький", "Средний", "Большой", "Очень большой"])
        
        # Создание выпадающего списка для выбора размера кнопок
        self.button_size_combo = QComboBox()
        self.button_size_combo.addItems(["Маленький", "Средний", "Большой", "Очень большой"])
        
        # Добавление строк в форму настроек размеров
        size_layout.addRow("Размер шрифта:", self.font_size_combo)
        size_layout.addRow("Размер кнопок:", self.button_size_combo)
        
        size_group.setLayout(size_layout)  # Установка макета для группы размеров
        layout.addWidget(size_group)  # Добавление группы в основной макет
        
        # Создание группы специальных возможностей
        access_group = QGroupBox("Специальные возможности")
        access_layout = QVBoxLayout()  # Вертикальный макет для флажков
        
        # Создание флажка для режима высокой контрастности
        self.high_contrast_check = QCheckBox("Высокая контрастность")
        
        # Создание флажка для включения/выключения анимации
        self.animation_check = QCheckBox("Включить анимацию")
        self.animation_check.setChecked(True)  # Установка значения по умолчанию (включено)
        
        # Добавление флажков в макет специальных возможностей
        access_layout.addWidget(self.high_contrast_check)
        access_layout.addWidget(self.animation_check)
        
        access_group.setLayout(access_layout)  # Установка макета для группы
        layout.addWidget(access_group)  # Добавление группы в основной макет
        
        # Создание макета для кнопок в нижней части окна
        button_layout = QHBoxLayout()
        
        # Создание кнопки "Применить"
        self.apply_btn = QPushButton("Применить")
        self.apply_btn.clicked.connect(self.apply_settings)  # Подключение обработчика нажатия
        
        # Создание кнопки "OK"
        self.ok_btn = QPushButton("OK")
        self.ok_btn.clicked.connect(self.ok_clicked)  # Подключение обработчика нажатия
        
        # Создание кнопки "Отмена"
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)  # Подключение стандартного метода reject
        
        # Создание кнопки "Сбросить настройки"
        self.reset_btn = QPushButton("Сбросить настройки")
        self.reset_btn.clicked.connect(self.reset_settings)  # Подключение обработчика нажатия
        
        # Добавление всех кнопок в горизонтальный макет
        button_layout.addWidget(self.apply_btn)
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.reset_btn)
        
        layout.addLayout(button_layout)  # Добавление макета с кнопками в основной макет
        
        self.setLayout(layout)  # Установка основного макета для диалогового окна
    
    def load_current_settings(self):
        """Загрузка текущих настроек из менеджера в элементы интерфейса"""
        settings = self.settings_manager.get_all_settings()  # Получение всех настроек
        
        # Загрузка темы
        theme_map = {"dark": "Темная", "light": "Светлая", "shield": "Щ.И.Т."}
        # Установка текущего значения в выпадающем списке тем
        self.theme_combo.setCurrentText(theme_map.get(settings["theme"], "Темная"))
        
        # Загрузка формы элементов
        shape_map = {"rectangular": "Прямоугольные", "rounded": "Закругленные"}
        # Установка текущего значения в выпадающем списке форм
        self.shape_combo.setCurrentText(shape_map.get(settings["shape"], "Прямоугольные"))
        
        # Загрузка размера шрифта
        font_size_map = {"small": "Маленький", "medium": "Средний", "large": "Большой", "x-large": "Очень большой"}
        # Установка текущего значения в выпадающем списке размеров шрифта
        self.font_size_combo.setCurrentText(font_size_map.get(settings["font_size"], "Средний"))
        
        # Загрузка размера кнопок (используется та же карта соответствий)
        self.button_size_combo.setCurrentText(font_size_map.get(settings["button_size"], "Средний"))
        
        # Загрузка специальных возможностей
        # Преобразование строки "true"/"false" в булево значение для флажка
        self.high_contrast_check.setChecked(settings["high_contrast"] == "true")
        self.animation_check.setChecked(settings["animation_enabled"] == "true")
    
    def apply_settings(self):
        """Применение настроек из элементов интерфейса к менеджеру настроек"""
        # Сохранение выбранной темы
        theme_map = {"Темная": "dark", "Светлая": "light", "Щ.И.Т.": "shield"}
        self.settings_manager.set_setting("theme", theme_map[self.theme_combo.currentText()])
        
        # Сохранение выбранной формы элементов
        shape_map = {"Прямоугольные": "rectangular", "Закругленные": "rounded"}
        self.settings_manager.set_setting("shape", shape_map[self.shape_combo.currentText()])
        
        # Сохранение выбранного размера шрифта и кнопок
        font_size_map = {"Маленький": "small", "Средний": "medium", "Большой": "large", "Очень большой": "x-large"}
        self.settings_manager.set_setting("font_size", font_size_map[self.font_size_combo.currentText()])
        self.settings_manager.set_setting("button_size", font_size_map[self.button_size_combo.currentText()])
        
        # Сохранение настроек специальных возможностей
        self.settings_manager.set_setting("high_contrast", "true" if self.high_contrast_check.isChecked() else "false")
        self.settings_manager.set_setting("animation_enabled", "true" if self.animation_check.isChecked() else "false")
        
        # Применение изменений к родительскому окну (если оно существует)
        if self.parent:
            # Импорт ThemeManager напрямую в методе для избежания циклических импортов
            from theme_manager import ThemeManager
            # Применение темы к приложению
            ThemeManager.apply_theme(self.parent.app, self.settings_manager)
            
            # Обновление видимости анимации фона (если есть такой атрибут)
            if hasattr(self.parent, 'background'):
                # Показать/скрыть анимацию в зависимости от настройки
                self.parent.background.setVisible(self.settings_manager.get_setting("animation_enabled") == "true")
        
        # Показать информационное сообщение об успешном применении настроек
        QMessageBox.information(self, "Успех", "Настройки применены!")
    
    def ok_clicked(self):
        """
        Обработчик нажатия кнопки OK
        Применяет настройки и закрывает окно
        """
        self.apply_settings()  # Применить настройки
        self.accept()  # Закрыть окно с результатом "принято"
    
    def reset_settings(self):
        """Сброс всех настроек к значениям по умолчанию"""
        # Запрос подтверждения у пользователя
        reply = QMessageBox.question(self, "Подтверждение", 
                                "Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?",
                                QMessageBox.Yes | QMessageBox.No)
        
        # Если пользователь подтвердил сброс
        if reply == QMessageBox.Yes:
            self.settings_manager.reset_to_defaults()  # Сбросить настройки в менеджере
            self.load_current_settings()  # Обновить элементы интерфейса
            # Показать информационное сообщение
            QMessageBox.information(self, "Успех", "Настройки сброшены к значениям по умолчанию!")