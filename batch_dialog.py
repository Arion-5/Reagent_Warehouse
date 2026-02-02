# Импорт необходимых виджетов и компонентов PyQt5
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox,
                            QPushButton, QFormLayout, QTableWidget, QTableWidgetItem,
                            QMessageBox, QGroupBox, QHeaderView, QSpinBox, QTextEdit)
from PyQt5.QtCore import Qt, QDate  # Константы и классы для работы с датами
from PyQt5.QtGui import QFont  # Работа со шрифтами
# Импорт моделей базы данных и других необходимых классов
from models import Session, Reagent, Laboratory, Batch, BatchReagent, Unit, ToxicityClass, AccessLevel
import random  # Для генерации случайных инвентарных номеров

class AddBatchDialog(QDialog):
    """
    Диалоговое окно для добавления новой партии реактивов
    Позволяет указать данные партии и добавить в нее реактивы
    """
    
    def __init__(self, session, parent=None):
        """Инициализация диалогового окна"""
        super().__init__(parent)  # Вызов конструктора родительского класса QDialog
        self.session = session  # Сессия базы данных SQLAlchemy
        self.setWindowTitle("Добавить партию")  # Установка заголовка окна
        self.setModal(True)  # Окно будет модальным (блокирует родительское окно)
        self.setFixedSize(900, 700)  # Фиксированный размер окна
        self.reagent_rows = []  # Список для хранения данных о строках реактивов
        self.initUI()  # Инициализация пользовательского интерфейса
        
    def initUI(self):
        """Инициализация пользовательского интерфейса диалогового окна"""
        layout = QVBoxLayout()  # Создание вертикального компоновщика
        
        # Блок 1: Основные данные партии
        main_group = QGroupBox("Данные партии")  # Группа для основных данных
        main_layout = QFormLayout()  # Форма для размещения полей
        
        # Выбор лаборатории-владельца
        self.lab_combo = QComboBox()
        self.lab_combo.addItem("Общая партия", None)  # Опция для партии без владельца
        labs = self.session.query(Laboratory).all()  # Получение всех лабораторий из БД
        for lab in labs:
            self.lab_combo.addItem(lab.name, lab.id)  # Добавление лабораторий в комбобокс
        
        # Поле для даты производства
        self.manufacturing_date = QDateEdit()
        self.manufacturing_date.setDate(QDate.currentDate().addMonths(-6))  # По умолчанию 6 месяцев назад
        self.manufacturing_date.setCalendarPopup(True)  # Всплывающий календарь
        
        # Поле для срока годности
        self.expiration_date = QDateEdit()
        self.expiration_date.setDate(QDate.currentDate().addYears(1))  # По умолчанию через год
        self.expiration_date.setCalendarPopup(True)  # Всплывающий календарь
        
        # Поле для места хранения
        self.location_edit = QLineEdit()
        
        # Добавление полей в форму
        main_layout.addRow("Владелец:", self.lab_combo)
        main_layout.addRow("Дата производства:", self.manufacturing_date)
        main_layout.addRow("Срок годности:", self.expiration_date)
        main_layout.addRow("Место хранения:", self.location_edit)
        
        main_group.setLayout(main_layout)  # Установка компоновки для группы
        layout.addWidget(main_group)  # Добавление группы в основной компоновщик
        
        # Блок 2: Реактивы в партии
        reagents_group = QGroupBox("Реактивы в партии")
        reagents_layout = QVBoxLayout()
        
        # Таблица для добавления реактивов
        self.reagents_table = QTableWidget()
        self.reagents_table.setColumnCount(7)  # 7 колонок
        # Установка заголовков колонок
        self.reagents_table.setHorizontalHeaderLabels(["Реактив", "Количество", "Ед. изм.", "Класс опасности", "CAS номер", "Уровень доступа", "Действия"])
        self.reagents_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)  # Растягивание колонок
        
        # Кнопки для управления таблицей
        table_buttons = QHBoxLayout()
        add_row_btn = QPushButton("Добавить реактив")
        add_row_btn.clicked.connect(self.add_reagent_row)  # Привязка к методу добавления строки
        remove_row_btn = QPushButton("Удалить реактив")
        remove_row_btn.clicked.connect(self.remove_reagent_row)  # Привязка к методу удаления строки
        
        table_buttons.addWidget(add_row_btn)
        table_buttons.addWidget(remove_row_btn)
        
        reagents_layout.addWidget(self.reagents_table)
        reagents_layout.addLayout(table_buttons)
        reagents_group.setLayout(reagents_layout)
        layout.addWidget(reagents_group)
        
        # Блок 3: Кнопки сохранения и отмены
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить")
        self.save_button.clicked.connect(self.save_batch)  # Привязка к методу сохранения
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)  # Закрытие диалога без сохранения
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)  # Установка компоновки для диалогового окна
        
        self.add_reagent_row()  # Добавление первой строки для реактива
    
    def add_reagent_row(self):
        """Добавление новой строки в таблицу реактивов"""
        row = self.reagents_table.rowCount()  # Определение номера новой строки
        self.reagents_table.insertRow(row)  # Вставка новой строки в таблицу
        
        # Создание комбобокса для выбора реактива
        reagent_combo = QComboBox()
        reagent_combo.setEditable(True)  # Разрешение ввода нового значения
        reagent_combo.addItem("-- Выберите или введите новый --", None)
        
        # Заполнение существующими реактивами из БД
        reagents = self.session.query(Reagent).all()
        for reagent in reagents:
            reagent_combo.addItem(reagent.name, reagent.id)
        
        # Привязка сигнала изменения выбора реактива
        reagent_combo.currentIndexChanged.connect(lambda idx, r=row: self.on_reagent_changed(r, idx))
        
        # Спинбокс для количества
        amount_spin = QSpinBox()
        amount_spin.setRange(1, 1000)  # Диапазон от 1 до 1000
        amount_spin.setValue(1)  # Значение по умолчанию
        
        # Комбобокс для единиц измерения
        unit_combo = QComboBox()
        units = self.session.query(Unit).all()
        for unit in units:
            unit_combo.addItem(unit.name, unit.id)
        
        # Комбобокс для класса опасности
        toxicity_combo = QComboBox()
        toxicities = self.session.query(ToxicityClass).all()
        for toxicity in toxicities:
            toxicity_combo.addItem(toxicity.name, toxicity.id)
        
        # Поле для CAS номера
        cas_edit = QLineEdit()
        
        # Комбобокс для уровня доступа
        access_combo = QComboBox()
        access_levels = self.session.query(AccessLevel).all()
        for access in access_levels:
            access_combo.addItem(access.name, access.id)
        
        # Сохранение ссылок на виджеты строки
        reagent_data = {
            'reagent_combo': reagent_combo,
            'amount_spin': amount_spin,
            'unit_combo': unit_combo,
            'toxicity_combo': toxicity_combo,
            'cas_edit': cas_edit,
            'access_combo': access_combo
        }
        self.reagent_rows.append(reagent_data)  # Добавление в список строк
        
        # Размещение виджетов в ячейках таблицы
        self.reagents_table.setCellWidget(row, 0, reagent_combo)
        self.reagents_table.setCellWidget(row, 1, amount_spin)
        self.reagents_table.setCellWidget(row, 2, unit_combo)
        self.reagents_table.setCellWidget(row, 3, toxicity_combo)
        self.reagents_table.setCellWidget(row, 4, cas_edit)
        self.reagents_table.setCellWidget(row, 5, access_combo)
        
        # Кнопка для просмотра инвентарных номеров
        view_numbers_btn = QPushButton("Просмотреть номера")
        view_numbers_btn.clicked.connect(lambda: self.view_inventory_numbers(row))
        self.reagents_table.setCellWidget(row, 6, view_numbers_btn)
    
    def remove_reagent_row(self):
        """Удаление выбранной строки с реактивом из таблицы"""
        current_row = self.reagents_table.currentRow()  # Получение текущей выбранной строки
        # Проверка, что строка выбрана и в таблице остается хотя бы одна строка
        if current_row >= 0 and self.reagents_table.rowCount() > 1:
            self.reagents_table.removeRow(current_row)  # Удаление строки из таблицы
            self.reagent_rows.pop(current_row)  # Удаление данных строки из списка
    
    def on_reagent_changed(self, row, index):
        """Обработка изменения выбранного реактива в строке"""
        reagent_combo = self.reagent_rows[row]['reagent_combo']
        reagent_id = reagent_combo.currentData()  # Получение ID выбранного реактива
        
        if reagent_id:
            # Если выбран существующий реактив
            reagent = self.session.query(Reagent).get(reagent_id)
            # Автозаполнение полей данными из БД
            self.reagent_rows[row]['cas_edit'].setText(reagent.cas_number or "")
            self.reagent_rows[row]['unit_combo'].setCurrentIndex(
                self.reagent_rows[row]['unit_combo'].findData(reagent.unit_id))
            self.reagent_rows[row]['toxicity_combo'].setCurrentIndex(
                self.reagent_rows[row]['toxicity_combo'].findData(reagent.toxicity_class_id))
            
            # Установка уровня доступа на основе класса опасности
            if reagent.toxicity_class:
                access_level = reagent.toxicity_class.required_access_level
                self.reagent_rows[row]['access_combo'].setCurrentIndex(
                    self.reagent_rows[row]['access_combo'].findData(access_level))
            
            # Блокировка полей для редактирования (данные берутся из БД)
            self.reagent_rows[row]['cas_edit'].setEnabled(False)
            self.reagent_rows[row]['unit_combo'].setEnabled(False)
            self.reagent_rows[row]['toxicity_combo'].setEnabled(False)
            self.reagent_rows[row]['access_combo'].setEnabled(False)
        else:
            # Если выбран вариант "ввести новый" или вводится новый реактив
            # Разблокировка полей для ручного ввода
            self.reagent_rows[row]['cas_edit'].setEnabled(True)
            self.reagent_rows[row]['unit_combo'].setEnabled(True)
            self.reagent_rows[row]['toxicity_combo'].setEnabled(True)
            self.reagent_rows[row]['access_combo'].setEnabled(True)
    
    def generate_inventory_number(self):
        """Генерация уникального инвентарного номера"""
        while True:
            # Генерация 6-значного шестнадцатеричного числа
            number = ''.join(random.choice('0123456789ABCDEF') for _ in range(6))
            # Проверка уникальности номера в БД
            existing = self.session.query(BatchReagent).filter_by(inventory_number=number).first()
            if not existing:
                return number  # Возврат уникального номера
    
    def view_inventory_numbers(self, row):
        """Отображение генерируемых инвентарных номеров для реактива"""
        reagent_data = self.reagent_rows[row]
        reagent_name = reagent_data['reagent_combo'].currentText()
        amount = reagent_data['amount_spin'].value()
        
        # Генерация списка инвентарных номеров
        numbers = [self.generate_inventory_number() for _ in range(amount)]
        
        # Создание диалогового окна для отображения номеров
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Инвентарные номера для {reagent_name}")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        label = QLabel(f"Будут созданы следующие инвентарные номера для {reagent_name}:")
        layout.addWidget(label)
        
        # Текстовое поле для отображения номеров
        numbers_text = QTextEdit()
        numbers_text.setPlainText("\n".join(numbers))
        numbers_text.setReadOnly(True)
        layout.addWidget(numbers_text)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()  # Отображение диалога
    
    def save_batch(self):
        """Сохранение партии и связанных реактивов в базу данных"""
        # Проверка дат
        if self.expiration_date.date() <= self.manufacturing_date.date():
            QMessageBox.warning(self, "Ошибка", "Срок годности не может быть раньше даты производства")
            return
        
        try:
            # Создание объекта партии
            batch = Batch(
                owner_lab_id=self.lab_combo.currentData(),
                manufacturing_date=self.manufacturing_date.date().toPyDate(),
                expiration_date=self.expiration_date.date().toPyDate(),
                storage_location=self.location_edit.text().strip() or None
            )
            self.session.add(batch)
            self.session.flush()  # Получение ID партии
            
            # Обработка каждого реактива в таблице
            for i, reagent_data in enumerate(self.reagent_rows):
                amount = reagent_data['amount_spin'].value()
                reagent_name = reagent_data['reagent_combo'].currentText().strip()
                cas_number = reagent_data['cas_edit'].text().strip()
                
                # Проверка наличия названия реактива
                if not reagent_name or reagent_name == "-- Выберите или введите новый --":
                    QMessageBox.warning(self, "Ошибка", f"В строке {i+1} не указано название реактива")
                    return
                
                # Проверка существования реактива в БД
                existing_reagent = self.session.query(Reagent).filter_by(name=reagent_name).first()
                
                if existing_reagent:
                    reagent_id = existing_reagent.id
                else:
                    # Создание нового реактива
                    new_reagent = Reagent(
                        name=reagent_name,
                        cas_number=cas_number if cas_number else None,
                        unit_id=reagent_data['unit_combo'].currentData(),
                        toxicity_class_id=reagent_data['toxicity_combo'].currentData(),
                        volume_per_unit=1.0,
                        custom_access_level=reagent_data['access_combo'].currentData()
                    )
                    self.session.add(new_reagent)
                    self.session.flush()  # Получение ID нового реактива
                    reagent_id = new_reagent.id
                
                # Создание записей BatchReagent для каждого экземпляра реактива
                for j in range(amount):
                    batch_reagent = BatchReagent(
                        batch_id=batch.id,
                        reagent_id=reagent_id,
                        inventory_number=self.generate_inventory_number()
                    )
                    self.session.add(batch_reagent)
            
            self.session.commit()  # Сохранение всех изменений в БД
            self.accept()  # Закрытие диалога с результатом "принято"
        except Exception as e:
            self.session.rollback()  # Откат изменений при ошибке
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить партию: {str(e)}")