"""
Модуль ExportManager - утилиты для экспорта данных в Excel
Предоставляет функциональность для выгрузки транзакций и списка реагентов в формате Excel
"""

import pandas as pd  # Импорт библиотеки для работы с табличными данными
from datetime import datetime  # Импорт для работы с датами и временем
from models import Transaction, Reagent  # Импорт моделей данных из приложения

class ExportManager:
    """Класс для управления экспортом данных в различные форматы"""
    
    def export_to_excel(self, session, transactions=None):
        """
        Экспорт списка транзакций в файл Excel
        Args:
            session: сессия базы данных SQLAlchemy
            transactions: список транзакций (опционально, если None - загружаются все)
        Returns:
            Имя созданного файла или None в случае ошибки
        """
        try:
            # Если транзакции не переданы, загружаем все из базы данных
            if transactions is None:
                transactions = session.query(Transaction).all()
            
            data = []  # Список для хранения данных транзакций
            # Проходим по всем транзакциям и формируем структуру для DataFrame
            for t in transactions:
                # Получаем название реагента из связанных таблиц
                reagent_name = t.batch_reagent.reagent.name if t.batch_reagent and t.batch_reagent.reagent else "Неизвестно"
                # Получаем названия лабораторий откуда и куда
                from_lab = t.from_lab.name if t.from_lab else "Склад"
                to_lab = t.to_lab.name if t.to_lab else "Склад"
                
                # Добавляем словарь с данными транзакции в список
                data.append({
                    'Дата': t.date_time.strftime('%Y-%m-%d %H:%M'),  # Форматирование даты
                    'Реагент': reagent_name,  # Название реагента
                    'Количество': t.amount,  # Количество реагента
                    'Тип': 'Приход' if t.transaction_type == 'in' else 'Расход',  # Тип операции
                    'Откуда': from_lab,  # Откуда перемещен реагент
                    'Куда': to_lab,  # Куда перемещен реагент
                    'Кто выдал': t.issuer.name if t.issuer else "Неизвестно",  # Кто выдал реагент
                    'Кто получил': t.receiver.name if t.receiver else "Неизвестно"  # Кто получил реагент
                })
            
            # Создаем DataFrame из собранных данных
            df = pd.DataFrame(data)
            # Генерируем уникальное имя файла с текущей датой и временем
            filename = f"отчет_транзакции_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            # Сохраняем DataFrame в файл Excel
            df.to_excel(filename, index=False, engine='openpyxl')
            return filename  # Возвращаем имя созданного файла
            
        except Exception as e:
            # Обработка ошибок экспорта
            print(f"Ошибка экспорта в Excel: {e}")
            return None  # В случае ошибки возвращаем None
    
    def export_reagents_list(self, session):
        """
        Экспорт списка всех реагентов в файл Excel
        Args:
            session: сессия базы данных SQLAlchemy
        Returns:
            Имя созданного файла или None в случае ошибки
        """
        try:
            # Получаем все реагенты из базы данных
            reagents = session.query(Reagent).all()
            
            data = []  # Список для хранения данных о реагентах
            # Проходим по всем реагентам и формируем структуру для DataFrame
            for reagent in reagents:
                data.append({
                    'Название': reagent.name,  # Название реагента
                    'CAS номер': reagent.cas_number,  # CAS номер (уникальный идентификатор)
                    'Описание': reagent.description,  # Описание реагента
                    'Единица измерения': reagent.unit.name,  # Единица измерения
                    'Класс токсичности': reagent.toxicity_class.name,  # Класс опасности
                    'Объем за единицу': reagent.volume_per_unit  # Объем в единице измерения
                })
            
            # Создаем DataFrame из собранных данных
            df = pd.DataFrame(data)
            # Генерируем уникальное имя файла с текущей датой и временем
            filename = f"список_реагентов_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            # Сохраняем DataFrame в файл Excel
            df.to_excel(filename, index=False, engine='openpyxl')
            return filename  # Возвращаем имя созданного файла
            
        except Exception as e:
            # Обработка ошибок экспорта
            print(f"Ошибка экспорта реагентов: {e}")
            return None  # В случае ошибки возвращаем None