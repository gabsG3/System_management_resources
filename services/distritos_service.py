from typing import List
from database.connection import get_session
from database.models import Distrito

def obtener_distritos() -> List[Distrito]:
    """Obtener todos los distritos disponibles"""
    try:
        with get_session() as db:
            distritos = db.query(Distrito).order_by(Distrito.nombre).all()
            print(f"✅ Se cargaron {len(distritos)} distritos")
            return distritos
    except Exception as e:
        print(f"❌ Error al obtener distritos: {e}")
        return []