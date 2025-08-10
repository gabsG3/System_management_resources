import streamlit as st
from services.producto_service import producto_service, categoria_service
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd  

def mostrar_pagina_productos():
    st.title("📦 Gestión de Productos - Farmacia")
    
    # Sidebar para navegación
    menu_productos = st.sidebar.radio("Menú Productos", [
        "📋 Ver Productos",
        "➕ Agregar Producto", 
        "🔍 Buscar Producto",
        "✏️ Editar Producto",
        "⚠️ Alertas de Stock"
    ])
    
    if menu_productos == "📋 Ver Productos":
        mostrar_lista_productos()
    
    elif menu_productos == "➕ Agregar Producto":
        mostrar_formulario_agregar()
    
    elif menu_productos == "🔍 Buscar Producto":
        mostrar_busqueda_productos()
    
    elif menu_productos == "✏️ Editar Producto":
        mostrar_edicion_productos()
    
    elif menu_productos == "⚠️ Alertas de Stock":
        mostrar_alertas_stock()

def mostrar_lista_productos():
    df_exportar = producto_service.exportar_a_dataframe()
    
    st.download_button(
        label="⬇️ Descargar Productos (CSV)",
        data=df_exportar.to_csv(index=False).encode("utf-8"),
        file_name="productos_farmacia.csv",
        mime="text/csv"
    )
    
    st.header("📋 Lista de Productos")
    # Filtros
    col1, col2, col3 = st.columns(3)
    with col1:
        incluir_sin_stock = st.checkbox("Incluir productos sin stock", value=True)
    with col2:
        categorias = categoria_service.obtener_categorias()
        categoria_filtro = st.selectbox(
            "Filtrar por categoría",
            options=["Todas"] + [cat.nombre for cat in categorias]
        )
    
    # Obtener productos
    productos = producto_service.obtener_productos(incluir_sin_stock)
    
    # Filtrar por categoría si se seleccionó
    if categoria_filtro != "Todas":
        productos = [p for p in productos if p.categoria and p.categoria.nombre == categoria_filtro]
    
    if productos:
        data = []
        for producto in productos:
            data.append({
                "ID": producto.id_producto,
                "Nombre": producto.nombre,
                "Precio": f"S/. {producto.precio:.2f}",
                "Stock": producto.stock,
                "Categoría": producto.categoria.nombre if producto.categoria else "Sin categoría",
                "Estado Stock": "🔴 Bajo" if producto.necesita_restock else "🟢 Normal"
            })
        
        st.dataframe(data, use_container_width=True)
        
        # Métricas rápidas
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Productos", len(productos))
        with col2:
            bajo_stock = len([p for p in productos if p.necesita_restock])
            st.metric("Productos Bajo Stock", bajo_stock)
        with col3:
            sin_stock = len([p for p in productos if p.stock == 0])
            st.metric("Sin Stock", sin_stock)
        with col4:
            valor_total = sum(p.precio * p.stock for p in productos)
            st.metric("Valor Inventario", f"S/. {valor_total:,.2f}")
    else:
        st.info("No se encontraron productos con los filtros aplicados.")

def mostrar_formulario_agregar():
    st.header("➕ Agregar Nuevo Producto")
    
    # Obtener categorías para el selectbox
    categorias = categoria_service.obtener_categorias()
    
    if not categorias:
        st.warning("⚠️ No hay categorías disponibles. Debe crear categorías primero.")
        
        # Formulario rápido para crear categoría
        with st.expander("Crear nueva categoría"):
            with st.form("form_categoria"):
                nombre_cat = st.text_input("Nombre de la categoría")
                descripcion_cat = st.text_area("Descripción")
                tipo_cat = st.selectbox("Tipo", ["Medicamento", "Cosmético", "Suplemento", "Otros"])
                id_almacen = st.number_input("ID del Almacén", min_value=1, step=1)
                
                if st.form_submit_button("Crear Categoría"):
                    if nombre_cat:
                        categoria_data = {
                            "nombre": nombre_cat,
                            "descripcion": descripcion_cat,
                            "tipo": tipo_cat,
                            "id_almacen": id_almacen
                        }
                        if categoria_service.agregar_categoria(categoria_data):
                            st.success("✅ Categoría creada correctamente.")
                            st.rerun()
                        else:
                            st.error("❌ Error al crear la categoría.")
        return
    
    # Formulario principal
    with st.form("form_producto"):
        col1, col2 = st.columns(2)
        
        with col1:
            nombre = st.text_input("Nombre del Producto*")
            precio = st.number_input("Precio (S/.)*", min_value=0.01, step=0.01)
            stock = st.number_input("Stock Inicial", min_value=0, step=1, value=0)
        
        with col2:
            categoria_opciones = [(cat.id_categoria, cat.nombre) for cat in categorias]
            categoria_seleccionada = st.selectbox(
                "Categoría*",
                options=categoria_opciones,
                format_func=lambda x: x[1]
            )
        
        submitted = st.form_submit_button("💾 Guardar Producto")
        
        if submitted:
            if not all([nombre, precio, categoria_seleccionada]):
                st.error("Por favor, complete todos los campos obligatorios (*).")
            else:
                producto_data = {
                    "nombre": nombre.strip(),
                    "precio": precio,
                    "stock": stock,
                    "id_categoria": categoria_seleccionada[0]
                }
                
                if producto_service.agregar_producto(producto_data):
                    st.success("✅ Producto agregado correctamente.")
                    st.rerun()
                else:
                    st.error("❌ Error al agregar el producto.")

def mostrar_busqueda_productos():
    st.header("🔍 Buscar Productos")
    
    termino = st.text_input("Buscar por nombre del producto:")
    
    if termino:
        productos = producto_service.buscar_productos(termino)
        if productos:
            for producto in productos:
                with st.expander(f"📦 {producto.nombre} - Stock: {producto.stock}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**ID:** {producto.id_producto}")
                        st.write(f"**Precio:** S/. {producto.precio:.2f}")
                        st.write(f"**Stock:** {producto.stock}")
                    with col2:
                        st.write(f"**Categoría:** {producto.categoria.nombre if producto.categoria else 'Sin categoría'}")
                        if producto.necesita_restock:
                            st.warning("⚠️ Stock bajo - Necesita reposición")
                        else:
                            st.success("✅ Stock normal")
        else:
            st.info("No se encontraron productos con ese nombre.")

def mostrar_edicion_productos():
    st.header("✏️ Editar Producto")
    
    productos = producto_service.obtener_productos()
    if productos:
        opciones = [(p.id_producto, f"{p.nombre} (Stock: {p.stock})") for p in productos]
        seleccion = st.selectbox(
            "Seleccionar producto:",
            options=opciones,
            format_func=lambda x: x[1]
        )
        
        if seleccion:
            id_producto = seleccion[0]
            producto = producto_service.obtener_producto_por_id(id_producto)
            
            if producto:
                # Formulario de edición
                with st.form("form_editar_producto"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        nombre = st.text_input("Nombre", value=producto.nombre)
                        precio = st.number_input("Precio", value=float(producto.precio), min_value=0.01)
                    
                    with col2:
                        stock = st.number_input("Stock", value=producto.stock, min_value=0)
                        
                        # Categorías
                        categorias = categoria_service.obtener_categorias()
                        categoria_actual = next((i for i, cat in enumerate(categorias) 
                                              if cat.id_categoria == producto.id_categoria), 0)
                        categoria_opciones = [(cat.id_categoria, cat.nombre) for cat in categorias]
                        categoria_nueva = st.selectbox(
                            "Categoría",
                            options=categoria_opciones,
                            index=categoria_actual,
                            format_func=lambda x: x[1]
                        )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.form_submit_button("💾 Actualizar"):
                            producto_data = {
                                "nombre": nombre.strip(),
                                "precio": precio,
                                "stock": stock,
                                "id_categoria": categoria_nueva[0]
                            }
                            
                            if producto_service.actualizar_producto(id_producto, producto_data):
                                st.success("✅ Producto actualizado correctamente.")
                                st.rerun()
                            else:
                                st.error("❌ Error al actualizar el producto.")
                    
                    with col2:
                        if st.form_submit_button("🗑️ Eliminar", type="secondary"):
                            if producto_service.eliminar_producto(id_producto):
                                st.success("✅ Producto eliminado correctamente.")
                                st.rerun()
                            else:
                                st.error("❌ Error al eliminar el producto.")
    else:
        st.info("No hay productos registrados.")

def mostrar_alertas_stock():
    st.header("⚠️ Alertas de Stock Bajo")
    
    productos_bajo_stock = producto_service.obtener_productos_bajo_stock()
    
    if productos_bajo_stock:
        st.warning(f"🔴 {len(productos_bajo_stock)} productos necesitan reposición")
        
        for producto in productos_bajo_stock:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
                
                with col1:
                    st.write(f"**{producto.nombre}**")
                    st.write(f"Categoría: {producto.categoria.nombre if producto.categoria else 'Sin categoría'}")
                
                with col2:
                    st.metric("Stock Actual", producto.stock)
                
                with col3:
                    st.metric("Precio", f"S/. {producto.precio:.2f}")
                
                with col4:
                    # Botón para actualizar stock rápidamente
                    nuevo_stock = st.number_input(
                        f"Nuevo stock",
                        min_value=0,
                        value=producto.stock,
                        key=f"stock_{producto.id_producto}"
                    )
                    if st.button(f"Actualizar", key=f"btn_{producto.id_producto}"):
                        if producto_service.actualizar_stock(producto.id_producto, nuevo_stock):
                            st.success("✅ Stock actualizado")
                            st.rerun()
                
                st.divider()
    else:
        st.success("🟢 ¡Excelente! Todos los productos tienen stock suficiente.")

def mostrar_dashboard_productos():
    st.header("📊 Dashboard de Productos")
    
    # Obtener estadísticas
    stats = producto_service.obtener_estadisticas_productos()
    
    if stats:
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Productos", stats['total_productos'])
        with col2:
            st.metric("Sin Stock", stats['productos_sin_stock'])
        with col3:
            st.metric("Stock Bajo", stats['productos_bajo_stock'])
        with col4:
            st.metric("Valor Inventario", f"S/. {stats['valor_inventario']:,.2f}")
        
        # Gráficos
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de productos por categoría
            if stats['productos_por_categoria']:
                fig_categorias = px.pie(
                    values=list(stats['productos_por_categoria'].values()),
                    names=list(stats['productos_por_categoria'].keys()),
                    title="Productos por Categoría"
                )
                st.plotly_chart(fig_categorias, use_container_width=True)
        
        with col2:
            # Gráfico de estado de stock
            stock_data = {
                'Estado': ['Stock Normal', 'Stock Bajo', 'Sin Stock'],
                'Cantidad': [
                    stats['total_productos'] - stats['productos_bajo_stock'] - stats['productos_sin_stock'],
                    stats['productos_bajo_stock'],
                    stats['productos_sin_stock']
                ],
                'Color': ['green', 'orange', 'red']
            }
            
            fig_stock = px.bar(
                x=stock_data['Estado'],
                y=stock_data['Cantidad'],
                color=stock_data['Color'],
                title="Estado del Stock",
                color_discrete_map={'green': 'green', 'orange': 'orange', 'red': 'red'}
            )
            st.plotly_chart(fig_stock, use_container_width=True)
        
        # Tabla de productos más valiosos
        st.subheader("💰 Top 10 Productos Más Valiosos")
        productos = producto_service.obtener_productos()
        productos_valor = [(p.nombre, p.precio * p.stock, p.stock) for p in productos]
        productos_valor.sort(key=lambda x: x[1], reverse=True)
        
        if productos_valor:
            top_10 = productos_valor[:10]
            df_top = pd.DataFrame(top_10, columns=['Producto', 'Valor Total', 'Stock'])
            df_top['Valor Total'] = df_top['Valor Total'].apply(lambda x: f"S/. {x:.2f}")
            st.dataframe(df_top, use_container_width=True)

if __name__ == "__main__":
    mostrar_pagina_productos()