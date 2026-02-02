import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta
from models import Transaction, BatchReagent, Batch

class ChartGenerator:
    @staticmethod
    def generate_consumption_chart(session, reagent_id, days=30):
        """Генерирует график потребления за последние 30 дней"""
        try:
            transactions = session.query(Transaction).join(BatchReagent).filter(
                BatchReagent.reagent_id == reagent_id,
                Transaction.date_time >= datetime.now() - timedelta(days=days)
            ).order_by(Transaction.date_time).all()
            
            if not transactions:
                return None
            
            dates = [t.date_time for t in transactions]
            amounts = [t.amount for t in transactions]
            types = [t.transaction_type for t in transactions]
            
            plt.figure(figsize=(10, 4))
            
            # Разделяем приход и расход
            in_dates = [dates[i] for i, t in enumerate(types) if t == 'in']
            in_amounts = [amounts[i] for i, t in enumerate(types) if t == 'in']
            out_dates = [dates[i] for i, t in enumerate(types) if t == 'out']
            out_amounts = [amounts[i] for i, t in enumerate(types) if t == 'out']
            
            plt.plot(in_dates, in_amounts, marker='o', label='Приход', color='green')
            plt.plot(out_dates, out_amounts, marker='s', label='Расход', color='red')
            
            plt.title('Потребление реагента за последние 30 дней')
            plt.xlabel('Дата')
            plt.ylabel('Количество')
            plt.legend()
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Конвертируем в base64 для отображения в PyQt
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100)
            buf.seek(0)
            plt.close()  # Закрываем график чтобы не накапливать в памяти
            return base64.b64encode(buf.getvalue()).decode()
            
        except Exception as e:
            print(f"Ошибка генерации графика: {e}")
            return None