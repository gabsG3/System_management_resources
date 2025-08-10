import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
from typing import Optional, List
from services.compra_service import (
    buscar_compras_por_producto, 
    buscar_compras_por_rango_precio, 
    calcular_precio_promedio_producto, 
    obtener_proveedores, 
    obtener_compras_del_mes, 
    obtener_compras_de_hoy, 
    contar_proveedores_activos, 
    obtener_compras_por_periodo, 
    obtener_compras_pendientes, 
    buscar_compras_por_proveedor,
    obtener_compra_completa_por_id,
    crear_proveedor_nuevo,
    agregar_compra,
    eliminar_proveedor
)
from services import categoria_service, producto_service, compra_service, distritos_service
from services.producto_service import ProductoService
from database.models import Compra, DetalleCompra, Proveedor, Producto, CategoriaProducto
from services.distritos_service import obtener_distritos


def mostrar_pagina_compras():
    st.title("📥 Gestión de Compras")        
    menu = st.sidebar.radio("Menú Compras", [
        "🛒 Nueva Compra",
        "📋 Gestión Compras",  # FUSIÓN: Historial + Búsqueda + Detalle
        "📊 Reportes Compras",
        "🏭 Proveedores",
        "📦 Órdenes Pendientes"
    ])
    
    if menu == "🛒 Nueva Compra":
        mostrar_nueva_compra()
    elif menu == "📋 Gestión Compras":
        mostrar_gestion_compras()  # NUEVA FUNCIÓN FUSIONADA
    elif menu == "📊 Reportes Compras":
        mostrar_reportes_compras()
    elif menu == "🏭 Proveedores":
        mostrar_proveedores()
    elif menu == "📦 Órdenes Pendientes":
        mostrar_ordenes_pendientes()

def mostrar_dashboard_compras():
    """Dashboard principal de compras - CORREGIDO para gráficos"""
    st.header("📊 Dashboard de Compras")
    try:
        compras_mes = obtener_compras_del_mes()
        compras_hoy = obtener_compras_de_hoy()
        total_proveedores = contar_proveedores_activos()
        
        producto_service = ProductoService()
        productos_bajo_stock = producto_service.obtener_productos_bajo_stock()

        # Mostrar métricas
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_mes = sum(c.costo_total for c in compras_mes) if compras_mes else 0
            st.metric("💰 Compras del Mes", f"S/. {total_mes:,.2f}")
        with col2:
            st.metric("📦 Compras del Mes (Cant.)", len(compras_mes) if compras_mes else 0)
        with col3:
            total_hoy = sum(c.costo_total for c in compras_hoy) if compras_hoy else 0
            st.metric("📈 Compras Hoy", f"S/. {total_hoy:,.2f}")
        with col4:
            st.metric("🏭 Proveedores Activos", total_proveedores)

        st.markdown("---")
        
        # GRÁFICOS CORREGIDOS
        if compras_mes:
            col1, col2 = st.columns(2)
            
            with col1:
                # Gráfico de compras por día del mes - CORREGIDO
                try:
                    compras_por_dia = {}
                    for compra in compras_mes:
                        # Manejar diferentes tipos de fecha
                        if hasattr(compra.fecha, 'strftime'):
                            fecha_key = compra.fecha.strftime('%Y-%m-%d')
                        elif isinstance(compra.fecha, str):
                            fecha_key = compra.fecha[:10]  # Tomar solo YYYY-MM-DD
                        else:
                            fecha_key = str(compra.fecha)
                        
                        compras_por_dia[fecha_key] = compras_por_dia.get(fecha_key, 0) + float(compra.costo_total)
                    
                    if compras_por_dia:
                        df_dias = pd.DataFrame(list(compras_por_dia.items()), columns=['Fecha', 'Monto'])
                        df_dias['Fecha'] = pd.to_datetime(df_dias['Fecha'], errors='coerce')
                        df_dias = df_dias.dropna().sort_values('Fecha')
                        
                        if not df_dias.empty:
                            fig_linea = px.line(df_dias, x='Fecha', y='Monto', 
                                               title='💰 Evolución de Compras del Mes',
                                               markers=True)
                            fig_linea.update_layout(height=300)
                            st.plotly_chart(fig_linea, use_container_width=True)
                        else:
                            st.info("No hay datos válidos para el gráfico de evolución")
                except Exception as e:
                    st.error(f"Error en gráfico de evolución: {e}")
            
            with col2:
                # Gráfico de compras por proveedor - CORREGIDO
                try:
                    proveedores_mes = {}
                    for compra in compras_mes:
                        proveedor_nombre = "Sin proveedor"
                        if hasattr(compra, 'proveedor') and compra.proveedor and hasattr(compra.proveedor, 'nombre'):
                            proveedor_nombre = compra.proveedor.nombre
                        
                        proveedores_mes[proveedor_nombre] = proveedores_mes.get(proveedor_nombre, 0) + float(compra.costo_total)
                    
                    if proveedores_mes:
                        df_proveedores = pd.DataFrame(list(proveedores_mes.items()), columns=['Proveedor', 'Monto'])
                        fig_pie = px.pie(df_proveedores, values='Monto', names='Proveedor',
                                        title='🏭 Compras por Proveedor')
                        fig_pie.update_layout(height=300)
                        st.plotly_chart(fig_pie, use_container_width=True)
                    else:
                        st.info("No hay datos de proveedores para mostrar")
                except Exception as e:
                    st.error(f"Error en gráfico de proveedores: {e}")
        else:
            st.info("📈 No hay compras este mes para mostrar gráficos")
        
        # Alertas de productos bajo stock
        if productos_bajo_stock:
            st.warning(f"⚠️ Hay {len(productos_bajo_stock)} productos bajo stock.")
            with st.expander("Ver productos con bajo stock"):
                for producto in productos_bajo_stock[:10]:  # Mostrar hasta 10
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.write(f"📦 {producto.nombre}")
                    with col2:
                        st.write(f"Stock: {producto.stock}")
                    with col3:
                        if producto.stock <= 5:
                            st.error("🔴 Crítico")
                        elif producto.stock <= 10:
                            st.warning("🟡 Bajo")
                        else:
                            st.info("🟢 Medio")

    except Exception as e:
        st.error(f"Error en el dashboard: {e}")

def mostrar_nueva_compra():
    """Interfaz para registrar una nueva compra - CORREGIDA"""
    st.header("🛒 Nueva Compra")
    
    try:
        # Información del proveedor
        st.subheader("🏭 Información del Proveedor")
        
        proveedores = obtener_proveedores()
        if not proveedores:
            st.warning("No hay proveedores registrados.")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("➕ Crear Proveedor"):
                    st.session_state.mostrar_form_proveedor = True
            with col2:
                if st.button("🔄 Actualizar Lista"):
                    st.rerun()
            
            # Mostrar formulario si se solicitó
            if st.session_state.get('mostrar_form_proveedor', False):
                crear_proveedor_rapido()
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            proveedor_opciones = {f"{p.nombre} - {p.ruc}": p for p in proveedores}
            proveedor_seleccionado = st.selectbox("Proveedor", list(proveedor_opciones.keys()))
            proveedor = proveedor_opciones[proveedor_seleccionado]
        
        with col2:
            fecha_compra = st.date_input("Fecha de Compra", value=date.today())
        
        with col3:
            tipo_compra = st.selectbox("Tipo de Compra", ["Restock", "Nueva Adquisición", "Emergencia"])
        
        # Información adicional
        col1, col2 = st.columns(2)
        with col1:
            numero_factura = st.text_input("Número de Factura (opcional)")
        with col2:
            condiciones_pago = st.selectbox("Condiciones de Pago", ["Contado", "30 días", "45 días", "60 días"])
        
        # Productos a comprar
        st.subheader("📦 Productos a Comprar")
        
        # Inicializar carrito de compras
        if 'carrito_compra' not in st.session_state:
            st.session_state.carrito_compra = []
        
        producto_service = ProductoService()
        productos = producto_service.obtener_productos()
        
        if productos:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                producto_opciones = {f"{p.nombre} (Stock: {p.stock})": p for p in productos}
                producto_seleccionado = st.selectbox("Producto", list(producto_opciones.keys()))
            
            with col2:
                cantidad = st.number_input("Cantidad", min_value=1, value=1)
            
            with col3:
                precio_compra = st.number_input("Precio Unitario", min_value=0.01, value=1.0, step=0.01)
            
            with col4:
                st.write("")
                st.write("")
                if st.button("➕ Agregar"):
                    if producto_seleccionado and cantidad > 0:
                        producto = producto_opciones[producto_seleccionado]
                        agregar_a_carrito_compra(producto, cantidad, precio_compra)
        
        # Mostrar carrito de compras
        mostrar_carrito_compras()
        
        # Finalizar compra - CORREGIDO
        if st.session_state.carrito_compra:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                descuento = st.number_input("Descuento (%)", min_value=0.0, max_value=100.0, value=0.0)
            
            with col2:
                subtotal = sum(item['subtotal'] for item in st.session_state.carrito_compra)
                descuento_monto = subtotal * (descuento / 100)
                impuesto = (subtotal - descuento_monto) * 0.18  # IGV 18%
                total = subtotal - descuento_monto + impuesto
                
                st.metric("Subtotal", f"S/. {subtotal:.2f}")
                st.metric("IGV (18%)", f"S/. {impuesto:.2f}")
                st.metric("Total", f"S/. {total:.2f}")
            
            with col3:
                st.write("")
                st.write("")
                observaciones = st.text_area("Observaciones")
                if st.button("💰 Registrar Compra", type="primary"):
                    registrar_compra(proveedor, fecha_compra, tipo_compra, numero_factura, 
                                   condiciones_pago, descuento, total, observaciones)
    
    except Exception as e:
        st.error(f"Error al mostrar nueva compra: {e}")
        st.error(f"Tipo de error: {type(e).__name__}")
        import traceback
        st.code(traceback.format_exc())

def crear_proveedor_rapido():
    """Crear un proveedor rápido - CORREGIDO CON MEJOR MANEJO DE ERRORES"""
    with st.form("crear_proveedor_rapido"):
        st.subheader("➕ Crear Proveedor Rápido")
        
        nombre = st.text_input("Nombre del Proveedor*", placeholder="Ej: Distribuidora ABC")
        ruc = st.text_input("RUC* (11 dígitos)", placeholder="12345678901", max_chars=11)
        telefono = st.text_input("Teléfono", placeholder="999888777")
        email = st.text_input("Email", placeholder="contacto@proveedor.com")
        
        # Validación del RUC en tiempo real
        if ruc and (not ruc.isdigit() or len(ruc) != 11):
            st.error(f"⚠️ El RUC debe tener exactamente 11 dígitos numéricos. Actual: {len(ruc)} caracteres")
        
        # Seleccionar distrito con mejor manejo de errores
        distrito_nombre = None
        opciones_distrito = {}
        
        try:
            distritos = obtener_distritos()
            if distritos:
                opciones_distrito = {d.nombre: d.id_distrito for d in distritos}
                distrito_nombre = st.selectbox("Distrito*", list(opciones_distrito.keys()))
                st.success(f"✅ {len(distritos)} distritos disponibles")
            else:
                st.error("❌ No se pudieron cargar los distritos de la base de datos")
                st.info("💡 Verifica la conexión a la base de datos y que existan distritos registrados")
        except Exception as e:
            st.error(f"❌ Error al cargar distritos: {e}")
            st.code(f"Error técnico: {type(e).__name__}: {str(e)}")
        
        submitted = st.form_submit_button("Crear Proveedor")
        
        if submitted:
            # Validaciones del lado del cliente
            errores = []
            
            if not nombre:
                errores.append("El nombre es obligatorio")
            
            if not ruc:
                errores.append("El RUC es obligatorio")
            elif not ruc.isdigit():
                errores.append("El RUC debe contener solo números")
            elif len(ruc) != 11:
                errores.append(f"El RUC debe tener 11 dígitos (actual: {len(ruc)})")
            
            if not distrito_nombre or not opciones_distrito:
                errores.append("Debe seleccionar un distrito válido")
            
            # Mostrar errores de validación
            if errores:
                for error in errores:
                    st.error(f"❌ {error}")
                return
            
            # Validación de email básica (opcional)
            if email and '@' not in email:
                st.warning("⚠️ El email no parece válido, pero se guardará así")
            
            # Intentar crear el proveedor
            try:
                proveedor_data = {
                    'nombre': nombre.strip(),
                    'ruc': ruc.strip(),
                    'telefono': telefono.strip() if telefono else '',
                    'email': email.strip() if email else '',
                    'direccion': '',
                    'observaciones': f'Creado desde formulario rápido el {datetime.now().strftime("%d/%m/%Y %H:%M")}',
                    'id_distrito': opciones_distrito[distrito_nombre]
                }
                
                # Mostrar datos que se van a enviar (para debugging)
                with st.expander("🔧 Datos a enviar (debug)", expanded=False):
                    st.json(proveedor_data)
                
                with st.spinner("Creando proveedor..."):
                    success = crear_proveedor_nuevo(proveedor_data)
                
                if success:
                    st.success(f"✅ Proveedor '{nombre}' creado exitosamente")
                    st.balloons()
                    st.session_state.mostrar_form_proveedor = False
                    # Pequeña pausa antes de recargar
                    import time
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Error al crear proveedor")
                    st.info("💡 Posibles causas:")
                    st.info("• El RUC ya está registrado en el sistema")
                    st.info("• Error de conexión con la base de datos")
                    st.info("• El distrito seleccionado no es válido")
                    
                    # Sugerir verificación
                    if st.button("🔍 Verificar si RUC existe"):
                        proveedores_existentes = obtener_proveedores()
                        ruc_existente = any(p.ruc == ruc for p in proveedores_existentes)
                        if ruc_existente:
                            st.error(f"❌ Confirmado: Ya existe un proveedor con RUC {ruc}")
                        else:
                            st.info(f"✅ El RUC {ruc} no está duplicado")
                        
            except Exception as e:
                st.error(f"❌ Error inesperado al crear proveedor: {e}")
                st.code(f"Error técnico: {type(e).__name__}: {str(e)}")
                
                # Información adicional para debugging
                with st.expander("🔧 Información técnica", expanded=False):
                    st.write("**Datos del proveedor:**")
                    st.json(proveedor_data if 'proveedor_data' in locals() else "No disponible")
                    st.write("**Distritos disponibles:**")
                    st.write(f"Total: {len(opciones_distrito)}")
                    if opciones_distrito:
                        st.write(list(opciones_distrito.keys())[:5])  # Mostrar solo los primeros 5

def registrar_compra(proveedor, fecha_compra, tipo_compra, numero_factura,
                    condiciones_pago, descuento, total, observaciones):
    """Registrar compra - COMPLETAMENTE CORREGIDA"""
    try:
        if not st.session_state.carrito_compra:
            st.error("❌ No hay productos en el carrito")
            return
            
        compra_data = {
            'id_proveedor': int(proveedor.id_proveedor),  # Asegurar que es int
            'fecha': fecha_compra.strftime('%Y-%m-%d'),
            'costo_total': float(total),
            'observaciones': observaciones or '',
            'numero_factura': numero_factura or '',
            'tipo_compra': tipo_compra or 'Restock',
            'condiciones_pago': condiciones_pago or 'Contado',
            'descuento': float(descuento) if descuento else 0.0
        }

        detalle_productos = []
        for item in st.session_state.carrito_compra:
            detalle = {
                'id_producto': int(item['id_producto']),
                'cantidad': int(item['cantidad']),
                'costo_unitario': float(item['costo_unitario'])  # Campo correcto según el service
            }
            detalle_productos.append(detalle)

        if not detalle_productos:
            st.error("❌ No hay productos válidos para registrar")
            return

        if not proveedor or not hasattr(proveedor, 'id_proveedor'):
            st.error("❌ Proveedor no válido")
            return

        # Debug info
        st.write("**Datos de depuración:**")
        st.write(f"Proveedor ID: {proveedor.id_proveedor}")
        st.write(f"Productos en carrito: {len(detalle_productos)}")
        st.write(f"Total: S/. {total:.2f}")


        with st.spinner("Registrando compra..."):
            success = agregar_compra(compra_data, detalle_productos)
            
        if success:
            st.success("✅ Compra registrada correctamente.")
            # Limpiar carrito
            st.session_state.carrito_compra = []
            st.balloons()
            # Pequeña pausa antes del rerun
            import time
            time.sleep(1)
            st.rerun()
        else:
            st.error("❌ Error al registrar la compra. Revise los logs para más detalles.")

    except Exception as e:
        st.error(f"❌ Error al registrar compra: {str(e)}")
        st.error(f"Tipo de error: {type(e).__name__}")
        # Mostrar traceback completo para debugging
        import traceback
        st.code(traceback.format_exc())

def agregar_a_carrito_compra(producto, cantidad, precio_compra):
    """Agregar producto al carrito - CORREGIDO"""
    try:
        item = {
            'id_producto': int(producto.id_producto),  # Asegurar tipo int
            'nombre': str(producto.nombre),
            'cantidad': int(cantidad),
            'costo_unitario': float(precio_compra),
            'subtotal': float(precio_compra) * int(cantidad),
            'stock_actual': int(producto.stock)
        }
        
        # Verificar si ya existe
        existe = False
        for i, item_carrito in enumerate(st.session_state.carrito_compra):
            if item_carrito['id_producto'] == item['id_producto']:
                st.session_state.carrito_compra[i]['cantidad'] += cantidad
                st.session_state.carrito_compra[i]['subtotal'] = (
                    st.session_state.carrito_compra[i]['costo_unitario'] * 
                    st.session_state.carrito_compra[i]['cantidad']
                )
                existe = True
                break
        
        if not existe:
            st.session_state.carrito_compra.append(item)
        
        st.success(f"✅ {producto.nombre} agregado al carrito")
        
    except Exception as e:
        st.error(f"Error al agregar al carrito: {e}")

def mostrar_carrito_compras():
    """Mostrar carrito de compras"""
    if st.session_state.carrito_compra:
        st.subheader("🛒 Carrito de Compras")
        
        for i, item in enumerate(st.session_state.carrito_compra):
            col1, col2, col3, col4, col5, col6 = st.columns([3, 1, 1, 1, 1, 1])
            
            with col1:
                st.write(f"{item['nombre']} (Stock: {item['stock_actual']})")
            with col2:
                st.write(item['cantidad'])
            with col3:
                st.write(f"S/. {item['costo_unitario']:.2f}")
            with col4:
                st.write(f"S/. {item['subtotal']:.2f}")
            with col5:
                nuevo_stock = item['stock_actual'] + item['cantidad']
                st.write(f"→ {nuevo_stock}")
            with col6:
                if st.button("🗑️", key=f"del_compra_{i}"):
                    st.session_state.carrito_compra.pop(i)
                    st.rerun()
        
        # Totales
        subtotal = sum(item['subtotal'] for item in st.session_state.carrito_compra)
        cantidad_items = len(st.session_state.carrito_compra)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Items", cantidad_items)
        with col2:
            st.metric("Subtotal", f"S/. {subtotal:.2f}")
        with col3:
            if st.button("🗑️ Limpiar Carrito"):
                st.session_state.carrito_compra = []
                st.rerun()

def mostrar_gestion_compras():
    """NUEVA FUNCIÓN: Fusiona historial, búsqueda y detalle"""
    st.header("📋 Gestión de Compras")
    
    tab1, tab2= st.tabs(["📋 Historial", "🔍 Buscar"])
    
    with tab1:
        mostrar_historial_compras_interno()
    
    with tab2:
        mostrar_buscar_compras_interno()

def mostrar_historial_compras_interno():
    """Historial de compras - interno"""
    try:
        # Filtros
        col1, col2, col3 = st.columns(3)
        
        with col1:
            fecha_inicio = st.date_input("Fecha Inicio", value=date.today() - timedelta(days=30))
        
        with col2:
            fecha_fin = st.date_input("Fecha Fin", value=date.today())
        
        with col3:
            estado_filter = st.selectbox("Estado", ["Todos", "Pendiente", "Recibida", "Cancelada"])
        
        # Obtener compras
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, estado_filter)
        
        if compras:
            data = []
            for compra in compras:
                fecha_str = compra.fecha.strftime('%d/%m/%Y') if hasattr(compra.fecha, 'strftime') else str(compra.fecha)
                proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                
                data.append({
                    "ID": compra.id_compra,
                    "Fecha": fecha_str,
                    "Proveedor": proveedor_nombre,
                    "Total": f"S/. {compra.costo_total:.2f}",
                    "Estado": getattr(compra, 'estado', 'Pendiente')
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            # Estadísticas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Compras", len(compras))
            with col2:
                total = sum(c.costo_total for c in compras)
                st.metric("Monto Total", f"S/. {total:,.2f}")
            with col3:
                promedio = total / len(compras) if compras else 0
                st.metric("Promedio", f"S/. {promedio:.2f}")
                
        else:
            st.info("No se encontraron compras en el período seleccionado.")
            
    except Exception as e:
        st.error(f"Error al cargar historial: {e}")

def mostrar_buscar_compras_interno():
    """Búsqueda de compras - interno"""
    try:
        tipo_busqueda = st.radio("Buscar por:", ["ID Compra", "Proveedor", "Producto", "Rango de Precio"])
        
        if tipo_busqueda == "ID Compra":
            id_compra = st.text_input("ID de Compra")
            if st.button("Buscar") and id_compra:
                try:
                    compra = obtener_compra_completa_por_id(int(id_compra))
                    if compra:
                        mostrar_detalle_compra_especifico(compra)
                    else:
                        st.error("Compra no encontrada.")
                except ValueError:
                    st.error("Por favor, ingresa un ID válido.")
        
        elif tipo_busqueda == "Proveedor":
            proveedores = obtener_proveedores()
            if proveedores:
                proveedor_opciones = {p.nombre: p.id_proveedor for p in proveedores}
                proveedor_seleccionado = st.selectbox("Seleccionar Proveedor", list(proveedor_opciones.keys()))
                
                col1, col2 = st.columns(2)
                with col1:
                    fecha_desde = st.date_input("Desde", value=date.today() - timedelta(days=90))
                with col2:
                    fecha_hasta = st.date_input("Hasta", value=date.today())
                
                if st.button("Buscar"):
                    id_proveedor = proveedor_opciones[proveedor_seleccionado]
                    compras = buscar_compras_por_proveedor(id_proveedor, fecha_desde, fecha_hasta)
                    mostrar_resultados_busqueda_compras(compras, f"Compras del proveedor: {proveedor_seleccionado}")
        
        elif tipo_busqueda == "Producto":
            producto_service = ProductoService()
            productos = producto_service.obtener_productos()
            if productos:
                producto_opciones = {p.nombre: p.id_producto for p in productos}
                producto_seleccionado = st.selectbox("Seleccionar Producto", list(producto_opciones.keys()))
                
                if st.button("Buscar"):
                    id_producto = producto_opciones[producto_seleccionado]
                    compras = buscar_compras_por_producto(id_producto)
                    mostrar_resultados_busqueda_compras(compras, f"Compras que incluyen: {producto_seleccionado}")
        
        elif tipo_busqueda == "Rango de Precio":
            col1, col2 = st.columns(2)
            with col1:
                precio_min = st.number_input("Precio Mínimo", min_value=0.0, value=0.0)
            with col2:
                precio_max = st.number_input("Precio Máximo", min_value=0.0, value=10000.0)
            
            if st.button("Buscar"):
                compras = buscar_compras_por_rango_precio(precio_min, precio_max)
                mostrar_resultados_busqueda_compras(compras, f"Compras entre S/. {precio_min} - S/. {precio_max}")
    
    except Exception as e:
        st.error(f"Error en búsqueda: {e}")

def mostrar_detalle_compra_especifico(compra):
    """Mostrar detalle específico de una compra"""
    try:
        st.subheader(f"📋 Detalle de Compra #{compra.id_compra}")
        
        # Información general
        col1, col2, col3 = st.columns(3)
        with col1:
            fecha_str = compra.fecha.strftime('%d/%m/%Y') if hasattr(compra.fecha, 'strftime') else str(compra.fecha)
            st.metric("Fecha", fecha_str)
        with col2:
            proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
            st.metric("Proveedor", proveedor_nombre)
        with col3:
            st.metric("Total", f"S/. {compra.costo_total:.2f}")
        
        # Estado y otros datos
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Estado", getattr(compra, 'estado', 'Pendiente'))
        with col2:
            numero_factura = getattr(compra, 'numero_factura', 'Sin factura')
            st.metric("Número Factura", numero_factura)
        
        # Detalle de productos
        if hasattr(compra, 'detalles') and compra.detalles:
            st.subheader("📦 Productos Comprados")
            
            data = []
            for detalle in compra.detalles:
                producto_nombre = detalle.producto.nombre if hasattr(detalle, 'producto') and detalle.producto else "Sin nombre"
                
                data.append({
                    "Producto": producto_nombre,
                    "Cantidad": detalle.cantidad,
                    "Precio Unitario": f"S/. {detalle.costo_unitario:.2f}",
                    "Subtotal": f"S/. {detalle.cantidad * detalle.costo_unitario:.2f}"
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
        
        # Observaciones
        if hasattr(compra, 'observaciones') and compra.observaciones:
            st.subheader("📝 Observaciones")
            st.write(compra.observaciones)
            
    except Exception as e:
        st.error(f"Error al mostrar detalle: {e}")

def mostrar_resultados_busqueda_compras(compras, titulo):
    """Mostrar resultados de búsqueda de compras"""
    st.subheader(titulo)
    
    if compras:
        data = []
        for compra in compras:
            fecha_str = compra.fecha.strftime('%d/%m/%Y') if hasattr(compra.fecha, 'strftime') else str(compra.fecha)
            proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
            
            data.append({
                "ID": compra.id_compra,
                "Fecha": fecha_str,
                "Proveedor": proveedor_nombre,
                "Total": f"S/. {compra.costo_total:.2f}",
                "Estado": getattr(compra, 'estado', 'Pendiente')
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        
        # Estadísticas rápidas
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Compras", len(compras))
        with col2:
            total = sum(c.costo_total for c in compras)
            st.metric("Monto Total", f"S/. {total:,.2f}")
        with col3:
            promedio = total / len(compras) if compras else 0
            st.metric("Promedio", f"S/. {promedio:.2f}")
    else:
        st.info("No se encontraron compras con los criterios especificados")

def mostrar_formulario_proveedor(): 
    """Mostrar formulario para crear nuevo proveedor - CORREGIDO"""
    st.subheader("➕ Nuevo Proveedor")

    with st.form("nuevo_proveedor"):
        col1, col2 = st.columns(2)

        with col1:
            nombre = st.text_input("Nombre", placeholder="Nombre del proveedor")
            ruc = st.text_input("RUC", placeholder="12345678901")
            telefono = st.text_input("Teléfono", placeholder="999888777")

            # Selección de distrito con manejo de errores
            try:
                distritos = obtener_distritos()
                if distritos:
                    opciones_distrito = {d.nombre: d.id_distrito for d in distritos}
                    distrito_nombre = st.selectbox("Distrito*", list(opciones_distrito.keys()))
                else:
                    st.error("No se pudieron cargar los distritos")
                    distrito_nombre = None
                    opciones_distrito = {}
            except Exception as e:
                st.error(f"Error al cargar distritos: {e}")
                distrito_nombre = None
                opciones_distrito = {}

        with col2:
            email = st.text_input("Email", placeholder="contacto@proveedor.com")
            direccion = st.text_area("Dirección", placeholder="Dirección completa")
            observaciones = st.text_area("Observaciones", placeholder="Notas adicionales")

        submitted = st.form_submit_button("💾 Guardar Proveedor")

        if submitted:
            if nombre and ruc and distrito_nombre:
                try:
                    proveedor_data = {
                        'nombre': nombre,
                        'ruc': ruc,
                        'telefono': telefono or '',
                        'email': email or '',
                        'direccion': direccion or '',
                        'observaciones': observaciones or '',
                        'id_distrito': opciones_distrito[distrito_nombre]
                    }

                    success = crear_proveedor_nuevo(proveedor_data)
                    if success:
                        st.success(f"✅ Proveedor {nombre} registrado exitosamente")
                        st.rerun()
                    else:
                        st.error("❌ Error al registrar proveedor. Verifique que el RUC no esté duplicado.")

                except Exception as e:
                    st.error(f"Error al registrar proveedor: {e}")
                    st.error(f"Datos enviados: {proveedor_data}")
            else:
                st.error("Por favor completa los campos obligatorios (Nombre, RUC y Distrito)")

def mostrar_reportes_compras():
    """Generar reportes de compras"""
    st.header("📊 Reportes de Compras")
    
    try:
        tipo_reporte = st.selectbox("Tipo de Reporte", [
            "Compras por Período",
            "Análisis por Proveedor", 
            "Productos Más Comprados",
            "Control de Gastos",
            "Evaluación de Proveedores"
        ])
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_inicio = st.date_input("Fecha Inicio", value=date.today() - timedelta(days=30))
        with col2:
            fecha_fin = st.date_input("Fecha Fin", value=date.today())
        
        if st.button("📈 Generar Reporte"):
            if tipo_reporte == "Compras por Período":
                generar_reporte_compras_periodo(fecha_inicio, fecha_fin)
            elif tipo_reporte == "Análisis por Proveedor":
                generar_reporte_analisis_proveedores(fecha_inicio, fecha_fin)
            elif tipo_reporte == "Productos Más Comprados":
                generar_reporte_productos_comprados(fecha_inicio, fecha_fin)
            elif tipo_reporte == "Control de Gastos":
                generar_reporte_control_gastos(fecha_inicio, fecha_fin)
            elif tipo_reporte == "Evaluación de Proveedores":
                generar_reporte_evaluacion_proveedores(fecha_inicio, fecha_fin)
    
    except Exception as e:
        st.error(f"Error en reportes: {e}")

def generar_reporte_compras_periodo(fecha_inicio, fecha_fin):
    """Generar reporte de compras por período"""
    st.subheader(f"📊 Reporte de Compras - {fecha_inicio} a {fecha_fin}")
    
    try:
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, "Todos")
        
        if compras:
            # Métricas generales
            total_compras = len(compras)
            monto_total = sum(c.costo_total for c in compras)
            promedio_compra = monto_total / total_compras if total_compras > 0 else 0
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Compras", total_compras)
            with col2:
                st.metric("Monto Total", f"S/. {monto_total:,.2f}")
            with col3:
                st.metric("Promedio por Compra", f"S/. {promedio_compra:.2f}")
            
            # Gráfico de compras por día
            try:
                compras_por_dia = {}
                for compra in compras:
                    fecha = compra.fecha.strftime('%Y-%m-%d') if hasattr(compra.fecha, 'strftime') else str(compra.fecha)
                    compras_por_dia[fecha] = compras_por_dia.get(fecha, 0) + compra.costo_total
                
                if compras_por_dia:
                    df_dias = pd.DataFrame(list(compras_por_dia.items()), columns=['Fecha', 'Total'])
                    df_dias['Fecha'] = pd.to_datetime(df_dias['Fecha'])
                    df_dias = df_dias.sort_values('Fecha')
                    fig = px.line(df_dias, x='Fecha', y='Total', title='Compras por Día', markers=True)
                    st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error en gráfico temporal: {e}")
            
            # Top 5 proveedores
            try:
                proveedores_total = {}
                for compra in compras:
                    proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                    proveedores_total[proveedor_nombre] = proveedores_total.get(proveedor_nombre, 0) + compra.costo_total
                
                top_proveedores = sorted(proveedores_total.items(), key=lambda x: x[1], reverse=True)[:5]
                
                st.subheader("🏆 Top 5 Proveedores")
                for i, (proveedor, total) in enumerate(top_proveedores, 1):
                    st.write(f"{i}. {proveedor}: S/. {total:,.2f}")
            except Exception as e:
                st.error(f"Error en análisis de proveedores: {e}")
        else:
            st.info("No hay compras en el período seleccionado")
            
    except Exception as e:
        st.error(f"Error al generar reporte: {e}")

def generar_reporte_analisis_proveedores(fecha_inicio, fecha_fin):
    """Generar análisis de proveedores"""
    st.subheader("🏭 Análisis de Proveedores")
    
    try:
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, "Todos")
        
        if compras:
            proveedores_stats = {}
            
            for compra in compras:
                proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                
                if proveedor_nombre not in proveedores_stats:
                    proveedores_stats[proveedor_nombre] = {
                        'total_compras': 0,
                        'monto_total': 0,
                        'compras_count': 0
                    }
                
                proveedores_stats[proveedor_nombre]['total_compras'] += 1
                proveedores_stats[proveedor_nombre]['monto_total'] += compra.costo_total
                proveedores_stats[proveedor_nombre]['compras_count'] += 1
            
            # Crear DataFrame
            data = []
            for proveedor, stats in proveedores_stats.items():
                promedio = stats['monto_total'] / stats['compras_count'] if stats['compras_count'] > 0 else 0
                data.append({
                    'Proveedor': proveedor,
                    'Cantidad Compras': stats['compras_count'],
                    'Monto Total': f"S/. {stats['monto_total']:,.2f}",
                    'Promedio por Compra': f"S/. {promedio:.2f}"
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            # Gráfico de distribución
            try:
                df_plot = pd.DataFrame([(k, v['monto_total']) for k, v in proveedores_stats.items()], 
                                     columns=['Proveedor', 'Total'])
                if not df_plot.empty:
                    fig = px.bar(df_plot, x='Proveedor', y='Total', title='Compras por Proveedor')
                    st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error en gráfico de proveedores: {e}")
        else:
            st.info("No hay datos para analizar")
            
    except Exception as e:
        st.error(f"Error en análisis: {e}")

def generar_reporte_productos_comprados(fecha_inicio, fecha_fin):
    """Generar reporte de productos más comprados"""
    st.subheader("📦 Productos Más Comprados")
    
    try:
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, "Todos")
        
        if compras:
            productos_stats = {}
            
            for compra in compras:
                if hasattr(compra, 'detalles') and compra.detalles:
                    for detalle in compra.detalles:
                        producto_nombre = detalle.producto.nombre if hasattr(detalle, 'producto') and detalle.producto else "Sin nombre"
                        
                        if producto_nombre not in productos_stats:
                            productos_stats[producto_nombre] = {
                                'cantidad_total': 0,
                                'monto_total': 0,
                                'veces_comprado': 0
                            }
                        
                        productos_stats[producto_nombre]['cantidad_total'] += detalle.cantidad
                        productos_stats[producto_nombre]['monto_total'] += detalle.cantidad * detalle.costo_unitario
                        productos_stats[producto_nombre]['veces_comprado'] += 1
            
            if productos_stats:
                # Crear DataFrame
                data = []
                for producto, stats in productos_stats.items():
                    data.append({
                        'Producto': producto,
                        'Cantidad Comprada': stats['cantidad_total'],
                        'Monto Total': f"S/. {stats['monto_total']:,.2f}",
                        'Veces Comprado': stats['veces_comprado']
                    })
                
                df = pd.DataFrame(data)
                df = df.sort_values('Cantidad Comprada', ascending=False)
                st.dataframe(df, use_container_width=True)
                
                # Top 10 productos
                try:
                    top_productos = df.head(10)
                    if not top_productos.empty:
                        fig = px.bar(top_productos, x='Producto', y='Cantidad Comprada', 
                                    title='Top 10 Productos Más Comprados')
                        fig.update_xaxes(tickangle=45)
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error en gráfico de productos: {e}")
            else:
                st.info("No se encontraron detalles de productos")
        else:
            st.info("No hay datos de productos para mostrar")
            
    except Exception as e:
        st.error(f"Error al generar reporte: {e}")

def generar_reporte_control_gastos(fecha_inicio, fecha_fin):
    """Generar reporte de control de gastos"""
    st.subheader("💰 Control de Gastos")
    
    try:
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, "Todos")
        
        if compras:
            # Gastos por mes
            gastos_mensuales = {}
            for compra in compras:
                if hasattr(compra.fecha, 'strftime'):
                    fecha = compra.fecha
                else:
                    fecha = datetime.strptime(str(compra.fecha), '%Y-%m-%d')
                
                mes_año = fecha.strftime('%Y-%m')
                gastos_mensuales[mes_año] = gastos_mensuales.get(mes_año, 0) + compra.costo_total
            
            if gastos_mensuales:
                try:
                    df_gastos = pd.DataFrame(list(gastos_mensuales.items()), columns=['Mes', 'Gasto'])
                    fig = px.line(df_gastos, x='Mes', y='Gasto', title='Evolución de Gastos Mensuales', markers=True)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error en gráfico de gastos: {e}")
                
                # Estadísticas
                total_gastos = sum(gastos_mensuales.values())
                promedio_mensual = total_gastos / len(gastos_mensuales) if gastos_mensuales else 0
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Gastado", f"S/. {total_gastos:,.2f}")
                with col2:
                    st.metric("Promedio Mensual", f"S/. {promedio_mensual:,.2f}")
        else:
            st.info("No hay datos de gastos para mostrar")
            
    except Exception as e:
        st.error(f"Error al generar control de gastos: {e}")

def generar_reporte_evaluacion_proveedores(fecha_inicio, fecha_fin):
    """Generar evaluación de proveedores"""
    st.subheader("⭐ Evaluación de Proveedores")
    
    try:
        compras = obtener_compras_por_periodo(fecha_inicio, fecha_fin, "Todos")
        
        if compras:
            evaluacion = {}
            
            for compra in compras:
                proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                
                if proveedor_nombre not in evaluacion:
                    evaluacion[proveedor_nombre] = {
                        'compras_completadas': 0,
                        'compras_pendientes': 0,
                        'monto_total': 0
                    }
                
                estado = getattr(compra, 'estado', 'Pendiente')
                if estado == "Recibida":
                    evaluacion[proveedor_nombre]['compras_completadas'] += 1
                elif estado == "Pendiente":
                    evaluacion[proveedor_nombre]['compras_pendientes'] += 1
                    
                evaluacion[proveedor_nombre]['monto_total'] += compra.costo_total
            
            # Crear DataFrame de evaluación
            data = []
            for proveedor, stats in evaluacion.items():
                total_compras = stats['compras_completadas'] + stats['compras_pendientes']
                cumplimiento = (stats['compras_completadas'] / total_compras * 100) if total_compras > 0 else 0
                
                data.append({
                    'Proveedor': proveedor,
                    'Compras Totales': total_compras,
                    'Completadas': stats['compras_completadas'],
                    'Pendientes': stats['compras_pendientes'],
                    'Cumplimiento (%)': f"{cumplimiento:.1f}%",
                    'Monto Total': f"S/. {stats['monto_total']:,.2f}"
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No hay datos para evaluar proveedores")
            
    except Exception as e:
        st.error(f"Error al generar evaluación: {e}")

# ==================== GESTIÓN DE PROVEEDORES ====================

def mostrar_proveedores():
    """Gestión de proveedores"""
    st.header("🏭 Gestión de Proveedores")
    
    tab1, tab2, tab3 = st.tabs(["📋 Lista Proveedores", "➕ Nuevo Proveedor", "📊 Análisis"])
    
    with tab1:
        mostrar_lista_proveedores()
    
    with tab2:
        mostrar_formulario_proveedor()
    
    with tab3:
        mostrar_analisis_proveedores()

def mostrar_lista_proveedores():
    """Mostrar lista de proveedores"""
    st.subheader("📋 Lista de Proveedores")
    
    try:
        proveedores = obtener_proveedores()
        
        if proveedores:
            data = []
            for proveedor in proveedores:
                data.append({
                    'ID': proveedor.id_proveedor,
                    'Nombre': proveedor.nombre,
                    'RUC': proveedor.ruc,
                    'Teléfono': getattr(proveedor, 'telefono', 'No registrado'),
                    'Email': getattr(proveedor, 'email', 'No registrado'),
                    'Dirección': getattr(proveedor, 'direccion', 'No registrada')
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)

            # 🔹 Sección de eliminación siempre visible
            st.markdown("---")
            st.warning("⚠️ Eliminar un proveedor es irreversible. "
                       "Si tiene compras registradas, no se eliminará.")

            # Lista desplegable con proveedores
            opciones = [f"{p.id_proveedor} - {p.nombre}" for p in proveedores]
            seleccion = st.selectbox("Seleccione un proveedor para eliminar:", opciones)

            # Checkbox de confirmación siempre visible
            confirmar = st.checkbox("✅ Confirmo que deseo eliminar este proveedor y entiendo que no se puede deshacer.")

            # Botón para eliminar
            if st.button("🗑️ Eliminar Proveedor", type="primary"):
                if confirmar:
                    id_proveedor = int(seleccion.split(" - ")[0])
                    exito, mensaje = eliminar_proveedor(id_proveedor)  # ← Función del service
                    if exito:
                        st.success(mensaje)
                        st.rerun()
                    else:
                        st.error(mensaje)
                else:
                    st.info("Marca la casilla de confirmación para proceder.")

            # Botón para refrescar lista
            if st.button("🔄 Actualizar Lista"):
                st.rerun()
                
        else:
            st.info("No hay proveedores registrados")
            
    except Exception as e:
        st.error(f"Error al cargar proveedores: {e}")



def mostrar_analisis_proveedores():
    """Mostrar análisis de proveedores"""
    st.subheader("📊 Análisis de Proveedores")
    
    try:
        proveedores = obtener_proveedores()
        
        if proveedores:
            # Análisis de compras por proveedor en los últimos 3 meses
            fecha_inicio = date.today() - timedelta(days=90)
            compras = obtener_compras_por_periodo(fecha_inicio, date.today(), "Todos")
            
            # Estadísticas por proveedor
            stats_proveedores = {}
            for compra in compras:
                proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                
                if proveedor_nombre not in stats_proveedores:
                    stats_proveedores[proveedor_nombre] = {
                        'compras': 0,
                        'monto_total': 0
                    }
                
                stats_proveedores[proveedor_nombre]['compras'] += 1
                stats_proveedores[proveedor_nombre]['monto_total'] += compra.costo_total
            
            if stats_proveedores:
                # Gráficos de proveedores
                df_stats = pd.DataFrame([
                    {'Proveedor': prov, 'Compras': stats['compras'], 'Monto': stats['monto_total']}
                    for prov, stats in stats_proveedores.items()
                ])
                
                col1, col2 = st.columns(2)
                with col1:
                    try:
                        fig1 = px.bar(df_stats, x='Proveedor', y='Compras', title='Número de Compras por Proveedor')
                        fig1.update_xaxes(tickangle=45)
                        st.plotly_chart(fig1, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error en gráfico de compras: {e}")
                
                with col2:
                    try:
                        fig2 = px.bar(df_stats, x='Proveedor', y='Monto', title='Monto Total por Proveedor')
                        fig2.update_xaxes(tickangle=45)
                        st.plotly_chart(fig2, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error en gráfico de montos: {e}")
            else:
                st.info("No hay datos de compras en los últimos 3 meses")
        else:
            st.info("No hay proveedores registrados para analizar")
            
    except Exception as e:
        st.error(f"Error en análisis: {e}")

# ==================== ÓRDENES PENDIENTES ====================

def mostrar_ordenes_pendientes():
    """Mostrar órdenes pendientes"""
    st.header("📦 Órdenes Pendientes")
    
    try:
        producto_service = ProductoService()
        productos_bajo_stock = producto_service.obtener_productos_bajo_stock()
        
        if productos_bajo_stock:
            st.subheader("⚠️ Productos que Necesitan Restock")
            
            data = []
            for producto in productos_bajo_stock:
                cantidad_sugerida = calcular_cantidad_sugerida(producto)
                prioridad = "🔴 Alta" if producto.stock <= 5 else "🟡 Media" if producto.stock <= 10 else "🟢 Baja"
                
                data.append({
                    "Producto": producto.nombre,
                    "Stock Actual": producto.stock,
                    "Stock Mínimo": 10,
                    "Cantidad Sugerida": cantidad_sugerida,
                    "Precio Promedio": f"S/. {calcular_precio_promedio_producto(producto.id_producto):.2f}",
                    "Categoría": producto.categoria.nombre if hasattr(producto, 'categoria') and producto.categoria else "Sin categoría",
                    "Prioridad": prioridad
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            if st.button("📋 Generar Orden de Compra Automática"):
                generar_orden_automatica(productos_bajo_stock)
        
        else:
            st.success("✅ No hay productos que requieran restock inmediato")
        
        # Mostrar compras pendientes de recibir
        st.subheader("📋 Compras Pendientes de Recibir")
        compras_pendientes = obtener_compras_pendientes()
        
        if compras_pendientes:
            data_pendientes = []
            for compra in compras_pendientes:
                fecha_str = compra.fecha.strftime('%d/%m/%Y') if hasattr(compra.fecha, 'strftime') else str(compra.fecha)
                proveedor_nombre = compra.proveedor.nombre if hasattr(compra, 'proveedor') and compra.proveedor else "Sin proveedor"
                
                data_pendientes.append({
                    "ID": compra.id_compra,
                    "Fecha": fecha_str,
                    "Proveedor": proveedor_nombre,
                    "Total": f"S/. {compra.costo_total:.2f}",
                    "Estado": getattr(compra, 'estado', 'Pendiente')
                })
            
            df_pendientes = pd.DataFrame(data_pendientes)
            st.dataframe(df_pendientes, use_container_width=True)
            
            # Opción para marcar como recibida
            if data_pendientes:
                compra_ids = [str(c['ID']) for c in data_pendientes]
                compra_a_marcar = st.selectbox("Marcar compra como recibida:", compra_ids, format_func=lambda x: f"Compra #{x}")
                
                if st.button("✅ Marcar como Recibida"):
                    marcar_compra_recibida(int(compra_a_marcar))
        else:
            st.info("📦 No hay compras pendientes de recibir")
        
    except Exception as e:
        st.error(f"Error al cargar órdenes: {e}")

# ==================== FUNCIONES AUXILIARES ====================

def calcular_cantidad_sugerida(producto):
    """Calcular cantidad sugerida de compra"""
    try:
        stock_minimo = 15
        cantidad_sugerida = max(stock_minimo - producto.stock, 10)
        return cantidad_sugerida
    except Exception:
        return 20

def generar_orden_automatica(productos_bajo_stock):
    """Generar orden de compra automática"""
    st.subheader("📋 Orden de Compra Automática")
    
    try:
        orden_data = []
        total_estimado = 0
        
        for producto in productos_bajo_stock:
            cantidad_sugerida = calcular_cantidad_sugerida(producto)
            precio_estimado = calcular_precio_promedio_producto(producto.id_producto)
            subtotal_estimado = cantidad_sugerida * precio_estimado
            
            orden_data.append({
                'Producto': producto.nombre,
                'Stock Actual': producto.stock,
                'Cantidad Sugerida': cantidad_sugerida,
                'Precio Estimado': f"S/. {precio_estimado:.2f}",
                'Subtotal Estimado': f"S/. {subtotal_estimado:.2f}"
            })
            
            total_estimado += subtotal_estimado
        
        if orden_data:
            df_orden = pd.DataFrame(orden_data)
            st.dataframe(df_orden, use_container_width=True)
            
            st.metric("💰 Total Estimado", f"S/. {total_estimado:,.2f}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📝 Generar Orden de Compra"):
                    st.success("✅ Orden de compra generada exitosamente")
            
            with col2:
                if st.button("📧 Enviar a Proveedores"):
                    st.info("📧 Funcionalidad de envío en desarrollo")
        else:
            st.info("No hay productos para generar orden automática")
            
    except Exception as e:
        st.error(f"Error al generar orden automática: {e}")

def marcar_compra_recibida(id_compra):
    """Marcar una compra como recibida"""
    try:
        success = compra_service.actualizar_estado_compra(id_compra, "Recibida")
        if success:
            st.success(f"✅ Compra #{id_compra} marcada como recibida")
            st.rerun()
        else:
            st.error("❌ Error al actualizar el estado de la compra")
    except Exception as e:
        st.error(f"Error al marcar compra como recibida: {e}")

def exportar_historial_excel(df):
    """Exportar historial a Excel"""
    try:
        import io
        output = io.BytesIO()

        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name='Compras', index=False)

        output.seek(0)

        st.download_button(
            label="📥 Descargar Excel",
            data=output.getvalue(),
            file_name=f'historial_compras_{datetime.now().strftime("%Y%m%d")}.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        st.success("✅ Archivo preparado para descarga")

    except Exception as e:
        st.error(f"Error al exportar: {e}")

if __name__ == "__main__":
    mostrar_pagina_compras()