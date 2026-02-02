import sys
import os
import subprocess
from pathlib import Path

def get_project_root():
    """
    Определяет корневую директорию проекта.
    
    Возвращает:
        Path: Объект Path, указывающий на корневую папку проекта.
    """
    return Path(__file__).parent

def is_installed():
    """
    Проверяет, установлено ли приложение на компьютере пользователя.
    
    Проверяет наличие папки приложения в локальном AppData.
    
    Возвращает:
        bool: True если приложение установлено, иначе False.
    """
    return (Path.home() / "AppData" / "Local" / "ReagentWarehouse").exists()

def install_dependencies():
    """
    Устанавливает необходимые Python-пакеты из requirements.txt.
    
    Использует pip для установки зависимостей, перечисленных в файле requirements.txt.
    
    Возвращает:
        bool: True если установка прошла успешно, иначе False.
    
    Исключения:
        subprocess.CalledProcessError: Если команда pip завершилась с ошибкой.
    """
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        return True
    except subprocess.CalledProcessError:
        return False

def launch_application():
    """
    Запускает основное приложение с проверкой зависимостей.
    
    Выполняет:
    1. Проверку наличия ключевых библиотек (PyQt5, SQLAlchemy).
    2. Добавление корня проекта в sys.path для корректного импорта.
    3. Запуск основного приложения через функцию run_application().
    
    Возвращает:
        bool: True если приложение запущено успешно, иначе False.
    """
    try:
        # Проверяем зависимости
        try:
            import PyQt5
            import sqlalchemy
        except ImportError:
            print("❌ Установите зависимости: pip install -r requirements.txt")
            return False
        
        # Запускаем основное приложение
        project_root = get_project_root()
        sys.path.insert(0, str(project_root))
        
        from main import run_application
        run_application()
        return True
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """
    Главная функция-точка входа лаунчера.
    
    Выполняет:
    1. Вывод приветственного сообщения.
    2. Проверку установки приложения.
    3. При первом запуске - вызов установщика.
    4. Запуск основного приложения.
    5. Обработку ошибок запуска.
    
    Процесс:
    - Если приложение не установлено, вызывается setup_application() из installer.py.
    - В любом случае пытается запустить основное приложение.
    - При неудачном запуске ожидает нажатия Enter перед завершением.
    """
    print("=" * 50)
    print("    СИСТЕМА УПРАВЛЕНИЯ СКЛАДОМ РЕАГЕНТОВ")
    print("=" * 50)
    print(f"📁 Расположение проекта: {get_project_root()}")
    
    # Проверяем установку
    if not is_installed():
        print("⚙️  Первый запуск - выполняется настройка...")
        from installer import setup_application
        setup_application()
    
    # Запускаем приложение
    print("\n🚀 Запуск приложения...")
    success = launch_application()
    
    if not success:
        print("\n❌ Не удалось запустить приложение")
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    """
    Точка входа при прямом запуске скрипта.
    
    Запускает главную функцию лаунчера.
    """
    main()