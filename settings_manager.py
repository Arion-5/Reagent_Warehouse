"""
Модуль SettingsManager - управление настройками приложения
Обеспечивает сохранение, загрузку и управление пользовательскими настройками
"""

import json  # Импорт модуля для работы с JSON (используется косвенно через QSettings)
import os  # Импорт модуля для работы с операционной системой
from PyQt5.QtCore import QSettings  # Импорт класса QSettings для работы с настройками Qt

class SettingsManager:
    """Класс для управления настройками приложения"""
    
    def __init__(self):
        """Инициализация менеджера настроек"""
        # Создание объекта QSettings для сохранения настроек между запусками
        # Параметры: организация "SHIELD", приложение "ReagentWarehouse"
        self.settings = QSettings("SHIELD", "ReagentWarehouse")
        
        # Словарь настроек по умолчанию
        self.default_settings = {
            "theme": "dark",  # Тема оформления: dark, light, shield
            "shape": "rectangular",  # Форма элементов: rectangular (прямоугольные), rounded (закругленные)
            "font_size": "medium",  # Размер шрифта: small, medium, large, x-large
            "button_size": "medium",  # Размер кнопок: small, medium, large, x-large
            "high_contrast": False,  # Режим высокой контрастности: False (выключен) или True (включен)
            "animation_enabled": True  # Включение анимации: True (включено) или False (выключено)
        }
    
    def get_setting(self, key):
        """
        Получение значения настройки по ключу
        Args:
            key: ключ настройки (строка)
        Returns:
            Значение настройки, если оно существует, иначе значение по умолчанию
        """
        # Получение значения из QSettings, если оно отсутствует - возвращается значение по умолчанию
        return self.settings.value(key, self.default_settings.get(key, ""))
    
    def set_setting(self, key, value):
        """
        Установка значения настройки
        Args:
            key: ключ настройки (строка)
            value: значение настройки
        """
        # Сохранение значения в QSettings (автоматически сохраняется в системном хранилище)
        self.settings.setValue(key, value)
    
    def get_all_settings(self):
        """
        Получение всех настроек в виде словаря
        Returns:
            Словарь со всеми текущими настройками
        """
        settings_dict = {}  # Создание пустого словаря для хранения всех настроек
        # Перебор всех ключей из настроек по умолчанию
        for key in self.default_settings.keys():
            # Получение значения каждой настройки и добавление в словарь
            settings_dict[key] = self.get_setting(key)
        return settings_dict  # Возврат полного словаря настроек
    
    def reset_to_defaults(self):
        """Сброс всех настроек к значениям по умолчанию"""
        # Перебор всех пар ключ-значение из настроек по умолчанию
        for key, value in self.default_settings.items():
            # Установка каждого значения по умолчанию
            self.set_setting(key, value)