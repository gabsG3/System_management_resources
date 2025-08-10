from database.connection import get_session
from database.models import Venta, DetalleVenta, Producto
from services.producto_service import obtener_productos_por_nombre_o_codigo  # ← IMPORTAR DESDE TU SERVICE
from datetime import datetime
from typing import List

def crear_venta(venta_data: dict, detalles: List[dict]) -> int:
    session = get_session()
    try:
        venta = Venta(
            fecha=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total=venta_data['total'],
            id_empleado=venta_data['id_empleado'],
            observaciones=venta_data.get('observaciones', '')
        )
        session.add(venta)
        session.flush()  # Para obtener id_venta

        for item in detalles:
            producto = session.query(Producto).filter(Producto.id_producto == item['id_producto']).with_for_update().one()
            if producto.stock < item['cantidad']:
                raise ValueError(f"Stock insuficiente para {producto.nombre}")

            producto.stock -= item['cantidad']

            detalle = DetalleVenta(
                id_venta=venta.id_venta,
                id_producto=item['id_producto'],
                cantidad=item['cantidad'],
                precio_unitario=item['precio']
                # ← REMOVIDO: subtotal=item['subtotal'] porque es una propiedad calculada
            )
            session.add(detalle)

        session.commit()
        return venta.id_venta
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

