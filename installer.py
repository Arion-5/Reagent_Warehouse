# Импорт системных модулей
import sys  # Доступ к аргументам командной строки и системным функциям
import os  # Работа с файловой системой
from pathlib import Path  # Работа с путями файловой системы
import win32com.client  # Windows API для создания ярлыков (pip install pywin32)

def get_project_root():
    """Возвращает корневую папку проекта на диске D"""
    return Path(__file__).parent  # Получаем путь к директории, содержащей этот файл

def create_desktop_shortcut():
    """Создает ярлык на рабочем столе"""
    try:
        # Получаем путь к рабочему столу текущего пользователя
        desktop = Path.home() / "Desktop"
        project_root = get_project_root()
        
        # Путь к launcher.py в проекте на диске D
        launcher_script = project_root / "launcher.py"
        
        # Исполняемый файл Python (используем тот, который запускает этот скрипт)
        python_exe = sys.executable
        
        # Создаем COM-объект для работы с ярлыками Windows
        shell = win32com.client.Dispatch("WScript.Shell")
        
        # Создаем ярлык на рабочем столе
        shortcut = shell.CreateShortcut(str(desktop / "Склад реагентов.lnk"))
        shortcut.TargetPath = python_exe  # Целевой файл - python.exe
        shortcut.Arguments = f'"{launcher_script}"'  # Аргумент - путь к launcher.py
        shortcut.WorkingDirectory = str(project_root)  # Рабочая директория
        shortcut.IconLocation = python_exe  # Иконка (можно заменить на свою иконку)
        shortcut.Description = "Система управления складом химических реагентов"  # Описание
        shortcut.save()  # Сохраняем ярлык
        
        print("✅ Ярлык создан на рабочем столе")
        return True  # Возвращаем успех
    except Exception as e:  # Обработка ошибок
        print(f"❌ Ошибка создания ярлыка: {e}")
        return False  # Возвращаем неудачу

def create_start_menu_shortcut():
    """Создает ярлык в меню Пуск"""
    try:
        # Путь к папке меню "Пуск" текущего пользователя
        start_menu = Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        start_menu.mkdir(parents=True, exist_ok=True)  # Создаем папку, если не существует
        
        project_root = get_project_root()
        launcher_script = project_root / "launcher.py"
        python_exe = sys.executable
        
        # Создаем COM-объект для работы с ярлыками Windows
        shell = win32com.client.Dispatch("WScript.Shell")
        
        # Создаем ярлык в меню "Пуск"
        shortcut = shell.CreateShortcut(str(start_menu / "Склад реагентов.lnk"))
        shortcut.TargetPath = python_exe
        shortcut.Arguments = f'"{launcher_script}"'
        shortcut.WorkingDirectory = str(project_root)
        shortcut.IconLocation = python_exe
        shortcut.Description = "Система управления складом химических реагентов"
        shortcut.save()
        
        print("✅ Ярлык создан в меню Пуск")
        return True  # Возвращаем успех
    except Exception as e:  # Обработка ошибок
        print(f"❌ Ошибка создания ярлыка в меню Пуск: {e}")
        return False  # Возвращаем неудачу

def setup_application():
    """Настройка приложения"""
    print("🚀 Настройка приложения 'Склад реагентов'...")
    
    # Создаем необходимые папки в AppData для хранения данных приложения
    app_data = Path.home() / "AppData" / "Local" / "ReagentWarehouse"
    app_data.mkdir(parents=True, exist_ok=True)  # Создаем папку (если не существует)
    
    # Копируем файл базы данных если нужно
    # Сейчас эта функция не реализована - можно добавить копирование из исходной папки проекта
    if not (app_data / "warehouse.db").exists():
        # Здесь можно скопировать начальную базу данных
        # Например: shutil.copy2(project_root / "warehouse.db", app_data / "warehouse.db")
        pass  # Заглушка для будущей реализации
    
    # Создаем ярлыки на рабочем столе и в меню "Пуск"
    desktop_success = create_desktop_shortcut()
    start_menu_success = create_start_menu_shortcut()
    
    # Выводим информацию о результатах установки
    if desktop_success or start_menu_success:
        print("\n🎉 Установка завершена!")
        print("📌 Приложение доступно:")
        if desktop_success:
            print("   - На рабочем столе")
        if start_menu_success:
            print("   - В меню Пуск → Программы")
        print(f"📁 Исходный код остаётся в: {get_project_root()}")
    else:
        print("\n⚠️ Ярлыки не созданы, но приложение можно запускать напрямую")

# Точка входа при прямом запуске скрипта
if __name__ == "__main__":
    setup_application()  # Запуск установки
    input("\nНажмите Enter для выхода...")  # Ожидание нажатия Enter перед выходом