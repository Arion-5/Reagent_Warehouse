import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                            QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                            QTableWidget, QTableWidgetItem, QMessageBox,
                            QHeaderView, QLineEdit, QDateEdit, QComboBox,
                            QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox,
                            QDialog, QDialogButtonBox, QStyleFactory, QMenu, QAction,
                            QTextEdit, QListWidget, QProgressBar, QSplitter, QInputDialog)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QPalette, QColor, QPixmap
from models import Session, Reagent, Batch, Laboratory, LabWorker, WarehouseWorker, WarehousePosition, Unit, ToxicityClass, AccessLevel, Transaction, BatchReagent
from datetime import datetime, timedelta
from animated_background import AnimatedBackground
from dialogs import AddReagentDialog, AddLaboratoryDialog, AddLabWorkerDialog, AddWarehouseWorkerDialog, TransactionDialog
from qrcode_generator import QRCodeDialog
from batch_dialog import AddBatchDialog
from settings_manager import SettingsManager
from theme_manager import ThemeManager
from settings_dialog import SettingsDialog
from notification_manager import NotificationManager
from charts import ChartGenerator
from export_utils import ExportManager
from backup_manager import BackupManager
from search_utils import QuickSearch
from enhanced_qrcode import EnhancedQRGenerator
from ml_utils import ReagentUsagePredictor, AnomalyDetector

# Отображение системных уведомлений и предупреждений
class NotificationDialog(QDialog):
    # Инициализирует диалог уведомлений, устанавливает размер и заголовок окна
    def __init__(self, notification_manager, parent=None):
        super().__init__(parent)
        self.notification_manager = notification_manager
        self.setWindowTitle("Уведомления системы")
        self.setGeometry(200, 200, 600, 400)
        self.setup_ui()
        self.load_notifications()
    
    # Создает интерфейс диалога: кнопки, список уведомлений, элементы управления
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("Системные уведомления")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)
        
        # Кнопки действий
        button_layout = QHBoxLayout()
        
        self.check_expiring_btn = QPushButton("Проверить сроки годности")
        self.check_expiring_btn.clicked.connect(self.check_expiring_reagents)
        button_layout.addWidget(self.check_expiring_btn)
        
        self.clear_btn = QPushButton("Очистить уведомления")
        self.clear_btn.clicked.connect(self.clear_notifications)
        button_layout.addWidget(self.clear_btn)
        
        layout.addLayout(button_layout)
        
        # Список уведомлений
        self.notifications_list = QListWidget()
        layout.addWidget(self.notifications_list)
        
        # Кнопки диалога
        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    # Загружает и отображает уведомления из менеджера уведомлений в списке
    def load_notifications(self):
        self.notifications_list.clear()
        notifications = self.notification_manager.get_notifications(50)
        for notification in notifications:
            level_icon = "⚠️" if notification['level'] == 'warning' else "🔴" if notification['level'] == 'critical' else "ℹ️"
            text = f"{level_icon} {notification['timestamp'].strftime('%H:%M')} - {notification['message']}"
            self.notifications_list.addItem(text)
    
    # Проверяет реактивы с истекающим сроком годности и обновляет список уведомлений
    def check_expiring_reagents(self):
        from models import Session
        session = Session()
        try:
            count = self.notification_manager.check_expiring_reagents(session)
            self.load_notifications()
            QMessageBox.information(self, "Проверка завершена", f"Найдено {count} реактивов с истекающим сроком годности")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при проверке: {str(e)}")
        finally:
            session.close()
    
    # Очищает все уведомления и обновляет интерфейс
    def clear_notifications(self):
        self.notification_manager.clear_notifications()
        self.load_notifications()

# Генерация и отображение графиков потребления реактивов
class ChartDialog(QDialog):

    # Инициализирует диалог графиков, устанавливает размер и заголовок окна
    def __init__(self, chart_generator, parent=None):
        super().__init__(parent)
        self.chart_generator = chart_generator
        self.setWindowTitle("Графики потребления реактив")
        self.setGeometry(200, 200, 800, 600)
        self.setup_ui()
    
    # Создает интерфейс: выбор реактива, настройка периода, область для графика
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Выбор реактива
        form_layout = QFormLayout()
        
        self.reagent_combo = QComboBox()
        self.load_reagents()
        form_layout.addRow("Реактив:", self.reagent_combo)
        
        self.days_spin = QSpinBox()
        self.days_spin.setRange(7, 365)
        self.days_spin.setValue(30)
        self.days_spin.setSuffix(" дней")
        form_layout.addRow("Период:", self.days_spin)
        
        layout.addLayout(form_layout)
        
        # Кнопка генерации
        self.generate_btn = QPushButton("Сгенерировать график")
        self.generate_btn.clicked.connect(self.generate_chart)
        layout.addWidget(self.generate_btn)
        
        # Область для графика
        self.chart_label = QLabel()
        self.chart_label.setAlignment(Qt.AlignCenter)
        self.chart_label.setMinimumSize(600, 400)
        self.chart_label.setText("График будет отображен здесь")
        layout.addWidget(self.chart_label)
        
        # Кнопки диалога
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    # Загружает список реактивов из базы данных в комбобокс
    def load_reagents(self):
        from models import Session, Reagent
        session = Session()
        try:
            reagents = session.query(Reagent).all()
            for reagent in reagents:
                self.reagent_combo.addItem(reagent.name, reagent.id)
        except Exception as e:
            print(f"Ошибка загрузки реактивов: {e}")
        finally:
            session.close()
    
    # Генерирует график потребления для выбранного реактива и периода
    def generate_chart(self):
        reagent_id = self.reagent_combo.currentData()
        days = self.days_spin.value()
        
        if not reagent_id:
            QMessageBox.warning(self, "Ошибка", "Выберите реактив")
            return
        
        from models import Session
        session = Session()
        try:
            chart_data = self.chart_generator.generate_consumption_chart(session, reagent_id, days)
            if chart_data:
                self.display_chart(chart_data)
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать график")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка генерации графика: {str(e)}")
        finally:
            session.close()
    
    # Отображает сгенерированный график в виде изображения в интерфейсе
    def display_chart(self, chart_data):
        from PyQt5.QtCore import QByteArray
        import base64
        # Декодируем base64 и создаем QPixmap
        image_data = base64.b64decode(chart_data)
        pixmap = QPixmap()
        pixmap.loadFromData(image_data)
        self.chart_label.setPixmap(pixmap.scaled(600, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation))

# Экспорт данных в Excel и другие форматы
class ExportDialog(QDialog):

    # Инициализирует диалог экспорта, устанавливает размер и заголовок окна
    def __init__(self, export_manager, parent=None):
        super().__init__(parent)
        self.export_manager = export_manager
        self.setWindowTitle("Экспорт данных")
        self.setGeometry(200, 200, 400, 200)
        self.setup_ui()
    
    # Создает интерфейс: выбор типа отчета, прогресс-бар, кнопки экспорта
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Выбор типа экспорта
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItem("Транзакции", "transactions")
        self.report_type_combo.addItem("Список реактив", "reagents")
        self.report_type_combo.addItem("Остатки на складе", "stock")
        
        form_layout = QFormLayout()
        form_layout.addRow("Тип отчета:", self.report_type_combo)
        layout.addLayout(form_layout)
        
        # Прогресс бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Кнопки экспорта
        button_layout = QHBoxLayout()
        
        self.export_btn = QPushButton("Экспорт в Excel")
        self.export_btn.clicked.connect(self.export_data)
        button_layout.addWidget(self.export_btn)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Cancel)
        button_box.rejected.connect(self.reject)
        button_layout.addWidget(button_box)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    # Выполняет экспорт данных в выбранном формате с отображением прогресса
    def export_data(self):
        report_type = self.report_type_combo.currentData()
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Индикатор прогресса без определенного конца
        
        from models import Session
        session = Session()
        try:
            if report_type == "transactions":
                filename = self.export_manager.export_to_excel(session)
            elif report_type == "reagents":
                filename = self.export_manager.export_reagents_list(session)
            else:
                filename = None
            
            if filename:
                QMessageBox.information(self, "Успех", f"Данные экспортированы в файл:\n{filename}")
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать данные")
                
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка экспорта: {str(e)}")
        finally:
            session.close()
            self.progress_bar.setVisible(False)

# Генерация QR-кодов с расширенной информацией
class EnhancedQRCodeDialog(QDialog):

    # Инициализирует диалог генерации QR-кодов, устанавливает размер и заголовок
    def __init__(self, qr_generator, parent=None):
        super().__init__(parent)
        self.qr_generator = qr_generator
        self.setWindowTitle("Генератор QR-кодов")
        self.setGeometry(200, 200, 400, 500)
        self.setup_ui()
    
    # Создает интерфейс: выбор реактива, кнопка генерации, область для QR-кода
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Выбор реактива
        form_layout = QFormLayout()
        
        self.reagent_combo = QComboBox()
        self.load_reagents()
        form_layout.addRow("Реактив:", self.reagent_combo)
        
        layout.addLayout(form_layout)
        
        # Кнопка генерации
        self.generate_btn = QPushButton("Сгенерировать QR-код")
        self.generate_btn.clicked.connect(self.generate_qr)
        layout.addWidget(self.generate_btn)
        
        # Область для QR-кода
        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignCenter)
        self.qr_label.setMinimumSize(300, 300)
        self.qr_label.setText("QR-код будет отображен здесь")
        self.qr_label.setStyleSheet("border: 1px solid gray;")
        layout.addWidget(self.qr_label)
        
        # Кнопки диалога
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    # Загружает список реактивов из базы данных в комбобокс
    def load_reagents(self):
        from models import Session, Reagent
        session = Session()
        try:
            reagents = session.query(Reagent).all()
            for reagent in reagents:
                self.reagent_combo.addItem(reagent.name, reagent.id)
        except Exception as e:
            print(f"Ошибка загрузки реактив: {e}")
        finally:
            session.close()
    
    # Генерирует QR-код для выбранного реактива и отображает его
    def generate_qr(self):
        reagent_id = self.reagent_combo.currentData()
        
        if not reagent_id:
            QMessageBox.warning(self, "Ошибка", "Выберите реактив")
            return
        
        from models import Session
        session = Session()
        try:
            pixmap = self.qr_generator.generate_reagent_qr(reagent_id, session)
            if pixmap:
                self.qr_label.setPixmap(pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сгенерировать QR-код")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка генерации QR-кода: {str(e)}")
        finally:
            session.close()

# Расширенный поиск по базе данных
class SearchDialog(QDialog):

    # Инициализирует диалог поиска, устанавливает размер и заголовок окна
    def __init__(self, search_utils, parent=None):
        super().__init__(parent)
        self.search_utils = search_utils
        self.setWindowTitle("Расширенный поиск")
        self.setGeometry(200, 200, 600, 400)
        self.setup_ui()
    
    # Создает интерфейс: поле поиска, список результатов, область деталей
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Поле поиска
        search_layout = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Введите название, CAS номер или описание...")
        self.search_edit.textChanged.connect(self.do_search)
        search_layout.addWidget(self.search_edit)
        
        self.search_btn = QPushButton("Найти")
        self.search_btn.clicked.connect(self.do_search)
        search_layout.addWidget(self.search_btn)
        
        layout.addLayout(search_layout)
        
        # Результаты
        self.results_list = QListWidget()
        self.results_list.itemDoubleClicked.connect(self.show_reagent_details)
        layout.addWidget(self.results_list)
        
        # Детали
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        layout.addWidget(self.details_text)
        
        # Кнопки диалога
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    # Выполняет поиск реактивов по запросу и отображает результаты
    def do_search(self):
        query = self.search_edit.text()
        if not query:
            self.results_list.clear()
            self.details_text.clear()
            return
        
        
        session = Session()
        try:
            results = self.search_utils.search_reagents(session, query)
            self.results_list.clear()
            
            for reagent in results:
                self.results_list.addItem(f"{reagent.name} (CAS: {reagent.cas_number})")
                
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка поиска: {str(e)}")
        finally:
            session.close()
    
    # Показывает детальную информацию о выбранном реактиве
    def show_reagent_details(self, item):
        reagent_name = item.text().split(" (CAS:")[0]
        
        from models import Session, Reagent
        session = Session()
        try:
            reagent = session.query(Reagent).filter_by(name=reagent_name).first()
            if reagent:
                details = f"""
                Название: {reagent.name}
                CAS номер: {reagent.cas_number}
                Описание: {reagent.description}
                Единица измерения: {reagent.unit.name}
                Класс токсичности: {reagent.toxicity_class.name}
                Объем за единицу: {reagent.volume_per_unit}
                """
                self.details_text.setText(details)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка загрузки деталей: {str(e)}")
        finally:
            session.close()

# Главное окно приложения, объединяющее все компоненты системы.
class MainWindow(QMainWindow):
    # 	Конструктор класса, инициализирует сессию БД, менеджеры и настраивает UI
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.settings_manager = SettingsManager()
        self.app = QApplication.instance()
        
        # Инициализация менеджеров
        self.notification_manager = NotificationManager()
        self.chart_generator = ChartGenerator()
        self.export_manager = ExportManager()
        self.backup_manager = BackupManager()
        self.search_utils = QuickSearch()
        self.qr_generator = EnhancedQRGenerator()
        
        self.initUI()
        
    # Устанавливает темную цветовую палитру для интерфейса
    def set_dark_palette(self):
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.Window, QColor(10, 10, 22))
        dark_palette.setColor(QPalette.WindowText, QColor(0, 255, 255))
        dark_palette.setColor(QPalette.Base, QColor(15, 15, 30))
        dark_palette.setColor(QPalette.AlternateBase, QColor(20, 20, 40))
        dark_palette.setColor(QPalette.ToolTipBase, QColor(0, 255, 255))
        dark_palette.setColor(QPalette.ToolTipText, QColor(10, 10, 22))
        dark_palette.setColor(QPalette.Text, QColor(0, 255, 255))
        dark_palette.setColor(QPalette.Button, QColor(0, 40, 80))
        dark_palette.setColor(QPalette.ButtonText, QColor(0, 255, 255))
        dark_palette.setColor(QPalette.BrightText, Qt.red)
        dark_palette.setColor(QPalette.Link, QColor(0, 170, 255))
        dark_palette.setColor(QPalette.Highlight, QColor(0, 102, 255))
        dark_palette.setColor(QPalette.HighlightedText, Qt.black)
        
        QApplication.setPalette(dark_palette)

    # Создает вкладку с ML-аналитикой (прогнозы, аномалии, оптимизация)
    def createMLTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        title = QLabel("ML-Аналитика и прогнозирование")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # Прогнозирование расхода
        prediction_group = QGroupBox("Прогноз расхода реактивов")
        prediction_layout = QVBoxLayout()
        
        self.reagent_combo = QComboBox()
        reagents = self.session.query(Reagent).all()
        for reagent in reagents:
            self.reagent_combo.addItem(reagent.name, reagent.id)
        
        predict_btn = QPushButton("Спрогнозировать расход")
        predict_btn.clicked.connect(self.predict_usage)
        
        self.prediction_result = QLabel("Результат прогноза появится здесь")
        self.prediction_result.setWordWrap(True)
        
        prediction_layout.addWidget(QLabel("Выберите реактив:"))
        prediction_layout.addWidget(self.reagent_combo)
        prediction_layout.addWidget(predict_btn)
        prediction_layout.addWidget(self.prediction_result)
        prediction_group.setLayout(prediction_layout)
        layout.addWidget(prediction_group)
        
        # Рекомендации по закупкам
        procurement_group = QGroupBox("Рекомендации по закупкам")
        procurement_layout = QVBoxLayout()
        
        optimize_btn = QPushButton("Рассчитать оптимальные закупки")
        optimize_btn.clicked.connect(self.optimize_procurement)
        
        self.procurement_table = QTableWidget()
        self.procurement_table.setColumnCount(4)
        self.procurement_table.setHorizontalHeaderLabels(["Реактив", "Текущий запас", "Прогноз расхода", "Рекомендуемая закупка"])
        self.procurement_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        procurement_layout.addWidget(optimize_btn)
        procurement_layout.addWidget(self.procurement_table)
        procurement_group.setLayout(procurement_layout)
        layout.addWidget(procurement_group)
        
        # Обнаружение аномалий
        anomaly_group = QGroupBox("Обнаружение аномалий")
        anomaly_layout = QVBoxLayout()
        
        detect_btn = QPushButton("Проверить на аномалии")
        detect_btn.clicked.connect(self.detect_anomalies)
        
        self.anomalies_table = QTableWidget()
        self.anomalies_table.setColumnCount(4)
        self.anomalies_table.setHorizontalHeaderLabels(["Дата", "Реактив", "Количество", "Тип"])
        self.anomalies_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        anomaly_layout.addWidget(detect_btn)
        anomaly_layout.addWidget(self.anomalies_table)
        anomaly_group.setLayout(anomaly_layout)
        layout.addWidget(anomaly_group)
        
        tab.setLayout(layout)
        return tab

    # Прогнозирует месячный расход выбранного реактива
    def predict_usage(self):
        try:
            reagent_id = self.reagent_combo.currentData()
            from ml_utils import ReagentUsagePredictor
            predictor = ReagentUsagePredictor()
            
            if not predictor.is_trained:
                if not predictor.train(self.session):
                    QMessageBox.warning(self, "Ошибка", "Недостаточно данных для обучения модели")
                    return
            
            predicted_usage = predictor.predict_usage(reagent_id)
            reagent = self.session.query(Reagent).get(reagent_id)
            
            # Расчет текущего запаса
            current_stock = sum(br.amount for br in reagent.batch_reagents)
            
            if predicted_usage is not None and predicted_usage > 0:
                self.prediction_result.setText(
                    f"Прогноз месячного расхода: {predicted_usage:.2f}\n"
                    f"Текущий запас: {current_stock:.2f}\n"
                    f"Достаточно на: {current_stock/predicted_usage:.1f} месяцев"
                )
            else:
                self.prediction_result.setText("Недостаточно данных для прогноза")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при прогнозировании: {str(e)}")

    # Рассчитывает оптимальные объемы закупок для всех реактивов
    def optimize_procurement(self):
        try:
            from ml_utils import ProcurementOptimizer, ReagentUsagePredictor
            optimizer = ProcurementOptimizer()
            predictor = ReagentUsagePredictor()
            
            if not predictor.train(self.session):
                QMessageBox.warning(self, "Ошибка", "Недостаточно данных для анализа")
                return
            
            reagents = self.session.query(Reagent).all()
            self.procurement_table.setRowCount(len(reagents))
            
            for row, reagent in enumerate(reagents):
                current_stock = sum(br.amount for br in reagent.batch_reagents)
                predicted_usage = predictor.predict_usage(reagent.id)
                recommended_order = optimizer.calculate_optimal_order(current_stock, predicted_usage)
                
                self.procurement_table.setItem(row, 0, QTableWidgetItem(reagent.name))
                self.procurement_table.setItem(row, 1, QTableWidgetItem(f"{current_stock:.2f}"))
                
                usage_text = f"{predicted_usage:.2f}" if predicted_usage else "Н/Д"
                self.procurement_table.setItem(row, 2, QTableWidgetItem(usage_text))
                
                order_text = f"{recommended_order:.2f}" if predicted_usage else "Н/Д"
                order_item = QTableWidgetItem(order_text)
                if recommended_order > 0:
                    order_item.setBackground(QColor(255, 200, 200))  # Красный фон для срочных закупок
                self.procurement_table.setItem(row, 3, order_item)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при оптимизации закупок: {str(e)}")

    # Обнаруживает аномальные транзакции в системе
    def detect_anomalies(self):
        try:
            from ml_utils import AnomalyDetector
            detector = AnomalyDetector()
            anomalies = detector.detect_anomalies(self.session)
            
            self.anomalies_table.setRowCount(len(anomalies))
            
            for row, anomaly in enumerate(anomalies):
                self.anomalies_table.setItem(row, 0, QTableWidgetItem(anomaly.date_time.strftime("%d.%m.%Y")))
                reagent_name = anomaly.batch_reagent.reagent.name if anomaly.batch_reagent and anomaly.batch_reagent.reagent else "Неизвестно"
                self.anomalies_table.setItem(row, 1, QTableWidgetItem(reagent_name))
                self.anomalies_table.setItem(row, 2, QTableWidgetItem(str(anomaly.amount)))
                self.anomalies_table.setItem(row, 3, QTableWidgetItem("Приход" if anomaly.transaction_type == "in" else "Расход"))
            
            if anomalies:
                QMessageBox.information(self, "Результат", f"Найдено {len(anomalies)} аномальных транзакций")
            else:
                QMessageBox.information(self, "Результат", "Аномальных транзакций не обнаружено")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при обнаружении аномалий: {str(e)}")

    # Создает основной интерфейс: панель инструментов, вкладки, применяет тему
    def initUI(self):
        self.setWindowTitle('Система складского учета реактивов')
        self.setGeometry(100, 100, 1200, 800)
        
        # Создаем панель инструментов
        self.toolbar = self.addToolBar('MainToolbar')
        
        # Применяем настройки темы
        ThemeManager.apply_theme(self.app, self.settings_manager)

        # Анимированный фон (включается/выключается в настройках)
        self.background = AnimatedBackground(self)
        self.background.setGeometry(0, 0, self.width(), self.height())
        self.background.lower()

        # Показываем/скрываем анимацию в зависимости от настроек
        animation_enabled = self.settings_manager.get_setting("animation_enabled") == "true"
        self.background.setVisible(animation_enabled)

        # Кнопка настроек
        settings_btn = QPushButton("⚙ Настройки")
        settings_btn.clicked.connect(self.show_settings_dialog)
        self.toolbar.addWidget(settings_btn)

        # Быстрый переключатель темы
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Темная", "Светлая", "Щ.И.Т."])
        current_theme = self.settings_manager.get_setting("theme")
        theme_map = {"dark": "Темная", "light": "Светлая", "shield": "Щ.И.Т."}
        self.theme_combo.setCurrentText(theme_map.get(current_theme, "Темная"))
        self.theme_combo.currentTextChanged.connect(self.quick_theme_change)
        
        self.toolbar.addWidget(QLabel(" Тема:"))
        self.toolbar.addWidget(self.theme_combo)
        
        self.toolbar.addSeparator()
        
        # ТОЛЬКО УНИКАЛЬНЫЕ КНОПКИ В ВЕРХНЕЙ ПАНЕЛИ
        # Кнопка ML-аналитики (уникальная для панели - быстрый доступ)
        ml_btn = QPushButton("🤖 ML Аналитика")
        ml_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(8))
        ml_btn.setToolTip("Быстрый переход к ML-аналитике")
        self.toolbar.addWidget(ml_btn)
        
        self.tabs = QTabWidget()
        self.tabs.setObjectName("mainTabs")
        self.setCentralWidget(self.tabs)

        self.tabs.addTab(self.createDashboardTab(), "Дашборд")
        self.tabs.addTab(self.createReagentsTab(), "Реактивы")
        self.tabs.addTab(self.createBatchesTab(), "Партии")
        self.tabs.addTab(self.createBatchReagentsTab(), "Реактивы в партиях")
        self.tabs.addTab(self.createTransactionsTab(), "Транзакции")
        self.tabs.addTab(self.createLabsTab(), "Лаборатории")
        self.tabs.addTab(self.createLabWorkersTab(), "Работники лабораторий")
        self.tabs.addTab(self.createWarehouseWorkersTab(), "Работники склада")
        self.tabs.addTab(self.createMLTab(), "ML-Аналитика")
        
        self.load_data()
        
    # Быстро меняет тему оформления приложения в главном окне
    def quick_theme_change(self, theme_name):
        theme_map = {"Темная": "dark", "Светлая": "light", "Щ.И.Т.": "shield"}
        self.settings_manager.set_setting("theme", theme_map[theme_name])
        ThemeManager.apply_theme(self.app, self.settings_manager)

    # 	Открывает диалог настроек приложения
    def show_settings_dialog(self):
        dialog = SettingsDialog(self.settings_manager, self)
        dialog.exec_()
    
    # Открывает диалог уведомлений
    def show_notifications_dialog(self):
        dialog = NotificationDialog(self.notification_manager, self)
        dialog.exec_()
    
    # Открывает диалог графиков потребления
    def show_charts_dialog(self):
        dialog = ChartDialog(self.chart_generator, self)
        dialog.exec_()
    
    # Открывает диалог экспорта данных
    def show_export_dialog(self):
        dialog = ExportDialog(self.export_manager, self)
        dialog.exec_()
    
    # Создает резервную копию базы данных
    def create_backup(self):
        try:
            success = self.backup_manager.create_backup()
            if success:
                QMessageBox.information(self, "Успех", "Резервная копия базы данных создана успешно!")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось создать резервную копию")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при создании бэкапа: {str(e)}")
    
    # Открывает диалог расширенного поиска
    def show_search_dialog(self):
        dialog = SearchDialog(self.search_utils, self)
        dialog.exec_()
    
    # Открывает диалог генерации расширенных QR-кодов
    def show_enhanced_qr_dialog(self):
        dialog = EnhancedQRCodeDialog(self.qr_generator, self)
        dialog.exec_()

    # Создает главную вкладку с общей статистикой и быстрыми действиями
    def createDashboardTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        self.dashboard_tab = tab
        
        title = QLabel("Обзор склада реактивов")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        quick_access = QHBoxLayout()
        
        receive_btn = QPushButton("Прием реактивов")
        receive_btn.clicked.connect(lambda: self.show_transaction_dialog('in'))
        
        issue_btn = QPushButton("Выдача реактивов")
        issue_btn.clicked.connect(lambda: self.show_transaction_dialog('out'))
        
        qr_btn = QPushButton("Генератор QR-кодов")
        qr_btn.clicked.connect(self.show_qr_generator)
        
        # Новые кнопки быстрого доступа
        notifications_btn = QPushButton("🔔 Уведомления")
        notifications_btn.clicked.connect(self.show_notifications_dialog)
        
        charts_btn = QPushButton("📊 Графики")
        charts_btn.clicked.connect(self.show_charts_dialog)
        
        export_btn = QPushButton("📋 Экспорт")
        export_btn.clicked.connect(self.show_export_dialog)
        
        quick_access.addWidget(receive_btn)
        quick_access.addWidget(issue_btn)
        quick_access.addWidget(qr_btn)
        quick_access.addWidget(notifications_btn)
        quick_access.addWidget(charts_btn)
        quick_access.addWidget(export_btn)
        layout.addLayout(quick_access)
        
        # Группа утилит
        utils_group = QGroupBox("Дополнительные утилиты")
        utils_layout = QHBoxLayout()
        
        backup_btn = QPushButton("💾 Создать бэкап")
        backup_btn.clicked.connect(self.create_backup)
        
        search_btn = QPushButton("🔍 Расширенный поиск")
        search_btn.clicked.connect(self.show_search_dialog)
        
        enhanced_qr_btn = QPushButton("📱 Расширенные QR-коды")
        enhanced_qr_btn.clicked.connect(self.show_enhanced_qr_dialog)
        
        ml_btn = QPushButton("🤖 ML Аналитика")
        ml_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(8))  # Переход на ML вкладку
        
        utils_layout.addWidget(backup_btn)
        utils_layout.addWidget(search_btn)
        utils_layout.addWidget(enhanced_qr_btn)
        utils_layout.addWidget(ml_btn)
        
        utils_group.setLayout(utils_layout)
        layout.addWidget(utils_group)
        
        stats_group = QGroupBox("Статистика")
        stats_group.setObjectName("statsGroup")
        stats_layout = QVBoxLayout()
        
        self.stats_reagents = QLabel()
        self.stats_batches = QLabel()
        self.stats_batch_reagents = QLabel()
        self.stats_labs = QLabel()
        self.stats_lab_workers = QLabel()
        self.stats_warehouse_workers = QLabel()
        
        stats_layout.addWidget(self.stats_reagents)
        stats_layout.addWidget(self.stats_batches)
        stats_layout.addWidget(self.stats_batch_reagents)
        stats_layout.addWidget(self.stats_labs)
        stats_layout.addWidget(self.stats_lab_workers)
        stats_layout.addWidget(self.stats_warehouse_workers)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        expiring_group = QGroupBox("Партии с истекающим сроком годности")
        expiring_layout = QVBoxLayout()
        
        self.expiring_table = QTableWidget()
        self.expiring_table.setColumnCount(5)
        self.expiring_table.setHorizontalHeaderLabels(["Реактив", "Партия", "Срок годности", "Остаток", "Инв. номер"])
        self.expiring_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        expiring_layout.addWidget(self.expiring_table)
        expiring_group.setLayout(expiring_layout)
        layout.addWidget(expiring_group)
        
        tab.setLayout(layout)
        return tab
    
    # Создает вкладку для управления справочником реактивов
    def createReagentsTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Управление реактивами")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        add_btn = QPushButton("Добавить реактив")
        add_btn.clicked.connect(self.show_add_reagent_dialog)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_reagents_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.reagents_table = QTableWidget()
        self.reagents_table.setColumnCount(7)
        self.reagents_table.setHorizontalHeaderLabels(["ID", "Название", "CAS номер", "Ед. изм.", "Класс опасности", "Объем/ед.", "Описание"])
        self.reagents_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.reagents_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.reagents_table.customContextMenuRequested.connect(self.show_reagents_context_menu)
        
        layout.addWidget(self.reagents_table)
        tab.setLayout(layout)
        return tab
    
    # Создает вкладку для управления партиями реактивов
    def createBatchesTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Управление партиями")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        add_btn = QPushButton("Добавить партию")
        add_btn.clicked.connect(self.show_add_batch_dialog)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_batches_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.batches_table = QTableWidget()
        self.batches_table.setColumnCount(6)
        self.batches_table.setHorizontalHeaderLabels(["ID", "Дата производства", "Срок годности", "Владелец", "Место хранения", "Кол-во реактивов"])
        self.batches_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.batches_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.batches_table.customContextMenuRequested.connect(self.show_batches_context_menu)
        
        layout.addWidget(self.batches_table)
        tab.setLayout(layout)
        return tab
    # Создает вкладку для просмотра реактивов в партиях
    def createBatchReagentsTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Реактивы в партиях")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_batch_reagents_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.batch_reagents_table = QTableWidget()
        self.batch_reagents_table.setColumnCount(8)
        self.batch_reagents_table.setHorizontalHeaderLabels(["ID", "Партия", "Реактив", "Количество", "Ед. изм.", "Инв. номер", "CAS номер", "Уровень доступа"])
        self.batch_reagents_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.batch_reagents_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.batch_reagents_table.customContextMenuRequested.connect(self.show_batch_reagents_context_menu)
        
        layout.addWidget(self.batch_reagents_table)
        tab.setLayout(layout)
        return tab
    # Создает вкладку с историей транзакций и фильтрами
    def createTransactionsTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        title = QLabel("История транзакций")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        filter_group = QGroupBox("Фильтры")
        filter_layout = QFormLayout()
        
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        
        filter_layout.addRow("С:", self.date_from)
        filter_layout.addRow("По:", self.date_to)
        
        filter_btn = QPushButton("Применить фильтр")
        filter_btn.clicked.connect(self.filter_transactions)
        filter_layout.addRow(filter_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_transactions_data)
        filter_layout.addRow(refresh_btn)
        
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        self.transactions_table = QTableWidget()
        self.transactions_table.setColumnCount(9)
        self.transactions_table.setHorizontalHeaderLabels(["Дата", "Тип", "Реактив", "Количество", "От кого", "Кому", "Выдал", "Получил", "Инв. номер"])
        self.transactions_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.transactions_table)
        tab.setLayout(layout)
        return tab

    # Создает вкладку для управления лабораториями
    def createLabsTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Управление лабораториями")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        add_btn = QPushButton("Добавить лабораторию")
        add_btn.clicked.connect(self.show_add_lab_dialog)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_labs_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.labs_table = QTableWidget()
        self.labs_table.setColumnCount(3)
        self.labs_table.setHorizontalHeaderLabels(["ID", "Название", "Квота хранения"])
        self.labs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.labs_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.labs_table.customContextMenuRequested.connect(self.show_labs_context_menu)
        
        layout.addWidget(self.labs_table)
        tab.setLayout(layout)
        return tab
    # Создает вкладку для управления сотрудниками лабораторий
    def createLabWorkersTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Управление работниками лабораторий")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        add_btn = QPushButton("Добавить работника")
        add_btn.clicked.connect(self.show_add_lab_worker_dialog)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_lab_workers_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.lab_workers_table = QTableWidget()
        self.lab_workers_table.setColumnCount(5)
        self.lab_workers_table.setHorizontalHeaderLabels(["ID", "ФИО", "Лаборатория", "Уровень доступа", "Личная квота"])
        self.lab_workers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.lab_workers_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lab_workers_table.customContextMenuRequested.connect(self.show_lab_workers_context_menu)
        
        layout.addWidget(self.lab_workers_table)
        tab.setLayout(layout)
        return tab

    # Создает вкладку для управления складским персоналом
    def createWarehouseWorkersTab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Управление работниками склада")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)
        
        add_btn = QPushButton("Добавить работника")
        add_btn.clicked.connect(self.show_add_warehouse_worker_dialog)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_warehouse_workers_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.warehouse_workers_table = QTableWidget()
        self.warehouse_workers_table.setColumnCount(4)
        self.warehouse_workers_table.setHorizontalHeaderLabels(["ID", "ФИО", "Должность", "Статус"])
        self.warehouse_workers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.warehouse_workers_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.warehouse_workers_table.customContextMenuRequested.connect(self.show_warehouse_workers_context_menu)
        
        layout.addWidget(self.warehouse_workers_table)
        tab.setLayout(layout)
        return tab

    # Вызывает все методы загрузки данных для обновления интерфейса
    def load_data(self):
        self.load_reagents_data()
        self.load_batches_data()
        self.load_batch_reagents_data()
        self.load_transactions_data()
        self.load_labs_data()
        self.load_lab_workers_data()
        self.load_warehouse_workers_data()
        self.load_expiring_batches()
        self.update_dashboard_stats()

    # Обновляет статистические данные на дашборде
    def update_dashboard_stats(self):
        total_reagents = self.session.query(Reagent).count()
        total_batches = self.session.query(Batch).count()
        total_batch_reagents = self.session.query(BatchReagent).count()
        total_labs = self.session.query(Laboratory).count()
        total_lab_workers = self.session.query(LabWorker).count()
        total_warehouse_workers = self.session.query(WarehouseWorker).count()
        
        self.stats_reagents.setText(f"Всего реактивов: {total_reagents}")
        self.stats_batches.setText(f"Всего партий: {total_batches}")
        self.stats_batch_reagents.setText(f"Всего реактивов в партиях: {total_batch_reagents}")
        self.stats_labs.setText(f"Всего лабораторий: {total_labs}")
        self.stats_lab_workers.setText(f"Всего работников лабораторий: {total_lab_workers}")
        self.stats_warehouse_workers.setText(f"Всего работников склада: {total_warehouse_workers}")

    # Загружает данные о реактивах в таблицу
    def load_reagents_data(self):
        reagents = self.session.query(Reagent).all()
        self.reagents_table.setRowCount(len(reagents))
        
        for row, reagent in enumerate(reagents):
            self.reagents_table.setItem(row, 0, QTableWidgetItem(str(reagent.id)))
            self.reagents_table.setItem(row, 1, QTableWidgetItem(reagent.name))
            self.reagents_table.setItem(row, 2, QTableWidgetItem(reagent.cas_number or ""))
            self.reagents_table.setItem(row, 3, QTableWidgetItem(reagent.unit.abbreviation))
            self.reagents_table.setItem(row, 4, QTableWidgetItem(reagent.toxicity_class.name))
            self.reagents_table.setItem(row, 5, QTableWidgetItem(str(reagent.volume_per_unit)))
            self.reagents_table.setItem(row, 6, QTableWidgetItem(reagent.description or ""))
    
    # Загружает данные о партиях в таблицу
    def load_batches_data(self):
        batches = self.session.query(Batch).all()
        self.batches_table.setRowCount(len(batches))
        
        for row, batch in enumerate(batches):
            self.batches_table.setItem(row, 0, QTableWidgetItem(str(batch.id)))
            self.batches_table.setItem(row, 1, QTableWidgetItem(batch.manufacturing_date.strftime("%d.%m.%Y")))
            self.batches_table.setItem(row, 2, QTableWidgetItem(batch.expiration_date.strftime("%d.%m.%Y")))
            owner = batch.owner_lab.name if batch.owner_lab else "Общий"
            self.batches_table.setItem(row, 3, QTableWidgetItem(owner))
            self.batches_table.setItem(row, 4, QTableWidgetItem(batch.storage_location or ""))
            self.batches_table.setItem(row, 5, QTableWidgetItem(str(len(batch.batch_reagents))))

    # Загружает данные о реактивах в партиях
    def load_batch_reagents_data(self):
        batch_reagents = self.session.query(BatchReagent).all()
        self.batch_reagents_table.setRowCount(len(batch_reagents))
        
        for row, batch_reagent in enumerate(batch_reagents):
            self.batch_reagents_table.setItem(row, 0, QTableWidgetItem(str(batch_reagent.id)))
            self.batch_reagents_table.setItem(row, 1, QTableWidgetItem(str(batch_reagent.batch.id)))
            self.batch_reagents_table.setItem(row, 2, QTableWidgetItem(batch_reagent.reagent.name))
            self.batch_reagents_table.setItem(row, 3, QTableWidgetItem(str(batch_reagent.amount)))
            self.batch_reagents_table.setItem(row, 4, QTableWidgetItem(batch_reagent.reagent.unit.abbreviation))
            self.batch_reagents_table.setItem(row, 5, QTableWidgetItem(batch_reagent.inventory_number))
            self.batch_reagents_table.setItem(row, 6, QTableWidgetItem(batch_reagent.reagent.cas_number or ""))
            
            access_level = batch_reagent.reagent.custom_access_level if batch_reagent.reagent.custom_access_level else batch_reagent.reagent.toxicity_class.required_access_level
            self.batch_reagents_table.setItem(row, 7, QTableWidgetItem(str(access_level)))
    
    # Загружает историю транзакций с фильтром по умолчанию
    def load_transactions_data(self):
        month_ago = QDate.currentDate().addMonths(-1)
        transactions = self.session.query(Transaction).filter(
            Transaction.date_time >= month_ago.toString("yyyy-MM-dd")
        ).all()
        
        self.transactions_table.setRowCount(len(transactions))
        
        for row, transaction in enumerate(transactions):
            self.transactions_table.setItem(row, 0, QTableWidgetItem(transaction.date_time.strftime("%d.%m.%Y %H:%M")))
            self.transactions_table.setItem(row, 1, QTableWidgetItem("Приход" if transaction.transaction_type == "in" else "Расход"))
            self.transactions_table.setItem(row, 2, QTableWidgetItem(transaction.batch_reagent.reagent.name))
            self.transactions_table.setItem(row, 3, QTableWidgetItem(str(transaction.amount)))
            
            from_lab = transaction.from_lab.name if transaction.from_lab else "Склад"
            to_lab = transaction.to_lab.name if transaction.to_lab else "Склад"
            
            self.transactions_table.setItem(row, 4, QTableWidgetItem(from_lab))
            self.transactions_table.setItem(row, 5, QTableWidgetItem(to_lab))
            self.transactions_table.setItem(row, 6, QTableWidgetItem(transaction.issuer.name))
            
            receiver = transaction.receiver.name if transaction.receiver else ""
            self.transactions_table.setItem(row, 7, QTableWidgetItem(receiver))
            self.transactions_table.setItem(row, 8, QTableWidgetItem(transaction.batch_reagent.inventory_number))
    
    # Загружает данные о лабораториях
    def load_labs_data(self):
        labs = self.session.query(Laboratory).all()
        self.labs_table.setRowCount(len(labs))
        
        for row, lab in enumerate(labs):
            self.labs_table.setItem(row, 0, QTableWidgetItem(str(lab.id)))
            self.labs_table.setItem(row, 1, QTableWidgetItem(lab.name))
            self.labs_table.setItem(row, 2, QTableWidgetItem(str(lab.storage_quota)))
    
    # Загружает данные о сотрудниках лабораторий
    def load_lab_workers_data(self):
        lab_workers = self.session.query(LabWorker).all()
        self.lab_workers_table.setRowCount(len(lab_workers))
        
        for row, worker in enumerate(lab_workers):
            self.lab_workers_table.setItem(row, 0, QTableWidgetItem(str(worker.id)))
            self.lab_workers_table.setItem(row, 1, QTableWidgetItem(worker.name))
            
            lab = worker.laboratory.name if worker.laboratory else "Не назначена"
            self.lab_workers_table.setItem(row, 2, QTableWidgetItem(lab))
            
            self.lab_workers_table.setItem(row, 3, QTableWidgetItem(worker.access_level.name))
            self.lab_workers_table.setItem(row, 4, QTableWidgetItem(str(worker.personal_quota)))
    
    # Загружает данные о складском персонале
    def load_warehouse_workers_data(self):
        warehouse_workers = self.session.query(WarehouseWorker).all()
        self.warehouse_workers_table.setRowCount(len(warehouse_workers))
        
        for row, worker in enumerate(warehouse_workers):
            self.warehouse_workers_table.setItem(row, 0, QTableWidgetItem(str(worker.id)))
            self.warehouse_workers_table.setItem(row, 1, QTableWidgetItem(worker.name))
            self.warehouse_workers_table.setItem(row, 2, QTableWidgetItem(worker.position.name))
            
            status = "Активен" if worker.is_active else "Неактивен"
            self.warehouse_workers_table.setItem(row, 3, QTableWidgetItem(status))
    
    # Загружает партии с истекающим сроком годности
    def load_expiring_batches(self):
        month_later = QDate.currentDate().addMonths(1)
        expiring_batches = self.session.query(Batch).filter(
            Batch.expiration_date <= month_later.toString("yyyy-MM-dd")
        ).all()
        
        expiring_reagents = []
        for batch in expiring_batches:
            for batch_reagent in batch.batch_reagents:
                if batch_reagent.amount > 0:
                    expiring_reagents.append((batch_reagent, batch))
        
        self.expiring_table.setRowCount(len(expiring_reagents))
        
        for row, (batch_reagent, batch) in enumerate(expiring_reagents):
            self.expiring_table.setItem(row, 0, QTableWidgetItem(batch_reagent.reagent.name))
            self.expiring_table.setItem(row, 1, QTableWidgetItem(str(batch.id)))
            self.expiring_table.setItem(row, 2, QTableWidgetItem(batch.expiration_date.strftime("%d.%m.%Y")))
            self.expiring_table.setItem(row, 3, QTableWidgetItem(str(batch_reagent.amount)))
            self.expiring_table.setItem(row, 4, QTableWidgetItem(batch_reagent.inventory_number))

    # Применяет фильтры к таблице транзакций по датам
    def filter_transactions(self):
        date_from = self.date_from.date().toString("yyyy-MM-dd")
        date_to = self.date_to.date().addDays(1).toString("yyyy-MM-dd")
        
        transactions = self.session.query(Transaction).filter(
            Transaction.date_time >= date_from,
            Transaction.date_time < date_to
        ).all()
        
        self.transactions_table.setRowCount(len(transactions))
        
        for row, transaction in enumerate(transactions):
            self.transactions_table.setItem(row, 0, QTableWidgetItem(transaction.date_time.strftime("%d.%m.%Y %H:%M")))
            self.transactions_table.setItem(row, 1, QTableWidgetItem("Приход" if transaction.transaction_type == "in" else "Расход"))
            self.transactions_table.setItem(row, 2, QTableWidgetItem(transaction.batch_reagent.reagent.name))
            self.transactions_table.setItem(row, 3, QTableWidgetItem(str(transaction.amount)))
            
            from_lab = transaction.from_lab.name if transaction.from_lab else "Склад"
            to_lab = transaction.to_lab.name if transaction.to_lab else "Склад"
            
            self.transactions_table.setItem(row, 4, QTableWidgetItem(from_lab))
            self.transactions_table.setItem(row, 5, QTableWidgetItem(to_lab))
            self.transactions_table.setItem(row, 6, QTableWidgetItem(transaction.issuer.name))
            
            receiver = transaction.receiver.name if transaction.receiver else ""
            self.transactions_table.setItem(row, 7, QTableWidgetItem(receiver))
            self.transactions_table.setItem(row, 8, QTableWidgetItem(transaction.batch_reagent.inventory_number))
    
    # Открывает диалог добавления нового реактива
    def show_add_reagent_dialog(self):
        dialog = AddReagentDialog(self.session, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_reagents_data()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Реактив успешно добавлен")
    
    # Открывает диалог добавления лаборатории
    def show_add_lab_dialog(self):
        dialog = AddLaboratoryDialog(self.session, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_labs_data()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Лаборатория успешно добавлена")
    # Открывает диалог добавления сотрудника лаборатории
    def show_add_lab_worker_dialog(self):
        dialog = AddLabWorkerDialog(self.session, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_lab_workers_data()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Работник лаборатории успешно добавлен")
    # Открывает диалог добавления складского работника
    def show_add_warehouse_worker_dialog(self):
        dialog = AddWarehouseWorkerDialog(self.session, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_warehouse_workers_data()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Работник склада успешно добавлен")
    
    # Открывает диалог добавления партии
    def show_add_batch_dialog(self):
        dialog = AddBatchDialog(self.session, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_batches_data()
            self.load_batch_reagents_data()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Партия успешно добавлена")
    
    # Открывает диалог регистрации приема/выдачи
    def show_transaction_dialog(self, transaction_type):
        dialog = TransactionDialog(self.session, transaction_type, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_batch_reagents_data()
            self.load_transactions_data()
            self.load_expiring_batches()
            self.update_dashboard_stats()
            QMessageBox.information(self, "Успех", "Транзакция успешно выполнена")
    
    # Открывает диалог генерации QR-кода
    def show_qr_generator(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Генератор QR-кодов")
        dialog.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        
        label = QLabel("Выберите реактив для генерации QR-кода:")
        layout.addWidget(label)
        
        batch_reagent_combo = QComboBox()
        batch_reagents = self.session.query(BatchReagent).all()
        for br in batch_reagents:
            batch_reagent_combo.addItem(f"{br.reagent.name} (Партия: {br.batch.id}, Инв. №: {br.inventory_number})", br.inventory_number)
        
        layout.addWidget(batch_reagent_combo)
        
        generate_btn = QPushButton("Сгенерировать QR-код")
        generate_btn.clicked.connect(lambda: self.generate_qr_code(batch_reagent_combo.currentData()))
        layout.addWidget(generate_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    # Генерирует QR-код для выбранного инвентарного номера
    def generate_qr_code(self, inventory_number):
        if inventory_number:
            dialog = QRCodeDialog(inventory_number, self)
            dialog.exec_()
        else:
            QMessageBox.warning(self, "Ошибка", "Не выбран реактив для генерации QR-кода")
    
    # Показывает контекстное меню для таблицы реактивов
    def show_reagents_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_reagent)
        menu.addAction(delete_action)
        menu.exec_(self.reagents_table.viewport().mapToGlobal(position))
    
    # Показывает контекстное меню для таблицы партий
    def show_batches_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_batch)
        menu.addAction(delete_action)
        menu.exec_(self.batches_table.viewport().mapToGlobal(position))
    
    # Показывает контекстное меню для таблицы реактивов в партиях
    def show_batch_reagents_context_menu(self, position):
        menu = QMenu()
        qr_action = QAction("Сгенерировать QR-код", self)
        qr_action.triggered.connect(self.generate_selected_batch_reagent_qr)
        menu.addAction(qr_action)
        menu.exec_(self.batch_reagents_table.viewport().mapToGlobal(position))
    
    # Показывает контекстное меню для таблицы сотрудников лабораторий
    def show_lab_workers_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_lab_worker)
        menu.addAction(delete_action)
        menu.exec_(self.lab_workers_table.viewport().mapToGlobal(position))
    
    # Показывает контекстное меню для таблицы складских работников
    def show_warehouse_workers_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_warehouse_worker)
        menu.addAction(delete_action)
        menu.exec_(self.warehouse_workers_table.viewport().mapToGlobal(position))

    # Показывает контекстное меню для таблицы лабораторий
    def show_labs_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_lab)
        menu.addAction(delete_action)
        menu.exec_(self.labs_table.viewport().mapToGlobal(position))
    
    # Генерирует QR-код для выбранного элемента таблицы
    def generate_selected_batch_reagent_qr(self):
        selected_row = self.batch_reagents_table.currentRow()
        if selected_row >= 0:
            inventory_number = self.batch_reagents_table.item(selected_row, 5).text()
            self.generate_qr_code(inventory_number)
    
    # 	Удаляет выбранный реактив после подтверждения
    def delete_selected_reagent(self):
        selected_row = self.reagents_table.currentRow()
        if selected_row >= 0:
            reagent_id = int(self.reagents_table.item(selected_row, 0).text())
            reagent = self.session.query(Reagent).get(reagent_id)
            
            reply = QMessageBox.question(self, "Подтверждение", 
                                    f"Вы уверены, что хотите удалить реактив '{reagent.name}'?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    self.session.delete(reagent)
                    self.session.commit()
                    self.load_reagents_data()
                    self.update_dashboard_stats()
                    QMessageBox.information(self, "Успех", "Реактив успешно удален")
                except Exception as e:
                    self.session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить реактив: {str(e)}")
    
    # Удаляет выбранную партию после подтверждения
    def delete_selected_batch(self):
        selected_row = self.batches_table.currentRow()
        if selected_row >= 0:
            batch_id = int(self.batches_table.item(selected_row, 0).text())
            batch = self.session.query(Batch).get(batch_id)
            
            reply = QMessageBox.question(self, "Подтверждение", 
                                    f"Вы уверены, что хотите удалить партию #{batch_id}?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    self.session.delete(batch)
                    self.session.commit()
                    self.load_batches_data()
                    self.load_batch_reagents_data()
                    self.load_expiring_batches()
                    self.update_dashboard_stats()
                    QMessageBox.information(self, "Успех", "Партия успешно удалена")
                except Exception as e:
                    self.session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить партию: {str(e)}")
    
    # Удаляет выбранную лабораторию после подтверждения
    def delete_selected_lab(self):
        selected_row = self.labs_table.currentRow()
        if selected_row >= 0:
            lab_id = int(self.labs_table.item(selected_row, 0).text())
            lab = self.session.query(Laboratory).get(lab_id)
            
            reply = QMessageBox.question(self, "Подтверждение", 
                                    f"Вы уверены, что хотите удалить лабораторию '{lab.name}'?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    self.session.delete(lab)
                    self.session.commit()
                    self.load_labs_data()
                    self.load_lab_workers_data()
                    self.load_batches_data()
                    self.update_dashboard_stats()
                    QMessageBox.information(self, "Успех", "Лаборатория успешно удалена")
                except Exception as e:
                    self.session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить лабораторию: {str(e)}")
    
    # Удаляет выбранного сотрудника лаборатории после подтверждения
    def delete_selected_lab_worker(self):
        selected_row = self.lab_workers_table.currentRow()
        if selected_row >= 0:
            worker_id = int(self.lab_workers_table.item(selected_row, 0).text())
            worker = self.session.query(LabWorker).get(worker_id)
            
            reply = QMessageBox.question(self, "Подтверждение", 
                                    f"Вы уверены, что хотите удалить работника '{worker.name}'?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    self.session.delete(worker)
                    self.session.commit()
                    self.load_lab_workers_data()
                    self.update_dashboard_stats()
                    QMessageBox.information(self, "Успех", "Работник лаборатории успешно удален")
                except Exception as e:
                    self.session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить работника: {str(e)}")
    
    # Удаляет выбранного складского работника после подтверждения
    def delete_selected_warehouse_worker(self):
        selected_row = self.warehouse_workers_table.currentRow()
        if selected_row >= 0:
            worker_id = int(self.warehouse_workers_table.item(selected_row, 0).text())
            worker = self.session.query(WarehouseWorker).get(worker_id)
            
            reply = QMessageBox.question(self, "Подтверждение", 
                                    f"Вы уверены, что хотите удалить работника '{worker.name}'?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                try:
                    self.session.delete(worker)
                    self.session.commit()
                    self.load_warehouse_workers_data()
                    self.update_dashboard_stats()
                    QMessageBox.information(self, "Успех", "Работник склада успешно удален")
                except Exception as e:
                    self.session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить работника: {str(e)}")
    
    # Обрабатывает закрытие окна, закрывает сессию БД
    def closeEvent(self, event):
        self.session.close()
        event.accept()

# Главная функция запуска приложения, создает QApplication, настраивает тему и стили, запускает главное окно
def main():
    app = QApplication(sys.argv)

    # Создаем менеджер настроек и применяем тему
    settings_manager = SettingsManager()
    ThemeManager.apply_theme(app, settings_manager)

    try:
        with open('shield_style.qss', 'r', encoding='utf-8') as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("Файл стилей не найден. Приложение запущено без стилей.")
    except Exception as e:
        print(f"Ошибка при загрузке стилей: {e}")

    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()