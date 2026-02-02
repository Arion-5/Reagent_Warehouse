"""
Модуль ProcurementOptimizer - оптимизатор закупок
Вычисляет оптимальные объемы заказа на основе текущих запасов и прогноза использования
"""

class ProcurementOptimizer:
    """Класс для расчета оптимальных объемов закупки реагентов"""
    
    def __init__(self):
        """Инициализация оптимизатора закупок"""
        self.safety_stock_factor = 1.2  # Коэффициент страхового запаса (20% запас)
    
    def calculate_optimal_order(self, current_stock, predicted_usage, lead_time_days=30):
        """
        Расчет оптимального объема заказа
        Args:
            current_stock: текущее количество реагента на складе
            predicted_usage: прогнозируемое использование за месяц
            lead_time_days: время поставки в днях (по умолчанию 30 дней)
        Returns:
            Оптимальный объем заказа или 0, если заказ не требуется
        """
        daily_usage = predicted_usage / 30  # Расчет среднедневного использования
        # Расчет страхового запаса: дневное использование * время поставки * коэффициент
        safety_stock = daily_usage * lead_time_days * self.safety_stock_factor
        # Расчет точки заказа: страховой запас + использование за время поставки
        reorder_point = safety_stock + daily_usage * lead_time_days
        
        # Проверка, достиг ли текущий запас точки заказа
        if current_stock <= reorder_point:
            # Расчет объема заказа: прогноз на 1.5 месяца минус текущий запас
            return max(predicted_usage * 1.5 - current_stock, 0)
        return 0  # Заказ не требуется