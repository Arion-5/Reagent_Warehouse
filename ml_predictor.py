import pandas as pd  # Работа с табличными данными
from sklearn.ensemble import RandomForestRegressor  # Алгоритм случайного леса для регрессии
from sklearn.model_selection import train_test_split  # Разделение данных на выборки
import joblib  # Сохранение и загрузка моделей
from datetime import datetime  # Работа с датами
from models import Transaction  # Импорт модели транзакций из БД

# Класс для прогнозирования расхода реактивов (упрощенная версия из ml_utils.py)
class ReagentUsagePredictor:
    def __init__(self):
        # Инициализация модели случайного леса
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False  # Флаг обучения модели
    
    def prepare_training_data(self, session):
        """Подготовка данных для обучения из истории транзакций"""
        transactions = session.query(Transaction).all()  # Запрос всех транзакций
        
        data = []  # Список для данных
        for transaction in transactions:
            data.append({
                'reagent_id': transaction.batch_reagent.reagent_id,  # ID реактива
                'month': transaction.date_time.month,  # Месяц транзакции
                'amount': transaction.amount,  # Количество
                'lab_id': transaction.to_lab_id if transaction.to_lab else None,  # ID лаборатории
                'transaction_type': 1 if transaction.transaction_type == 'out' else 0  # Тип операции
            })
        
        return pd.DataFrame(data)  # Возврат DataFrame
    
    def train(self, session):
        """Обучение модели на исторических данных"""
        df = self.prepare_training_data(session)  # Подготовка данных
        if len(df) < 10:  # Проверка минимального количества данных
            return False
            
        # Выделение признаков и целевой переменной
        X = df[['reagent_id', 'month', 'lab_id']]
        y = df['amount']
        
        # Разделение данных на обучающую и тестовую выборки
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        
        # Обучение модели
        self.model.fit(X_train, y_train)
        self.is_trained = True  # Установка флага
        
        # Сохранение модели в файл
        joblib.dump(self.model, 'reagent_predictor_model.pkl')
        return True  # Успешное обучение
    
    def predict_usage(self, reagent_id, lab_id=None):
        """Прогноз расхода для конкретного реактива"""
        if not self.is_trained:  # Проверка, обучена ли модель
            return None
            
        current_month = datetime.now().month  # Текущий месяц
        # Формирование признаков для предсказания
        features = [[reagent_id, current_month, lab_id if lab_id else 0]]
        return self.model.predict(features)[0]  # Возврат прогноза