# Импорт необходимых модулей SQLAlchemy для работы с базой данных
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, DateTime, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base  # Для создания базового класса моделей
from sqlalchemy.orm import relationship, sessionmaker  # Для создания связей между таблицами и сессий
import datetime  # Для работы с датой и временем
from database import engine, SessionLocal as Session  # Импорт настроек подключения к БД

# Создание базового класса для всех моделей (таблиц) в базе данных
Base = declarative_base()

# Класс для хранения единиц измерения (литры, граммы и т.д.)
class Unit(Base):
    __tablename__ = 'units'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, unique=True, nullable=False)  # Название единицы измерения
    abbreviation = Column(String, unique=True, nullable=False)  # Сокращение (например, "Л" для литров)
    
    # Связь с таблицей реактивов (один ко многим)
    reagents = relationship("Reagent", back_populates="unit")

# Класс для хранения классов опасности химических веществ
class ToxicityClass(Base):
    __tablename__ = 'toxicity_classes'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, unique=True, nullable=False)  # Название класса опасности
    description = Column(String)  # Описание класса
    required_access_level = Column(Integer, nullable=False)  # Требуемый уровень доступа для работы с этим классом
    
    # Связь с таблицей реактивов
    reagents = relationship("Reagent", back_populates="toxicity_class")

# Класс для хранения уровней доступа сотрудников
class AccessLevel(Base):
    __tablename__ = 'access_levels'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, unique=True, nullable=False)  # Название уровня доступа
    level = Column(Integer, unique=True, nullable=False)  # Числовой уровень (чем выше - тем больше прав)
    
    # Связь с таблицей сотрудников лабораторий
    lab_workers = relationship("LabWorker", back_populates="access_level")

# Класс для хранения должностей работников склада
class WarehousePosition(Base):
    __tablename__ = 'warehouse_positions'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, nullable=False)  # Название должности
    description = Column(String)  # Описание должности
    access_level = Column(Integer, nullable=False)  # Уровень доступа для этой должности
    
    # Связь с таблицей работников склада
    warehouse_workers = relationship("WarehouseWorker", back_populates="position")

# Класс для хранения информации о лабораториях
class Laboratory(Base):
    __tablename__ = 'laboratories'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, unique=True, nullable=False)  # Название лаборатории
    storage_quota = Column(Float, nullable=False, default=0.0)  # Максимальный объем реактивов, который может хранить
    
    # Связи с другими таблицами
    lab_workers = relationship("LabWorker", back_populates="laboratory")  # Сотрудники лаборатории
    batches = relationship("Batch", back_populates="owner_lab")  # Партии реактивов, принадлежащие лаборатории

# Класс для хранения информации о сотрудниках лабораторий
class LabWorker(Base):
    __tablename__ = 'lab_workers'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, nullable=False)  # ФИО сотрудника
    laboratory_id = Column(Integer, ForeignKey('laboratories.id'))  # Ссылка на лабораторию
    access_level_id = Column(Integer, ForeignKey('access_levels.id'), nullable=False)  # Уровень доступа
    personal_quota = Column(Float, nullable=False, default=0.0)  # Личная квота на получение реактивов
    
    # Связи с другими таблицами
    laboratory = relationship("Laboratory", back_populates="lab_workers")  # Лаборатория сотрудника
    access_level = relationship("AccessLevel", back_populates="lab_workers")  # Уровень доступа
    received_transactions = relationship("Transaction", foreign_keys="Transaction.received_by_worker_id", back_populates="receiver")  # Полученные транзакции

# Класс для хранения информации о работниках склада
class WarehouseWorker(Base):
    __tablename__ = 'warehouse_workers'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, nullable=False)  # ФИО работника
    position_id = Column(Integer, ForeignKey('warehouse_positions.id'), nullable=False)  # Должность
    is_active = Column(Boolean, nullable=False, default=True)  # Активен ли работник
    
    # Связи с другими таблицами
    position = relationship("WarehousePosition", back_populates="warehouse_workers")  # Должность работника
    issued_transactions = relationship("Transaction", foreign_keys="Transaction.issued_by_worker_id", back_populates="issuer")  # Выданные транзакции

# Класс для хранения информации о химических реактивах
class Reagent(Base):
    __tablename__ = 'reagents'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    name = Column(String, nullable=False)  # Название реактива
    description = Column(String)  # Описание
    cas_number = Column(String, unique=True)  # Уникальный CAS-номер химического вещества
    unit_id = Column(Integer, ForeignKey('units.id'), nullable=False)  # Единица измерения
    toxicity_class_id = Column(Integer, ForeignKey('toxicity_classes.id'), nullable=False)  # Класс опасности
    volume_per_unit = Column(Float, nullable=False)  # Объем на единицу измерения
    custom_access_level = Column(Integer, ForeignKey('access_levels.id'))  # Специальный уровень доступа (если нужен нестандартный)
    
    # Связи с другими таблицами
    batch_reagents = relationship("BatchReagent", back_populates="reagent")  # Связь с партиями
    unit = relationship("Unit", back_populates="reagents")  # Единица измерения
    toxicity_class = relationship("ToxicityClass", back_populates="reagents")  # Класс опасности
    custom_access = relationship("AccessLevel", foreign_keys=[custom_access_level])  # Специальный уровень доступа

# Класс для хранения информации о конкретных экземплярах реактивов в партиях
class BatchReagent(Base):
    __tablename__ = 'batch_reagents'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    batch_id = Column(Integer, ForeignKey('batches.id'), nullable=False)  # Ссылка на партию
    reagent_id = Column(Integer, ForeignKey('reagents.id'), nullable=False)  # Ссылка на реактив
    amount = Column(Float, nullable=False, default=1.0)  # Количество реактива в партии
    inventory_number = Column(String(6), unique=True)  # Уникальный инвентарный номер (6 символов)
    
    # Связи с другими таблицами
    batch = relationship("Batch", back_populates="batch_reagents")  # Партия
    reagent = relationship("Reagent", back_populates="batch_reagents")  # Реактив
    transactions = relationship("Transaction", back_populates="batch_reagent")  # Транзакции с этим реактивом

# Класс для хранения информации о партиях реактивов
class Batch(Base):
    __tablename__ = 'batches'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    manufacturing_date = Column(Date, nullable=False)  # Дата производства
    expiration_date = Column(Date, nullable=False)  # Срок годности
    owner_lab_id = Column(Integer, ForeignKey('laboratories.id'))  # Лаборатория-владелец (может быть NULL для общих партий)
    storage_location = Column(String)  # Место хранения на складе
    
    # Связи с другими таблицами
    owner_lab = relationship("Laboratory", back_populates="batches")  # Лаборатория-владелец
    batch_reagents = relationship("BatchReagent", back_populates="batch")  # Реактивы в партии

# Класс для хранения информации о всех операциях с реактивами (прием/выдача)
class Transaction(Base):
    __tablename__ = 'transactions'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    batch_reagent_id = Column(Integer, ForeignKey('batch_reagents.id'), nullable=False)  # Ссылка на конкретный реактив в партии
    amount = Column(Float, nullable=False)  # Количество в операции
    transaction_type = Column(String, nullable=False)  # Тип операции: 'in' (прием) или 'out' (выдача)
    date_time = Column(DateTime, nullable=False, default=datetime.datetime.utcnow)  # Дата и время операции
    from_lab_id = Column(Integer, ForeignKey('laboratories.id'))  # Лаборатория-отправитель
    to_lab_id = Column(Integer, ForeignKey('laboratories.id'))  # Лаборатория-получатель
    issued_by_worker_id = Column(Integer, ForeignKey('warehouse_workers.id'), nullable=False)  # Кто выдал (работник склада)
    received_by_worker_id = Column(Integer, ForeignKey('lab_workers.id'))  # Кто получил (сотрудник лаборатории)
    
    # Связи с другими таблицами
    batch_reagent = relationship("BatchReagent", back_populates="transactions")  # Реактив
    from_lab = relationship("Laboratory", foreign_keys=[from_lab_id])  # Лаборатория-отправитель
    to_lab = relationship("Laboratory", foreign_keys=[to_lab_id])  # Лаборатория-получатель
    issuer = relationship("WarehouseWorker", foreign_keys=[issued_by_worker_id], back_populates="issued_transactions")  # Кто выдал
    receiver = relationship("LabWorker", foreign_keys=[received_by_worker_id], back_populates="received_transactions")  # Кто получил
    
    # Ограничение: тип операции может быть только 'in' или 'out'
    __table_args__ = (
        CheckConstraint("transaction_type IN ('in', 'out')"),
    )

# Класс для хранения расписания работы склада
class WarehouseSchedule(Base):
    __tablename__ = 'warehouse_schedule'  # Название таблицы в БД
    id = Column(Integer, primary_key=True, autoincrement=True)  # Уникальный идентификатор
    warehouse_worker_id = Column(Integer, ForeignKey('warehouse_workers.id'), nullable=False)  # Работник склада
    work_date = Column(Date, nullable=False)  # Дата работы
    shift_start = Column(String, nullable=False)  # Начало смены (в формате "HH:MM")
    shift_end = Column(String, nullable=False)  # Конец смены (в формате "HH:MM")
    
    # Связь с работником склада
    warehouse_worker = relationship("WarehouseWorker")

# Создание фабрики сессий для работы с базой данных
Session = sessionmaker(bind=engine)

def init_db():
    """Инициализирует базу данных, создавая все таблицы и начальные данные"""
    from database import engine
    Base.metadata.create_all(engine)  # Создание всех таблиц в БД
    session = Session()  # Создание сессии для работы с БД
    
    # Заполнение таблицы единиц измерения, если она пуста
    if session.query(Unit).count() == 0:
        units = [
            Unit(name='литры', abbreviation='Л'),
            Unit(name='миллилитры', abbreviation='МЛ'),
            Unit(name='килограммы', abbreviation='КГ'),
            Unit(name='граммы', abbreviation='Г'),
            Unit(name='штуки', abbreviation='ШТ')
        ]
        session.add_all(units)  # Добавление всех единиц измерения

    # Заполнение таблицы уровней доступа, если она пуста
    if session.query(AccessLevel).count() == 0:
        access_levels = [
            AccessLevel(name='Лаборант', level=1),
            AccessLevel(name='Научный сотрудник', level=2),
            AccessLevel(name='Старший научный сотрудник', level=3),
            AccessLevel(name='Заведующий лабораторией', level=4)
        ]
        session.add_all(access_levels)

    # Заполнение таблицы классов опасности, если она пуста
    if session.query(ToxicityClass).count() == 0:
        toxicity_classes = [
            ToxicityClass(name='I класс', description='Чрезвычайно опасные вещества', required_access_level=4),
            ToxicityClass(name='II класс', description='Высокоопасные вещества', required_access_level=3),
            ToxicityClass(name='III класс', description='Умеренно опасные вещества', required_access_level=2),
            ToxicityClass(name='IV класс', description='Малоопасные вещества', required_access_level=1)
        ]
        session.add_all(toxicity_classes)
    
    # Заполнение таблицы должностей на складе, если она пуста
    if session.query(WarehousePosition).count() == 0:
        warehouse_positions = [
            WarehousePosition(name='Кладовщик', description='Ответственный за хранение реактивов', access_level=2),
            WarehousePosition(name='Старший кладовщик', description='Руководитель складского хозяйства', access_level=3),
            WarehousePosition(name='Инженер по хранению', description='Специалист по условиям хранения опасных веществ', access_level=4),
            WarehousePosition(name='Охранник склада', description='Обеспечение безопасности склада', access_level=1),
            WarehousePosition(name='Химик-технолог', description='Специалист по работе с химическими веществами', access_level=4)
        ]
        session.add_all(warehouse_positions)
    
    # Заполнение таблицы лабораторий, если она пуста
    if session.query(Laboratory).count() == 0:
        laboratories = [
            Laboratory(name='Общая лаборатория', storage_quota=10000.0),
            Laboratory(name='Лаборатория органической химии', storage_quota=5000.0),
            Laboratory(name='Лаборатория неорганической химии', storage_quota=5000.0),
            Laboratory(name='Лаборатория биохимии', storage_quota=3000.0)
        ]
        session.add_all(laboratories)
    
    session.commit()  # Сохранение всех изменений в БД
    session.close()  # Закрытие сессии

# Если файл запущен напрямую, а не импортирован как модуль
if __name__ == '__main__':
    init_db()  # Инициализация базы данных
    print("База данных инициализирована")  # Сообщение об успешной инициализации