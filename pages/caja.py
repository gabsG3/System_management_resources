import streamlit as st
from services.caja_services import abrir_caja, cerrar_caja, obtener_caja_abierta
from datetime import datetime

def barra_superior(cajero_nombre, turno):
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        # st.image("logo_farmacia.png", width=80)  # Línea removida porque da error
        pass
    with col2:
        st.markdown(f"### Cajero: {cajero_nombre} | Turno: {turno}")
    with col3:
        if st.button("Cerrar Sesión"):
            st.session_state.clear()
            st.rerun()

def gestion_caja():
    st.header("💰 Gestión de Caja")
    
    # ID del empleado (en producción esto vendría de la sesión/autenticación)
    id_empleado = 1  # Cambiar por el ID real del cajero logueado
    
    # Verificar estado de caja
    try:
        caja_actual = obtener_caja_abierta(id_empleado)
    except Exception as e:
        st.error(f"Error al consultar caja: {e}")
        return
    
    if caja_actual:
        mostrar_caja_abierta(caja_actual)
    else:
        mostrar_formulario_apertura(id_empleado)

def mostrar_caja_abierta(caja):
    """Muestra información de la caja abierta y permite cerrarla"""
    st.success("✅ **Caja Abierta**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"""
        **ID Caja:** {caja.id_caja}
        **Empleado:** {caja.id_empleado}
        **Saldo Inicial:** S/. {caja.saldo_inicial:.2f}
        **Fecha Apertura:** {caja.fecha_apertura.strftime('%Y-%m-%d %H:%M:%S')}
        **Estado:** {caja.estado.upper()}
        """)
    
    with col2:
        st.write("### Cerrar Caja")
        
        # Calcular saldo sugerido (saldo inicial + ventas del día)
        # Aquí podrías agregar lógica para calcular ventas del día
        saldo_sugerido = caja.saldo_inicial  # Por ahora solo el inicial
        
        saldo_final = st.number_input(
            "Saldo Final", 
            min_value=0.0, 
            value=float(saldo_sugerido),
            step=0.01,
            format="%.2f"
        )
        
        if st.button("🔒 Cerrar Caja", type="primary"):
            try:
                cerrar_caja(caja.id_caja, saldo_final)
                st.success("✅ Caja cerrada correctamente")
                st.rerun()
            except Exception as e:
                st.error(f"Error al cerrar caja: {e}")

def mostrar_formulario_apertura(id_empleado):
    """Muestra formulario para abrir una nueva caja"""
    st.warning("⚠️ **No hay caja abierta**")
    st.info("Para poder realizar ventas, primero debes abrir una caja.")
    
    st.write("### Abrir Nueva Caja")
    
    col1, col2 = st.columns(2)
    
    with col1:
        saldo_inicial = st.number_input(
            "Saldo Inicial (S/.)", 
            min_value=0.0, 
            value=100.0,  # Valor por defecto
            step=0.01,
            format="%.2f",
            help="Monto en efectivo con el que inicias tu turno"
        )
    
    with col2:
        st.write("")  # Espacio
        st.write("")  # Espacio
        if st.button("🔓 Abrir Caja", type="primary", use_container_width=True):
            try:
                id_caja = abrir_caja(id_empleado, saldo_inicial)
                st.success(f"✅ Caja #{id_caja} abierta correctamente")
                st.info("Ya puedes realizar ventas")
                st.rerun()
            except ValueError as e:
                st.error(f"Error: {e}")
            except Exception as e:
                st.error(f"Error al abrir caja: {e}")

def mostrar_historial_cajas(id_empleado):
    """Muestra el historial de cajas del empleado (opcional)"""
    st.write("### 📊 Historial de Cajas")
    st.info("Esta funcionalidad se puede implementar más adelante")
    
    # Aquí podrías agregar una consulta para mostrar las últimas cajas cerradas
    # del empleado con sus saldos, fechas, etc.

def main():
    """Función principal del módulo de caja"""
    # Verificar autenticación (aquí deberías tener tu sistema de login)
    cajero_nombre = "Juan Pérez"  # Obtener del sistema de autenticación
    turno = "Mañana"  # Obtener del sistema de turnos
    
    # Mostrar barra superior
    barra_superior(cajero_nombre, turno)
    
    # Mostrar gestión de caja
    gestion_caja()
    
    # Mostrar historial (opcional)
    st.divider()
    # mostrar_historial_cajas(1)  # Descomenta si quieres mostrar historial

if __name__ == "__main__":
    main()