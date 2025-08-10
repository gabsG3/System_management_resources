from database.connection import get_session
from database.models import Inventario, Producto, Almacen
from typing import List, Optional

def obtener_inventario() -> List[Inventario]:
    try:
        db = get_session()
        inventario = db.query(Inventario).all()
        db.close()
        return inventario
    except Exception as e:
        print(f"Error al obtener inventario: {e}")
        return []

def obtener_inventario_por_producto(id_producto: int) -> Optional[Inventario]:
    try:
        db = get_session()
        item = db.query(Inventario).filter_by(id_producto=id_producto).first()
        db.close()
        return item
    except Exception as e:
        print(f"Error al obtener inventario del producto: {e}")
        return None

def agregar_inventario(data: dict) -> bool:
    try:
        db = get_session()

        # Validaciones
        producto = db.query(Producto).filter_by(id_producto=data["id_producto"]).first()
        almacen = db.query(Almacen).filter_by(id_almacen=data["id_almacen"]).first()
        if not producto or not almacen:
            print("Producto o Almacén no existe.")
            db.close()
            return False

        nuevo = Inventario(**data)
        db.add(nuevo)
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al agregar inventario: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def actualizar_cantidad(id_producto: int, nueva_cantidad: int) -> bool:
    try:
        db = get_session()
        item = db.query(Inventario).filter_by(id_producto=id_producto).first()
        if not item:
            db.close()
            return False
        item.cantidad = nueva_cantidad
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al actualizar cantidad: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False