from database.connection import get_session
from database.models import Cliente
from database.models import Venta, DetalleVenta
from database.models import Producto
from sqlalchemy.orm import joinedload
from sqlalchemy import desc, func, and_
from datetime import datetime, timedelta

def obtener_cliente_por_dni(dni):
    """Obtiene cliente por DNI"""
    try:
        session = get_session()
        cliente = session.query(Cliente).filter(Cliente.dni == dni).first()
        
        if cliente:
            return {
                "id_cliente": cliente.id_cliente,
                "nombre": f"{cliente.nombre} {cliente.apellido}",
                "nombre_solo": cliente.nombre,
                "apellido": cliente.apellido,
                "dni": cliente.dni,
                "telefono": cliente.telefono or ""
            }
        return None
        
    except Exception as e:
        raise Exception(f"Error al buscar cliente: {e}")
    finally:
        session.close()

def crear_cliente(datos_cliente):
    """Crea un nuevo cliente"""
    try:
        session = get_session()
        
        # Verificar si ya existe
        cliente_existente = session.query(Cliente).filter(Cliente.dni == datos_cliente["dni"]).first()
        if cliente_existente:
            raise Exception("Ya existe un cliente con ese DNI")
        
        nuevo_cliente = Cliente(
            nombre=datos_cliente["nombre"],
            apellido=datos_cliente["apellido"],
            dni=datos_cliente["dni"],
            telefono=datos_cliente.get("telefono")
        )
        
        session.add(nuevo_cliente)
        session.commit()
        session.refresh(nuevo_cliente)
        
        return nuevo_cliente.id_cliente
        
    except Exception as e:
        session.rollback()
        raise Exception(f"Error al crear cliente: {e}")
    finally:
        session.close()

def actualizar_cliente(id_cliente, datos_cliente):
    """Actualiza datos de un cliente"""
    try:
        session = get_session()
        
        cliente = session.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
        if not cliente:
            raise Exception("Cliente no encontrado")
        
        # Verificar DNI único (excepto el mismo cliente)
        dni_existente = session.query(Cliente).filter(
            and_(Cliente.dni == datos_cliente["dni"], Cliente.id_cliente != id_cliente)
        ).first()
        if dni_existente:
            raise Exception("Ya existe otro cliente con ese DNI")
        
        cliente.nombre = datos_cliente["nombre"]
        cliente.apellido = datos_cliente["apellido"]
        cliente.dni = datos_cliente["dni"]
        cliente.telefono = datos_cliente.get("telefono")
        
        session.commit()
        return True
        
    except Exception as e:
        session.rollback()
        raise Exception(f"Error al actualizar cliente: {e}")
    finally:
        session.close()

def obtener_todos_los_clientes(limite=None):
    """Obtiene lista de todos los clientes"""
    try:
        session = get_session()
        query = session.query(Cliente).order_by(Cliente.nombre, Cliente.apellido)
        
        if limite:
            query = query.limit(limite)
            
        clientes = query.all()
        
        return [{
            "id_cliente": c.id_cliente,
            "nombre": f"{c.nombre} {c.apellido}",
            "dni": c.dni,
            "telefono": c.telefono or ""
        } for c in clientes]
        
    except Exception as e:
        raise Exception(f"Error al obtener clientes: {e}")
    finally:
        session.close()

def buscar_clientes(termino_busqueda):
    """Busca clientes por nombre, apellido o DNI"""
    try:
        session = get_session()
        
        clientes = session.query(Cliente).filter(
            (Cliente.nombre.ilike(f"%{termino_busqueda}%")) |
            (Cliente.apellido.ilike(f"%{termino_busqueda}%")) |
            (Cliente.dni.like(f"%{termino_busqueda}%"))
        ).order_by(Cliente.nombre).limit(20).all()
        
        return [{
            "id_cliente": c.id_cliente,
            "nombre": f"{c.nombre} {c.apellido}",
            "dni": c.dni,
            "telefono": c.telefono or ""
        } for c in clientes]
        
    except Exception as e:
        raise Exception(f"Error al buscar clientes: {e}")
    finally:
        session.close()

def obtener_historial_compras(id_cliente, limite=50):
    """Obtiene historial de compras de un cliente"""
    try:
        session = get_session()
        
        # Obtener ventas con detalles
        ventas = session.query(Venta).options(
            joinedload(Venta.detalles).joinedload(DetalleVenta.producto)
        ).filter(
            Venta.observaciones.like(f"%Cliente: {id_cliente}%")  # Ajustar según cómo guardas el cliente
        ).order_by(desc(Venta.fecha_venta)).limit(limite).all()
        
        historial = []
        for venta in ventas:
            productos_venta = []
            for detalle in venta.detalles:
                productos_venta.append({
                    "nombre": detalle.producto.nombre,
                    "cantidad": detalle.cantidad,
                    "precio_unitario": float(detalle.precio_unitario),
                    "subtotal": float(detalle.subtotal)
                })
            
            historial.append({
                "id_venta": venta.id_venta,
                "fecha": venta.fecha_venta.strftime("%d/%m/%Y %H:%M"),
                "total": float(venta.total),
                "observaciones": venta.observaciones,
                "productos": productos_venta
            })
        
        return historial
        
    except Exception as e:
        raise Exception(f"Error al obtener historial: {e}")
    finally:
        session.close()

def obtener_estadisticas_cliente(id_cliente):
    """Obtiene estadísticas de compras del cliente"""
    try:
        session = get_session()
        
        # Total de compras y monto gastado
        stats = session.query(
            func.count(Venta.id_venta).label('total_compras'),
            func.sum(Venta.total).label('monto_total')
        ).filter(
            Venta.observaciones.like(f"%Cliente: {id_cliente}%")
        ).first()
        
        # Última compra
        ultima_compra = session.query(Venta).filter(
            Venta.observaciones.like(f"%Cliente: {id_cliente}%")
        ).order_by(desc(Venta.fecha_venta)).first()
        
        # Producto más comprado
        producto_favorito = session.query(
            Producto.nombre,
            func.sum(DetalleVenta.cantidad).label('total_cantidad')
        ).join(DetalleVenta).join(Venta).filter(
            Venta.observaciones.like(f"%Cliente: {id_cliente}%")
        ).group_by(Producto.nombre).order_by(desc('total_cantidad')).first()
        
        return {
            "total_compras": stats.total_compras or 0,
            "monto_total": float(stats.monto_total or 0),
            "promedio_compra": float(stats.monto_total or 0) / max(stats.total_compras or 1, 1),
            "ultima_compra": ultima_compra.fecha_venta.strftime("%d/%m/%Y") if ultima_compra else "Nunca",
            "producto_favorito": producto_favorito.nombre if producto_favorito else "Sin compras"
        }
        
    except Exception as e:
        raise Exception(f"Error al obtener estadísticas: {e}")
    finally:
        session.close()

def eliminar_cliente(id_cliente):
    """Elimina un cliente (solo si no tiene compras)"""
    try:
        session = get_session()
        
        cliente = session.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
        if not cliente:
            raise Exception("Cliente no encontrado")
        
        # Verificar si tiene compras
        tiene_compras = session.query(Venta).filter(
            Venta.observaciones.like(f"%Cliente: {id_cliente}%")
        ).first()
        
        if tiene_compras:
            raise Exception("No se puede eliminar cliente con historial de compras")
        
        session.delete(cliente)
        session.commit()
        return True
        
    except Exception as e:
        session.rollback()
        raise Exception(f"Error al eliminar cliente: {e}")
    finally:
        session.close()