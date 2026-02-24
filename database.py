from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# URL de conexión a la base de datos
# Para desarrollo local usa SQLite (no necesitas instalar nada)
# Para producción cambia a PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./labsaf.db"  # Archivo local para desarrollo
    # PostgreSQL en producción:
    # "postgresql://usuario:contraseña@localhost:5432/labsaf"
)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Solo necesario para SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Función para obtener sesión de BD (se usa en cada endpoint)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
