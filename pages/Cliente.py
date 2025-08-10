# pages/clientes.py
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from services.cliente_service import (
    obtener_todos_los_clientes, 
    buscar_clientes, 
    obtener_cliente_por_dni,
    crear_cliente, 
    actualizar_cliente, 
    eliminar_cliente,
    obtener_historial_compras,
    obtener_estadisticas_cliente
)

def barra_superior():
    """Barra de navegación superior"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### 👥 **GESTIÓN DE CLIENTES**")

def mostrar_estadisticas_generales():
    """Muestra estadísticas generales de clientes"""
    try:
        clientes = obtener_todos_los_clientes()
        total_clientes = len(clientes)
        
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📊 Total Clientes", total_clientes)
        with col2:
            st.metric("👤 Nuevos (30d)", "12")  # Implementar lógica real
        with col3:
            st.metric("🛒 Con Compras", "85%")  # Implementar lógica real
        with col4:
            st.metric("💰 Ticket Promedio", "S/. 45.30")  # Implementar lógica real
            
    except Exception as e:
        st.error(f"Error al cargar estadísticas: {e}")

def registro_cliente():
    """Formulario para registrar nuevo cliente"""
    with st.expander("➕ **Registrar Nuevo Cliente**", expanded=False):
        with st.form("form_nuevo_cliente"):
            col1, col2 = st.columns(2)
            
            with col1:
                nombre = st.text_input("Nombre *", key="nuevo_nombre")
                dni = st.text_input("DNI *", key="nuevo_dni", max_chars=8)
            
            with col2:
                apellido = st.text_input("Apellido *", key="nuevo_apellido")
                telefono = st.text_input("Teléfono", key="nuevo_telefono")
            
            submitted = st.form_submit_button("✅ Registrar Cliente", type="primary")
            
            if submitted:
                if not nombre or not apellido or not dni:
                    st.error("❌ Complete los campos obligatorios (Nombre, Apellido, DNI)")
                elif len(dni) != 8 or not dni.isdigit():
                    st.error("❌ DNI debe tener 8 dígitos")
                else:
                    try:
                        datos_cliente = {
                            "nombre": nombre.strip(),
                            "apellido": apellido.strip(), 
                            "dni": dni.strip(),
                            "telefono": telefono.strip() if telefono else None
                        }
                        
                        id_cliente = crear_cliente(datos_cliente)
                        st.success(f"✅ Cliente registrado correctamente (ID: {id_cliente})")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error al registrar cliente: {e}")

def busqueda_y_listado():
    """Sección de búsqueda y listado de clientes"""
    st.subheader("🔍 Buscar Clientes")
    
    # Barra de búsqueda
    col1, col2 = st.columns([3, 1])
    with col1:
        termino_busqueda = st.text_input(
            "Buscar por nombre, apellido o DNI", 
            key="busqueda_cliente",
            placeholder="Escriba para buscar..."
        )
    with col2:
        mostrar_todos = st.checkbox("Ver todos", key="mostrar_todos")
    
    try:
        # Obtener clientes
        if termino_busqueda and len(termino_busqueda) >= 2:
            clientes = buscar_clientes(termino_busqueda)
        elif mostrar_todos:
            clientes = obtener_todos_los_clientes(limite=100)
        else:
            clientes = obtener_todos_los_clientes(limite=20)
        
        if not clientes:
            st.info("🔍 No se encontraron clientes")
            return
        
        st.write(f"**Mostrando {len(clientes)} cliente(s):**")
        
        # Convertir a DataFrame para mejor visualización
        df_clientes = pd.DataFrame(clientes)
        
        # Tabla interactiva con selección
        selected_rows = st.data_editor(
            df_clientes,
            column_config={
                "id_cliente": st.column_config.NumberColumn("ID", width="small"),
                "nombre": st.column_config.TextColumn("Nombre Completo"),
                "dni": st.column_config.TextColumn("DNI"),
                "telefono": st.column_config.TextColumn("Teléfono")
            },
            hide_index=True,
            use_container_width=True,
            disabled=["id_cliente", "nombre", "dni", "telefono"]
        )
        
        # Acciones rápidas
        if len(clientes) > 0:
            st.write("**Acciones rápidas:**")
            cols = st.columns(len(clientes) if len(clientes) <= 5 else 5)
            
            for i, cliente in enumerate(clientes[:5]):
                with cols[i]:
                    if st.button(f"👁️ Ver", key=f"ver_{cliente['id_cliente']}"):
                        st.session_state.cliente_seleccionado = cliente['id_cliente']
                        st.session_state.mostrar_perfil = True
                        st.rerun()
    
    except Exception as e:
        st.error(f"Error al buscar clientes: {e}")

def perfil_cliente():
    """Muestra el perfil detallado de un cliente"""
    if not st.session_state.get('mostrar_perfil', False):
        return
    
    id_cliente = st.session_state.get('cliente_seleccionado')
    if not id_cliente:
        return
    
    try:
        # Obtener datos del cliente
        cliente = obtener_cliente_por_dni("")  # Necesitarás crear obtener_cliente_por_id
        if not cliente:
            st.error("Cliente no encontrado")
            return
        
        st.markdown("---")
        st.subheader(f"👤 Perfil de Cliente")
        
        # Botón volver
        if st.button("⬅️ Volver a la lista"):
            st.session_state.mostrar_perfil = False
            st.rerun()
        
        # Tabs del perfil
        tab1, tab2, tab3, tab4 = st.tabs(["📋 Datos", "📊 Estadísticas", "🛒 Historial", "✏️ Editar"])
        
        with tab1:
            mostrar_datos_cliente(id_cliente)
        
        with tab2:
            mostrar_estadisticas_cliente(id_cliente)
        
        with tab3:
            mostrar_historial_cliente(id_cliente)
        
        with tab4:
            editar_cliente(id_cliente)
    
    except Exception as e:
        st.error(f"Error al cargar perfil: {e}")

def mostrar_datos_cliente(id_cliente):
    """Muestra los datos básicos del cliente"""
    try:
        # Aquí necesitarías obtener_cliente_por_id, por ahora simulo
        cliente_data = {
            "nombre": "Juan Pérez García",
            "dni": "12345678",
            "telefono": "987654321"
        }
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("👤 **Información Personal**")
            st.write(f"**Nombre:** {cliente_data['nombre']}")
            st.write(f"**DNI:** {cliente_data['dni']}")
            st.write(f"**Teléfono:** {cliente_data.get('telefono', 'No registrado')}")
        
        with col2:
            st.info("📅 **Información de Cuenta**")
            st.write(f"**Cliente desde:** 15/03/2024")
            st.write(f"**Última compra:** 28/07/2024")
            st.write(f"**Estado:** Activo ✅")
    
    except Exception as e:
        st.error(f"Error al mostrar datos: {e}")

def mostrar_estadisticas_cliente(id_cliente):
    """Muestra estadísticas y gráficos del cliente"""
    try:
        stats = obtener_estadisticas_cliente(id_cliente)
        
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🛒 Total Compras", stats['total_compras'])
        with col2:
            st.metric("💰 Total Gastado", f"S/. {stats['monto_total']:.2f}")
        with col3:
            st.metric("📊 Ticket Promedio", f"S/. {stats['promedio_compra']:.2f}")
        with col4:
            st.metric("📅 Última Compra", stats['ultima_compra'])
        
        st.write(f"**🎯 Producto Favorito:** {stats['producto_favorito']}")
        
        # Gráfico de evolución de compras (simulado)
        st.subheader("📈 Evolución de Compras")
        
        # Datos simulados para el gráfico
        fechas = pd.date_range(start='2024-01-01', end='2024-07-31', freq='M')
        compras = [2, 1, 3, 0, 2, 1, 4]
        montos = [45.50, 23.00, 78.90, 0, 56.20, 34.80, 125.30]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=fechas, 
            y=compras,
            mode='lines+markers',
            name='Número de Compras',
            line=dict(color='#1f77b4'),
            yaxis='y'
        ))
        
        fig.add_trace(go.Scatter(
            x=fechas,
            y=montos,
            mode='lines+markers', 
            name='Monto (S/.)',
            line=dict(color='#ff7f0e'),
            yaxis='y2'
        ))
        
        fig.update_layout(
            title='Evolución Mensual de Compras',
            xaxis_title='Mes',
            yaxis=dict(title='Número de Compras', side='left'),
            yaxis2=dict(title='Monto (S/.)', side='right', overlaying='y'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error al mostrar estadísticas: {e}")

def mostrar_historial_cliente(id_cliente):
    """Muestra el historial de compras detallado"""
    try:
        historial = obtener_historial_compras(id_cliente)
        
        if not historial:
            st.info("📋 Este cliente aún no ha realizado compras")
            return
        
        st.write(f"**📋 Historial de Compras ({len(historial)} compras)**")
        
        for i, compra in enumerate(historial):
            with st.expander(f"🧾 Compra #{compra['id_venta']} - {compra['fecha']} - S/. {compra['total']:.2f}"):
                
                # Información general
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Fecha:** {compra['fecha']}")
                    st.write(f"**Total:** S/. {compra['total']:.2f}")
                with col2:
                    st.write(f"**Productos:** {len(compra['productos'])}")
                    # Extraer método de pago de observaciones
                    observaciones = compra.get('observaciones', '')
                    metodo = 'No especificado'
                    if 'Pago:' in observaciones:
                        metodo = observaciones.split('Pago:')[1].split(',')[0].strip()
                    st.write(f"**Método de pago:** {metodo}")
                
                # Detalle de productos
                if compra['productos']:
                    st.write("**📦 Productos comprados:**")
                    productos_df = pd.DataFrame(compra['productos'])
                    st.dataframe(
                        productos_df,
                        column_config={
                            "nombre": "Producto",
                            "cantidad": "Cant.",
                            "precio_unitario": st.column_config.NumberColumn("Precio Unit.", format="S/. %.2f"),
                            "subtotal": st.column_config.NumberColumn("Subtotal", format="S/. %.2f")
                        },
                        hide_index=True,
                        use_container_width=True
                    )
    
    except Exception as e:
        st.error(f"Error al mostrar historial: {e}")

def editar_cliente(id_cliente):
    """Formulario para editar datos del cliente"""
    st.info("✏️ **Editar Información del Cliente**")
    
    # Aquí necesitarías obtener los datos actuales del cliente
    # Por ahora simulo los datos
    cliente_actual = {
        "nombre": "Juan",
        "apellido": "Pérez García", 
        "dni": "12345678",
        "telefono": "987654321"
    }
    
    with st.form("form_editar_cliente"):
        col1, col2 = st.columns(2)
        
        with col1:
            nombre = st.text_input("Nombre *", value=cliente_actual["nombre"])
            dni = st.text_input("DNI *", value=cliente_actual["dni"], max_chars=8)
        
        with col2:
            apellido = st.text_input("Apellido *", value=cliente_actual["apellido"])
            telefono = st.text_input("Teléfono", value=cliente_actual.get("telefono", ""))
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Guardar Cambios", type="primary")
        with col2:
            if st.form_submit_button("🗑️ Eliminar Cliente", type="secondary"):
                confirmar_eliminacion(id_cliente)
        
        if submitted:
            if not nombre or not apellido or not dni:
                st.error("❌ Complete los campos obligatorios")
            elif len(dni) != 8 or not dni.isdigit():
                st.error("❌ DNI debe tener 8 dígitos")
            else:
                try:
                    datos_actualizados = {
                        "nombre": nombre.strip(),
                        "apellido": apellido.strip(),
                        "dni": dni.strip(),
                        "telefono": telefono.strip() if telefono else None
                    }
                    
                    actualizar_cliente(id_cliente, datos_actualizados)
                    st.success("✅ Cliente actualizado correctamente")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error al actualizar: {e}")

def confirmar_eliminacion(id_cliente):
    """Confirma la eliminación del cliente"""
    st.error("⚠️ **¿Está seguro de eliminar este cliente?**")
    st.write("Esta acción no se puede deshacer. Solo se pueden eliminar clientes sin historial de compras.")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("❌ Sí, eliminar", type="secondary"):
            try:
                eliminar_cliente(id_cliente)
                st.success("✅ Cliente eliminado correctamente")
                st.session_state.mostrar_perfil = False
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error al eliminar: {e}")
    
    with col2:
        if st.button("↩️ Cancelar"):
            st.rerun()

def main():
    """Función principal de la página de clientes"""
    # Configurar página
    st.set_page_config(
        page_title="Gestión de Clientes",
        page_icon="👥",
        layout="wide"
    )
    
    # Inicializar estado
    if 'mostrar_perfil' not in st.session_state:
        st.session_state.mostrar_perfil = False
    
    # Barra superior
    barra_superior()
    
    # Verificar si se debe mostrar perfil
    if st.session_state.get('mostrar_perfil', False):
        perfil_cliente()
    else:
        # Vista principal
        mostrar_estadisticas_generales()
        
        st.markdown("---")
        registro_cliente()
        
        st.markdown("---")
        busqueda_y_listado()

if __name__ == "__main__":
    main()