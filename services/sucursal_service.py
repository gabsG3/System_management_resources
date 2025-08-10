from sqlalchemy.orm import Session
from database.connection import get_session
from database.models import Sucursal

def obtener_sucursales():
    """Obtiene todas las sucursales"""
    try:
        session = get_session()
        sucursales = session.query(Sucursal).all()
        session.close()
        return sucursales
    except Exception as e:
        print(f"Error al obtener sucursales: {e}")
        return []

def obtener_sucursal_por_id(id_sucursal):
    """Obtiene una sucursal específica"""
    try:
        session = get_session()
        sucursal = session.query(Sucursal).filter(
            Sucursal.id_sucursal == id_sucursal
        ).first()
        session.close()
        return sucursal
    except Exception as e:
        print(f"Error al obtener sucursal: {e}")
        return None

def agregar_sucursal(sucursal):
    """Agrega una nueva sucursal"""
    try:
        session = get_session()
        session.add(sucursal)
        session.commit()
        session.close()
        return True
    except Exception as e:
        print(f"Error al agregar sucursal: {e}")
        return False