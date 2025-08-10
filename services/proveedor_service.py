from typing import List, Optional
from sqlalchemy.orm import joinedload
from database.connection import get_session
from database.models import Proveedor, Compra

def obtener_proveedores() -> List[Proveedor]:
    """Obtener todos los proveedores"""
    try:
        with get_session() as db:
            proveedores = db.query(Proveedor).order_by(Proveedor.nombre).all()
            return proveedores
    except Exception as e:
        print(f"Error al obtener proveedores: {e}")
        return []

def obtener_proveedor_por_id(id_proveedor: int) -> Optional[Proveedor]:
    """Obtener un proveedor por su ID"""
    try:
        with get_session() as db:
            proveedor = db.query(Proveedor).filter_by(id_proveedor=id_proveedor).first()
            return proveedor
    except Exception as e:
        print(f"Error al obtener proveedor: {e}")
        return None

def crear_proveedor(proveedor_data: dict) -> bool:
    """Crear nuevo proveedor"""
    try:
        with get_session() as db:
            # Verificar si el RUC ya existe
            proveedor_existente = db.query(Proveedor).filter_by(ruc=proveedor_data['ruc']).first()
            if proveedor_existente:
                print(f"Proveedor con RUC {proveedor_data['ruc']} ya existe")
                return False

            nuevo_proveedor = Proveedor(
                nombre=proveedor_data['nombre'].strip(),
                ruc=proveedor_data['ruc'].strip(),
                telefono=proveedor_data.get('telefono', '').strip(),
                email=proveedor_data.get('email', '').strip(),
                direccion=proveedor_data.get('direccion', '').strip(),
                observaciones=proveedor_data.get('observaciones', '').strip()
            )
            
            db.add(nuevo_proveedor)
            db.commit()
            print(f"Proveedor {proveedor_data['nombre']} creado exitosamente")
            return True
            
    except Exception as e:
        print(f"Error al crear proveedor: {e}")
        return False

def actualizar_proveedor(id_proveedor: int, proveedor_data: dict) -> bool:
    """Actualizar datos de un proveedor"""
    try:
        with get_session() as db:
            proveedor = db.query(Proveedor).filter_by(id_proveedor=id_proveedor).first()
            if not proveedor:
                print(f"Proveedor {id_proveedor} no encontrado")
                return False

            # Verificar si el nuevo RUC ya existe en otro proveedor
            if 'ruc' in proveedor_data and proveedor_data['ruc'] != proveedor.ruc:
                proveedor_existente = db.query(Proveedor).filter_by(ruc=proveedor_data['ruc']).first()
                if proveedor_existente:
                    print(f"RUC {proveedor_data['ruc']} ya existe en otro proveedor")
                    return False

            # Actualizar campos
            if 'nombre' in proveedor_data:
                proveedor.nombre = proveedor_data['nombre'].strip()
            if 'ruc' in proveedor_data:
                proveedor.ruc = proveedor_data['ruc'].strip()
            if 'telefono' in proveedor_data:
                proveedor.telefono = proveedor_data['telefono'].strip()
            if 'email' in proveedor_data:
                proveedor.email = proveedor_data['email'].strip()
            if 'direccion' in proveedor_data:
                proveedor.direccion = proveedor_data['direccion'].strip()
            if 'observaciones' in proveedor_data:
                proveedor.observaciones = proveedor_data['observaciones'].strip()

            db.commit()
            print(f"Proveedor {id_proveedor} actualizado exitosamente")
            return True
            
    except Exception as e:
        print(f"Error al actualizar proveedor: {e}")
        return False

def eliminar_proveedor(id_proveedor: int) -> bool:
    """Eliminar un proveedor (solo si no tiene compras asociadas)"""
    try:
        with get_session() as db:
            proveedor = db.query(Proveedor).filter_by(id_proveedor=id_proveedor).first()
            if not proveedor:
                print(f"Proveedor {id_proveedor} no encontrado")
                return False

            # Verificar si tiene compras asociadas
            compras_asociadas = db.query(Compra).filter_by(id_proveedor=id_proveedor).count()
            if compras_asociadas > 0:
                print(f"No se puede eliminar el proveedor {id_proveedor}: tiene {compras_asociadas} compras asociadas")
                return False

            db.delete(proveedor)
            db.commit()
            print(f"Proveedor {id_proveedor} eliminado exitosamente")
            return True
            
    except Exception as e:
        print(f"Error al eliminar proveedor: {e}")
        return False

def buscar_proveedores(termino_busqueda: str) -> List[Proveedor]:
    """Buscar proveedores por nombre o RUC"""
    try:
        with get_session() as db:
            proveedores = db.query(Proveedor)\
                .filter(
                    (Proveedor.nombre.ilike(f'%{termino_busqueda}%')) |
                    (Proveedor.ruc.ilike(f'%{termino_busqueda}%'))
                )\
                .order_by(Proveedor.nombre)\
                .all()
            return proveedores
    except Exception as e:
        print(f"Error al buscar proveedores: {e}")
        return []

def obtener_estadisticas_proveedor(id_proveedor: int) -> dict:
    """Obtener estadísticas de un proveedor"""
    try:
        with get_session() as db:
            # Total de compras
            total_compras = db.query(Compra).filter_by(id_proveedor=id_proveedor).count()
            
            # Monto total gastado
            monto_total = db.query(db.func.sum(Compra.costo_total))\
                .filter_by(id_proveedor=id_proveedor)\
                .scalar() or 0
            
            # Compras pendientes
            compras_pendientes = db.query(Compra)\
                .filter_by(id_proveedor=id_proveedor, estado="Pendiente")\
                .count()
            
            # Última compra
            ultima_compra = db.query(Compra)\
                .filter_by(id_proveedor=id_proveedor)\
                .order_by(Compra.fecha.desc())\
                .first()
            
            return {
                'total_compras': total_compras,
                'monto_total': float(monto_total),
                'compras_pendientes': compras_pendientes,
                'ultima_compra_fecha': ultima_compra.fecha if ultima_compra else None,
                'promedio_por_compra': float(monto_total / total_compras) if total_compras > 0 else 0
            }
            
    except Exception as e:
        print(f"Error al obtener estadísticas del proveedor: {e}")
        return {
            'total_compras': 0,
            'monto_total': 0.0,
            'compras_pendientes': 0,
            'ultima_compra_fecha': None,
            'promedio_por_compra': 0.0
        }