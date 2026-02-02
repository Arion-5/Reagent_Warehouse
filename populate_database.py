from models import Session, Unit, ToxicityClass, AccessLevel, WarehousePosition, Laboratory, LabWorker, WarehouseWorker, Reagent, Batch, BatchReagent, Transaction, WarehouseSchedule
import datetime
import random

def populate_database():
    """Заполняет базу данных демонстрационными данными"""
    session = Session()
    
    try:
        print("Начинаем заполнение базы данных...")
        
        # 1. Добавляем базовые данные (если их нет)
        add_basic_data(session)
        
        # 2. Добавляем лабораторных работников
        add_lab_workers(session)
        
        # 3. Добавляем складских работников
        add_warehouse_workers(session)
        
        # 4. Добавляем реагенты
        add_reagents(session)
        
        # 5. Добавляем партии
        add_batches(session)
        
        # 6. Добавляем BatchReagent записи
        add_batch_reagents(session)
        
        # 7. Добавляем транзакции
        add_transactions(session)
        
        # 8. Добавляем расписание
        add_schedule(session)
        
        session.commit()
        print("База данных успешно заполнена!")
        
        # Показываем статистику
        show_database_stats(session)
        
    except Exception as e:
        session.rollback()
        print(f"Ошибка при заполнении базы данных: {e}")
        raise
    finally:
        session.close()

def add_basic_data(session):
    """Добавляет базовые данные (единицы измерения, уровни доступа и т.д.)"""
    print("Добавляем базовые данные...")
    
    # Единицы измерения
    if session.query(Unit).count() == 0:
        units = [
            Unit(name='литры', abbreviation='Л'),
            Unit(name='миллилитры', abbreviation='МЛ'),
            Unit(name='килограммы', abbreviation='КГ'),
            Unit(name='граммы', abbreviation='Г'),
            Unit(name='штуки', abbreviation='ШТ')
        ]
        session.add_all(units)

    # Уровни доступа
    if session.query(AccessLevel).count() == 0:
        access_levels = [
            AccessLevel(name='Лаборант', level=1),
            AccessLevel(name='Научный сотрудник', level=2),
            AccessLevel(name='Старший научный сотрудник', level=3),
            AccessLevel(name='Заведующий лабораторией', level=4)
        ]
        session.add_all(access_levels)

    # Классы токсичности
    if session.query(ToxicityClass).count() == 0:
        toxicity_classes = [
            ToxicityClass(name='I класс', description='Чрезвычайно опасные вещества', required_access_level=4),
            ToxicityClass(name='II класс', description='Высокоопасные вещества', required_access_level=3),
            ToxicityClass(name='III класс', description='Умеренно опасные вещества', required_access_level=2),
            ToxicityClass(name='IV класс', description='Малоопасные вещества', required_access_level=1)
        ]
        session.add_all(toxicity_classes)
    
    # Должности на складе
    if session.query(WarehousePosition).count() == 0:
        warehouse_positions = [
            WarehousePosition(name='Кладовщик', description='Ответственный за хранение реактивов', access_level=2),
            WarehousePosition(name='Старший кладовщик', description='Руководитель складского хозяйства', access_level=3),
            WarehousePosition(name='Инженер по хранению', description='Специалист по условиям хранения опасных веществ', access_level=4),
            WarehousePosition(name='Охранник склада', description='Обеспечение безопасности склада', access_level=1),
            WarehousePosition(name='Химик-технолог', description='Специалист по работе с химическими веществами', access_level=4)
        ]
        session.add_all(warehouse_positions)
    
    # Лаборатории
    if session.query(Laboratory).count() == 0:
        laboratories = [
            Laboratory(name='Общая лаборатория', storage_quota=10000.0),
            Laboratory(name='Лаборатория органической химии', storage_quota=5000.0),
            Laboratory(name='Лаборатория неорганической химии', storage_quota=5000.0),
            Laboratory(name='Лаборатория биохимии', storage_quota=3000.0)
        ]
        session.add_all(laboratories)

def add_lab_workers(session):
    """Добавляет лабораторных работников"""
    if session.query(LabWorker).count() == 0:
        print("Добавляем лабораторных работников...")
        lab_workers = [
            LabWorker(name='Иванов Иван Иванович', laboratory_id=1, access_level_id=2, personal_quota=1000.0),
            LabWorker(name='Петрова Мария Сергеевна', laboratory_id=2, access_level_id=3, personal_quota=1500.0),
            LabWorker(name='Сидоров Алексей Владимирович', laboratory_id=3, access_level_id=2, personal_quota=1200.0),
            LabWorker(name='Козлова Елена Дмитриевна', laboratory_id=4, access_level_id=4, personal_quota=2000.0),
            LabWorker(name='Никитин Сергей Петрович', laboratory_id=1, access_level_id=1, personal_quota=800.0)
        ]
        session.add_all(lab_workers)

def add_warehouse_workers(session):
    """Добавляет складских работников"""
    if session.query(WarehouseWorker).count() == 0:
        print("Добавляем складских работников...")
        warehouse_workers = [
            WarehouseWorker(name='Смирнов Андрей Петрович', position_id=1, is_active=True),
            WarehouseWorker(name='Федоров Дмитрий Николаевич', position_id=2, is_active=True),
            WarehouseWorker(name='Николаева Ольга Игоревна', position_id=3, is_active=True),
            WarehouseWorker(name='Васильев Павел Александрович', position_id=4, is_active=True),
            WarehouseWorker(name='Григорьева Татьяна Сергеевна', position_id=5, is_active=True)
        ]
        session.add_all(warehouse_workers)

def add_reagents(session):
    """Добавляет реагенты"""
    if session.query(Reagent).count() == 0:
        print("Добавляем реагенты...")
        reagents = [
            Reagent(name='Соляная кислота', description='Концентрированная соляная кислота', 
                    cas_number='7647-01-0', unit_id=1, toxicity_class_id=2, volume_per_unit=1.0),
            Reagent(name='Гидроксид натрия', description='Твердый гидроксид натрия', 
                    cas_number='1310-73-2', unit_id=3, toxicity_class_id=2, volume_per_unit=1.0),
            Reagent(name='Этанол', description='96% этиловый спирт', 
                    cas_number='64-17-5', unit_id=1, toxicity_class_id=3, volume_per_unit=0.789),
            Reagent(name='Серная кислота', description='Концентрированная серная кислота', 
                    cas_number='7664-93-9', unit_id=1, toxicity_class_id=2, volume_per_unit=1.84),
            Reagent(name='Ацетон', description='Чистый ацетон для хроматографии', 
                    cas_number='67-64-1', unit_id=1, toxicity_class_id=3, volume_per_unit=0.784),
            Reagent(name='Метанол', description='Чистый метиловый спирт', 
                    cas_number='67-56-1', unit_id=1, toxicity_class_id=2, volume_per_unit=0.791),
            Reagent(name='Толуол', description='Толуол для анализа', 
                    cas_number='108-88-3', unit_id=1, toxicity_class_id=3, volume_per_unit=0.867),
            Reagent(name='Хлороформ', description='Хлороформ для экстракции', 
                    cas_number='67-66-3', unit_id=1, toxicity_class_id=2, volume_per_unit=1.49)
        ]
        session.add_all(reagents)

def add_batches(session):
    """Добавляет партии реактивов"""
    if session.query(Batch).count() == 0:
        print("Добавляем партии...")
        batches = [
            Batch(manufacturing_date=datetime.date(2024, 1, 15), 
                expiration_date=datetime.date(2025, 1, 15), 
                owner_lab_id=1, storage_location='Стеллаж А1'),
            Batch(manufacturing_date=datetime.date(2024, 2, 10), 
                expiration_date=datetime.date(2025, 2, 10), 
                owner_lab_id=2, storage_location='Холодильник Б2'),
            Batch(manufacturing_date=datetime.date(2024, 3, 5), 
                expiration_date=datetime.date(2025, 3, 5), 
                owner_lab_id=3, storage_location='Шкаф В3'),
            Batch(manufacturing_date=datetime.date(2024, 3, 20), 
                expiration_date=datetime.date(2025, 3, 20), 
                owner_lab_id=4, storage_location='Морозильник Г4'),
            Batch(manufacturing_date=datetime.date(2024, 4, 1), 
                expiration_date=datetime.date(2025, 4, 1), 
                owner_lab_id=1, storage_location='Стеллаж А3')
        ]
        session.add_all(batches)

def add_batch_reagents(session):
    """Добавляет связки партий и реактивов"""
    if session.query(BatchReagent).count() == 0:
        print("Добавляем BatchReagent записи...")
        
        # Получаем все партии и реагенты
        batches = session.query(Batch).all()
        reagents = session.query(Reagent).all()
        
        batch_reagents = []
        inventory_counter = 100001
        
        for i, batch in enumerate(batches):
            # Каждая партия содержит несколько реагентов
            for j in range(2):  # По 2 реагента в каждой партии
                reagent_index = (i * 2 + j) % len(reagents)
                batch_reagent = BatchReagent(
                    batch_id=batch.id,
                    reagent_id=reagents[reagent_index].id,
                    amount=random.uniform(1.0, 20.0),
                    inventory_number=str(inventory_counter)
                )
                batch_reagents.append(batch_reagent)
                inventory_counter += 1
        
        session.add_all(batch_reagents)

def add_transactions(session):
    """Добавляет транзакции"""
    if session.query(Transaction).count() == 0:
        print("Добавляем транзакции...")
        
        # Получаем необходимые данные
        batch_reagents = session.query(BatchReagent).all()
        labs = session.query(Laboratory).all()
        lab_workers = session.query(LabWorker).all()
        warehouse_workers = session.query(WarehouseWorker).all()
        
        transactions = []
        
        # Создаем транзакции прихода для каждой BatchReagent записи
        for i, batch_reagent in enumerate(batch_reagents):
            transaction = Transaction(
                batch_reagent_id=batch_reagent.id,
                amount=batch_reagent.amount,
                transaction_type='in',
                date_time=datetime.datetime(2024, 1, 10 + i, 9, 0, 0),
                to_lab_id=batch_reagent.batch.owner_lab_id,
                issued_by_worker_id=warehouse_workers[i % len(warehouse_workers)].id,
                received_by_worker_id=lab_workers[i % len(lab_workers)].id
            )
            transactions.append(transaction)
        
        # Создаем транзакции расхода (50% от количества приходов)
        num_out_transactions = len(batch_reagents) // 2
        for i in range(num_out_transactions):
            batch_reagent = batch_reagents[i]
            transaction = Transaction(
                batch_reagent_id=batch_reagent.id,
                amount=random.uniform(0.1, batch_reagent.amount / 2),
                transaction_type='out',
                date_time=datetime.datetime(2024, 2, 1 + i, 14, 0, 0),
                from_lab_id=batch_reagent.batch.owner_lab_id,
                to_lab_id=labs[(i + 1) % len(labs)].id,
                issued_by_worker_id=warehouse_workers[(i + 1) % len(warehouse_workers)].id,
                received_by_worker_id=lab_workers[(i + 1) % len(lab_workers)].id
            )
            transactions.append(transaction)
        
        # Добавляем исторические транзакции за разные месяцы для ML анализа
        for month in range(1, 4):  # Январь, Февраль, Март
            for i in range(3):  # По 3 транзакции каждого типа в месяц
                # In транзакции
                br_index = i % len(batch_reagents)
                transaction_in = Transaction(
                    batch_reagent_id=batch_reagents[br_index].id,
                    amount=random.uniform(1.0, 5.0),
                    transaction_type='in',
                    date_time=datetime.datetime(2024, month, 5 + i, 10, 0, 0),
                    to_lab_id=labs[br_index % len(labs)].id,
                    issued_by_worker_id=warehouse_workers[br_index % len(warehouse_workers)].id,
                    received_by_worker_id=lab_workers[br_index % len(lab_workers)].id
                )
                transactions.append(transaction_in)
                
                # Out транзакции
                br_index = (i + 1) % len(batch_reagents)
                transaction_out = Transaction(
                    batch_reagent_id=batch_reagents[br_index].id,
                    amount=random.uniform(0.5, 3.0),
                    transaction_type='out',
                    date_time=datetime.datetime(2024, month, 15 + i, 16, 0, 0),
                    from_lab_id=labs[br_index % len(labs)].id,
                    to_lab_id=labs[(br_index + 1) % len(labs)].id,
                    issued_by_worker_id=warehouse_workers[(br_index + 1) % len(warehouse_workers)].id,
                    received_by_worker_id=lab_workers[(br_index + 1) % len(lab_workers)].id
                )
                transactions.append(transaction_out)
        
        session.add_all(transactions)

def add_schedule(session):
    """Добавляет расписание работы склада"""
    if session.query(WarehouseSchedule).count() == 0:
        print("Добавляем расписание...")
        
        warehouse_workers = session.query(WarehouseWorker).all()
        schedule_entries = []
        start_date = datetime.date(2024, 4, 1)
        
        for day in range(14):  # Расписание на 2 недели
            work_date = start_date + datetime.timedelta(days=day)
            
            # Утренняя смена
            morning_shift = WarehouseSchedule(
                warehouse_worker_id=warehouse_workers[day % len(warehouse_workers)].id,
                work_date=work_date,
                shift_start="08:00",
                shift_end="16:00"
            )
            schedule_entries.append(morning_shift)
            
            # Вечерняя смена
            evening_shift = WarehouseSchedule(
                warehouse_worker_id=warehouse_workers[(day + 1) % len(warehouse_workers)].id,
                work_date=work_date,
                shift_start="16:00",
                shift_end="00:00"
            )
            schedule_entries.append(evening_shift)
        
        session.add_all(schedule_entries)

def show_database_stats(session):
    """Показывает статистику базы данных"""
    print("\n--- Статистика базы данных ---")
    
    tables = {
        'Laboratory': Laboratory,
        'LabWorker': LabWorker,
        'WarehouseWorker': WarehouseWorker,
        'Reagent': Reagent,
        'Batch': Batch,
        'BatchReagent': BatchReagent,
        'Transaction': Transaction,
        'WarehouseSchedule': WarehouseSchedule
    }
    
    for name, model in tables.items():
        count = session.query(model).count()
        print(f"{name}: {count} записей")

def test_ml_functions():
    """Тестирует функции машинного обучения"""
    from ml_utils import ReagentUsagePredictor, AnomalyDetector, ProcurementOptimizer
    
    session = Session()
    
    try:
        print("\n--- Тестирование ML функций ---")
        
        # Тестирование предсказателя использования
        predictor = ReagentUsagePredictor()
        if predictor.train(session):
            print("✓ Модель предсказания использования успешно обучена")
            
            # Тестируем предсказание для первого реагента
            reagent_id = 1
            predicted_usage = predictor.predict_usage(reagent_id)
            if predicted_usage:
                print(f"✓ Предсказанное использование для реагента {reagent_id}: {predicted_usage:.2f}")
        else:
            print("✗ Недостаточно данных для обучения модели предсказания")
        
        # Тестирование детектора аномалий
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(session)
        print(f"✓ Найдено аномальных транзакций: {len(anomalies)}")
        
        # Тестирование оптимизатора закупок
        optimizer = ProcurementOptimizer()
        current_stock = 50.0
        predicted_usage = 30.0
        
        optimal_order = optimizer.calculate_optimal_order(current_stock, predicted_usage)
        print(f"✓ Оптимальный объем заказа: {optimal_order:.2f}")
        
    except Exception as e:
        print(f"✗ Ошибка при тестировании ML функций: {e}")
    finally:
        session.close()

if __name__ == '__main__':
    # Сначала инициализируем базу (создаем таблицы)
    from models import init_db
    init_db()
    
    # Затем заполняем данными
    populate_database()
    
    # Тестируем ML функции
    test_ml_functions()
    
    print("\nГотово! База данных заполнена и протестирована.")