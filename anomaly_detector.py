# Импорт необходимых библиотек
from sklearn.ensemble import IsolationForest  # Алгоритм обнаружения аномалий
from models import Transaction  # Модель транзакции из базы данных
import numpy as np  # Библиотека для работы с массивами и математическими операциями

class AnomalyDetector:
    """
    Класс для обнаружения аномальных транзакций в системе
    Использует алгоритм Isolation Forest для выявления выбросов
    """
    
    def __init__(self):
        """Инициализация детектора аномалий"""
        # Создание модели Isolation Forest
        self.model = IsolationForest(contamination=0.1, random_state=42) # 10% данных - аномалия, 42 - случайное начальное значение
    
    def detect_anomalies(self, session):
        """
        Обнаружение аномальных транзакций в базе данных
        Args:
            session: Сессия базы данных SQLAlchemy
        Returns:
            Список объектов Transaction, помеченных как аномальные
        """
        # Получение всех транзакций из базы данных
        transactions = session.query(Transaction).all()
        
        # Списки для хранения признаков и соответствующих транзакций
        features = []  # Признаки для обучения модели
        transaction_data = []  # Соответствующие объекты транзакций
        
        # Извлечение признаков из каждой транзакции
        for transaction in transactions:
            # Формирование вектора признаков для текущей транзакции
            feature_vector = [
                transaction.amount,  # 1. Сумма транзакции
                len(transaction.batch_reagent.reagent.name),  # 2. Длина названия реагента
                1 if transaction.transaction_type == 'out' else 0  # 3. Тип транзакции (0=in, 1=out)
            ]
            # Добавление вектора признаков в общий список
            features.append(feature_vector)
            # Сохранение объекта транзакции для последующего сопоставления
            transaction_data.append(transaction)
        
        # Проверка минимального количества транзакций для анализа
        # Isolation Forest требует минимального набора данных
        if len(features) < 5:
            return []  # Возвращаем пустой список при недостатке данных
        
        # Обучение модели на извлеченных признаках и предсказание аномалий
        # fit_predict() обучает модель и сразу возвращает предсказания
        # Возвращает 1 для нормальных и -1 для аномальных записей
        predictions = self.model.fit_predict(features)
        
        # Фильтрация аномальных транзакций
        # Создаем список транзакций, помеченных как аномальные (pred == -1)
        anomalies = [transaction_data[i] for i, pred in enumerate(predictions) if pred == -1]
        
        # Возвращаем список обнаруженных аномалий
        return anomalies