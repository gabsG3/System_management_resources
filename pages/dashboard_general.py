import streamlit as st
from pages import productos
from pages import categoria
from pages import empleado
from pages import almacen
from pages import ventas
from pages import compras
from pages import inventario
from pages import recetas
from pages import promociones

def mostrar_dashboard_general():
    st.title("📊 Dashboard General - Farmacia")

    seccion = st.selectbox("Seleccionar Dashboard", [
        "📦 Productos",
        "🏷️ Categorías",
        "👨‍⚕️ Empleados",
        "🏬 Almacén",
        "🧾 Ventas",
        "📥 Compras",
        "📊 Inventario",
        "🎉 Promociones"
    ])

    if seccion == "📦 Productos":
        productos.mostrar_dashboard_productos()
    elif seccion == "🏷️ Categorías":
        categoria.mostrar_dashboard_categorias()
    elif seccion == "👨‍⚕️ Empleados":
        empleado.mostrar_dashboard_empleados()
    elif seccion == "🏬 Almacén":
        almacen.mostrar_dashboard_almacenes()
    elif seccion == "🧾 Ventas":
        ventas.mostrar_dashboard_ventas()
    elif seccion == "📥 Compras":
        compras.mostrar_dashboard_compras()
    elif seccion == "📊 Inventario":
        inventario.mostrar_dashboard_inventario()
    elif seccion == "🎉 Promociones":
        promociones.mostrar_dashboard_promociones()

if __name__ == "__main__":
    mostrar_dashboard_general()
print("Funciones disponibles en inventario:", dir(inventario))