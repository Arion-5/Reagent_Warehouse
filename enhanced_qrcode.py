import qrcode
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import QBuffer, QIODevice
import io

class EnhancedQRGenerator:
    def generate_reagent_qr(self, reagent_id, session):
        """Генерирует QR-код с информацией о реагенте"""
        try:
            from models import Reagent
            
            reagent = session.query(Reagent).get(reagent_id)
            
            if not reagent:
                return None
            
            # Формируем данные для QR-кода
            qr_data = f"""
Реагент: {reagent.name}
CAS: {reagent.cas_number or 'Не указан'}
Класс опасности: {reagent.toxicity_class.name}
Единица измерения: {reagent.unit.name}
Описание: {reagent.description or 'Нет описания'}
            """.strip()
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Конвертируем для PyQt
            buffer = QBuffer()
            buffer.open(QIODevice.ReadWrite)
            
            # Сохраняем изображение в буфер
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='PNG')
            buffer.write(img_bytes.getvalue())
            buffer.seek(0)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.data(), "PNG")
            return pixmap
            
        except Exception as e:
            print(f"Ошибка генерации QR-кода: {e}")
            return None