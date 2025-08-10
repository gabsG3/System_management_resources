import sqlite3
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from .base import Base  # ✅ Solo importa Base, no la redefinas

# Configuración de la base de datos
DATABASE_URL = "mysql+mysqlconnector://root:tami1512@localhost/SistemaGRE"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL) 
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# ❌ ELIMINAR: Base = declarative_base()  # <-- Esta línea causaba el problema

def get_session():
    """Obtiene una sesión de la base de datos"""
    try:
        session = SessionLocal()
        return session
    except Exception as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None

def close_session(session):
    """Cierra la sesión de la base de datos"""
    if session:
        session.close()

# Alternativa con SQLite básico (si no usas SQLAlchemy)
def get_sqlite_connection():
    """Conexión básica con SQLite"""
    try:
        conn = sqlite3.connect('recursos.db')
        return conn
    except sqlite3.Error as e:
        print(f"Error de SQLite: {e}")
        return None

# Crear tablas básicas si no existen
def init_database():
    """Inicializa la base de datos con tablas básicas"""
    conn = get_sqlite_connection()
    if conn:
        cursor = conn.cursor()
        
        # Tabla de productos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                categoria_id INTEGER,
                precio REAL,
                stock INTEGER,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (categoria_id) REFERENCES categorias (id)
            )
        ''')
        
        # Tabla de categorías
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("Base de datos inicializada correctamente")

# Inicializar la base de datos al importar el módulo
if __name__ == "__main__":
    init_database()