from sqlalchemy.orm import Session
from database.connection import get_session  # ✅ Si tu función se llama así
from database.models import Empleado, Sucursal
from typing import List, Optional

def obtener_empleados() -> List[Empleado]:
    """Obtener todos los empleados"""
    try:
        db = get_session()
        empleados = db.query(Empleado).all()
        db.close()
        return empleados
    except Exception as e:
        print(f"Error al obtener empleados: {e}")
        return []

def obtener_empleado_por_id(id_empleado: int) -> Optional[Empleado]:
    """Obtener un empleado por ID"""
    try:
        db = get_session()
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        db.close()
        return empleado
    except Exception as e:
        print(f"Error al obtener empleado: {e}")
        return None

def agregar_empleado(empleado_data) -> bool:
    """Agregar un nuevo empleado"""
    try:
        # Si el parámetro es un objeto Empleado, convertirlo a dict
        if isinstance(empleado_data, Empleado):
            empleado_data = {
                "id_empleado": empleado_data.id_empleado,
                "nombre": empleado_data.nombre,
                "apellido": empleado_data.apellido,
                "dni": empleado_data.dni,
                "id_sucursal": empleado_data.id_sucursal
            }

        db = get_session()
        
        # Verificar que la sucursal existe
        sucursal = db.query(Sucursal).filter(Sucursal.id_sucursal == empleado_data['id_sucursal']).first()
        if not sucursal:
            print(f"Error: Sucursal {empleado_data['id_sucursal']} no existe")
            db.close()
            return False
        
        empleado = Empleado(**empleado_data)
        db.add(empleado)
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al agregar empleado: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def actualizar_empleado(id_empleado: int, empleado_data: dict) -> bool:
    """Actualizar un empleado existente"""
    try:
        db = get_session()
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        
        if not empleado:
            db.close()
            return False
        
        # Actualizar campos
        for key, value in empleado_data.items():
            if hasattr(empleado, key):
                setattr(empleado, key, value)
        
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al actualizar empleado: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def eliminar_empleado(id_empleado: int) -> bool:
    """Eliminar un empleado"""
    try:
        db = get_session()
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        
        if not empleado:
            db.close()
            return False
        
        db.delete(empleado)
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al eliminar empleado: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def buscar_empleados(termino: str) -> List[Empleado]:
    """Buscar empleados por nombre, apellido o DNI"""
    try:
        db = get_session()
        empleados = db.query(Empleado).filter(
            (Empleado.nombre.ilike(f"%{termino}%")) |
            (Empleado.apellido.ilike(f"%{termino}%")) |
            (Empleado.dni.ilike(f"%{termino}%"))
        ).all()
        db.close()
        return empleados
    except Exception as e:
        print(f"Error al buscar empleados: {e}")
        return []
    
def actualizar_empleado_mejorado(empleado: Empleado) -> bool:
    """Actualizar empleado usando objeto Empleado directamente"""
    try:
        db = get_session()
        empleado_existente = db.query(Empleado).filter(
            Empleado.id_empleado == empleado.id_empleado
        ).first()
        
        if not empleado_existente:
            db.close()
            return False
        
        empleado_existente.nombre = empleado.nombre
        empleado_existente.apellido = empleado.apellido
        empleado_existente.dni = empleado.dni
        empleado_existente.id_sucursal = empleado.id_sucursal
        
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al actualizar empleado: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def agregar_empleado_mejorado(empleado: Empleado) -> bool:
    """Agregar empleado usando objeto Empleado directamente"""
    try:
        db = get_session()
        
        # Verificar DNI duplicado
        empleado_existente = db.query(Empleado).filter(
            Empleado.dni == empleado.dni
        ).first()
        
        if empleado_existente:
            print(f"Ya existe un empleado con DNI: {empleado.dni}")
            db.close()
            return False
        
        db.add(empleado)
        db.commit()
        db.close()
        return True
    except Exception as e:
        print(f"Error al agregar empleado: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False