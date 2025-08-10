from database.connection import get_session
from database.models import Caja
from datetime import datetime

def abrir_caja(id_empleado: int, saldo_inicial: float):
    session = get_session()
    try:
        # Verificar que no haya caja abierta para ese empleado
        caja_abierta = session.query(Caja).filter(
            Caja.id_empleado == id_empleado,
            Caja.estado == 'abierta'
        ).first()
        if caja_abierta:
            raise ValueError("Caja ya está abierta para este empleado.")
        
        caja = Caja(
            id_empleado=id_empleado,
            saldo_inicial=saldo_inicial,
            saldo_final=0.0,
            fecha_apertura=datetime.now(),
            fecha_cierre=None,
            estado='abierta'
        )
        session.add(caja)
        session.commit()
        return caja.id_caja
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def cerrar_caja(id_caja: int, saldo_final: float):
    session = get_session()
    try:
        caja = session.query(Caja).filter(Caja.id_caja == id_caja, Caja.estado == 'abierta').first()
        if not caja:
            raise ValueError("Caja no encontrada o ya cerrada.")
        
        caja.saldo_final = saldo_final
        caja.fecha_cierre = datetime.now()
        caja.estado = 'cerrada'
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def obtener_caja_abierta(id_empleado: int):
    session = get_session()
    try:
        caja = session.query(Caja).filter(
            Caja.id_empleado == id_empleado,
            Caja.estado == 'abierta'
        ).first()
        return caja
    finally:
        session.close()
