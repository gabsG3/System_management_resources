from sqlalchemy.orm import Session
from database.connection import get_session
from database.models import TurnoEmpleado, Empleado
from datetime import datetime, date

def obtener_turnos_hoy():
    """Obtiene todos los turnos del día actual"""
    try:
        session = get_session()
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        
        turnos = session.query(TurnoEmpleado).filter(
            TurnoEmpleado.fecha == fecha_hoy
        ).all()
        
        session.close()
        return turnos
    except Exception as e:
        print(f"Error al obtener turnos de hoy: {e}")
        return []

def crear_turno(id_empleado, fecha, hora_inicio, hora_fin, tipo_turno):
    """Crea un nuevo turno para un empleado"""
    try:
        session = get_session()
        
        # Generar ID automáticamente
        ultimo_turno = session.query(TurnoEmpleado).order_by(TurnoEmpleado.id_turno.desc()).first()
        nuevo_id = (ultimo_turno.id_turno + 1) if ultimo_turno else 1
        
        nuevo_turno = TurnoEmpleado(
            id_turno=nuevo_id,
            id_empleado=id_empleado,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            turno=tipo_turno
        )
        
        session.add(nuevo_turno)
        session.commit()
        session.close()
        return True
    except Exception as e:
        print(f"Error al crear turno: {e}")
        return False

def obtener_turnos_empleado(id_empleado, fecha=None):
    """Obtiene turnos de un empleado específico, opcionalmente filtrado por fecha"""
    try:
        session = get_session()
        
        query = session.query(TurnoEmpleado).filter(
            TurnoEmpleado.id_empleado == id_empleado
        )
        
        if fecha:
            query = query.filter(TurnoEmpleado.fecha == fecha)
            
        turnos = query.all()
        session.close()
        return turnos
    except Exception as e:
        print(f"Error al obtener turnos del empleado: {e}")
        return []

def obtener_empleados_disponibles():
    """Obtiene empleados que no tienen turno hoy"""
    try:
        session = get_session()
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        
        # Subconsulta de empleados con turno hoy
        empleados_con_turno = session.query(TurnoEmpleado.id_empleado).filter(
            TurnoEmpleado.fecha == fecha_hoy
        ).subquery()
        
        # Empleados sin turno hoy
        empleados_disponibles = session.query(Empleado).filter(
            ~Empleado.id_empleado.in_(empleados_con_turno)
        ).all()
        
        session.close()
        return empleados_disponibles
    except Exception as e:
        print(f"Error al obtener empleados disponibles: {e}")
        return []

def eliminar_turno(id_turno):
    """Elimina un turno específico"""
    try:
        session = get_session()
        turno = session.query(TurnoEmpleado).filter(
            TurnoEmpleado.id_turno == id_turno
        ).first()
        
        if turno:
            session.delete(turno)
            session.commit()
            session.close()
            return True
        else:
            session.close()
            return False
    except Exception as e:
        print(f"Error al eliminar turno: {e}")
        return False
    
def obtener_historial_turnos(id_empleado=None):
    """Obtiene el historial completo de turnos, opcionalmente filtrado por empleado"""
    try:
        session = get_session()
        query = session.query(TurnoEmpleado)
        
        if id_empleado:
            query = query.filter(TurnoEmpleado.id_empleado == id_empleado)
        
        # Ordenar por fecha descendente para mostrar los últimos primero
        turnos = query.order_by(TurnoEmpleado.fecha.desc(), TurnoEmpleado.hora_inicio.desc()).all()
        session.close()
        return turnos
    except Exception as e:
        print(f"Error al obtener historial de turnos: {e}")
        return []

def obtener_estadisticas_turnos():
    """Obtiene estadísticas generales de turnos"""
    try:
        session = get_session()
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        
        total_turnos_hoy = session.query(TurnoEmpleado).filter(
            TurnoEmpleado.fecha == fecha_hoy
        ).count()
        
        turnos_por_tipo = session.query(
            TurnoEmpleado.turno,
            session.query(TurnoEmpleado).filter(
                TurnoEmpleado.fecha == fecha_hoy,
                TurnoEmpleado.turno == TurnoEmpleado.turno
            ).count()
        ).filter(TurnoEmpleado.fecha == fecha_hoy).group_by(TurnoEmpleado.turno).all()
        
        session.close()
        
        return {
            'total_hoy': total_turnos_hoy,
            'por_tipo': dict(turnos_por_tipo)
        }
    except Exception as e:
        print(f"Error al obtener estadísticas: {e}")
        return {'total_hoy': 0, 'por_tipo': {}}