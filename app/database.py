# app/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# База на SQLite рядом с проектом (файл auxo.db в корне)
SQLALCHEMY_DATABASE_URL = "sqlite:///./auxo.db"

# Для SQLite нужно указать этот параметр
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Сессии БД
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для всех моделей
Base = declarative_base()


# Зависимость FastAPI — получить сессию БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
