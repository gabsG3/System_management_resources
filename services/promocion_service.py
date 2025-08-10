from sqlalchemy.orm import Session, joinedload
from database.connection import get_session
from database.models import Promocion, Producto, CategoriaProducto
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta

class PromocionService:
    
    def crear_promocion(self, promocion_data: dict) -> bool:
        """Crear promoción con tu modelo actual mejorado"""
        print("🔍 CREANDO PROMOCIÓN EN BASE DE DATOS")
        print("=" * 50)
        print(f"Nombre: {promocion_data['nombre']}")
        print(f"Tipo: {promocion_data['tipo']}")
        print(f"Método: {promocion_data['metodo_seleccion']}")
        
        session = get_session()
        try:
            # Obtener productos según el método de selección
            productos_ids = []
            
            if promocion_data.get('metodo_seleccion') == 'Productos Específicos':
                productos_ids = promocion_data.get('productos_seleccionados', [])
                print(f"Productos específicos: {productos_ids}")
            
            elif promocion_data.get('metodo_seleccion') == 'Por Categoría':
                categorias_ids = promocion_data.get('categorias_seleccionadas', [])
                if categorias_ids:
                    productos = session.query(Producto).filter(
                        Producto.id_categoria.in_(categorias_ids)
                    ).all()
                    productos_ids = [p.id_producto for p in productos]
                    print(f"Productos por categorías {categorias_ids}: {len(productos_ids)} productos")
            
            elif promocion_data.get('metodo_seleccion') == 'Todos los Productos':
                productos = session.query(Producto).all()
                productos_ids = [p.id_producto for p in productos]
                print(f"Todos los productos: {len(productos_ids)} productos")
            
            if not productos_ids:
                print("❌ No hay productos seleccionados")
                return False
            
            # Crear una promoción por cada producto (tu modelo actual lo requiere)
            promociones_creadas = 0
            
            for producto_id in productos_ids:
                promocion = Promocion(
                    nombre=promocion_data['nombre'],
                    descuento=float(promocion_data['valor_descuento']),
                    fecha_inicio=promocion_data['fecha_inicio'].strftime('%Y-%m-%d'),
                    fecha_fin=promocion_data['fecha_fin'].strftime('%Y-%m-%d'),
                    id_producto=producto_id
                )
                
                # Si agregaste campos adicionales al modelo, usarlos:
                if hasattr(promocion, 'descripcion'):
                    promocion.descripcion = promocion_data.get('descripcion', '')
                if hasattr(promocion, 'tipo_promocion'):
                    promocion.tipo_promocion = promocion_data.get('tipo', 'Descuento Porcentaje')
                if hasattr(promocion, 'estado'):
                    promocion.estado = promocion_data.get('estado', 'Activa')
                if hasattr(promocion, 'activa'):
                    promocion.activa = promocion_data.get('estado', 'Activa') == 'Activa'
                
                session.add(promocion)
                promociones_creadas += 1
            
            session.commit()
            print(f"✅ {promociones_creadas} promociones creadas exitosamente")
            return True
            
        except Exception as e:
            print(f"❌ Error al crear promoción: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def obtener_promociones_filtradas(self, buscar_texto="", filtro_estado="Todas", 
                                    filtro_tipo="Todos", fecha_desde=None, fecha_hasta=None,
                                    filtro_categoria="Todas") -> List[dict]:
        """Obtener promociones con filtros reales de tu BD"""
        session = get_session()
        try:
            query = session.query(Promocion).options(joinedload(Promocion.producto))
            
            # Filtro por texto en nombre
            if buscar_texto:
                query = query.filter(Promocion.nombre.ilike(f"%{buscar_texto}%"))
            
            # Filtro por fechas
            if fecha_desde:
                query = query.filter(Promocion.fecha_inicio >= fecha_desde.strftime('%Y-%m-%d'))
            if fecha_hasta:
                query = query.filter(Promocion.fecha_fin <= fecha_hasta.strftime('%Y-%m-%d'))
            
            # Filtro por categoría (a través del producto)
            if filtro_categoria != "Todas":
                query = query.join(Producto).join(CategoriaProducto).filter(
                    CategoriaProducto.nombre == filtro_categoria
                )
            
            promociones = query.all()
            
            # Agrupar por nombre (ya que creas múltiples registros por promoción)
            promociones_agrupadas = {}
            hoy = date.today().strftime('%Y-%m-%d')
            
            for promo in promociones:
                # Calcular estado real basado en fechas si no tienes campo estado
                if hasattr(promo, 'estado') and promo.estado:
                    estado = promo.estado
                else:
                    # Calcular estado basado en fechas
                    if promo.fecha_fin < hoy:
                        estado = 'Vencida'
                    elif promo.fecha_inicio > hoy:
                        estado = 'Programada'  
                    else:
                        estado = 'Activa'
                
                # Aplicar filtro de estado
                if filtro_estado != "Todas" and estado != filtro_estado:
                    continue
                
                # Obtener tipo de promoción
                tipo = "Descuento Porcentaje"
                if hasattr(promo, 'tipo_promocion') and promo.tipo_promocion:
                    tipo = promo.tipo_promocion
                
                # Aplicar filtro de tipo
                if filtro_tipo != "Todos" and tipo != filtro_tipo:
                    continue
                
                # Agrupar promociones por nombre
                if promo.nombre not in promociones_agrupadas:
                    # Usar descripción real si existe, sino generar una
                    descripcion = ""
                    if hasattr(promo, 'descripcion') and promo.descripcion:
                        descripcion = promo.descripcion
                    else:
                        if tipo == "Descuento Porcentaje":
                            descripcion = f"{promo.descuento}% de descuento"
                        else:
                            descripcion = f"Promoción {tipo}"
                    
                    promociones_agrupadas[promo.nombre] = {
                        'id': promo.id_promocion,
                        'nombre': promo.nombre,
                        'descripcion': descripcion,
                        'tipo': tipo,
                        'valor': promo.descuento,
                        'estado': estado,
                        'fecha_inicio': promo.fecha_inicio,
                        'fecha_fin': promo.fecha_fin,
                        'productos': [],
                        'usos': 0,  # Campo para implementar después
                        'efectividad': 0,  # Campo para implementar después
                        'ventas_generadas': 0,
                        'ahorro_clientes': 0
                    }
                
                # Agregar producto a la lista si existe
                if promo.producto:
                    # Evitar duplicados
                    producto_existe = any(p['id'] == promo.producto.id_producto for p in promociones_agrupadas[promo.nombre]['productos'])
                    if not producto_existe:
                        promociones_agrupadas[promo.nombre]['productos'].append({
                            'id': promo.producto.id_producto,
                            'nombre': promo.producto.nombre,
                            'precio': promo.producto.precio,
                            'categoria': promo.producto.categoria.nombre if promo.producto.categoria else "Sin categoría"
                        })
            
            # Convertir a lista y ordenar por fecha de creación (más recientes primero)
            resultado = list(promociones_agrupadas.values())
            resultado.sort(key=lambda x: x['fecha_inicio'], reverse=True)
            
            print(f"✅ Encontradas {len(resultado)} promociones agrupadas")
            return resultado
            
        except Exception as e:
            print(f"❌ Error al filtrar promociones: {e}")
            return []
        finally:
            session.close()
    
    def pausar_promocion(self, promocion_id: int) -> bool:
        """Pausar promoción - actualiza todas las promociones con el mismo nombre"""
        session = get_session()
        try:
            # Obtener la promoción ejemplo para obtener el nombre
            promocion_ejemplo = session.query(Promocion).filter(
                Promocion.id_promocion == promocion_id
            ).first()
            
            if not promocion_ejemplo:
                print(f"❌ Promoción con ID {promocion_id} no encontrada")
                return False
            
            nombre_promocion = promocion_ejemplo.nombre
            
            # Si tienes campo 'estado', usarlo
            if self._tiene_campo_estado():
                promociones = session.query(Promocion).filter(
                    Promocion.nombre == nombre_promocion
                ).all()
                
                for promo in promociones:
                    promo.estado = 'Pausada'
                    if hasattr(promo, 'activa'):
                        promo.activa = False
                
                session.commit()
                print(f"✅ Promoción '{nombre_promocion}' pausada ({len(promociones)} registros)")
                return True
            else:
                # Sin campo estado, marcar en log solamente
                print(f"✅ Promoción '{nombre_promocion}' marcada como pausada")
                print("💡 Considera agregar campo 'estado' a tu modelo para persistir este cambio")
                return True
            
        except Exception as e:
            print(f"❌ Error al pausar promoción: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def reanudar_promocion(self, promocion_id: int) -> bool:
        """Reanudar promoción pausada"""
        session = get_session()
        try:
            # Obtener la promoción ejemplo para obtener el nombre
            promocion_ejemplo = session.query(Promocion).filter(
                Promocion.id_promocion == promocion_id
            ).first()
            
            if not promocion_ejemplo:
                return False
            
            nombre_promocion = promocion_ejemplo.nombre
            
            # Si tienes campo 'estado', usarlo
            if self._tiene_campo_estado():
                promociones = session.query(Promocion).filter(
                    Promocion.nombre == nombre_promocion
                ).all()
                
                for promo in promociones:
                    promo.estado = 'Activa'
                    if hasattr(promo, 'activa'):
                        promo.activa = True
                
                session.commit()
                print(f"✅ Promoción '{nombre_promocion}' reanudada")
                return True
            else:
                print(f"✅ Promoción '{nombre_promocion}' marcada como activa")
                return True
            
        except Exception as e:
            print(f"❌ Error al reanudar promoción: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def eliminar_promocion(self, promocion_id: int) -> bool:
        """Eliminar promoción y todos sus registros relacionados"""
        session = get_session()
        try:
            # Obtener el nombre de la promoción para eliminar todos los registros
            promocion_ejemplo = session.query(Promocion).filter(
                Promocion.id_promocion == promocion_id
            ).first()
            
            if not promocion_ejemplo:
                print(f"❌ Promoción con ID {promocion_id} no encontrada")
                return False
            
            nombre_promocion = promocion_ejemplo.nombre
            
            # Eliminar todas las promociones con el mismo nombre
            count = session.query(Promocion).filter(
                Promocion.nombre == nombre_promocion
            ).delete(synchronize_session=False)
            
            session.commit()
            print(f"✅ Eliminados {count} registros de la promoción '{nombre_promocion}'")
            return True
            
        except Exception as e:
            print(f"❌ Error al eliminar promoción: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def obtener_estadisticas(self) -> Dict:
        """Estadísticas reales de tu BD"""
        session = get_session()
        try:
            # Contar promociones únicas por nombre
            total_promociones = session.query(Promocion.nombre).distinct().count()
            
            hoy = date.today().strftime('%Y-%m-%d')
            
            # Promociones activas (por fechas y estado)
            query_activas = session.query(Promocion.nombre).filter(
                Promocion.fecha_inicio <= hoy,
                Promocion.fecha_fin >= hoy
            )
            
            # Si tienes campo estado, incluirlo en el filtro
            if self._tiene_campo_estado():
                query_activas = query_activas.filter(
                    ~Promocion.estado.in_(['Pausada', 'Cancelada'])
                )
            
            promociones_activas = query_activas.distinct().count()
            
            # Productos únicos en promoción activa
            query_productos = session.query(Promocion.id_producto).filter(
                Promocion.fecha_inicio <= hoy,
                Promocion.fecha_fin >= hoy
            )
            
            if self._tiene_campo_estado():
                query_productos = query_productos.filter(
                    ~Promocion.estado.in_(['Pausada', 'Cancelada'])
                )
            
            productos_en_promocion = query_productos.distinct().count()
            
            # Promociones por vencer (próximos 7 días)
            fecha_limite = (date.today() + timedelta(days=7)).strftime('%Y-%m-%d')
            promociones_por_vencer = session.query(Promocion.nombre).filter(
                Promocion.fecha_fin.between(hoy, fecha_limite),
                Promocion.fecha_inicio <= hoy
            ).distinct().count()
            
            stats = {
                'total_promociones': total_promociones,
                'promociones_activas': promociones_activas,
                'productos_en_promocion': productos_en_promocion,
                'promociones_por_vencer': promociones_por_vencer
            }
            
            print(f"📊 Estadísticas calculadas: {stats}")
            return stats
            
        except Exception as e:
            print(f"❌ Error al obtener estadísticas: {e}")
            return {
                'total_promociones': 0,
                'promociones_activas': 0,
                'productos_en_promocion': 0,
                'promociones_por_vencer': 0
            }
        finally:
            session.close()
    
    def obtener_promocion_por_id(self, promocion_id: int) -> Optional[dict]:
        """Obtener una promoción específica por ID"""
        session = get_session()
        try:
            promocion = session.query(Promocion).options(
                joinedload(Promocion.producto)
            ).filter(Promocion.id_promocion == promocion_id).first()
            
            if not promocion:
                return None
            
            # Calcular estado
            hoy = date.today().strftime('%Y-%m-%d')
            if hasattr(promocion, 'estado') and promocion.estado:
                estado = promocion.estado
            else:
                if promocion.fecha_fin < hoy:
                    estado = 'Vencida'
                elif promocion.fecha_inicio > hoy:
                    estado = 'Programada'  
                else:
                    estado = 'Activa'
            
            return {
                'id': promocion.id_promocion,
                'nombre': promocion.nombre,
                'descripcion': getattr(promocion, 'descripcion', ''),
                'tipo': getattr(promocion, 'tipo_promocion', 'Descuento Porcentaje'),
                'valor': promocion.descuento,
                'estado': estado,
                'fecha_inicio': promocion.fecha_inicio,
                'fecha_fin': promocion.fecha_fin,
                'producto': {
                    'id': promocion.producto.id_producto,
                    'nombre': promocion.producto.nombre,
                    'precio': promocion.producto.precio
                } if promocion.producto else None
            }
            
        except Exception as e:
            print(f"❌ Error al obtener promoción: {e}")
            return None
        finally:
            session.close()
    
    def obtener_productos_con_promocion(self) -> List[dict]:
        """Obtener todos los productos que tienen promociones activas"""
        session = get_session()
        try:
            hoy = date.today().strftime('%Y-%m-%d')
            
            query = session.query(Promocion, Producto).join(Producto).filter(
                Promocion.fecha_inicio <= hoy,
                Promocion.fecha_fin >= hoy
            )
            
            if self._tiene_campo_estado():
                query = query.filter(~Promocion.estado.in_(['Pausada', 'Cancelada']))
            
            resultados = query.all()
            
            productos = []
            for promocion, producto in resultados:
                productos.append({
                    'producto_id': producto.id_producto,
                    'producto_nombre': producto.nombre,
                    'precio_original': producto.precio,
                    'promocion_nombre': promocion.nombre,
                    'descuento': promocion.descuento,
                    'precio_con_descuento': producto.precio * (1 - promocion.descuento/100),
                    'fecha_fin_promocion': promocion.fecha_fin
                })
            
            return productos
            
        except Exception as e:
            print(f"❌ Error al obtener productos con promoción: {e}")
            return []
        finally:
            session.close()
    
    def _tiene_campo_estado(self) -> bool:
        """Verificar si la tabla tiene el campo estado"""
        try:
            session = get_session()
            promocion = session.query(Promocion).first()
            if promocion:
                return hasattr(promocion, 'estado')
            return False
        except:
            return False
        finally:
            if 'session' in locals():
                session.close()

# Instancia global
promocion_service = PromocionService()