# Импорт необходимых модулей
import shutil  # Для копирования файлов
import time  # Для работы со временем и паузами
import threading  # Для многопоточности (авто-бекапы в фоне)
from datetime import datetime  # Для работы с датой и временем
import os  # Для работы с файловой системой

class BackupManager:
    """Менеджер резервного копирования базы данных"""
    
    def __init__(self, db_path='warehouse.db'):
        """Инициализация менеджера бекапов"""
        # Путь к основной базе данных
        self.db_path = db_path
        
        # Создаем папку для бэкапов если ее нет
        if not os.path.exists('backups'):
            # Создаем директорию backups
            os.makedirs('backups')
    
    def create_backup(self):
        """Создает резервную копию базы данных"""
        try:
            # Генерируем метку времени в формате ГГГГММДД_ЧЧММ
            timestamp = datetime.now().strftime('%Y%m%d_%H%M')
            
            # Формируем путь для сохранения бекапа
            backup_path = f"backups/warehouse_backup_{timestamp}.db"
            
            # Копируем файл базы данных
            shutil.copy2(self.db_path, backup_path)
            
            # Выводим сообщение об успехе
            print(f"Резервная копия создана: {backup_path}")
            return True
            
        except Exception as e:
            # Обработка ошибок при создании бекапа
            print(f"Ошибка создания бэкапа: {e}")
            return False
    
    def clean_old_backups(self, keep_count=7):
        """Удаляет старые бэкапы, оставляя только keep_count последних"""
        try:
            # Проверяем существует ли папка backups
            if not os.path.exists('backups'):
                return
            
            backups = []
            # Перебираем все файлы в папке backups
            for file in os.listdir('backups'):
                # Фильтруем только файлы бекапов (начинаются с warehouse_backup_ и заканчиваются .db)
                if file.startswith('warehouse_backup_') and file.endswith('.db'):
                    # Полный путь к файлу
                    file_path = os.path.join('backups', file)
                    # Получаем время создания файла и сохраняем в список
                    backups.append((file_path, os.path.getctime(file_path)))
            
            # Сортируем по дате создания (новые сначала)
            backups.sort(key=lambda x: x[1], reverse=True)
            
            # Удаляем старые бекапы (все кроме первых keep_count)
            for backup in backups[keep_count:]:
                # Удаляем файл
                os.remove(backup[0])
                # Выводим сообщение об удалении
                print(f"Удален старый бэкап: {backup[0]}")
                
        except Exception as e:
            # Обработка ошибок при удалении старых бекапов
            print(f"Ошибка очистки бэкапов: {e}")
    
    def start_auto_backup(self):
        """Запускает автоматическое резервное копирование в отдельном потоке"""
        def backup_loop():
            """Бесконечный цикл для автоматического создания бекапов"""
            while True:
                # Создаем новый бекап
                self.create_backup()
                # Очищаем старые бекапы
                self.clean_old_backups()
                # Ждем 24 часа (86400 секунд)
                time.sleep(24 * 3600)
        
        # Создаем и запускаем поток-демон (закрывается при завершении главной программы)
        thread = threading.Thread(target=backup_loop, daemon=True)
        thread.start()