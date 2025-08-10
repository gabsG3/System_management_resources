import streamlit as st
from services.producto_service import producto_service
from services import categoria_service
import pandas as pd
import plotly.express as px

def mostrar_pagina_categorias():
    st.title("🏷️ Gestión de Categorías")

    menu = st.sidebar.radio("Menú Categorías", [
        "📋 Ver Categorías",
        "➕ Agregar / Editar Categoría"
    ])
    
    if menu == "📋 Ver Categorías":
        mostrar_lista_categorias()
    
    elif menu == "➕ Agregar / Editar Categoría":
        mostrar_formulario_categoria()

def mostrar_lista_categorias():
    st.header("📋 Lista de Categorías")
    
    categorias = categoria_service.obtener_categorias()
    
    if categorias:
        data = []
        for cat in categorias:
            data.append({
                "ID": cat.id_categoria,
                "Nombre": cat.nombre,
                "Descripción": cat.descripcion,
                "Tipo": cat.tipo,
                "Estado": cat.estado
            })
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)

        # --- 📥 Botón para exportar lista ---
        if st.button("📥 Exportar Lista"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Descargar CSV",
                data=csv,
                file_name=f"categorias_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

        # --- 🗑 Eliminar categoría ---
        st.subheader("🗑 Eliminar Categoría")
        st.markdown(
            "<span style='color:red; font-weight:bold;'> ATENCIÓN: Esta acción es irreversible. "
            "Si la categoría tiene productos asociados, podrían verse afectados.</span>",
            unsafe_allow_html=True
        )

        opciones = [f"{cat.id_categoria} - {cat.nombre}" for cat in categorias]
        seleccion = st.selectbox("Seleccionar categoría a eliminar", opciones)

        if seleccion:
            id_selected = int(seleccion.split(" - ")[0])
            categoria_seleccionada = next((c for c in categorias if c.id_categoria == id_selected), None)
            
            if categoria_seleccionada:
                num_productos = categoria_service.contar_productos_por_categoria(id_selected)
                if num_productos > 0:
                    st.warning(f"⚠️ Esta categoría tiene {num_productos} producto(s) asociado(s).")

            confirmar = st.checkbox(" Confirmo que deseo eliminar esta categoría permanentemente")
            
            if st.button("❌ Eliminar categoría seleccionada"):
                if confirmar:
                    try:
                        if categoria_service.eliminar_categoria(id_selected):
                            st.success("✅ Categoría eliminada correctamente.")
                            st.rerun()
                        else:
                            st.error("❌ No se pudo eliminar la categoría. Puede que tenga productos asociados.")
                    except Exception as e:
                        st.error(f"❌ Error inesperado al eliminar: {str(e)}")
                else:
                    st.warning("Debes confirmar antes de eliminar una categoría.")
    
    else:
        st.info("No hay categorías registradas.")

def mostrar_formulario_categoria():
    st.header("➕ Crear o Editar Categoría")
    
    tipos_disponibles = ["Medicamento", "Fármaco", "Cosmético", "Suplemento", "Otros"]
    
    categorias = categoria_service.obtener_categorias()
    opciones = ["Nueva Categoría"] + [f"{cat.id_categoria} - {cat.nombre}" for cat in categorias]
    seleccion = st.selectbox("Seleccionar Categoría", opciones)
    
    if seleccion == "Nueva Categoría":
        id_categoria = ""
        nombre = ""
        descripcion = ""
        tipo = "Medicamento"
        estado = "Activo"
    else:
        id_selected = seleccion.split(" - ")[0]
        categoria = next((c for c in categorias if str(c.id_categoria) == id_selected), None)
        if categoria:
            id_categoria = categoria.id_categoria
            nombre = categoria.nombre
            descripcion = categoria.descripcion
            tipo = categoria.tipo
            estado = categoria.estado
        else:
            id_categoria = ""
            nombre = ""
            descripcion = ""
            tipo = "Medicamento"
            estado = "Activo"

    with st.form("form_categoria", clear_on_submit=False):
        nombre_input = st.text_input("Nombre", value=nombre)
        descripcion_input = st.text_area("Descripción", value=descripcion)
        
        try:
            tipo_index = tipos_disponibles.index(tipo) if tipo in tipos_disponibles else 0
        except ValueError:
            tipo_index = 0
            
        tipo_input = st.selectbox("Tipo", tipos_disponibles, index=tipo_index)
        
        estados_disponibles = ["Activo", "Inactivo"]
        try:
            estado_index = estados_disponibles.index(estado) if estado in estados_disponibles else 0
        except ValueError:
            estado_index = 0
            
        estado_input = st.selectbox("Estado", estados_disponibles, index=estado_index)
        
        submitted = st.form_submit_button("💾 Guardar")
        
        if submitted:
            if not nombre_input.strip():
                st.error("❌ El nombre de la categoría es obligatorio.")
                return
                
            data = {
                "nombre": nombre_input.strip(),
                "descripcion": descripcion_input.strip(),
                "tipo": tipo_input,
                "estado": estado_input
            }
            
            try:
                if seleccion == "Nueva Categoría":
                    if categoria_service.categoria_existe(nombre_input.strip()):
                        st.error("❌ Ya existe una categoría con ese nombre.")
                        return
                        
                    ok, _ = categoria_service.agregar_categoria(data)
                    if ok:
                        st.success("✅ Categoría creada correctamente.")
                        st.rerun()
                    else:
                        st.error("❌ Error al crear la categoría.")

                else:
                    if categoria_service.categoria_existe(nombre_input.strip(), excluir_id=id_categoria):
                        st.error("❌ Ya existe otra categoría con ese nombre.")
                        return
                    
                    if categoria_service.actualizar_categoria(id_categoria, data):
                        st.success("✅ Categoría actualizada correctamente.")
                        st.rerun()
                    else:
                        st.error("❌ Error al actualizar la categoría.")
                        
            except Exception as e:
                st.error(f"❌ Error inesperado: {str(e)}")

def mostrar_dashboard_categorias():
    st.header("📊 Dashboard de Categorías")

    categorias = categoria_service.obtener_categorias()
    productos = producto_service.obtener_productos()

    total_categorias = len(categorias)
    total_productos = len(productos)
    categorias_con_productos = {}
    
    for cat in categorias:
        count = len([p for p in productos if p.id_categoria == cat.id_categoria])
        categorias_con_productos[cat.nombre] = count

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Categorías", total_categorias)
    with col2:
        st.metric("Total Productos", total_productos)

    if categorias_con_productos:
        fig = px.bar(
            x=list(categorias_con_productos.keys()),
            y=list(categorias_con_productos.values()),
            labels={'x': 'Categoría', 'y': 'Cantidad de Productos'},
            title="Productos por Categoría"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay categorías con productos para mostrar.")

if __name__ == "__main__":
    mostrar_pagina_categorias()
