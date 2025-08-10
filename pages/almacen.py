import streamlit as st
import pandas as pd
import plotly.express as px
from services.producto_service import producto_service
from services import categoria_service
from database.connection import get_session
from database.models import Almacen, Producto
from sqlalchemy.orm import joinedload

def mostrar_pagina_almacen():
    st.title("🏪 Gestión de Almacenes")
    
    menu = st.sidebar.radio("Menú Almacenes", [
        "🏪 Ver Almacenes", 
        "➕ Agregar Almacén",
        "📦 Productos por Almacén",
        "🔄 Transferencias"
    ])
    
    if menu == "🏪 Ver Almacenes":
        mostrar_lista_almacenes()
    elif menu == "➕ Agregar Almacén":
        mostrar_formulario_almacen()
    elif menu == "📦 Productos por Almacén":
        mostrar_productos_por_almacen()
    elif menu == "🔄 Transferencias":
        mostrar_transferencias()

def mostrar_lista_almacenes():
    """Mostrar lista de todos los almacenes con opción de eliminar"""
    st.header(" Lista de Almacenes")
    
    try:
        almacenes = obtener_almacenes()
        
        if almacenes:
            data = []
            for almacen in almacenes:
                productos_count = contar_productos_por_almacen(almacen.id_almacen)
                
                data.append({
                    "ID": almacen.id_almacen,
                    "Nombre": almacen.nombre,
                    "Ubicación": almacen.ubicacion,
                    "Capacidad": almacen.capacidad,
                    "Productos": productos_count,
                    "Estado": almacen.estado,
                    "Tipo": almacen.tipo_almacen
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            # --- 📥 Botón para exportar lista ---
            if st.button("📥 Exportar Lista"):
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name=f"almacenes_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )

            # --- 🗑 Eliminar almacén ---
            st.subheader("🗑 Eliminar Almacén")
            st.markdown(
                "<span style='color:red; font-weight:bold;'> ATENCIÓN: Esta acción es irreversible. "
                "Todos los productos asociados al almacén serán eliminados.</span>",
                unsafe_allow_html=True
            )

            id_a_eliminar = st.selectbox(
                "Selecciona un almacén para eliminar",
                [f"{a.id_almacen} - {a.nombre}" for a in almacenes]
            )

            confirmar = st.checkbox(" Confirmo que deseo eliminar este almacén permanentemente")
            
            if st.button("❌ Eliminar seleccionado"):
                if confirmar:
                    id_eliminar = int(id_a_eliminar.split(" - ")[0])
                    if eliminar_almacen(id_eliminar):
                        st.success("✅ Almacén eliminado correctamente.")
                        st.rerun()
                    else:
                        st.error("❌ Error al eliminar el almacén.")
                else:
                    st.warning("Debes confirmar antes de eliminar un almacén.")
        
        else:
            st.info("No hay almacenes registrados.")
            if st.button("➕ Crear Primer Almacén"):
                crear_almacen_inicial()
    
    except Exception as e:
        st.error(f"Error al cargar almacenes: {e}")

def eliminar_almacen(id_almacen):
    """Eliminar un almacén por ID"""
    session = get_session()
    try:
        almacen = session.query(Almacen).filter(Almacen.id_almacen == id_almacen).first()
        if almacen:
            session.delete(almacen)
            session.commit()
            return True
        return False
    except Exception as e:
        print(f"Error al eliminar almacén: {e}")
        session.rollback()
        return False
    finally:
        session.close()

def mostrar_formulario_almacen():
    """Formulario para crear/editar almacén"""
    st.header("➕ Gestionar Almacén")
    
    try:
        almacenes = obtener_almacenes()
        opciones = ["Nuevo Almacén"] + [f"{a.id_almacen} - {a.nombre}" for a in almacenes]
        seleccion = st.selectbox("Seleccionar Almacén", opciones)
        
        # Valores por defecto
        if seleccion == "Nuevo Almacén":
            nombre = ""
            ubicacion = ""
            capacidad = 1000
            tipo_almacen = "Principal"
            estado = "Activo"
            descripcion = ""
        else:
            id_selected = int(seleccion.split(" - ")[0])
            almacen = next((a for a in almacenes if a.id_almacen == id_selected), None)
            nombre = almacen.nombre
            ubicacion = almacen.ubicacion
            capacidad = almacen.capacidad
            tipo_almacen = almacen.tipo_almacen
            estado = almacen.estado
            descripcion = almacen.descripcion or ""
        
        with st.form("form_almacen"):
            col1, col2 = st.columns(2)
            
            with col1:
                nombre_input = st.text_input("Nombre del Almacén", value=nombre)
                ubicacion_input = st.text_input("Ubicación", value=ubicacion)
                capacidad_input = st.number_input("Capacidad", min_value=1, value=capacidad)
            
            with col2:
                tipo_input = st.selectbox(
                    "Tipo de Almacén", 
                    ["Principal", "Secundario", "Temporal", "Cuarentena"],
                    index=["Principal", "Secundario", "Temporal", "Cuarentena"].index(tipo_almacen)
                )
                estado_input = st.selectbox(
                    "Estado", 
                    ["Activo", "Inactivo", "Mantenimiento"],
                    index=["Activo", "Inactivo", "Mantenimiento"].index(estado)
                )
            
            descripcion_input = st.text_area("Descripción", value=descripcion)
            
            submitted = st.form_submit_button("💾 Guardar")
            if submitted:
                data = {
                    "nombre": nombre_input,
                    "ubicacion": ubicacion_input,
                    "capacidad": capacidad_input,
                    "tipo_almacen": tipo_input,
                    "estado": estado_input,
                    "descripcion": descripcion_input
                }
                
                if seleccion == "Nuevo Almacén":
                    if crear_almacen(data):
                        st.success("✅ Almacén creado correctamente.")
                    else:
                        st.error("❌ Error al crear almacén.")
                else:
                    if actualizar_almacen(id_selected, data):
                        st.success("✅ Almacén actualizado correctamente.")
                    else:
                        st.error("❌ Error al actualizar almacén.")
                st.rerun()
    
    except Exception as e:
        st.error(f"Error en formulario: {e}")

def mostrar_productos_por_almacen():
    """Mostrar productos por almacén específico"""
    st.header("📦 Productos por Almacén")
    
    try:
        almacenes = obtener_almacenes()
        
        if not almacenes:
            st.info("No hay almacenes registrados.")
            return
        
        # Selector de almacén
        almacen_opciones = {f"{a.nombre} - {a.ubicacion}": a.id_almacen for a in almacenes}
        almacen_seleccionado = st.selectbox(
            "Seleccionar Almacén", 
            list(almacen_opciones.keys()),
            key="select_almacen_productos"
        )
        
        if almacen_seleccionado:
            id_almacen = almacen_opciones[almacen_seleccionado]
            
            # Obtener productos específicos del almacén seleccionado
            productos = obtener_productos_por_almacen(id_almacen)
            
            if productos:
                # Filtros adicionales
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    mostrar_sin_stock = st.checkbox("Incluir sin stock", value=True)
                
                with col2:
                    # Obtener categorías específicas del almacén seleccionado
                    categorias = obtener_categorias_por_almacen(id_almacen)
                    categoria_filter = st.selectbox(
                        "Filtrar por categoría",
                        ["Todas"] + [c.nombre for c in categorias]
                    )
                
                with col3:
                    stock_minimo = st.number_input("Stock mínimo", min_value=0, value=0)
                
                # Aplicar filtros
                productos_filtrados = productos
                
                if not mostrar_sin_stock:
                    productos_filtrados = [p for p in productos_filtrados if p.stock > 0]
                
                if categoria_filter != "Todas":
                    productos_filtrados = [p for p in productos_filtrados 
                                         if p.categoria and p.categoria.nombre == categoria_filter]
                
                if stock_minimo > 0:
                    productos_filtrados = [p for p in productos_filtrados if p.stock >= stock_minimo]
                
                # Mostrar productos
                if productos_filtrados:
                    data = []
                    for producto in productos_filtrados:
                        data.append({
                            "ID": producto.id_producto,
                            "Nombre": producto.nombre,
                            "Stock": producto.stock,
                            "Precio": f"S/. {producto.precio:.2f}",
                            "Valor Total": f"S/. {producto.precio * producto.stock:.2f}",
                            "Categoría": producto.categoria.nombre if producto.categoria else "Sin categoría",
                            "Estado Stock": "🔴 Sin stock" if producto.stock == 0 
                                          else "🟡 Bajo stock" if producto.stock <= 10 
                                          else "🟢 Normal"
                        })
                    
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Estadísticas del almacén
                    st.subheader("📊 Estadísticas del Almacén")
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Total Productos", len(productos_filtrados))
                    
                    with col2:
                        total_stock = sum(p.stock for p in productos_filtrados)
                        st.metric("Total Stock", total_stock)
                    
                    with col3:
                        sin_stock = len([p for p in productos_filtrados if p.stock == 0])
                        st.metric("Sin Stock", sin_stock)
                    
                    with col4:
                        valor_total = sum(p.precio * p.stock for p in productos_filtrados)
                        st.metric("Valor Total", f"S/. {valor_total:,.2f}")
                
                else:
                    st.info("No hay productos que coincidan con los filtros aplicados.")
            
            else:
                st.info(f"No hay productos registrados en el almacén seleccionado: {almacen_seleccionado}")
    
    except Exception as e:
        st.error(f"Error al cargar productos por almacén: {e}")

def mostrar_transferencias():
    """Módulo de transferencias entre almacenes"""
    st.header("🔄 Transferencias entre Almacenes")
    
    try:
        almacenes = obtener_almacenes()
        productos = producto_service.obtener_productos()
        
        if len(almacenes) < 2:
            st.warning("Se necesitan al menos 2 almacenes para realizar transferencias.")
            return
        
        with st.form("form_transferencia"):
            col1, col2 = st.columns(2)
            
            with col1:
                almacen_origen = st.selectbox(
                    "Almacén Origen", 
                    [f"{a.id_almacen} - {a.nombre} ({a.ubicacion})" for a in almacenes]
                )
                
                producto_transferir = st.selectbox(
                    "Producto a Transferir",
                    [f"{p.id_producto} - {p.nombre} (Stock: {p.stock})" for p in productos if p.stock > 0]
                )
            
            with col2:
                almacen_destino = st.selectbox(
                    "Almacén Destino", 
                    [f"{a.id_almacen} - {a.nombre} ({a.ubicacion})" for a in almacenes]
                )
                
                cantidad = st.number_input("Cantidad a Transferir", min_value=1, max_value=100)
            
            motivo = st.text_area("Motivo de la Transferencia")
            
            submitted = st.form_submit_button("🔄 Realizar Transferencia")
            if submitted:
                if almacen_origen == almacen_destino:
                    st.error("❌ El almacén de origen y destino no pueden ser el mismo.")
                    return
                
                id_producto = int(producto_transferir.split(" - ")[0])
                id_origen = int(almacen_origen.split(" - ")[0])
                id_destino = int(almacen_destino.split(" - ")[0])
                
                session = get_session()
                try:
                    producto_origen = session.query(Producto).filter_by(id_producto=id_producto).first()
                    if not producto_origen or producto_origen.stock < cantidad:
                        st.error("❌ No hay suficiente stock para la transferencia.")
                        session.close()
                        return
                    
                    # Restar stock en origen
                    producto_origen.stock -= cantidad
                    
                    # Buscar si el producto existe en el almacén destino
                    producto_destino = session.query(Producto).filter_by(
                        nombre=producto_origen.nombre,
                        id_categoria=producto_origen.id_categoria
                    ).first()
                    
                    if producto_destino:
                        producto_destino.stock += cantidad
                    else:
                        # Crear un nuevo registro de producto en el almacén destino
                        nuevo_producto = Producto(
                            nombre=producto_origen.nombre,
                            precio=producto_origen.precio,
                            stock=cantidad,
                            id_categoria=producto_origen.id_categoria
                        )
                        session.add(nuevo_producto)
                    
                    session.commit()
                    st.success("✅ Transferencia realizada correctamente.")
                
                except Exception as e:
                    session.rollback()
                    st.error(f"Error al realizar la transferencia: {e}")
                
                finally:
                    session.close()
    
    except Exception as e:
        st.error(f"Error en transferencias: {e}")

def mostrar_grafico_almacenes_estado(almacenes):
    """Gráfico de estado de almacenes"""
    if almacenes:
        estados = {}
        for almacen in almacenes:
            estado = almacen.estado
            estados[estado] = estados.get(estado, 0) + 1
        
        fig = px.pie(
            values=list(estados.values()),
            names=list(estados.keys()),
            title="Estado de Almacenes"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos de almacenes.")

def mostrar_grafico_capacidad_almacenes(almacenes):
    """Gráfico de capacidad de almacenes"""
    if almacenes:
        nombres = [a.nombre for a in almacenes]
        capacidades = [a.capacidad for a in almacenes]
        
        fig = px.bar(
            x=nombres,
            y=capacidades,
            title="Capacidad de Almacenes",
            labels={"x": "Almacenes", "y": "Capacidad"}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos de capacidad.")

def obtener_categorias_por_almacen(id_almacen):
    """Obtener categorías específicas de un almacén"""
    from database.models import CategoriaProducto
    session = get_session()
    try:
        categorias = session.query(CategoriaProducto)\
            .filter(CategoriaProducto.id_almacen == id_almacen)\
            .all()
        return categorias
    except Exception as e:
        print(f"Error al obtener categorías del almacén {id_almacen}: {e}")
        return []
    finally:
        session.close()

def contar_productos_por_almacen(id_almacen):
    """Contar productos específicos de un almacén a través de categorías"""
    from database.models import CategoriaProducto
    session = get_session()
    try:
        count = session.query(Producto)\
            .join(CategoriaProducto, Producto.id_categoria == CategoriaProducto.id_categoria)\
            .filter(CategoriaProducto.id_almacen == id_almacen)\
            .count()
        return count
    except Exception as e:
        print(f"Error al contar productos del almacén {id_almacen}: {e}")
        return 0
    finally:
        session.close()

def obtener_productos_por_almacen(id_almacen):
    """Obtener productos específicos de un almacén a través de categorías"""
    from database.models import CategoriaProducto
    session = get_session()
    try:
        productos = (
            session.query(Producto)
            .join(CategoriaProducto, Producto.id_categoria == CategoriaProducto.id_categoria)
            .options(joinedload(Producto.categoria)) 
            .filter(CategoriaProducto.id_almacen == id_almacen)
            .all()
        )
        return productos
    except Exception as e:
        print(f"Error al obtener productos del almacén {id_almacen}: {e}")
        return []
    finally:
        session.close()

# Funciones auxiliares 
def obtener_almacenes():
    """Obtener todos los almacenes"""
    session = get_session()
    try:
        almacenes = session.query(Almacen).all()
        return almacenes
    except Exception as e:
        print(f"Error al obtener almacenes: {e}")
        return []
    finally:
        session.close()

def crear_almacen(data):
    """Crear nuevo almacén"""
    session = get_session()
    try:
        almacen = Almacen(**data)
        session.add(almacen)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"[ERROR crear_almacen] {e}")  # Solo en consola para desarrolladores
        st.error("❌ No se pudo crear el almacén. Verifique los datos ingresados.")  # Mensaje limpio
        return False
    finally:
        session.close()


def actualizar_almacen(id_almacen, data):
    """Actualizar almacén existente"""
    session = get_session()
    try:
        almacen = session.query(Almacen).filter(Almacen.id_almacen == id_almacen).first()
        if almacen:
            for key, value in data.items():
                if hasattr(almacen, key):
                    setattr(almacen, key, value)
            session.commit()
            return True
        return False
    except Exception as e:
        print(f"Error al actualizar almacén: {e}")
        session.rollback()
        return False
    finally:
        session.close()

def crear_almacen_inicial():
    """Crear almacén principal inicial"""
    data = {
        "nombre": "Almacén Principal",
        "ubicacion": "Planta Baja - Local Principal",
        "capacidad": 10000,
        "tipo_almacen": "Principal",
        "estado": "Activo",
        "descripcion": "Almacén principal creado automáticamente"
    }
    
    if crear_almacen(data):
        st.success("✅ Almacén principal creado correctamente.")
        st.rerun()
    else:
        st.error("❌ Error al crear almacén principal.")
        
def mostrar_dashboard_almacenes():
    """Dashboard principal de almacenes"""
    st.header("📊 Dashboard de Almacenes")
    
    try:
        almacenes = obtener_almacenes()
        todos_productos = []
        for almacen in almacenes:
            productos_almacen = obtener_productos_por_almacen(almacen.id_almacen)
            todos_productos.extend(productos_almacen)
        
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🏪 Total Almacenes", len(almacenes))
        
        with col2:
            almacenes_activos = len([a for a in almacenes if a.estado == "Activo"])
            st.metric("✅ Almacenes Activos", almacenes_activos)
        
        with col3:
            st.metric("📦 Total Productos", len(todos_productos))
        
        with col4:
            valor_total = sum(p.precio * p.stock for p in todos_productos)
            st.metric("💰 Valor Total", f"S/. {valor_total:,.2f}")
        
        st.markdown("---")
        
        # Gráficos
        col1, col2 = st.columns(2)
        
        with col1:
            mostrar_grafico_almacenes_estado(almacenes)
        
        with col2:
            mostrar_grafico_capacidad_almacenes(almacenes)
    
    except Exception as e:
        st.error(f"Error al cargar dashboard: {e}")

if __name__ == "__main__":
    mostrar_pagina_almacen()