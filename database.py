# Импорт необходимых модулей
import os  # Для работы с переменными окружения и файловой системой
from sqlalchemy import create_engine  # Создание подключения к БД
from sqlalchemy.orm import sessionmaker  # Создание фабрики сессий
from dotenv import load_dotenv  # Загрузка переменных окружения из .env файла

# Загрузка переменных окружения из файла .env в корне проекта
load_dotenv()

# Получение URL подключения к базе данных из переменных окружения
DATABASE_URL = os.environ["DATABASE_URL"]

# Создание объекта движка SQLAlchemy для подключения к БД
engine = create_engine(
    DATABASE_URL,  # URL подключения к базе данных
    future=True,  # Включение режима совместимости с будущими версиями SQLAlchemy 2.0
    pool_pre_ping=True  # Включение проверки активности соединения перед использованием
)

# Создание фабрики сессий для работы с базой данных
SessionLocal = sessionmaker(
    bind=engine,  # Привязка к созданному движку
    autoflush=False,  # Отключение автоматической отправки запросов при каждом изменении
    autocommit=False,  # Отключение автоматического коммита после каждого запроса
    future=True  # Использование нового API сессий из SQLAlchemy 2.0
)