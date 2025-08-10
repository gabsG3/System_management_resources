import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import plotly.express as px 
from collections import Counter 
import random  
from services.empleado_service import obtener_empleados, agregar_empleado, obtener_empleado_por_id, actualizar_empleado, eliminar_empleado
from services.turno_service import obtener_turnos_empleado, crear_turno, obtener_turnos_hoy, eliminar_turno, obtener_historial_turnos
from services.sucursal_service import obtener_sucursales
from database.models import Empleado, TurnoEmpleado

def mostrar_pagina_empleados():
    st.markdown("""<style>
        .employee-card {background: #f8f9fa; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #007bff;}
        .turn-card {background: linear-gradient(90deg, #28a745 0%, #20c997 100%); color: white; padding: 0.8rem; border-radius: 0.5rem;}
        .alert-info {background-color: #d1ecf1; border: 1px solid #bee5eb; color: #0c5460; padding: 0.75rem; border-radius: 0.5rem;}
    </style>""", unsafe_allow_html=True)

    st.title("👨‍💼 Gestión de Empleados")
    st.sidebar.title("Opciones")
    menu = st.sidebar.radio(
        "Seleccionar Acción:",
        ["📋 Ver Empleados", "➕ Agregar Empleado", "✏️ Editar Empleado", "⏰ Gestión de Turnos"]
    )

    if menu == "📋 Ver Empleados":
        mostrar_lista_empleados()
    elif menu == "➕ Agregar Empleado":
        mostrar_agregar_empleado()
    elif menu == "✏️ Editar Empleado":
        mostrar_editar_empleado()
    elif menu == "⏰ Gestión de Turnos":
        mostrar_gestion_turnos()

def mostrar_lista_empleados():
    st.header("📋 Lista de Empleados")
    try:
        empleados = obtener_empleados()
        sucursales = obtener_sucursales()

        if empleados:
            # Filtros
            col_filter1, col_filter2, col_filter3 = st.columns(3)
            with col_filter1:
                sucursal_filter = st.selectbox(
                    "🏢 Filtrar por Sucursal:",
                    ["Todas"] + [str(suc.id_sucursal) for suc in sucursales] if sucursales else ["Todas"]
                )
            with col_filter2:
                buscar_nombre = st.text_input("🔍 Buscar por nombre:")
            with col_filter3:
                mostrar_turnos = st.checkbox("Mostrar turnos activos", value=False)

            # Filtrado
            empleados_filtrados = empleados
            if sucursal_filter != "Todas":
                empleados_filtrados = [emp for emp in empleados_filtrados if str(emp.id_sucursal) == sucursal_filter]
            if buscar_nombre:
                empleados_filtrados = [emp for emp in empleados_filtrados if buscar_nombre.lower() in f"{emp.nombre} {emp.apellido}".lower()]

            st.markdown(f"**Total de empleados:** {len(empleados_filtrados)}")

            # Tarjetas
            for empleado in empleados_filtrados:
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 2])  # Quité la cuarta columna
                    with col1:
                        st.markdown(f"""
                        <div class="employee-card">
                            <h4>👤 {empleado.nombre} {empleado.apellido}</h4>
                            <p><strong>DNI:</strong> {empleado.dni}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        sucursal_nombre = next((suc.nombre for suc in sucursales if suc.id_sucursal == empleado.id_sucursal), f"Sucursal {empleado.id_sucursal}") if sucursales else f"Sucursal {empleado.id_sucursal}"
                        st.markdown(f"""
                        <div class="alert-info">
                            <strong>🏢 Sucursal:</strong><br>
                            {sucursal_nombre}
                        </div>
                        """, unsafe_allow_html=True)
                    with col3:
                        try:
                            turnos_hoy = obtener_turnos_hoy()
                            turno_actual = next((t for t in turnos_hoy if t.id_empleado == empleado.id_empleado), None)
                            if turno_actual:
                                st.markdown(f"""
                                <div class="turn-card">
                                    <strong>En Turno</strong><br>
                                    {turno_actual.turno}<br>
                                    {turno_actual.hora_inicio} - {turno_actual.hora_fin}
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.info("Sin turno hoy")
                        except:
                            st.warning("Error al verificar turno")

            # Turnos activos
            if mostrar_turnos:
                st.markdown("---")
                st.subheader("⏰ Turnos Activos Hoy")
                try:
                    turnos_hoy = obtener_turnos_hoy()
                    if turnos_hoy:
                        turnos_data = []
                        for turno in turnos_hoy:
                            empleado = next((emp for emp in empleados if emp.id_empleado == turno.id_empleado), None)
                            turnos_data.append({
                                "Empleado": f"{empleado.nombre} {empleado.apellido}" if empleado else "N/A",
                                "DNI": empleado.dni if empleado else "N/A",
                                "Turno": turno.turno,
                                "Horario": f"{turno.hora_inicio} - {turno.hora_fin}",
                                "Sucursal": empleado.id_sucursal if empleado else "N/A"
                            })
                        st.dataframe(pd.DataFrame(turnos_data), use_container_width=True)
                    else:
                        st.info("No hay turnos programados para hoy")
                except Exception as e:
                    st.error(f"Error al cargar turnos: {str(e)}")
        else:
            st.info("🔍 No hay empleados registrados.")
    except Exception as e:
        st.error(f"❌ Error al cargar empleados: {str(e)}")


def mostrar_agregar_empleado():
    st.header("➕ Agregar Nuevo Empleado")

    # Formulario de registro
    with st.form("form_empleado", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("👤 Nombre *")
            dni = st.text_input("🆔 DNI *", max_chars=8)
        with col2:
            apellido = st.text_input("👤 Apellido *")
            try:
                sucursales = obtener_sucursales()
                if sucursales:
                    opciones_sucursales = [(suc.id_sucursal, suc.nombre) for suc in sucursales]
                    id_sucursal = st.selectbox(
                        "🏢 Sucursal *",
                        opciones_sucursales,
                        format_func=lambda x: x[1]
                    )[0]
                else:
                    st.error("⚠ No hay sucursales registradas. Registre una antes de agregar empleados.")
                    id_sucursal = None
            except:
                st.error("❌ Error al obtener las sucursales.")
                id_sucursal = None

        st.markdown("---")
        submitted = st.form_submit_button("💾 Guardar Empleado", use_container_width=True)

    # Lógica después de enviar el formulario
    if submitted:
        errores = []

        # Validaciones
        if not nombre.strip():
            errores.append("El nombre es obligatorio")
        if not apellido.strip():
            errores.append("El apellido es obligatorio")
        if not dni.strip():
            errores.append("El DNI es obligatorio")
        elif len(dni.strip()) != 8 or not dni.strip().isdigit():
            errores.append("El DNI debe tener exactamente 8 dígitos")

        try:
            empleados_existentes = obtener_empleados()
            if any(emp.dni == dni.strip() for emp in empleados_existentes):
                errores.append("Ya existe un empleado con este DNI")
        except:
            pass

        if id_sucursal is None:
            errores.append("Debe seleccionar una sucursal válida.")

        # Mostrar errores
        if errores:
            for error in errores:
                st.error(f"❌ {error}")
        else:
            # Insertar empleado
            try:
                empleado = Empleado(
                    nombre=nombre.strip().title(),
                    apellido=apellido.strip().title(),
                    dni=dni.strip(),
                    id_sucursal=id_sucursal
                )
                if agregar_empleado(empleado):
                    st.success("✅ Empleado agregado correctamente.")
                    st.info("💡 Puede crear un turno desde 'Gestión de Turnos'.")
                else:
                    st.error("❌ Error al agregar el empleado.")
            except Exception as e:
                st.error(f"❌ Error inesperado: {str(e)}")

def mostrar_editar_empleado():
    st.header("✏️ Editar Empleado")
    try:
        empleados = obtener_empleados()
        if empleados:
            empleado_seleccionado = st.selectbox(
                "🔍 Seleccionar empleado a editar:",
                empleados,
                format_func=lambda x: f"{x.nombre} {x.apellido} - DNI: {x.dni}"
            )

            if empleado_seleccionado:
                st.markdown("---")
                # ---------------------------
                # FORMULARIO DE EDICIÓN
                # ---------------------------
                with st.form("form_editar_empleado"):
                    col1, col2 = st.columns(2)
                    with col1:
                        nombre = st.text_input("👤 Nombre *", value=empleado_seleccionado.nombre)
                        dni = st.text_input("🆔 DNI *", value=empleado_seleccionado.dni, max_chars=8)
                    with col2:
                        apellido = st.text_input("👤 Apellido *", value=empleado_seleccionado.apellido)
                        try:
                            sucursales = obtener_sucursales()
                            if sucursales:
                                opciones_sucursales = [(suc.id_sucursal, suc.nombre) for suc in sucursales]
                                sucursal_actual = next((i for i, (id_suc, _) in enumerate(opciones_sucursales)
                                                        if id_suc == empleado_seleccionado.id_sucursal), 0)
                                id_sucursal = st.selectbox(
                                    "🏢 Sucursal *",
                                    opciones_sucursales,
                                    index=sucursal_actual,
                                    format_func=lambda x: x[1]
                                )[0]
                            else:
                                id_sucursal = st.number_input(
                                    "🏢 ID Sucursal *",
                                    value=empleado_seleccionado.id_sucursal
                                )
                        except:
                            id_sucursal = st.number_input(
                                "🏢 ID Sucursal *",
                                value=empleado_seleccionado.id_sucursal
                            )

                    col_btn1, col_btn2 = st.columns(2)
                    actualizar = col_btn1.form_submit_button("💾 Actualizar", use_container_width=True)
                    eliminar = col_btn2.form_submit_button("🗑️ Eliminar", use_container_width=True, type="secondary")

                # ---------------------------
                # LÓGICA DE ACTUALIZAR
                # ---------------------------
                if actualizar:
                    if not all([nombre.strip(), apellido.strip(), dni.strip()]):
                        st.error("❌ Todos los campos son obligatorios")
                    elif len(dni.strip()) != 8 or not dni.strip().isdigit():
                        st.error("❌ El DNI debe tener exactamente 8 dígitos")
                    else:
                        empleado_data = {
                            "nombre": nombre.strip().title(),
                            "apellido": apellido.strip().title(),
                            "dni": dni.strip(),
                            "id_sucursal": id_sucursal
                        }
                        if actualizar_empleado(empleado_seleccionado.id_empleado, empleado_data):
                            st.success("✅ Empleado actualizado correctamente")
                            st.rerun()
                        else:
                            st.error("❌ Error al actualizar empleado")

                # ---------------------------
                # CONFIRMACIÓN DE ELIMINACIÓN (con session_state)
                # ---------------------------
                if eliminar:
                    st.session_state.confirmar_eliminacion = empleado_seleccionado.id_empleado

                if st.session_state.get("confirmar_eliminacion") == empleado_seleccionado.id_empleado:
                    st.warning("⚠️ Esta acción eliminará permanentemente al empleado")
                    col_c, col_x = st.columns(2)
                    confirmar = col_c.button("✅ Confirmar Eliminación", type="primary")
                    cancelar = col_x.button("❌ Cancelar")

                    if confirmar:
                        if eliminar_empleado(empleado_seleccionado.id_empleado):
                            st.success("✅ Empleado eliminado correctamente")
                            st.session_state.pop("confirmar_eliminacion")
                            st.rerun()
                        else:
                            st.error("❌ Error al eliminar empleado")

                    if cancelar:
                        st.session_state.pop("confirmar_eliminacion")
                        st.info("❌ Eliminación cancelada")

        else:
            st.info("🔍 No hay empleados registrados para editar.")
    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")

def mostrar_gestion_turnos():
    st.header("⏰ Gestión de Turnos")
    tab1, tab2 = st.tabs(["📅 Turnos", "➕ Crear Turno"])  # Quité la pestaña "Historial"
    
    with tab1:
        st.subheader("📅 Turnos Programados para Hoy")
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        
        try:
            turnos_hoy = obtener_turnos_hoy()
            empleados = obtener_empleados()
            
            if turnos_hoy:
                st.markdown(f"**📊 Total de empleados trabajando hoy: {len(turnos_hoy)}**")
                
                for turno in turnos_hoy:
                    empleado = next((emp for emp in empleados if emp.id_empleado == turno.id_empleado), None)
                    
                    col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 1, 1])
                    
                    with col1:
                        st.write(f"👤 **{empleado.nombre} {empleado.apellido}**" if empleado else "👤 **Empleado desconocido**")
                    
                    with col2:
                        icono_turno = {"Mañana": "🌅", "Tarde": "🌇", "Noche": "🌙"}.get(turno.turno, "⏰")
                        st.write(f"{icono_turno} {turno.turno}")
                    
                    with col3:
                        st.write(f"🕐 {turno.hora_inicio} - {turno.hora_fin}")
                    
                    with col4:
                        estado = "🟢 Activo"  # Podrías agregar lógica para determinar el estado real
                        st.write(estado)
                    
                    with col5:
                        if st.button("❌", key=f"eliminar_turno_{turno.id_turno}", help="Eliminar turno"):
                            try:
                                if eliminar_turno(turno.id_turno):
                                    st.success("Turno eliminado")
                                    st.rerun()
                                else:
                                    st.error("Error al eliminar turno")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                
            else:
                st.info("📭 No hay turnos programados para hoy")
                st.markdown("💡 **Sugerencia:** Crear turnos desde la pestaña 'Crear Turno'")
                
        except Exception as e:
            st.error(f"❌ Error al cargar turnos: {str(e)}")
        
        st.markdown("---")
        st.subheader("📊 Historial de Turnos")
        
        try:
            if empleados:
                empleado_filtro = st.selectbox(
                    "👤 Filtrar por empleado (opcional):",
                    ["Todos"] + [f"{emp.nombre} {emp.apellido}" for emp in empleados]
                )
                
                id_empleado_filtrado = None
                if empleado_filtro != "Todos":
                    empleado_obj = next(emp for emp in empleados if f"{emp.nombre} {emp.apellido}" == empleado_filtro)
                    id_empleado_filtrado = empleado_obj.id_empleado
                
                historial = obtener_historial_turnos(id_empleado=id_empleado_filtrado)
                
                if historial:
                    import pandas as pd
                    datos = []
                    for turno in historial:
                        emp = next((e for e in empleados if e.id_empleado == turno.id_empleado), None)
                        datos.append({
                            "Empleado": f"{emp.nombre} {emp.apellido}" if emp else "Desconocido",
                            "Fecha": turno.fecha.strftime("%d/%m/%Y") if hasattr(turno.fecha, 'strftime') else turno.fecha,
                            "Turno": turno.turno,
                            "Hora Inicio": turno.hora_inicio,
                            "Hora Fin": turno.hora_fin,
                        })
                    df = pd.DataFrame(datos)
                    st.dataframe(df)
                else:
                    st.info("No hay registros de turnos para mostrar")
            
            else:
                st.info("No hay empleados para mostrar historial")
                
        except Exception as e:
            st.error(f"Error al cargar historial: {str(e)}")
    
    with tab2:
        st.subheader("➕ Crear Nuevo Turno")
        
        try:
            empleados = obtener_empleados()
            
            if empleados:
                with st.form("form_crear_turno"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        empleado_seleccionado = st.selectbox(
                            "👤 Seleccionar Empleado:",
                            empleados,
                            format_func=lambda x: f"{x.nombre} {x.apellido}"
                        )
                        
                        tipo_turno = st.selectbox("⏰ Tipo de Turno:", ["Mañana", "Tarde", "Noche"])
                    
                    with col2:
                        fecha_turno = st.date_input("📅 Fecha del Turno:", min_value=date.today())
                        
                        # Horarios predefinidos según el turno
                        horarios_default = {
                            "Mañana": ("08:00", "14:00"),
                            "Tarde": ("14:00", "20:00"),
                            "Noche": ("20:00", "02:00")
                        }
                        
                        hora_inicio_default, hora_fin_default = horarios_default[tipo_turno]
                        
                        col_hora1, col_hora2 = st.columns(2)
                        with col_hora1:
                            hora_inicio = st.time_input("🕐 Hora Inicio:", 
                                                      value=datetime.strptime(hora_inicio_default, "%H:%M").time())
                        with col_hora2:
                            hora_fin = st.time_input("🕐 Hora Fin:", 
                                                   value=datetime.strptime(hora_fin_default, "%H:%M").time())
                    
                    # Mostrar resumen
                    st.markdown("---")
                    st.markdown("**📋 Resumen del Turno:**")
                    st.info(f"👤 **Empleado:** {empleado_seleccionado.nombre} {empleado_seleccionado.apellido}\n"
                           f"📅 **Fecha:** {fecha_turno.strftime('%d/%m/%Y')}\n"
                           f"⏰ **Turno:** {tipo_turno}\n"
                           f"🕐 **Horario:** {hora_inicio.strftime('%H:%M')} - {hora_fin.strftime('%H:%M')}")
                    
                    crear = st.form_submit_button("💾 Crear Turno", use_container_width=True)
                    
                    if crear:
                        try:
                            # Verificar si ya existe un turno para ese empleado en esa fecha
                            turnos_existentes = obtener_turnos_empleado(empleado_seleccionado.id_empleado, 
                                                                      fecha_turno.strftime("%Y-%m-%d"))
                            
                            if turnos_existentes:
                                st.error("❌ El empleado ya tiene un turno programado para esa fecha")
                            else:
                                if crear_turno(
                                    empleado_seleccionado.id_empleado,
                                    fecha_turno.strftime("%Y-%m-%d"),
                                    hora_inicio.strftime("%H:%M"),
                                    hora_fin.strftime("%H:%M"),
                                    tipo_turno
                                ):
                                    st.success("✅ Turno creado correctamente")
                                    st.rerun()
                                else:
                                    st.error("❌ Error al crear el turno")
                                    
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            else:
                st.warning("⚠️ No hay empleados registrados. Agregue empleados primero.")
                
        except Exception as e:
            st.error(f"❌ Error al cargar empleados: {str(e)}")

def mostrar_dashboard_empleados():
    st.header("📊 Dashboard de Empleados")

    try:
        empleados = obtener_empleados()
        turnos_hoy = obtener_turnos_hoy()
        sucursales = obtener_sucursales()

        if not empleados:
            st.info("No hay datos para mostrar")
            return

        # === MÉTRICAS PRINCIPALES ===
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Empleados", len(empleados))
        with col2:
            st.metric("Trabajando Hoy", len(turnos_hoy) if turnos_hoy else 0)
        with col3:
            porcentaje = (len(turnos_hoy) / len(empleados) * 100) if empleados else 0
            st.metric("% Activos Hoy", f"{porcentaje:.1f}%")

        st.markdown("---")

        # === GRÁFICO: EMPLEADOS POR SUCURSAL ===
        sucursal_map = {suc.id_sucursal: suc.nombre for suc in sucursales} if sucursales else {}
        empleados_por_sucursal = Counter([sucursal_map.get(emp.id_sucursal, f"Sucursal {emp.id_sucursal}") for emp in empleados])
        df_sucursales = pd.DataFrame(list(empleados_por_sucursal.items()), columns=["Sucursal", "Cantidad"])

        fig_bar = px.bar(
            df_sucursales,
            x="Sucursal",
            y="Cantidad",
            color="Sucursal",
            title="📊 Empleados por Sucursal",
            text_auto=True
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # === GRÁFICO: ACTIVOS VS INACTIVOS HOY ===
        activos = len(turnos_hoy)
        inactivos = len(empleados) - activos
        df_estado = pd.DataFrame({
            "Estado": ["Activos", "Inactivos"],
            "Cantidad": [activos, inactivos]
        })

        fig_pie = px.pie(
            df_estado,
            values="Cantidad",
            names="Estado",
            title="📌 Distribución de Empleados Hoy",
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        st.plotly_chart(fig_pie, use_container_width=True)

        # === GRÁFICO: ASISTENCIA ÚLTIMOS 7 DÍAS (SIMULADO) ===
        fechas = pd.date_range(end=pd.Timestamp.today(), periods=7)
        asistencia = [random.randint(0, len(empleados)) for _ in range(7)]
        df_asistencia = pd.DataFrame({"Fecha": fechas, "Empleados Trabajando": asistencia})

        fig_line = px.line(
            df_asistencia,
            x="Fecha",
            y="Empleados Trabajando",
            title="📅 Asistencia en los Últimos 7 Días",
            markers=True
        )
        st.plotly_chart(fig_line, use_container_width=True)

    except Exception as e:
        st.error(f"Error: {str(e)}")

if __name__ == "__main__":
    mostrar_pagina_empleados()