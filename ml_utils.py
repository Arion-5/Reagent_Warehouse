# Импорт необходимых библиотек для машинного обучения и обработки данных
import pandas as pd  # Библиотека для работы с табличными данными
from sklearn.ensemble import RandomForestRegressor, IsolationForest  # Алгоритмы машинного обучения
from sklearn.model_selection import train_test_split  # Разделение данных на обучающую и тестовую выборки
import joblib  # Сохранение и загрузка обученных моделей
import numpy as np  # Работа с массивами и математическими операциями
from datetime import datetime, timedelta  # Работа с датами и временем

# Класс для прогнозирования расхода реактивов на основе исторических данных
class ReagentUsagePredictor:
    def __init__(self):
        # Инициализация модели случайного леса для регрессии (прогнозирования числовых значений)
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False  # Флаг, указывающий, обучена ли модель
    
    def prepare_training_data(self, session):
        """Подготовка данных для обучения модели из истории транзакций"""
        from models import Transaction  # Импорт модели транзакций для работы с БД
        
        # Получение всех транзакций из базы данных
        transactions = session.query(Transaction).all()
        
        # Создание списка для хранения данных
        data = []
        for transaction in transactions:
            if transaction.batch_reagent:  # Проверка наличия связанного реактива
                data.append({
                    'reagent_id': transaction.batch_reagent.reagent_id,  # Идентификатор реактива
                    'month': transaction.date_time.month,  # Месяц транзакции
                    'amount': transaction.amount,  # Количество реактива
                    'lab_id': transaction.to_lab_id if transaction.to_lab else None,  # Лаборатория
                    'transaction_type': 1 if transaction.transaction_type == 'out' else 0  # Тип операции
                })
        
        return pd.DataFrame(data)  # Преобразование в DataFrame для анализа
    
    def train(self, session):
        """Обучение модели на исторических данных транзакций"""
        df = self.prepare_training_data(session)  # Подготовка данных
        if len(df) < 10:  # Минимальное количество данных для обучения
            return False  # Недостаточно данных
            
        # Разделение на признаки (X) и целевую переменную (y)
        X = df[['reagent_id', 'month', 'lab_id']]  # Признаки: ID реактива, месяц, ID лаборатории
        y = df['amount']  # Целевая переменная: количество
        
        # Разделение данных на обучающую и тестовую выборки (80%/20%)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        
        # Обучение модели на обучающих данных
        self.model.fit(X_train, y_train)
        self.is_trained = True  # Установка флага обученной модели
        
        # Сохранение обученной модели в файл для последующего использования
        joblib.dump(self.model, 'reagent_predictor_model.pkl')
        return True  # Успешное обучение
    
    def predict_usage(self, reagent_id, lab_id=None):
        """Прогнозирование расхода реактива для текущего месяца"""
        if not self.is_trained:  # Проверка, обучена ли модель
            return None
            
        current_month = datetime.now().month  # Текущий месяц
        features = pd.DataFrame(
            [[reagent_id, current_month, lab_id if lab_id else 0]],
            columns=['reagent_id', 'month', 'lab_id']
        )  # Формирование признаков
        return self.model.predict(features)[0]  # Прогноз и возврат результата


# Класс для обнаружения аномальных транзакций (подозрительных операций)
class AnomalyDetector:
    def __init__(self):
        # Инициализация модели Isolation Forest для обнаружения аномалий
        self.model = IsolationForest(contamination=0.1, random_state=42)
    
    def detect_anomalies(self, session):
        """Обнаружение аномальных транзакций в базе данных"""
        from models import Transaction  # Импорт модели транзакций
        
        transactions = session.query(Transaction).all()  # Получение всех транзакций
        
        features = []  # Список для признаков
        transaction_data = []  # Список для объектов транзакций
        
        # Извлечение признаков из каждой транзакции
        for transaction in transactions:
            if transaction.batch_reagent and transaction.batch_reagent.reagent:
                feature_vector = [
                    transaction.amount,  # Количество в транзакции
                    len(transaction.batch_reagent.reagent.name),  # Длина названия реактива
                    1 if transaction.transaction_type == 'out' else 0  # Тип операции
                ]
                features.append(feature_vector)
                transaction_data.append(transaction)
        
        if len(features) < 5:  # Минимальное количество данных для анализа
            return []
            
        # Обучение модели и предсказание аномалий (1 - норма, -1 - аномалия)
        predictions = self.model.fit_predict(features)
        
        # Фильтрация аномальных транзакций
        anomalies = [transaction_data[i] for i, pred in enumerate(predictions) if pred == -1]
        return anomalies


# Класс для оптимизации закупок реактивов
class ProcurementOptimizer:
    def __init__(self):
        self.safety_stock_factor = 1.2  # Коэффициент страхового запаса (20%)
    
    def calculate_optimal_order(self, current_stock, predicted_usage, lead_time_days=30):
        """Расчет оптимального объема заказа реактива"""
        if predicted_usage <= 0:  # Если прогноз расхода нулевой или отрицательный
            return 0
            
        daily_usage = predicted_usage / 30  # Среднедневной расход
        safety_stock = daily_usage * lead_time_days * self.safety_stock_factor  # Страховой запас
        reorder_point = safety_stock + daily_usage * lead_time_days  # Точка перезаказа
        
        # Если текущий запас ниже точки перезаказа
        if current_stock <= reorder_point:
            # Расчет объема заказа (прогноз * 1.5 - текущий запас)
            return max(predicted_usage * 1.5 - current_stock, 0)
        return 0  # Заказ не требуется