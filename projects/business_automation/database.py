from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# Xác định vị trí database
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tickets.db"

# Database URL
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
        
# Tạo Engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Tạo Session Factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Khởi tạo Base cho ORM Models
Base = declarative_base()