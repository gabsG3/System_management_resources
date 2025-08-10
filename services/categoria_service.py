from database.connection import get_session
from database.models import CategoriaProducto
from typing import List, Optional
from sqlalchemy import text
import traceback

def obtener_categorias() -> List[CategoriaProducto]:
    """Obtiene todas las categorías de la base de datos"""
    try:
        db = get_session()
        categorias = db.query(CategoriaProducto).all()
        db.close()
        return categorias
    except Exception as e:
        print(f"Error al obtener categorías: {e}")
        return []

def obtener_categoria_por_id(id_categoria: int) -> Optional[CategoriaProducto]:
    """Obtiene una categoría específica por su ID"""
    try:
        db = get_session()
        categoria = db.query(CategoriaProducto).filter_by(id_categoria=id_categoria).first()
        db.close()
        return categoria
    except Exception as e:
        print(f"Error al obtener categoría: {e}")
        return None

def agregar_categoria(categoria_data: dict):
    """Agrega una nueva categoría a la base de datos y devuelve (ok, error_msg)"""
    print("🔍 INICIANDO DIAGNÓSTICO DE CREACIÓN DE CATEGORÍA")
    print("=" * 50)
    
    try:
        print(f"✅ Datos recibidos: {categoria_data}")
        
        db = get_session()
        print("✅ Conexión a BD establecida correctamente")
        
        nueva_categoria = CategoriaProducto(**categoria_data)
        print(f"✅ Modelo creado: {nueva_categoria}")
        
        db.add(nueva_categoria)
        print("✅ Agregado a la sesión")
        
        db.commit()
        print("✅ COMMIT exitoso - Categoría guardada en MySQL")
        
        db.close()
        print("✅ Conexión cerrada correctamente")
        print("🎉 CATEGORÍA CREADA EXITOSAMENTE")
        print("=" * 50)
        return True, None
        
    except Exception as e:
        import traceback
        error_msg = f"{type(e).__name__}: {str(e)}"
        print("❌ ERROR DURANTE LA CREACIÓN:")
        print(error_msg)
        print(traceback.format_exc())
        
        if 'db' in locals():
            try:
                db.rollback()
                db.close()
                print("✅ Rollback completado")
            except Exception as rollback_error:
                print(f"❌ Error en rollback: {rollback_error}")
        
        return False, error_msg


def actualizar_categoria(id_categoria: int, categoria_data: dict) -> bool:
    """Actualiza una categoría existente en la base de datos"""
    print(f"🔍 ACTUALIZANDO CATEGORÍA ID: {id_categoria}")
    print(f"📝 Datos: {categoria_data}")
    
    try:
        db = get_session()
        categoria = db.query(CategoriaProducto).filter_by(id_categoria=id_categoria).first()
        
        if not categoria:
            print(f"❌ No se encontró la categoría con ID: {id_categoria}")
            db.close()
            return False
        
        print(f"✅ Categoría encontrada: {categoria.nombre}")
        
        # Actualizar los campos de la categoría
        for campo, valor in categoria_data.items():
            if hasattr(categoria, campo):
                valor_anterior = getattr(categoria, campo)
                setattr(categoria, campo, valor)
                print(f"   - {campo}: '{valor_anterior}' → '{valor}'")
            else:
                print(f"⚠️ Advertencia: El campo '{campo}' no existe en el modelo")
        
        db.commit()
        db.close()
        print("✅ Categoría actualizada exitosamente")
        return True
        
    except Exception as e:
        print(f"❌ Error al actualizar categoría: {e}")
        print(traceback.format_exc())
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def eliminar_categoria(id_categoria: int) -> bool:
    """Elimina una categoría de la base de datos"""
    print(f"🗑️ ELIMINANDO CATEGORÍA ID: {id_categoria}")
    
    try:
        db = get_session()
        categoria = db.query(CategoriaProducto).filter_by(id_categoria=id_categoria).first()
        
        if not categoria:
            print(f"❌ No se encontró la categoría con ID: {id_categoria}")
            db.close()
            return False
        
        print(f"✅ Categoría encontrada: {categoria.nombre}")
        db.delete(categoria)
        db.commit()
        db.close()
        print("✅ Categoría eliminada exitosamente")
        return True
        
    except Exception as e:
        print(f"❌ Error al eliminar categoría: {e}")
        print(traceback.format_exc())
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

def categoria_existe(nombre: str, excluir_id: Optional[int] = None) -> bool:
    """Verifica si una categoría con el nombre dado ya existe"""
    try:
        db = get_session()
        query = db.query(CategoriaProducto).filter_by(nombre=nombre)
        
        if excluir_id:
            query = query.filter(CategoriaProducto.id_categoria != excluir_id)
        
        categoria = query.first()
        db.close()
        existe = categoria is not None
        print(f"🔍 Verificando si existe '{nombre}': {'SÍ' if existe else 'NO'}")
        return existe
        
    except Exception as e:
        print(f"❌ Error al verificar si la categoría existe: {e}")
        if 'db' in locals():
            db.close()
        return False

def obtener_categorias_activas() -> List[CategoriaProducto]:
    """Obtiene solo las categorías con estado 'Activo'"""
    try:
        db = get_session()
        categorias = db.query(CategoriaProducto).filter_by(estado='Activo').all()
        db.close()
        return categorias
    except Exception as e:
        print(f"Error al obtener categorías activas: {e}")
        return []

def contar_productos_por_categoria(id_categoria: int) -> int:
    """Cuenta cuántos productos tiene una categoría específica"""
    try:
        from database.models import Producto
        
        db = get_session()
        count = db.query(Producto).filter_by(id_categoria=id_categoria).count()
        db.close()
        return count
        
    except Exception as e:
        print(f"Error al contar productos de la categoría: {e}")
        if 'db' in locals():
            db.close()
        return 0
