import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
from services import inventario_service
from services import categoria_service
from services.producto_service import producto_service

def mostrar_pagina_inventario():
    st.title("🧮 Gestión de Inventario")
    
    menu = st.sidebar.radio("Menú Inventario", [
        "📋 Estado Actual",
        "⚠️ Alertas de Stock",
        "🔄 Movimientos",
        "📈 Análisis de Rotación",
        "🏪 Inventario por Almacén",
        "📊 Valorización",
        "🔍 Auditoría"
    ])
    
    if menu == "📋 Estado Actual":
        mostrar_estado_actual()
    elif menu == "⚠️ Alertas de Stock":
        mostrar_alertas_stock()
    elif menu == "🔄 Movimientos":
        mostrar_movimientos_inventario()
    elif menu == "📈 Análisis de Rotación":
        mostrar_analisis_rotacion()
    elif menu == "🏪 Inventario por Almacén":
        mostrar_inventario_almacen()
    elif menu == "📊 Valorización":
        mostrar_valorizacion()
    elif menu == "🔍 Auditoría":
        mostrar_auditoria()

def mostrar_estado_actual():
    """Estado actual completo del inventario"""
    st.header("📋 Estado Actual del Inventario")
    
    try:
        # Usar tu inventario_service existente
        inventario_items = inventario_service.obtener_inventario()
        productos = producto_service.obtener_productos()
        
        if inventario_items:
            # Crear datos para mostrar
            data = []
            for item in inventario_items:
                # Buscar el producto correspondiente
                producto = next((p for p in productos if p.id_producto == item.id_producto), None)
                if producto:
                    estado_stock_producto = determinar_estado_stock(item.cantidad)  # Usar cantidad
                    valor_total = producto.precio * item.cantidad
                    
                    data.append({
                        "ID": producto.id_producto,
                        "Producto": producto.nombre,
                        "Categoría": producto.categoria.nombre if producto.categoria else "Sin categoría",
                        "Stock": item.cantidad,  # Usar cantidad
                        "Precio Unitario": f"S/. {producto.precio:.2f}",
                        "Valor Total": f"S/. {valor_total:.2f}",
                        "Estado": estado_stock_producto,
                        "Última Actualización": "Hoy"  # Placeholder
                    })
            
            if data:
                df = pd.DataFrame(data)
                
                st.dataframe(
                    df,
                    use_container_width=True,
                    height=400,
                    column_config={
                        "Estado": st.column_config.TextColumn(
                            "Estado",
                            help="Estado actual del stock"
                        )
                    }
                )
                
                # Resumen de la tabla
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Productos Mostrados", len(df))
                with col2:
                    total_stock = df["Stock"].sum()
                    st.metric("Stock Total", total_stock)
                with col3:
                    # Calcular valor total (removiendo formato)
                    valores = [float(v.replace("S/. ", "").replace(",", "")) for v in df["Valor Total"]]
                    valor_total = sum(valores)
                    st.metric("Valor Total", f"S/. {valor_total:,.2f}")
            else:
                st.info("No se pudieron cargar los datos de productos.")
        
        else:
            st.warning("No hay productos registrados en el inventario.")
    
    except Exception as e:
        st.error(f"Error al cargar estado actual: {e}")
        import traceback
        st.error(f"Detalle del error: {traceback.format_exc()}")

# Continúa con el resto de funciones...
# (Las demás funciones necesitarían actualizaciones similares)

def determinar_estado_stock(stock):
    """Determinar estado del stock"""
    if stock == 0:
        return "🔴 Sin Stock"
    elif stock <= 5:
        return "🟠 Crítico"
    elif stock <= 10:
        return "🟡 Bajo"
    elif stock <= 20:
        return "🟢 Normal"
    else:
        return "🔵 Alto"

def mostrar_grafico_distribucion_stock():
    """Gráfico de distribución de stock"""
    st.subheader("📊 Distribución de Stock")
    
    inventario_items = inventario_service.obtener_inventario()
    
    if inventario_items:
        # Categorizar por nivel de stock
        sin_stock = 0
        bajo_stock = 0
        stock_normal = 0
        alto_stock = 0
        
        for item in inventario_items:
            if item.cantidad == 0:  # Usar cantidad
                sin_stock += 1
            elif 0 < item.cantidad <= 10:
                bajo_stock += 1
            elif 10 < item.cantidad <= 50:
                stock_normal += 1
            else:
                alto_stock += 1
        
        labels = ['Sin Stock', 'Bajo Stock', 'Normal', 'Alto Stock']
        values = [sin_stock, bajo_stock, stock_normal, alto_stock]
        colors = ['red', 'orange', 'green', 'blue']
        
        if sum(values) > 0:  # Solo mostrar si hay datos
            fig = px.pie(values=values, names=labels, color_discrete_sequence=colors)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos para mostrar")

def mostrar_grafico_valor_por_categoria():
    """Gráfico de valor por categoría"""
    st.subheader("💰 Valor por Categoría")
    
    inventario_items = inventario_service.obtener_inventario()
    productos = producto_service.obtener_productos()
    
    if inventario_items and productos:
        valor_por_categoria = {}
        
        for item in inventario_items:
            # Buscar el producto correspondiente
            producto = next((p for p in productos if p.id_producto == item.id_producto), None)
            if producto:
                categoria = producto.categoria.nombre if producto.categoria else "Sin Categoría"
                valor = producto.precio * item.cantidad  # Usar cantidad
                
                if categoria in valor_por_categoria:
                    valor_por_categoria[categoria] += valor
                else:
                    valor_por_categoria[categoria] = valor
        
        if valor_por_categoria:
            fig = px.bar(
                x=list(valor_por_categoria.keys()),
                y=list(valor_por_categoria.values()),
                title="Valor de Inventario por Categoría"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos para mostrar")

def mostrar_resumen_alertas():
    """Mostrar resumen de alertas críticas"""
    st.subheader("🚨 Resumen de Alertas")
    
    inventario_items = inventario_service.obtener_inventario()
    
    sin_stock_count = 0
    bajo_stock_count = 0
    
    for item in inventario_items:
        if item.cantidad == 0:  # Usar cantidad
            sin_stock_count += 1
        elif 0 < item.cantidad <= 10:
            bajo_stock_count += 1
    
    if sin_stock_count > 0 or bajo_stock_count > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            if sin_stock_count > 0:
                st.error(f"🔴 {sin_stock_count} productos sin stock")
        
        with col2:
            if bajo_stock_count > 0:
                st.warning(f"🟡 {bajo_stock_count} productos con bajo stock")
    else:
        st.success("✅ Sin alertas críticas")

# AGREGAR: Las demás funciones que faltan...
def mostrar_alertas_stock():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_movimientos_inventario():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_analisis_rotacion():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_inventario_almacen():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_valorizacion():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_auditoria():
    st.info("Función en desarrollo - usar inventario_service")

def mostrar_dashboard_inventario():
    """Dashboard principal del inventario"""
    st.header("📊 Dashboard de Inventario")
    
    try:
        # Usar tu inventario_service existente
        inventario_items = inventario_service.obtener_inventario()
        productos = producto_service.obtener_productos()
        
        if not inventario_items:
            st.warning("No hay datos en el inventario.")
            return
        
        # Calcular estadísticas manualmente
        total_productos = len(inventario_items)
        stock_total = sum(item.cantidad for item in inventario_items)  # Usar cantidad
        productos_bajo_stock = len([item for item in inventario_items if item.cantidad <= 10])
        productos_sin_stock = len([item for item in inventario_items if item.cantidad == 0])
        
        # Calcular valor total
        valor_inventario = 0
        for item in inventario_items:
            # Buscar el producto correspondiente para obtener el precio
            producto = next((p for p in productos if p.id_producto == item.id_producto), None)
            if producto:
                valor_inventario += producto.precio * item.cantidad  # Usar cantidad
        
        # Métricas principales
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("📦 Total Productos", total_productos)
        
        with col2:
            st.metric("⚠️ Bajo Stock", productos_bajo_stock, 
                     delta=f"-{productos_bajo_stock}" if productos_bajo_stock > 0 else "0")
        
        with col3:
            st.metric("❌ Sin Stock", productos_sin_stock,
                     delta=f"-{productos_sin_stock}" if productos_sin_stock > 0 else "0")
        
        with col4:
            st.metric("💰 Valor Total", f"S/. {valor_inventario:,.2f}")
        
        with col5:
            if total_productos > 0:
                stock_promedio = stock_total / total_productos
                st.metric("📊 Stock Promedio", f"{stock_promedio:.1f}")
            else:
                st.metric("📊 Stock Promedio", "0")
        
        st.markdown("---")
        
        # Gráficos principales
        col1, col2 = st.columns(2)
        
        with col1:
            mostrar_grafico_distribucion_stock()
        
        with col2:
            mostrar_grafico_valor_por_categoria()
        
        # Alertas críticas
        mostrar_resumen_alertas()
    
    except Exception as e:
        st.error(f"Error al cargar dashboard: {e}")
        import traceback
        st.error(f"Detalle del error: {traceback.format_exc()}")
        
if __name__ == "__main__":
    mostrar_pagina_inventario()