from datetime import datetime, timedelta
from models import BatchReagent, Batch, Reagent
from sqlalchemy import func, and_
class NotificationManager:
    def __init__(self):
        self.notifications = []
    
    def add_notification(self, message, level="info"):
        """Добавляет уведомление"""
        self.notifications.append({
            'message': message,
            'level': level,
            'timestamp': datetime.now()
        })
    
    def get_notifications(self, max_count=10):
        """Возвращает последние уведомления"""
        return self.notifications[-max_count:]
    
    def clear_notifications(self):
        """Очищает все уведомления"""
        self.notifications.clear()
    
    def check_expiring_reagents(self, session):
        """Проверка реагентов с истекающим сроком годности"""
        try:
            warning_date = datetime.now().date() + timedelta(days=30)
            
            expiring = session.query(BatchReagent).join(Batch).filter(
                Batch.expiration_date <= warning_date
            ).all()
            
            for item in expiring:
                days_left = (item.batch.expiration_date - datetime.now().date()).days
                self.add_notification(
                    f"Срок годности истекает: {item.reagent.name} (осталось {days_left} дней)",
                    "warning" if days_left > 7 else "critical"
                )
                
            return len(expiring)
            
        except Exception as e:
            print(f"Ошибка проверки сроков годности: {e}")
            return 0
    
    def check_low_stock(self, session, threshold=10.0):
        """Проверка низких остатков реагентов"""
        try:
            current_date = datetime.now().date()
            
            # Получаем все реагенты с их общим количеством (только непросроченные партии)
            reagents_with_stock = session.query(
                Reagent.id,
                Reagent.name,
                Reagent.unit,
                Reagent.min_stock,  # если есть поле минимального запаса в модели
                func.coalesce(func.sum(BatchReagent.quantity), 0).label('total_quantity')
            ).outerjoin(
                BatchReagent, Reagent.id == BatchReagent.reagent_id
            ).outerjoin(
                Batch, 
                and_(
                    Batch.id == BatchReagent.batch_id,
                    Batch.expiration_date > current_date,  # только непросроченные
                    Batch.is_active == True  # если есть поле активности
                )
            ).group_by(
                Reagent.id,
                Reagent.name,
                Reagent.unit,
                Reagent.min_stock
            ).all()
            
            low_stock_count = 0
            
            for reagent in reagents_with_stock:
                min_required = reagent.min_stock if hasattr(reagent, 'min_stock') and reagent.min_stock is not None else threshold
                
                if reagent.total_quantity < min_required:
                    # Определяем уровень критичности
                    if reagent.total_quantity <= 0:
                        level = "critical"
                        message = f"РЕАГЕНТ ОТСУТСТВУЕТ: {reagent.name}"
                    elif reagent.total_quantity < min_required * 0.3:
                        level = "critical"
                        message = f"Критически низкий остаток: {reagent.name} ({reagent.total_quantity} {reagent.unit})"
                    elif reagent.total_quantity < min_required * 0.5:
                        level = "warning"
                        message = f"Низкий остаток: {reagent.name} ({reagent.total_quantity} {reagent.unit})"
                    else:
                        level = "info"
                        message = f"Маленький запас: {reagent.name} ({reagent.total_quantity} {reagent.unit})"
                    
                    self.add_notification(message, level)
                    low_stock_count += 1
            
            # Дополнительная проверка: реагенты без партий вообще
            all_reagents = session.query(Reagent).all()
            for reagent in all_reagents:
                has_batches = session.query(BatchReagent).filter_by(reagent_id=reagent.id).first()
                if not has_batches:
                    self.add_notification(
                        f"Реагент без партий: {reagent.name} (не было поставок)",
                        "warning"
                    )
            
            return low_stock_count
            
        except Exception as e:
            print(f"Ошибка проверки остатков: {e}")
            return 0