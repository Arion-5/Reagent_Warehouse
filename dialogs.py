from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox,
                            QSpinBox, QPushButton, QFormLayout, QTextEdit,
                            QCheckBox, QMessageBox, QGroupBox, QTableWidget, QHeaderView)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from models import Session, Unit, ToxicityClass, AccessLevel, Laboratory, LabWorker, WarehouseWorker, WarehousePosition, Reagent, Batch, Transaction, BatchReagent

# Диалог для добавления нового реактива в справочник
class AddReagentDialog(QDialog):

    # Инициализирует диалог добавления реактива, устанавливает параметры окна
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.session = session
        self.setWindowTitle("Добавить реактив")
        self.setModal(True)
        self.setFixedSize(500, 400)
        self.initUI()

    # Создает интерфейс с полями для ввода данных реактива (CAS, название, описание и т.д.)
    def initUI(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Данные реактива")
        form_layout = QFormLayout()
        
        self.cas_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        
        self.unit_combo = QComboBox()
        units = self.session.query(Unit).all()
        for unit in units:
            self.unit_combo.addItem(unit.name, unit.id)
        
        self.toxicity_combo = QComboBox()
        toxicities = self.session.query(ToxicityClass).all()
        for toxicity in toxicities:
            self.toxicity_combo.addItem(toxicity.name, toxicity.id)
        
        self.volume_spin = QDoubleSpinBox()
        self.volume_spin.setRange(0.01, 1000.0)
        self.volume_spin.setDecimals(3)
        self.volume_spin.setValue(1.0)
        
        form_layout.addRow("CAS номер:", self.cas_edit)
        form_layout.addRow("Название:", self.name_edit)
        form_layout.addRow("Описание:", self.description_edit)
        form_layout.addRow("Единица измерения:", self.unit_combo)
        form_layout.addRow("Класс опасности:", self.toxicity_combo)
        form_layout.addRow("Объем на единицу:", self.volume_spin)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_reagent)
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    # Сохраняет введенные данные в базу данных с валидацией обязательных полей
    def save_reagent(self):
        name = self.name_edit.text().strip()
        description = self.description_edit.toPlainText().strip()
        unit_id = self.unit_combo.currentData()
        toxicity_id = self.toxicity_combo.currentData()
        volume = self.volume_spin.value()
        cas_number = self.cas_edit.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название реактива не может быть пустым")
            return
        
        try:
            reagent = Reagent(
                name=name,
                description=description if description else None,
                cas_number=cas_number if cas_number else None,
                unit_id=unit_id,
                toxicity_class_id=toxicity_id,
                volume_per_unit=volume
            )
            self.session.add(reagent)
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить реактив: {str(e)}")

# Диалог для добавления новой лаборатории
class AddLaboratoryDialog(QDialog):

    # Инициализирует диалог добавления лаборатории
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.session = session
        self.setWindowTitle("Добавить лабораторию")
        self.setModal(True)
        self.setFixedSize(400, 200)
        self.initUI()

    # Создает форму с полями для названия лаборатории и квоты хранения
    def initUI(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Данные лаборатории")
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.quota_spin = QDoubleSpinBox()
        self.quota_spin.setRange(0, 100000)
        self.quota_spin.setValue(1000)
        
        form_layout.addRow("Название:", self.name_edit)
        form_layout.addRow("Квота хранения:", self.quota_spin)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_laboratory)
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)

    # Сохраняет данные лаборатории в базу данных
    def save_laboratory(self):
        name = self.name_edit.text().strip()
        quota = self.quota_spin.value()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название лаборатории не может быть пустым")
            return
        
        try:
            laboratory = Laboratory(name=name, storage_quota=quota)
            self.session.add(laboratory)
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить лабораторию: {str(e)}")

# Диалог для добавления сотрудника лаборатории
class AddLabWorkerDialog(QDialog):

    # Инициализирует диалог добавления сотрудника лаборатории
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.session = session
        self.setWindowTitle("Добавить работника лаборатории")
        self.setModal(True)
        self.setFixedSize(500, 300)
        self.initUI()

    # Создает форму с полями для ФИО, выбора лаборатории, уровня доступа и личной квоты
    def initUI(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Данные работника лаборатории")
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        
        self.lab_combo = QComboBox()
        self.lab_combo.addItem("Не назначена", None)
        labs = self.session.query(Laboratory).all()
        for lab in labs:
            self.lab_combo.addItem(lab.name, lab.id)
        
        self.access_combo = QComboBox()
        access_levels = self.session.query(AccessLevel).all()
        for access in access_levels:
            self.access_combo.addItem(access.name, access.id)
        
        self.quota_spin = QDoubleSpinBox()
        self.quota_spin.setRange(0, 10000)
        self.quota_spin.setValue(100)
        
        form_layout.addRow("ФИО:", self.name_edit)
        form_layout.addRow("Лаборатория:", self.lab_combo)
        form_layout.addRow("Уровень доступа:", self.access_combo)
        form_layout.addRow("Личная квота:", self.quota_spin)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_lab_worker)
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    # Сохраняет данные сотрудника лаборатории в базу данных
    def save_lab_worker(self):
        name = self.name_edit.text().strip()
        lab_id = self.lab_combo.currentData()
        access_id = self.access_combo.currentData()
        quota = self.quota_spin.value()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "ФИО работника не может быть пустым")
            return
        
        try:
            lab_worker = LabWorker(
                name=name,
                laboratory_id=lab_id,
                access_level_id=access_id,
                personal_quota=quota
            )
            self.session.add(lab_worker)
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить работника: {str(e)}")

# Диалог для добавления сотрудника склада
class AddWarehouseWorkerDialog(QDialog):
    # Инициализирует диалог добавления сотрудника склада
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.session = session
        self.setWindowTitle("Добавить работника склада")
        self.setModal(True)
        self.setFixedSize(500, 250)
        self.initUI()
    # Создает форму с полями для ФИО и выбора должности
    def initUI(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Данные работника склада")
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        
        self.position_combo = QComboBox()
        positions = self.session.query(WarehousePosition).all()
        for position in positions:
            self.position_combo.addItem(f"{position.name} (Уровень доступа: {position.access_level})", position.id)
        
        form_layout.addRow("ФИО:", self.name_edit)
        form_layout.addRow("Должность:", self.position_combo)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_warehouse_worker)
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    # Сохраняет данные сотрудника склада в базу данных
    def save_warehouse_worker(self):
        name = self.name_edit.text().strip()
        position_id = self.position_combo.currentData()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "ФИО работника не может быть пустым")
            return
        
        try:
            warehouse_worker = WarehouseWorker(
                name=name,
                position_id=position_id
            )
            self.session.add(warehouse_worker)
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить работника: {str(e)}")

# Диалог для регистрации операций приема/выдачи реактивов
class TransactionDialog(QDialog):
    # Инициализирует диалог для операций приема/выдачи реактивов
    def __init__(self, session, transaction_type, parent=None):
        super().__init__(parent)
        self.session = session
        self.transaction_type = transaction_type
        self.setWindowTitle("Прием" if transaction_type == 'in' else "Выдача")
        self.setModal(True)
        self.setFixedSize(500, 400)
        self.initUI()

    # Создает интерфейс для регистрации транзакций с учетом типа операции
    def initUI(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Данные транзакции")
        form_layout = QFormLayout()
        
        self.batch_reagent_combo = QComboBox()
        self.update_batch_reagents()
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.001, 10000)
        self.amount_spin.setDecimals(3)
        self.amount_spin.setValue(1.0)
        
        if self.transaction_type == 'out':
            self.from_lab_combo = QComboBox()
            self.from_lab_combo.addItem("Со склада", None)
            labs = self.session.query(Laboratory).all()
            for lab in labs:
                self.from_lab_combo.addItem(lab.name, lab.id)
            
            self.to_lab_combo = QComboBox()
            labs = self.session.query(Laboratory).all()
            for lab in labs:
                self.to_lab_combo.addItem(lab.name, lab.id)
            
            form_layout.addRow("От кого:", self.from_lab_combo)
            form_layout.addRow("Кому:", self.to_lab_combo)
        else:
            self.from_lab_combo = QComboBox()
            labs = self.session.query(Laboratory).all()
            for lab in labs:
                self.from_lab_combo.addItem(lab.name, lab.id)
            
            self.to_lab_combo = QComboBox()
            self.to_lab_combo.addItem("На склад", None)
            
            self.from_lab_combo.currentIndexChanged.connect(self.update_batches_for_in)
            
            form_layout.addRow("От кого:", self.from_lab_combo)
            form_layout.addRow("Кому:", self.to_lab_combo)
        
        # Работники склада для выдачи
        self.issuer_combo = QComboBox()
        warehouse_workers = self.session.query(WarehouseWorker).filter(WarehouseWorker.is_active == True).all()
        for worker in warehouse_workers:
            self.issuer_combo.addItem(f"{worker.name} ({worker.position.name})", worker.id)
        
        # Работники лабораторий для получения
        self.receiver_combo = QComboBox()
        lab_workers = self.session.query(LabWorker).all()
        for worker in lab_workers:
            lab_name = worker.laboratory.name if worker.laboratory else "Не назначена"
            self.receiver_combo.addItem(f"{worker.name} ({lab_name})", worker.id)
        
        form_layout.addRow("Реагент:", self.batch_reagent_combo)
        form_layout.addRow("Количество:", self.amount_spin)
        form_layout.addRow("Выдал:", self.issuer_combo)
        form_layout.addRow("Получил:", self.receiver_combo)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_transaction)
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        if self.transaction_type == 'in':
            self.update_batches_for_in(0)
    
    # Обновляет список доступных партий реактивов в комбобоксе
    def update_batch_reagents(self):
        self.batch_reagent_combo.clear()
        if self.transaction_type == 'out':
            batch_reagents = self.session.query(BatchReagent).filter(BatchReagent.amount > 0).all()
        else:
            batch_reagents = self.session.query(BatchReagent).all()
            
        for br in batch_reagents:
            text = f"{br.reagent.name} (Инв. №: {br.inventory_number}, Остаток: {br.amount})"
            self.batch_reagent_combo.addItem(text, br.id)
    # Обновляет список партий для операции приема на склад
    def update_batches_for_in(self, index):
        lab_id = self.from_lab_combo.currentData()
        self.batch_reagent_combo.clear()
        
        if lab_id is None:
            batch_reagents = self.session.query(BatchReagent).all()
        else:
            batch_reagents = self.session.query(BatchReagent).join(Batch).filter(
                (Batch.owner_lab_id == lab_id) | (Batch.owner_lab_id.is_(None))
            ).all()
        
        for br in batch_reagents:
            text = f"{br.reagent.name} (Инв. №: {br.inventory_number}, Остаток: {br.amount})"
            self.batch_reagent_combo.addItem(text, br.id)
    # Сохраняет транзакцию с проверкой уровня доступа и доступного количества
    def save_transaction(self):
        batch_reagent_id = self.batch_reagent_combo.currentData()
        amount = self.amount_spin.value()
        from_lab_id = self.from_lab_combo.currentData()
        to_lab_id = self.to_lab_combo.currentData()
        issuer_id = self.issuer_combo.currentData()
        receiver_id = self.receiver_combo.currentData()
        
        batch_reagent = self.session.query(BatchReagent).get(batch_reagent_id)
        
        if not batch_reagent:
            QMessageBox.warning(self, "Ошибка", "Не выбран реагент")
            return
        
        lab_worker = self.session.query(LabWorker).get(receiver_id)
        reagent = batch_reagent.reagent
        
        # Определяем требуемый уровень доступа
        required_access = reagent.custom_access_level if reagent.custom_access_level else reagent.toxicity_class.required_access_level
        
        if lab_worker.access_level.level < required_access:
            QMessageBox.warning(self, "Ошибка",
                            f"У сотрудника недостаточный уровень доступа. Требуется уровень {required_access} или выше")
            return
        
        if self.transaction_type == 'out' and amount > batch_reagent.amount:
            QMessageBox.warning(self, "Ошибка", f"Недостаточно реактива в партии. Доступно: {batch_reagent.amount}")
            return
        
        try:
            # Создаем транзакцию
            transaction = Transaction(
                batch_reagent_id=batch_reagent_id,
                amount=amount,
                transaction_type=self.transaction_type,
                from_lab_id=from_lab_id,
                to_lab_id=to_lab_id,
                issued_by_worker_id=issuer_id,
                received_by_worker_id=receiver_id
            )
            
            # Обновляем количество в партии
            if self.transaction_type == 'out':
                batch_reagent.amount -= amount
            else:
                batch_reagent.amount += amount
            
            self.session.add(transaction)
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить транзакцию: {str(e)}")