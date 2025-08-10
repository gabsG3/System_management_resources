# utils/helpers.py

import streamlit as st
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError

# 🧠 1. Mostrar mensajes con Streamlit
def show_success(message):
    st.success(message)

def show_error(message):
    st.error(message)

def show_warning(message):
    st.warning(message)

# 📅 2. Obtener fecha y hora actual
def current_datetime():
    return datetime.now()

def format_datetime(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")

# 🔐 3. Validaciones comunes
def is_valid_dni(dni: str) -> bool:
    return dni.isdigit() and len(dni) == 8

def is_positive_number(value) -> bool:
    try:
        return float(value) > 0
    except (ValueError, TypeError):
        return False

# 🛠️ 4. Manejo de errores SQLAlchemy
def handle_sqlalchemy_error(error: SQLAlchemyError):
    st.error("Error en la base de datos.")
    st.exception(error)

# 🧹 5. Limpiar campos de texto
def clean_text(text: str) -> str:
    return text.strip().title()

# 🔍 6. Buscar por ID en una lista de diccionarios
def find_by_id(data_list, item_id, id_key="id"):
    return next((item for item in data_list if item.get(id_key) == item_id), None)

# 📦 7. Exportar a Excel desde DataFrame
def export_to_excel(df, filename="reporte.xlsx"):
    try:
        df.to_excel(filename, index=False)
        st.success(f"Exportado correctamente como {filename}")
    except Exception as e:
        st.error("No se pudo exportar el archivo.")
        st.exception(e)
