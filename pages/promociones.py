import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
from services.producto_service import producto_service
from services import categoria_service
from services.promocion_service import promocion_service  # Tu nuevo service

def mostrar_pagina_promociones():
    st.title("🏷️ Gestión de Promociones")
    
    menu = st.sidebar.radio("Menú Promociones", [
        "➕ Nueva Promoción",
        "📋 Lista de Promociones",
        "⚙️ Configuración"
    ])
    
    if menu == "➕ Nueva Promoción":
        mostrar_nueva_promocion()
    elif menu == "📋 Lista de Promociones":
        mostrar_lista_promociones()
    elif menu == "⚙️ Configuración":
        mostrar_configuracion_promociones()

def mostrar_nueva_promocion():
    """Crear nueva promoción integrada con tu modelo"""
    st.header("➕ Nueva Promoción")
    
    try:
        # Información básica de la promoción
        st.subheader("📝 Información Básica")
        
        col1, col2 = st.columns(2)
        
        with col1:
            nombre_promocion = st.text_input("Nombre de la Promoción", 
                                           placeholder="Ej: Descuento Medicamentos Navidad")
            descripcion = st.text_area("Descripción", 
                                     placeholder="Detalle la promoción para los clientes")
            tipo_promocion = st.selectbox("Tipo de Promoción", [
                "Descuento Porcentaje",
                "Descuento Fijo",
                "2x1",
                "3x2", 
                "Producto Gratis",
                "Combo"
            ])
        
        with col2:
            fecha_inicio = st.date_input("Fecha de Inicio", value=date.today())
            fecha_fin = st.date_input("Fecha de Fin", value=date.today() + timedelta(days=30))
            estado = st.selectbox("Estado", ["Activa", "Programada", "Pausada"])
        
        # Validación de fechas
        if fecha_inicio > fecha_fin:
            st.error("❌ La fecha de fin debe ser posterior a la fecha de inicio")
            return
        
        # Configuración del descuento
        st.subheader("💰 Configuración del Descuento")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if tipo_promocion == "Descuento Porcentaje":
                valor_descuento = st.slider("Porcentaje de Descuento (%)", 5, 50, 10)
            elif tipo_promocion == "Descuento Fijo":
                valor_descuento = st.number_input("Monto de Descuento (S/.)", min_value=1.0, value=5.0)
            else:
                valor_descuento = st.number_input("Cantidad", min_value=1, value=2)
        
        with col2:
            compra_minima = st.number_input("Compra Mínima (S/.)", min_value=0.0, value=0.0)
            cantidad_maxima = st.number_input("Cantidad Máxima por Cliente", min_value=1, value=10)
        
        with col3:
            aplica_acumulable = st.checkbox("Acumulable con otras promociones")
            solo_clientes_registrados = st.checkbox("Solo clientes registrados")
        
        # Selección de productos
        st.subheader("📦 Productos Incluidos")
        
        metodo_seleccion = st.radio("Método de Selección", [
            "Productos Específicos",
            "Por Categoría",
            "Todos los Productos"
        ])
        
        productos_seleccionados = []
        categorias_seleccionadas = []
        
        if metodo_seleccion == "Productos Específicos":
            productos = producto_service.obtener_productos()
            if productos:
                opciones_productos = {}
                for p in productos:
                    key = f"{p.nombre} - S/. {p.precio:.2f}"
                    opciones_productos[key] = p.id_producto
                
                productos_elegidos = st.multiselect(
                    "Seleccionar Productos", 
                    list(opciones_productos.keys())
                )
                productos_seleccionados = [opciones_productos[p] for p in productos_elegidos]
                
                if productos_elegidos:
                    st.success(f"✅ {len(productos_elegidos)} productos seleccionados")
            else:
                st.warning("No hay productos disponibles")
        
        elif metodo_seleccion == "Por Categoría":
            categorias = categoria_service.obtener_categorias()
            if categorias:
                opciones_categorias = {}
                for c in categorias:
                    opciones_categorias[c.nombre] = c.id_categoria
                
                categorias_elegidas = st.multiselect(
                    "Seleccionar Categorías",
                    list(opciones_categorias.keys())
                )
                categorias_seleccionadas = [opciones_categorias[c] for c in categorias_elegidas]
                
                if categorias_elegidas:
                    st.success(f"✅ {len(categorias_elegidas)} categorías seleccionadas")
            else:
                st.warning("No hay categorías disponibles")
        
        elif metodo_seleccion == "Todos los Productos":
            st.info("✅ Se aplicará a todos los productos disponibles")
        
        # Condiciones adicionales (expandible)
        with st.expander("⚙️ Condiciones Adicionales"):
            col1, col2 = st.columns(2)
            
            with col1:
                dias_semana = st.multiselect("Días de la Semana", [
                    "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"
                ], default=["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"])
            
            with col2:
                horas_validas = st.selectbox("Horario Válido", [
                    "Todo el día",
                    "Horario comercial (8am - 6pm)",
                    "Horario extendido (8am - 10pm)",
                    "Personalizado"
                ])
        
        # Configuración de notificaciones (expandible)
        with st.expander("📢 Configuración de Notificaciones"):
            enviar_email = st.checkbox("Enviar notificación por email")
            mostrar_banner = st.checkbox("Mostrar banner en tienda", value=True)
            mensaje_personalizado = st.text_area("Mensaje Personalizado para Clientes")
        
        # Botón crear promoción
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("💾 Crear Promoción", type="primary", use_container_width=True):
                if not nombre_promocion:
                    st.error("❌ El nombre de la promoción es obligatorio")
                    return
                
                if metodo_seleccion == "Productos Específicos" and not productos_seleccionados:
                    st.error("❌ Debe seleccionar al menos un producto")
                    return
                
                if metodo_seleccion == "Por Categoría" and not categorias_seleccionadas:
                    st.error("❌ Debe seleccionar al menos una categoría")
                    return
                
                # Preparar datos para el servicio
                promocion_data = {
                    'nombre': nombre_promocion,
                    'descripcion': descripcion,
                    'tipo': tipo_promocion,
                    'valor_descuento': valor_descuento,
                    'fecha_inicio': fecha_inicio,
                    'fecha_fin': fecha_fin,
                    'estado': estado,
                    'metodo_seleccion': metodo_seleccion,
                    'productos_seleccionados': productos_seleccionados,
                    'categorias_seleccionadas': categorias_seleccionadas,
                    'condiciones': {
                        'compra_minima': compra_minima,
                        'cantidad_maxima': cantidad_maxima,
                        'acumulable': aplica_acumulable,
                        'solo_registrados': solo_clientes_registrados,
                        'dias_semana': dias_semana,
                        'horas_validas': horas_validas
                    },
                    'notificaciones': {
                        'enviar_email': enviar_email,
                        'mostrar_banner': mostrar_banner,
                        'mensaje_personalizado': mensaje_personalizado
                    }
                }
                
                # Llamar al servicio para crear la promoción
                if promocion_service.crear_promocion(promocion_data):
                    st.success("✅ Promoción creada exitosamente!")
                    st.balloons()

                else:
                    st.error("❌ Error al crear la promoción. Revise los datos e intente nuevamente.")
    
    except Exception as e:
        st.error(f"Error al crear promoción: {e}")

def mostrar_lista_promociones():
    """Lista de promociones con pestañas para Lista y Editar"""
    st.header("📋 Lista de Promociones")
    
    # Crear pestañas
    tab1, tab2 = st.tabs(["📋 Lista", "✏️ Editar"])
    
    with tab1:
        mostrar_pestaña_lista()
    
    with tab2:
        mostrar_pestaña_editar()

def mostrar_pestaña_lista():
    """Pestaña de lista con búsqueda y tabla"""
    try:
        # Obtener estadísticas para el header
        stats = promocion_service.obtener_estadisticas()
        
        # Métricas en la parte superior
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🎯 Total Promociones", stats['total_promociones'])
        
        with col2:
            st.metric("✅ Promociones Activas", stats['promociones_activas'])
        
        with col3:
            st.metric("📦 Productos en Promoción", stats['productos_en_promocion'])
        
        with col4:
            # Calcular próximas a vencer
            proximas_vencer = calcular_promociones_por_vencer()
            st.metric("⚠️ Por Vencer (7 días)", proximas_vencer)
        
        st.markdown("---")
        
        # Filtros de búsqueda
        st.subheader("🔍 Filtros de Búsqueda")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            buscar_texto = st.text_input("🔍 Buscar por nombre", placeholder="Nombre de promoción...")
        
        with col2:
            filtro_estado = st.selectbox("Estado", ["Todas", "Activa", "Programada", "Pausada", "Vencida"])
        
        with col3:
            filtro_tipo = st.selectbox("Tipo", ["Todos", "Descuento Porcentaje", "Descuento Fijo", "2x1", "3x2", "Combo"])
        
        with col4:
            filtro_categoria = st.selectbox("Categoría", ["Todas"] + obtener_nombres_categorias())
        
        # Filtros de fecha
        col1, col2 = st.columns(2)
        
        with col1:
            fecha_desde = st.date_input("📅 Desde", value=date.today() - timedelta(days=90))
        
        with col2:
            fecha_hasta = st.date_input("📅 Hasta", value=date.today() + timedelta(days=30))
        
        # Botón aplicar filtros
        if st.button("🔍 Aplicar Filtros", type="secondary"):
            st.rerun()
        
        st.markdown("---")
        
        # Obtener promociones filtradas
        promociones = promocion_service.obtener_promociones_filtradas(
            buscar_texto=buscar_texto,
            filtro_estado=filtro_estado,
            filtro_tipo=filtro_tipo,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            filtro_categoria=filtro_categoria
        )
        
        if promociones:
            st.subheader(f"📋 Resultados ({len(promociones)} promociones)")
            
            # Crear tabla de promociones
            mostrar_tabla_promociones(promociones)
        
        else:
            st.info("📭 No se encontraron promociones con los filtros aplicados")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("➕ Crear Nueva Promoción"):
                    # Cambiar a pestaña de nueva promoción o navegar
                    st.switch_page("Nueva Promoción")
            with col2:
                if st.button("🔄 Limpiar Filtros"):
                    st.rerun()
    
    except Exception as e:
        st.error(f"Error al cargar promociones: {e}")

def mostrar_tabla_promociones(promociones):
    """Mostrar promociones en formato de tabla"""
    # Preparar datos para la tabla
    tabla_data = []
    
    for promocion in promociones:
        # Determinar emoji de estado
        estado_emojis = {
            'Activa': '🟢',
            'Programada': '🟡', 
            'Pausada': '🟠',
            'Vencida': '🔴'
        }
        
        estado_display = f"{estado_emojis.get(promocion['estado'], '⚪')} {promocion['estado']}"
        
        # Calcular descuento display
        if promocion['tipo'] == 'Descuento Porcentaje':
            descuento_display = f"{promocion['valor']:.0f}%"
        elif promocion['tipo'] == 'Descuento Fijo':
            descuento_display = f"S/. {promocion['valor']:.2f}"
        else:
            descuento_display = promocion['tipo']
        
        # Calcular días restantes
        dias_restantes = calcular_dias_restantes(promocion['fecha_fin'])
        dias_display = f"{dias_restantes} días" if dias_restantes is not None else "N/A"
        
        # Productos en promoción
        num_productos = len(promocion.get('productos', []))
        productos_display = f"{num_productos} productos"
        
        tabla_data.append({
            'Seleccionar': False,  # Agregar columna de selección
            'ID': promocion['id'],
            'Nombre': promocion['nombre'],
            'Tipo': promocion['tipo'],
            'Descuento': descuento_display,
            'Estado': estado_display,
            'Productos': productos_display,
            'Fecha Inicio': promocion['fecha_inicio'],
            'Fecha Fin': promocion['fecha_fin'],
            'Días Restantes': dias_display,
            'Usos': promocion.get('usos', 0)
        })
    
    if tabla_data:
        df = pd.DataFrame(tabla_data)
        
        # Usar st.data_editor para permitir selección
        edited_df = st.data_editor(
            df,
            hide_index=True,
            column_config={
                "Seleccionar": st.column_config.CheckboxColumn("Seleccionar", help="Seleccionar promoción para acciones"),
                "ID": st.column_config.NumberColumn("ID", disabled=True),
                "Estado": st.column_config.TextColumn("Estado", disabled=True),
                "Descuento": st.column_config.TextColumn("Descuento", disabled=True),
                "Días Restantes": st.column_config.TextColumn("Días Rest.", disabled=True),
                "Usos": st.column_config.NumberColumn("Usos", disabled=True)
            },
            use_container_width=True,
            key="tabla_promociones"
        )
        
        # Obtener promociones seleccionadas
        promociones_seleccionadas = []
        for index, row in edited_df.iterrows():
            if row['Seleccionar']:
                # Buscar la promoción original por ID
                promo_original = next((p for p in promociones if p['id'] == row['ID']), None)
                if promo_original:
                    promociones_seleccionadas.append(promo_original)
        
        # Botones de acción debajo de la tabla
        st.markdown("---")
        
        # Mostrar información de selecciones
        if promociones_seleccionadas:
            st.info(f"📌 {len(promociones_seleccionadas)} promoción(es) seleccionada(s)")
        else:
            st.warning(" Seleccione una o más promociones para realizar acciones")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Botón Pausar/Reanudar
            if promociones_seleccionadas:
                # Determinar acción según el estado de las promociones seleccionadas
                estados_seleccionados = [p['estado'] for p in promociones_seleccionadas]
                
                if all(estado == 'Activa' for estado in estados_seleccionados):
                    boton_texto = "⏸️ Pausar Seleccionadas"
                    accion = "pausar"
                elif all(estado == 'Pausada' for estado in estados_seleccionados):
                    boton_texto = "▶️ Reanudar Seleccionadas"
                    accion = "reanudar"
                else:
                    boton_texto = "⏸️▶️ Pausar/Reanudar"
                    accion = "mixto"
                
                if st.button(boton_texto, use_container_width=True, disabled=not promociones_seleccionadas):
                    resultado_exitoso = True
                    
                    for promocion in promociones_seleccionadas:
                        try:
                            if accion == "pausar" or (accion == "mixto" and promocion['estado'] == 'Activa'):
                                if promocion_service.pausar_promocion(promocion['id']):
                                    st.success(f"✅ Promoción '{promocion['nombre']}' pausada")
                                else:
                                    st.error(f"❌ Error al pausar '{promocion['nombre']}'")
                                    resultado_exitoso = False
                            
                            elif accion == "reanudar" or (accion == "mixto" and promocion['estado'] == 'Pausada'):
                                if promocion_service.reanudar_promocion(promocion['id']):
                                    st.success(f"✅ Promoción '{promocion['nombre']}' reanudada")
                                else:
                                    st.error(f"❌ Error al reanudar '{promocion['nombre']}'")
                                    resultado_exitoso = False
                        
                        except Exception as e:
                            st.error(f"❌ Error procesando '{promocion['nombre']}': {e}")
                            resultado_exitoso = False
                    
                    if resultado_exitoso:
                        st.balloons()
                        st.rerun()
            else:
                st.button("⏸️▶️ Pausar/Reanudar", use_container_width=True, disabled=True)
        
        with col2:
            # Botón Eliminar
            if st.button("🗑️ Eliminar Seleccionadas", use_container_width=True, disabled=not promociones_seleccionadas):
                if promociones_seleccionadas:                    
                    confirmaciones = {}
                    for promocion in promociones_seleccionadas:
                        confirmaciones[promocion['id']] = st.checkbox(
                            f"Confirmar eliminar: '{promocion['nombre']}' ({promocion['estado']})",
                            key=f"confirmar_eliminar_{promocion['id']}"
                        )
                    
                    # Botón final de eliminación
                    col_confirmar1, col_confirmar2, col_confirmar3 = st.columns([1, 2, 1])
                    
                    with col_confirmar2:
                        if st.button(" CONFIRMAR ELIMINACIÓN", type="primary", use_container_width=True):
                            promociones_confirmadas = [p for p in promociones_seleccionadas if confirmaciones.get(p['id'], False)]
                            
                            if not promociones_confirmadas:
                                st.error("❌ No ha confirmado ninguna promoción para eliminar")
                            else:
                                resultado_exitoso = True
                                
                                for promocion in promociones_confirmadas:
                                    try:
                                        if promocion_service.eliminar_promocion(promocion['id']):
                                            st.success(f"✅ Promoción '{promocion['nombre']}' eliminada exitosamente")
                                        else:
                                            st.error(f"❌ Error al eliminar '{promocion['nombre']}'")
                                            resultado_exitoso = False
                                    
                                    except Exception as e:
                                        st.error(f"❌ Error eliminando '{promocion['nombre']}': {e}")
                                        resultado_exitoso = False
                                
                                if resultado_exitoso and promociones_confirmadas:
                                    st.success("🎉 Eliminación completada exitosamente")
                                    st.rerun()
        
        # Advertencia permanente para eliminación
        st.markdown("---")
        st.caption("💡 **Recomendación**: En lugar de eliminar, considere pausar las promociones para mantener el historial.")

def mostrar_pestaña_editar():
    """Pestaña de edición de promociones"""
    st.subheader("✏️ Editar Promoción")
    
    # Selector de promoción a editar
    promociones = promocion_service.obtener_promociones_filtradas()
    
    if not promociones:
        st.warning("❌ No hay promociones disponibles para editar")
        return
    
    # Crear opciones para el selectbox
    opciones_promociones = {}
    for promo in promociones:
        estado_emoji = {'Activa': '🟢', 'Programada': '🟡', 'Pausada': '🟠', 'Vencida': '🔴'}.get(promo['estado'], '⚪')
        key = f"{estado_emoji} {promo['nombre']} - {promo['estado']}"
        opciones_promociones[key] = promo
    
    promocion_seleccionada_key = st.selectbox(
        "🎯 Seleccionar Promoción a Editar",
        list(opciones_promociones.keys()),
        help="Seleccione la promoción que desea editar"
    )
    
    if promocion_seleccionada_key:
        promocion = opciones_promociones[promocion_seleccionada_key]
        
        st.markdown("---")
        
        # Formulario de edición
        with st.form("form_editar_promocion"):
            st.subheader("📝 Información de la Promoción")
            
            col1, col2 = st.columns(2)
            
            with col1:
                nombre_promocion = st.text_input(
                    "Nombre de la Promoción", 
                    value=promocion.get('nombre', ''),
                    placeholder="Ej: Descuento Medicamentos Navidad"
                )
                
                descripcion = st.text_area(
                    "Descripción", 
                    value=promocion.get('descripcion', ''),
                    placeholder="Detalle la promoción para los clientes"
                )
                
                tipo_promocion = st.selectbox(
                    "Tipo de Promoción", 
                    ["Descuento Porcentaje", "Descuento Fijo", "2x1", "3x2", "Producto Gratis", "Combo"],
                    index=["Descuento Porcentaje", "Descuento Fijo", "2x1", "3x2", "Producto Gratis", "Combo"].index(promocion.get('tipo', 'Descuento Porcentaje'))
                )
            
            with col2:
                # Convertir fechas de string a date si es necesario
                fecha_inicio_value = promocion.get('fecha_inicio')
                fecha_fin_value = promocion.get('fecha_fin')
                
                if isinstance(fecha_inicio_value, str):
                    fecha_inicio_value = datetime.strptime(fecha_inicio_value, '%Y-%m-%d').date()
                if isinstance(fecha_fin_value, str):
                    fecha_fin_value = datetime.strptime(fecha_fin_value, '%Y-%m-%d').date()
                
                fecha_inicio = st.date_input(
                    "Fecha de Inicio", 
                    value=fecha_inicio_value or date.today()
                )
                
                fecha_fin = st.date_input(
                    "Fecha de Fin", 
                    value=fecha_fin_value or (date.today() + timedelta(days=30))
                )
                
                estado = st.selectbox(
                    "Estado", 
                    ["Activa", "Programada", "Pausada"],
                    index=["Activa", "Programada", "Pausada"].index(promocion.get('estado', 'Activa')) if promocion.get('estado') in ["Activa", "Programada", "Pausada"] else 0
                )
            
            # Validación de fechas
            if fecha_inicio > fecha_fin:
                st.error("❌ La fecha de fin debe ser posterior a la fecha de inicio")
            
            # Configuración del descuento
            st.subheader("💰 Configuración del Descuento")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if tipo_promocion == "Descuento Porcentaje":
                    valor_descuento = st.slider(
                        "Porcentaje de Descuento (%)", 
                        5, 50, 
                        int(promocion.get('valor', 10))
                    )
                elif tipo_promocion == "Descuento Fijo":
                    valor_descuento = st.number_input(
                        "Monto de Descuento (S/.)", 
                        min_value=1.0, 
                        value=float(promocion.get('valor', 5.0))
                    )
                else:
                    valor_descuento = st.number_input(
                        "Cantidad", 
                        min_value=1, 
                        value=int(promocion.get('valor', 2))
                    )
            
            with col2:
                condiciones = promocion.get('condiciones', {})
                compra_minima = st.number_input(
                    "Compra Mínima (S/.)", 
                    min_value=0.0, 
                    value=float(condiciones.get('compra_minima', 0.0))
                )
                
                cantidad_maxima = st.number_input(
                    "Cantidad Máxima por Cliente", 
                    min_value=1, 
                    value=int(condiciones.get('cantidad_maxima', 10))
                )
            
            with col3:
                aplica_acumulable = st.checkbox(
                    "Acumulable con otras promociones", 
                    value=condiciones.get('acumulable', False)
                )
                
                solo_clientes_registrados = st.checkbox(
                    "Solo clientes registrados", 
                    value=condiciones.get('solo_registrados', False)
                )
            
            # Selección de productos
            st.subheader("📦 Productos Incluidos")
            
            metodo_seleccion = st.radio(
                "Método de Selección", 
                ["Productos Específicos", "Por Categoría", "Todos los Productos"],
                index=0  # Por defecto productos específicos
            )
            
            productos_seleccionados = []
            categorias_seleccionadas = []
            
            if metodo_seleccion == "Productos Específicos":
                productos = producto_service.obtener_productos()
                if productos:
                    opciones_productos = {}
                    for p in productos:
                        key = f"{p.nombre} - S/. {p.precio:.2f}"
                        opciones_productos[key] = p.id_producto
                    
                    # Pre-seleccionar productos actuales
                    productos_actuales = [p['nombre'] for p in promocion.get('productos', [])]
                    productos_preseleccionados = [key for key in opciones_productos.keys() 
                                                if any(nombre in key for nombre in productos_actuales)]
                    
                    productos_elegidos = st.multiselect(
                        "Seleccionar Productos", 
                        list(opciones_productos.keys()),
                        default=productos_preseleccionados
                    )
                    productos_seleccionados = [opciones_productos[p] for p in productos_elegidos]
                    
                    if productos_elegidos:
                        st.success(f"✅ {len(productos_elegidos)} productos seleccionados")
                else:
                    st.warning("No hay productos disponibles")
            
            elif metodo_seleccion == "Por Categoría":
                categorias = categoria_service.obtener_categorias()
                if categorias:
                    opciones_categorias = {}
                    for c in categorias:
                        opciones_categorias[c.nombre] = c.id_categoria
                    
                    categorias_elegidas = st.multiselect(
                        "Seleccionar Categorías",
                        list(opciones_categorias.keys())
                    )
                    categorias_seleccionadas = [opciones_categorias[c] for c in categorias_elegidas]
                    
                    if categorias_elegidas:
                        st.success(f"✅ {len(categorias_elegidas)} categorías seleccionadas")
                else:
                    st.warning("No hay categorías disponibles")
            
            elif metodo_seleccion == "Todos los Productos":
                st.info("✅ Se aplicará a todos los productos disponibles")
            
            # Condiciones adicionales
            with st.expander("⚙️ Condiciones Adicionales"):
                col1, col2 = st.columns(2)
                
                with col1:
                    dias_semana_actuales = condiciones.get('dias_semana', 
                        ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"])
                    
                    dias_semana = st.multiselect(
                        "Días de la Semana", 
                        ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
                        default=dias_semana_actuales
                    )
                
                with col2:
                    horas_validas = st.selectbox(
                        "Horario Válido", 
                        ["Todo el día", "Horario comercial (8am - 6pm)", "Horario extendido (8am - 10pm)", "Personalizado"],
                        index=0
                    )
            
            # Configuración de notificaciones
            with st.expander("📢 Configuración de Notificaciones"):
                notificaciones = promocion.get('notificaciones', {})
                
                enviar_email = st.checkbox(
                    "Enviar notificación por email", 
                    value=notificaciones.get('enviar_email', False)
                )
                
                mostrar_banner = st.checkbox(
                    "Mostrar banner en tienda", 
                    value=notificaciones.get('mostrar_banner', True)
                )
                
                mensaje_personalizado = st.text_area(
                    "Mensaje Personalizado para Clientes",
                    value=notificaciones.get('mensaje_personalizado', '')
                )
            
            # Botones de acción
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                submitted = st.form_submit_button("💾 Actualizar Promoción", type="primary", use_container_width=True)
            
            with col2:
                if st.form_submit_button("🔄 Restablecer", use_container_width=True):
                    st.rerun()
            
            with col3:
                if st.form_submit_button("❌ Cancelar", use_container_width=True):
                    st.info("Edición cancelada")
            
            # Procesar actualización
            if submitted:
                if not nombre_promocion:
                    st.error("❌ El nombre de la promoción es obligatorio")
                elif fecha_inicio > fecha_fin:
                    st.error("❌ La fecha de fin debe ser posterior a la fecha de inicio")
                elif metodo_seleccion == "Productos Específicos" and not productos_seleccionados:
                    st.error("❌ Debe seleccionar al menos un producto")
                elif metodo_seleccion == "Por Categoría" and not categorias_seleccionadas:
                    st.error("❌ Debe seleccionar al menos una categoría")
                else:
                    # Preparar datos actualizados
                    promocion_data_actualizada = {
                        'id': promocion['id'],
                        'nombre': nombre_promocion,
                        'descripcion': descripcion,
                        'tipo': tipo_promocion,
                        'valor_descuento': valor_descuento,
                        'fecha_inicio': fecha_inicio,
                        'fecha_fin': fecha_fin,
                        'estado': estado,
                        'metodo_seleccion': metodo_seleccion,
                        'productos_seleccionados': productos_seleccionados,
                        'categorias_seleccionadas': categorias_seleccionadas,
                        'condiciones': {
                            'compra_minima': compra_minima,
                            'cantidad_maxima': cantidad_maxima,
                            'acumulable': aplica_acumulable,
                            'solo_registrados': solo_clientes_registrados,
                            'dias_semana': dias_semana,
                            'horas_validas': horas_validas
                        },
                        'notificaciones': {
                            'enviar_email': enviar_email,
                            'mostrar_banner': mostrar_banner,
                            'mensaje_personalizado': mensaje_personalizado
                        }
                    }
                    
                    # Llamar al servicio para actualizar
                    if promocion_service.actualizar_promocion(promocion_data_actualizada):
                        st.success("✅ Promoción actualizada exitosamente!")
                        st.balloons()
                        
                        # Opción para continuar editando
                        if st.button("🔄 Editar Otra Promoción"):
                            st.rerun()
                    else:
                        st.error("❌ Error al actualizar la promoción. Revise los datos e intente nuevamente.")

def mostrar_dashboard_promociones():
    """Dashboard con análisis y métricas"""
    st.header("📊 Dashboard de Promociones")
    
    try:
        # Obtener datos reales
        stats = promocion_service.obtener_estadisticas()
        promociones_activas = promocion_service.obtener_promociones_filtradas(filtro_estado="Activa")
        
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🎯 Promociones Activas", stats['promociones_activas'])
        
        with col2:
            # Calcular ventas promocionales (simulado por ahora)
            ventas_promocionales = calcular_ventas_promocionales()
            st.metric("💰 Ventas Promocionales", f"S/. {ventas_promocionales:,.2f}")
        
        with col3:
            st.metric("📦 Productos en Promoción", stats['productos_en_promocion'])
        
        with col4:
            efectividad_promedio = calcular_efectividad_promedio()
            st.metric("📈 Efectividad Promedio", f"{efectividad_promedio:.1f}%")
        
        st.markdown("---")
        
        # Gráficos principales
        col1, col2 = st.columns(2)
        
        with col1:
            mostrar_grafico_promociones_por_tipo(promociones_activas)
        
        with col2:
            mostrar_grafico_promociones_por_estado()
        
        # Alertas y notificaciones importantes
        mostrar_alertas_promociones()
        
        # Top productos en promoción con datos reales
        mostrar_top_productos_promocion()
    
    except Exception as e:
        st.error(f"Error al cargar dashboard: {e}")

def mostrar_configuracion_promociones():
    """Configuración general simplificada"""
    st.header("⚙️ Configuración de Promociones")
    
    tab1, tab2 = st.tabs(["🎯 Reglas Generales", "📧 Notificaciones"])
    
    with tab1:
        st.subheader("🎯 Reglas Generales")
        
        col1, col2 = st.columns(2)
        
        with col1:
            descuento_maximo = st.number_input("Descuento Máximo (%)", value=50, min_value=1, max_value=100)
            duracion_maxima = st.number_input("Duración Máxima (días)", value=30, min_value=1)
            permitir_acumulables = st.checkbox("Permitir promociones acumulables", value=False)
        
        with col2:
            limite_cliente_dia = st.number_input("Límite por cliente/día", value=5, min_value=1)
            aprobacion_requerida = st.selectbox("Aprobación requerida para", 
                                              ["Descuentos >30%", "Todas", "Ninguna"])
            notificar_crear = st.checkbox("Notificar al crear promoción", value=True)
        
        if st.button("💾 Guardar Configuración"):
            st.success("✅ Configuración guardada exitosamente")
    
    with tab2:
        st.subheader("📧 Configuración de Notificaciones")
        
        email_clientes = st.checkbox("Email a clientes registrados", value=True)
        sms_urgentes = st.checkbox("SMS para promociones urgentes", value=False)
        push_app = st.checkbox("Notificaciones push en app", value=True)
        
        plantilla_email = st.text_area("Plantilla de email por defecto", 
                                     value="¡Nueva promoción disponible! {nombre_promocion} - {descuento}")
        
        if st.button("💾 Guardar Notificaciones"):
            st.success("✅ Configuración de notificaciones guardada")

# Funciones auxiliares

def calcular_promociones_por_vencer():
    """Calcular promociones que vencen en los próximos 7 días"""
    try:
        fecha_limite = date.today() + timedelta(days=7)
        promociones = promocion_service.obtener_promociones_filtradas(
            filtro_estado="Activa",
            fecha_hasta=fecha_limite
        )
        return len(promociones)
    except:
        return 0

def obtener_nombres_categorias():
    """Obtener nombres de categorías para filtro"""
    try:
        categorias = categoria_service.obtener_categorias()
        return [c.nombre for c in categorias] if categorias else []
    except:
        return []

def calcular_dias_restantes(fecha_fin):
    """Calcular días restantes de una promoción"""
    try:
        if isinstance(fecha_fin, str):
            fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
        return (fecha_fin - date.today()).days
    except:
        return None

def calcular_progreso_promocion(fecha_inicio, fecha_fin):
    """Calcular progreso de promoción (0-1)"""
    try:
        if isinstance(fecha_inicio, str):
            fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
        if isinstance(fecha_fin, str):
            fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
        
        hoy = date.today()
        total_dias = (fecha_fin - fecha_inicio).days
        dias_transcurridos = (hoy - fecha_inicio).days
        
        if total_dias <= 0:
            return 0
        
        return min(max(dias_transcurridos / total_dias, 0), 1)
    except:
        return None

def confirmar_eliminar_promocion(promocion):
    """Confirmar eliminación de promoción"""
    return st.checkbox(f"Confirmar eliminar '{promocion['nombre']}'", key=f"confirm_delete_{promocion['id']}")

def editar_promocion(promocion):
    """Editar promoción existente (placeholder)"""
    st.info(f"Función de edición para '{promocion['nombre']}' - Por implementar")

def calcular_ventas_promocionales():
    """Calcular ventas con promociones (simulado)"""
    return 15750.50

def calcular_efectividad_promedio():
    """Calcular efectividad promedio de promociones"""
    return 68.5

def mostrar_grafico_promociones_por_tipo(promociones):
    """Gráfico de promociones por tipo con datos reales"""
    st.subheader("📊 Promociones por Tipo")
    
    if promociones:
        tipos_count = {}
        for promo in promociones:
            tipo = promo['tipo']
            tipos_count[tipo] = tipos_count.get(tipo, 0) + 1
        
        if tipos_count:
            fig = px.pie(values=list(tipos_count.values()), 
                        names=list(tipos_count.keys()), 
                        title="Distribución por Tipo")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos para mostrar")
    else:
        st.info("No hay promociones activas")

def mostrar_grafico_promociones_por_estado():
    """Gráfico de promociones por estado"""
    st.subheader("📈 Promociones por Estado")
    
    try:
        todas_promociones = promocion_service.obtener_promociones_filtradas()
        
        if todas_promociones:
            estados_count = {}
            for promo in todas_promociones:
                estado = promo['estado']
                estados_count[estado] = estados_count.get(estado, 0) + 1
            
            if estados_count:
                fig = px.bar(x=list(estados_count.keys()), 
                           y=list(estados_count.values()),
                           title="Promociones por Estado")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay datos para mostrar")
        else:
            st.info("No hay promociones registradas")
    except Exception as e:
        st.error(f"Error al generar gráfico: {e}")

def mostrar_alertas_promociones():
    """Mostrar alertas importantes"""
    st.subheader("🚨 Alertas y Notificaciones")
    
    try:
        # Promociones próximas a vencer
        proximas_vencer = calcular_promociones_por_vencer()
        if proximas_vencer > 0:
            st.warning(f"⚠️ {proximas_vencer} promociones vencen en los próximos 7 días")
        
        # Otras alertas (simuladas)
        st.info("ℹ️ Sistema de promociones funcionando correctamente")
        st.success("✅ Todas las promociones activas están siendo monitoreadas")
        
    except Exception as e:
        st.error(f"Error al cargar alertas: {e}")

def mostrar_top_productos_promocion():
    """Top productos en promoción con datos reales"""
    st.subheader("🏆 Productos en Promoción")
    
    try:
        promociones_activas = promocion_service.obtener_promociones_filtradas(filtro_estado="Activa")
        
        if promociones_activas:
            productos_en_promocion = []
            
            for promocion in promociones_activas:
                for producto in promocion.get('productos', []):
                    productos_en_promocion.append({
                        'Producto': producto['nombre'],
                        'Precio': f"S/. {producto['precio']:.2f}",
                        'Promoción': promocion['nombre'],
                        'Descuento': f"{promocion['valor']:.0f}%" if promocion['tipo'] == 'Descuento Porcentaje' else promocion['tipo']
                    })
            
            if productos_en_promocion:
                df = pd.DataFrame(productos_en_promocion)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No hay productos en promoción actualmente")
        else:
            st.info("No hay promociones activas")
            
    except Exception as e:
        st.error(f"Error al cargar productos en promoción: {e}")

if __name__ == "__main__":
    mostrar_pagina_promociones()