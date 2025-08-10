from typing import List, Optional
from datetime import datetime, timedelta, date
from sqlalchemy.orm import joinedload, selectinload
from database.connection import get_session
from database.models import Compra, DetalleCompra, Proveedor, Producto, Distrito

def obtener_compras() -> List[Compra]:
    """Obtener todas las compras"""
    try:
        with get_session() as db:
            compras = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .all()
            # Forzar carga de relaciones antes de cerrar sesión
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
            return compras
    except Exception as e:
        print(f"Error al obtener compras: {e}")
        return []

def obtener_compra_por_id(id_compra: int) -> Optional[Compra]:
    """Obtener compra por ID básica"""
    try:
        with get_session() as db:
            compra = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .filter_by(id_compra=id_compra)\
                .first()
            
            if compra:
                # Forzar carga de relaciones
                _ = compra.proveedor.nombre if compra.proveedor else None
            
            return compra
    except Exception as e:
        print(f"Error al obtener compra: {e}")
        return None

def obtener_compra_completa_por_id(id_compra: int) -> Optional[Compra]:
    """Obtener compra con todas las relaciones cargadas (para detalles)"""
    try:
        with get_session() as db:
            compra = db.query(Compra)\
                .options(
                    joinedload(Compra.proveedor),
                    selectinload(Compra.detalles).joinedload(DetalleCompra.producto)
                )\
                .filter_by(id_compra=id_compra)\
                .first()
            
            if compra:
                # Forzar carga de todas las relaciones antes de cerrar sesión
                _ = compra.proveedor.nombre if compra.proveedor else None
                if hasattr(compra, 'detalles'):
                    for detalle in compra.detalles:
                        _ = detalle.producto.nombre if detalle.producto else None
            
            return compra
    except Exception as e:
        print(f"Error al obtener compra completa: {e}")
        return None

def agregar_compra(compra_data: dict, detalle_productos: list) -> bool:
    """Agregar nueva compra con sus detalles - Limpio sin dependencias de Streamlit"""
    try:
        with get_session() as db:
            # Validaciones iniciales
            if not compra_data or not detalle_productos:
                print("❌ Datos de compra o detalles faltantes")
                return False
            
            # Debug: Mostrar datos recibidos
            print(f"📊 Datos de compra recibidos: {compra_data}")
            print(f"📊 Detalles de productos recibidos: {detalle_productos}")
            
            # Verificar proveedor existe
            proveedor = db.query(Proveedor).filter_by(id_proveedor=compra_data['id_proveedor']).first()
            if not proveedor:
                print(f"❌ Proveedor con ID {compra_data['id_proveedor']} no encontrado")
                return False

            # Convertir fecha si es string
            fecha_compra = compra_data['fecha']
            if isinstance(fecha_compra, str):
                try:
                    fecha_compra = datetime.strptime(fecha_compra, '%Y-%m-%d').date()
                except ValueError as ve:
                    print(f"❌ Error al convertir fecha: {ve}")
                    return False

            # Crear la compra con campos obligatorios
            try:
                nueva_compra = Compra(
                    fecha=fecha_compra,
                    costo_total=float(compra_data['costo_total']),
                    observaciones=compra_data.get('observaciones', ''),
                    id_proveedor=int(compra_data['id_proveedor']),
                    estado='Pendiente'
                )
                
                # Campos opcionales
                if hasattr(Compra, 'numero_factura'):
                    nueva_compra.numero_factura = compra_data.get('numero_factura', '')
                if hasattr(Compra, 'tipo_compra'):
                    nueva_compra.tipo_compra = compra_data.get('tipo_compra', 'Restock')
                if hasattr(Compra, 'condiciones_pago'):
                    nueva_compra.condiciones_pago = compra_data.get('condiciones_pago', 'Contado')
                if hasattr(Compra, 'descuento'):
                    nueva_compra.descuento = float(compra_data.get('descuento', 0.0))
                
                db.add(nueva_compra)
                db.flush()  # Para obtener el ID antes del commit
                print(f"✅ Compra creada con ID: {nueva_compra.id_compra}")
                
            except Exception as compra_error:
                print(f"❌ Error al crear compra: {compra_error}")
                db.rollback()
                return False

            # Validar y agregar los detalles de la compra
            detalles_agregados = 0
            errores_detalle = []
            
            for i, detalle in enumerate(detalle_productos):
                try:
                    campos_requeridos = ['id_producto', 'cantidad', 'costo_unitario']
                    if not all(key in detalle for key in campos_requeridos):
                        errores_detalle.append(f"Detalle {i+1} incompleto. Campos requeridos: {campos_requeridos}")
                        continue

                    producto = db.query(Producto).filter_by(id_producto=detalle['id_producto']).first()
                    if not producto:
                        errores_detalle.append(f"Producto con ID {detalle['id_producto']} no encontrado")
                        continue

                    try:
                        cantidad = int(detalle['cantidad'])
                        costo_unitario = float(detalle['costo_unitario'])
                        if cantidad <= 0 or costo_unitario <= 0:
                            errores_detalle.append(f"Cantidad y costo deben ser positivos en detalle {i+1}")
                            continue
                    except (ValueError, TypeError) as ve:
                        errores_detalle.append(f"Datos inválidos en detalle {i+1}: {ve}")
                        continue

                    nuevo_detalle = DetalleCompra(
                        id_compra=nueva_compra.id_compra,
                        id_producto=int(detalle['id_producto']),
                        cantidad=cantidad,
                        costo_unitario=costo_unitario
                    )
                    db.add(nuevo_detalle)

                    stock_anterior = producto.stock
                    producto.stock += cantidad
                    print(f"✅ Detalle {i+1}: {producto.nombre} - Cantidad: {cantidad}, Stock: {stock_anterior} → {producto.stock}")
                    detalles_agregados += 1

                except Exception as detalle_error:
                    errores_detalle.append(f"Error en detalle {i+1}: {detalle_error}")
                    continue

            if detalles_agregados == 0:
                print(f"❌ No se pudo agregar ningún detalle válido. Errores: {'; '.join(errores_detalle)}")
                db.rollback()
                return False
            
            if errores_detalle:
                print(f"⚠️ Se procesaron {detalles_agregados} detalles correctamente, pero hubo {len(errores_detalle)} errores")

            db.commit()
            print(f"✅ Compra #{nueva_compra.id_compra} registrada exitosamente con {detalles_agregados} productos")
            return True

    except Exception as e:
        print(f"❌ Error general al agregar compra: {e}")
        return False


def crear_proveedor_nuevo(proveedor_data: dict) -> bool:
    """Crear nuevo proveedor - CORREGIDO CON VALIDACIONES MEJORADAS"""
    try:
        with get_session() as db:
            # Debug: mostrar datos recibidos
            print(f"📊 Datos de proveedor recibidos: {proveedor_data}")

            # Validaciones iniciales más específicas
            nombre = proveedor_data.get('nombre', '').strip()
            ruc = proveedor_data.get('ruc', '').strip()
            
            if not nombre:
                print("❌ El nombre del proveedor es obligatorio")
                return False
                
            if not ruc:
                print("❌ El RUC del proveedor es obligatorio")
                return False
            
            # Validar formato básico del RUC (debe tener 11 dígitos)
            if not ruc.isdigit() or len(ruc) != 11:
                print(f"❌ RUC debe tener exactamente 11 dígitos. RUC recibido: '{ruc}' (longitud: {len(ruc)})")
                return False

            # Verificar si el RUC ya existe (más específico en el error)
            proveedor_existente = db.query(Proveedor).filter_by(ruc=ruc).first()
            if proveedor_existente:
                print(f"❌ Ya existe un proveedor con RUC {ruc}: {proveedor_existente.nombre}")
                return False

            # Verificar que el distrito existe si se proporcionó
            id_distrito = proveedor_data.get('id_distrito')
            if id_distrito:
                try:
                    id_distrito = int(id_distrito)
                    distrito_existe = db.query(Distrito).filter_by(id_distrito=id_distrito).first()
                    if not distrito_existe:
                        print(f"❌ El distrito con ID {id_distrito} no existe")
                        return False
                except (ValueError, TypeError):
                    print(f"❌ ID de distrito inválido: {id_distrito}")
                    return False

            # Crear nuevo proveedor con datos validados
            nuevo_proveedor = Proveedor(
                nombre=nombre,
                ruc=ruc,
                telefono=str(proveedor_data.get('telefono', '')).strip(),
                email=str(proveedor_data.get('email', '')).strip(),
                direccion=str(proveedor_data.get('direccion', '')).strip(),
                observaciones=str(proveedor_data.get('observaciones', '')).strip()
            )

            # Agregar distrito solo si existe y es válido
            if hasattr(Proveedor, 'id_distrito') and id_distrito:
                nuevo_proveedor.id_distrito = id_distrito
                print(f"✅ Distrito asignado: ID {id_distrito}")

            # Intentar guardar en la base de datos
            try:
                db.add(nuevo_proveedor)
                db.commit()
                print(f"✅ Proveedor '{nombre}' creado exitosamente con ID: {nuevo_proveedor.id_proveedor}")
                return True
                
            except Exception as commit_error:
                db.rollback()
                print(f"❌ Error al guardar en base de datos: {commit_error}")
                
                # Verificar si es error de duplicado de RUC
                if "UNIQUE constraint failed" in str(commit_error) or "duplicate key" in str(commit_error).lower():
                    print(f"❌ Error de duplicado: Ya existe un proveedor con RUC {ruc}")
                
                return False

    except Exception as e:
        print(f"❌ Error general al crear proveedor: {e}")
        print(f"❌ Tipo de error: {type(e).__name__}")
        # Mostrar más información del error para debugging
        import traceback
        print(f"❌ Traceback completo: {traceback.format_exc()}")
        return False
    
def eliminar_proveedor(id_proveedor: int) -> tuple[bool, str]:
    """
    Elimina un proveedor si no tiene compras asociadas.
    Retorna (exito, mensaje).
    """
    try:
        with get_session() as db:
            # Verificar si existe el proveedor
            proveedor = db.query(Proveedor).filter_by(id_proveedor=id_proveedor).first()
            if not proveedor:
                return False, f"Proveedor con ID {id_proveedor} no encontrado."

            # Verificar si tiene compras asociadas
            compras_relacionadas = db.query(Compra).filter_by(id_proveedor=id_proveedor).count()
            if compras_relacionadas > 0:
                return False, f"El proveedor tiene {compras_relacionadas} compras registradas y no puede eliminarse."

            # Eliminar proveedor
            db.delete(proveedor)
            db.commit()
            return True, "Proveedor eliminado exitosamente."

    except Exception as e:
        return False, f"Error al eliminar proveedor: {e}"

def actualizar_estado_compra(id_compra: int, nuevo_estado: str) -> bool:
    """Actualizar estado de una compra"""
    try:
        with get_session() as db:
            compra = db.query(Compra).filter_by(id_compra=id_compra).first()
            if not compra:
                print(f"❌ Compra {id_compra} no encontrada")
                return False
            
            estado_anterior = getattr(compra, 'estado', 'Sin estado')
            compra.estado = nuevo_estado
            
            db.commit()
            print(f"✅ Estado de compra {id_compra} cambiado de '{estado_anterior}' a '{nuevo_estado}'")
            return True
            
    except Exception as e:
        print(f"❌ Error al actualizar estado de compra: {e}")
        return False

def cancelar_compra(id_compra: int) -> bool:
    """Cancelar compra y revertir stock si es necesario"""
    try:
        with get_session() as db:
            compra = db.query(Compra)\
                .options(selectinload(Compra.detalles))\
                .filter_by(id_compra=id_compra)\
                .first()
            
            if not compra:
                print(f"❌ Compra {id_compra} no encontrada")
                return False
            
            # Revertir el stock agregado cuando se creó la compra
            if getattr(compra, 'estado', 'Pendiente') in ["Pendiente", "Recibida"]:
                for detalle in compra.detalles:
                    producto = db.query(Producto).filter_by(id_producto=detalle.id_producto).first()
                    if producto:
                        stock_anterior = producto.stock
                        producto.stock -= detalle.cantidad
                        print(f"✅ Stock de {producto.nombre} reducido en {detalle.cantidad}: {stock_anterior} → {producto.stock}")
            
            compra.estado = "Cancelada"
            db.commit()
            print(f"✅ Compra {id_compra} cancelada exitosamente")
            return True
            
    except Exception as e:
        print(f"❌ Error al cancelar compra: {e}")
        return False

def calcular_precio_promedio_producto(id_producto: int) -> float:
    """Calcular precio promedio de compra de un producto"""
    try:
        with get_session() as db:
            # Obtener las últimas 10 compras del producto
            detalles = db.query(DetalleCompra)\
                .filter(DetalleCompra.id_producto == id_producto)\
                .order_by(DetalleCompra.id_detalle_compra.desc())\
                .limit(10)\
                .all()
            
            if detalles:
                precio_promedio = sum(d.costo_unitario for d in detalles) / len(detalles)
                return precio_promedio
            
            return 10.0  # Precio por defecto si no hay historial
    except Exception as e:
        print(f"Error al calcular precio promedio: {e}")
        return 10.0

def obtener_proveedores() -> List[Proveedor]:
    """Obtener todos los proveedores"""
    try:
        with get_session() as db:
            proveedores = db.query(Proveedor).order_by(Proveedor.nombre).all()
            return proveedores
    except Exception as e:
        print(f"Error al obtener proveedores: {e}")
        return []

def obtener_compras_del_mes() -> List[Compra]:
    """Obtener compras del mes actual"""
    try:
        with get_session() as db:
            inicio_mes = date.today().replace(day=1)
            compras = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .filter(Compra.fecha >= inicio_mes)\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
            
            return compras
    except Exception as e:
        print(f"Error al obtener compras del mes: {e}")
        return []

def obtener_compras_de_hoy() -> List[Compra]:
    """Obtener compras de hoy"""
    try:
        with get_session() as db:
            hoy = date.today()
            compras = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .filter(Compra.fecha == hoy)\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
            
            return compras
    except Exception as e:
        print(f"Error al obtener compras de hoy: {e}")
        return []

def contar_proveedores_activos() -> int:
    """Contar proveedores activos"""
    try:
        with get_session() as db:
            count = db.query(Proveedor).count()
            return count
    except Exception as e:
        print(f"Error al contar proveedores: {e}")
        return 0

def obtener_compras_por_periodo(fecha_inicio: date, fecha_fin: date, estado_filter: str) -> List[Compra]:
    """Obtener compras por período con filtro de estado"""
    try:
        with get_session() as db:
            query = db.query(Compra)\
                .options(
                    joinedload(Compra.proveedor),
                    selectinload(Compra.detalles).joinedload(DetalleCompra.producto)
                )\
                .filter(
                    Compra.fecha >= fecha_inicio,
                    Compra.fecha <= fecha_fin
                )
            
            if estado_filter != "Todos":
                query = query.filter(Compra.estado == estado_filter)
            
            compras = query.order_by(Compra.fecha.desc()).all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
                if hasattr(compra, 'detalles'):
                    for detalle in compra.detalles:
                        _ = detalle.producto.nombre if detalle.producto else None
            
            return compras
    except Exception as e:
        print(f"Error al obtener compras por período: {e}")
        return []

def obtener_compras_pendientes() -> List[Compra]:
    """Obtener compras con estado pendiente"""
    try:
        with get_session() as db:
            compras = db.query(Compra)\
                .options(
                    joinedload(Compra.proveedor),
                    selectinload(Compra.detalles)
                )\
                .filter(Compra.estado == "Pendiente")\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
                _ = len(compra.detalles) if hasattr(compra, 'detalles') else 0
            
            return compras
    except Exception as e:
        print(f"Error al obtener compras pendientes: {e}")
        return []

def buscar_compras_por_proveedor(id_proveedor: int, fecha_desde: date, fecha_hasta: date) -> List[Compra]:
    """Buscar compras por proveedor en un rango de fechas"""
    try:
        with get_session() as db:
            compras = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .filter(
                    Compra.id_proveedor == id_proveedor,
                    Compra.fecha >= fecha_desde,
                    Compra.fecha <= fecha_hasta
                )\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
            
            return compras
    except Exception as e:
        print(f"Error al buscar compras por proveedor: {e}")
        return []

def buscar_compras_por_producto(id_producto: int) -> List[Compra]:
    """Buscar compras que incluyen un producto específico"""
    try:
        with get_session() as db:
            compras = db.query(Compra)\
                .options(
                    joinedload(Compra.proveedor),
                    selectinload(Compra.detalles).joinedload(DetalleCompra.producto)
                )\
                .join(DetalleCompra)\
                .filter(DetalleCompra.id_producto == id_producto)\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
                if hasattr(compra, 'detalles'):
                    for detalle in compra.detalles:
                        _ = detalle.producto.nombre if detalle.producto else None
            
            return compras
    except Exception as e:
        print(f"Error al buscar compras por producto: {e}")
        return []

def buscar_compras_por_rango_precio(precio_min: float, precio_max: float) -> List[Compra]:
    """Buscar compras por rango de precio total"""
    try:
        with get_session() as db:
            compras = db.query(Compra)\
                .options(joinedload(Compra.proveedor))\
                .filter(
                    Compra.costo_total >= precio_min,
                    Compra.costo_total <= precio_max
                )\
                .order_by(Compra.fecha.desc())\
                .all()
            
            # Forzar carga de relaciones
            for compra in compras:
                _ = compra.proveedor.nombre if compra.proveedor else None
            
            return compras
    except Exception as e:
        print(f"Error al buscar compras por rango de precio: {e}")
        return []

def obtener_estadisticas_compras():
    """Obtener estadísticas generales de compras"""
    try:
        with get_session() as db:
            total_compras = db.query(Compra).count()
            compras_pendientes = db.query(Compra).filter(Compra.estado == "Pendiente").count()
            compras_recibidas = db.query(Compra).filter(Compra.estado == "Recibida").count()
            
            # Total gastado este mes
            inicio_mes = date.today().replace(day=1)
            total_mes = db.query(db.func.sum(Compra.costo_total))\
                .filter(Compra.fecha >= inicio_mes)\
                .scalar() or 0
            
            return {
                'total_compras': total_compras,
                'compras_pendientes': compras_pendientes,
                'compras_recibidas': compras_recibidas,
                'total_gastado_mes': float(total_mes)
            }
    except Exception as e:
        print(f"Error al obtener estadísticas: {e}")
        return {
            'total_compras': 0,
            'compras_pendientes': 0,
            'compras_recibidas': 0,
            'total_gastado_mes': 0.0
        }
    