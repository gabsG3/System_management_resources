from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from database.connection import get_session
from database.models import Producto, CategoriaProducto, Almacen
from typing import List, Optional, Dict
import pandas as pd

class ProductoService:
    
    def __init__(self):
        pass
    
    def obtener_productos(self, incluir_sin_stock: bool = True) -> List[Producto]:
        """Obtener todos los productos"""
        session = get_session()
        try:
            query = session.query(Producto).options(joinedload(Producto.categoria))
            if not incluir_sin_stock:
                query = query.filter(Producto.stock > 0)
            productos = query.all()
            return productos
        except Exception as e:
            print(f"Error al obtener productos: {e}")
            return []
        finally:
            session.close()
    
    def obtener_producto_por_id(self, id_producto: int) -> Optional[Producto]:
        """Obtener producto por ID"""
        session = get_session()
        try:
            producto = session.query(Producto).options(
                joinedload(Producto.categoria)
            ).filter(Producto.id_producto == id_producto).first()
            return producto
        except Exception as e:
            print(f"Error al obtener producto: {e}")
            return None
        finally:
            session.close()
    
    def agregar_producto(self, producto_data: dict) -> bool:
        """Agregar un nuevo producto"""
        session = get_session()
        try:
            # Verificar que la categoría existe
            categoria = session.query(CategoriaProducto).filter(
                CategoriaProducto.id_categoria == producto_data['id_categoria']
            ).first()
            
            if not categoria:
                print(f"Error: Categoría {producto_data['id_categoria']} no existe")
                return False
            
            producto = Producto(**producto_data)
            session.add(producto)
            session.commit()
            return True
        except Exception as e:
            print(f"Error al agregar producto: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def actualizar_producto(self, id_producto: int, producto_data: dict) -> bool:
        """Actualizar un producto existente"""
        session = get_session()
        try:
            producto = session.query(Producto).filter(
                Producto.id_producto == id_producto
            ).first()
            
            if not producto:
                return False
            
            # Actualizar campos
            for key, value in producto_data.items():
                if hasattr(producto, key):
                    setattr(producto, key, value)
            
            session.commit()
            return True
        except Exception as e:
            print(f"Error al actualizar producto: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def eliminar_producto(self, id_producto: int) -> bool:
        """Eliminar un producto"""
        session = get_session()
        try:
            producto = session.query(Producto).filter(
                Producto.id_producto == id_producto
            ).first()
            
            if not producto:
                return False
            
            session.delete(producto)
            session.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar producto: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def buscar_productos(self, termino: str) -> List[Producto]:
        """Buscar productos por nombre"""
        session = get_session()
        try:
            productos = session.query(Producto).options(
                joinedload(Producto.categoria)
            ).filter(
                Producto.nombre.ilike(f"%{termino}%")
            ).all()
            return productos
        except Exception as e:
            print(f"Error al buscar productos: {e}")
            return []
        finally:
            session.close()
    
    def obtener_productos_bajo_stock(self) -> List[Producto]:
        """Obtener productos que necesitan restock"""
        session = get_session()
        try:
            productos = session.query(Producto).options(
                joinedload(Producto.categoria)
            ).filter(Producto.stock <= 10).all()
            return productos
        except Exception as e:
            print(f"Error al obtener productos bajo stock: {e}")
            return []
        finally:
            session.close()
    
    def obtener_productos_por_categoria(self, id_categoria: int) -> List[Producto]:
        """Obtener productos por categoría"""
        session = get_session()
        try:
            productos = session.query(Producto).options(
                joinedload(Producto.categoria)
            ).filter(Producto.id_categoria == id_categoria).all()
            return productos
        except Exception as e:
            print(f"Error al obtener productos por categoría: {e}")
            return []
        finally:
            session.close()
    
    def actualizar_stock(self, id_producto: int, nueva_cantidad: int) -> bool:
        """Actualizar stock de un producto"""
        session = get_session()
        try:
            producto = session.query(Producto).filter(
                Producto.id_producto == id_producto
            ).first()
            
            if not producto:
                return False
            
            producto.stock = nueva_cantidad
            session.commit()
            return True
        except Exception as e:
            print(f"Error al actualizar stock: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def obtener_estadisticas_productos(self) -> Dict:
        """Obtener estadísticas de productos"""
        session = get_session()
        try:
            total_productos = session.query(Producto).count()
            productos_sin_stock = session.query(Producto).filter(Producto.stock == 0).count()
            productos_bajo_stock = session.query(Producto).filter(Producto.stock <= 10).count()
            
            # Valor total del inventario
            productos = session.query(Producto).all()
            valor_inventario = sum(p.precio * p.stock for p in productos)
            
            # Productos por categoría
            categorias_stats = session.query(
                CategoriaProducto.nombre,
                func.count(Producto.id_producto).label('cantidad')
            ).join(Producto).group_by(CategoriaProducto.nombre).all()
            
            return {
                'total_productos': total_productos,
                'productos_sin_stock': productos_sin_stock,
                'productos_bajo_stock': productos_bajo_stock,
                'valor_inventario': valor_inventario,
                'productos_por_categoria': dict(categorias_stats)
            }
        except Exception as e:
            print(f"Error al obtener estadísticas: {e}")
            return {}
        finally:
            session.close()
    
    def exportar_a_dataframe(self) -> pd.DataFrame:
        """Exportar productos a DataFrame"""
        productos = self.obtener_productos()
        data = []
        for producto in productos:
            data.append({
                'ID': producto.id_producto,
                'Nombre': producto.nombre,
                'Precio': producto.precio,
                'Stock': producto.stock,
                'Categoría': producto.categoria.nombre if producto.categoria else 'Sin categoría',
                'Necesita Restock': 'Sí' if producto.necesita_restock else 'No'
            })
        return pd.DataFrame(data)

# Servicio para Categorías
class CategoriaService:
    
    def obtener_categorias(self) -> List[CategoriaProducto]:
        """Obtener todas las categorías activas"""
        session = get_session()
        try:
            categorias = session.query(CategoriaProducto).filter(
                CategoriaProducto.estado == "Activo"
            ).all()
            return categorias
        except Exception as e:
            print(f"Error al obtener categorías: {e}")
            return []
        finally:
            session.close()
    
    def agregar_categoria(self, categoria_data: dict) -> bool:
        """Agregar nueva categoría"""
        session = get_session()
        try:
            categoria = CategoriaProducto(**categoria_data)
            session.add(categoria)
            session.commit()
            return True
        except Exception as e:
            print(f"Error al agregar categoría: {e}")
            session.rollback()
            return False
        finally:
            session.close()

def productos_bajo_stock(limite: int = 10) -> List:
    """Obtiene productos con stock bajo el límite especificado"""
    try:
        return producto_service.obtener_productos_bajo_stock()
    except Exception as e:
        print(f"Error al obtener productos bajo stock: {e}")
        return []
    
# Instancias globales
producto_service = ProductoService()
categoria_service = CategoriaService()

