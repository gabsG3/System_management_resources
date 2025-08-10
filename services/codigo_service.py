import re
from sqlalchemy.orm import Session
from database.connection import get_session
from database.models import Producto

def generar_codigo_producto(nombre_producto: str) -> str:
    """
    Genera un código único basado en el nombre del producto
    
    Ejemplos:
    - "Paracetamol 500mg" -> "PARA001", "PARA002", etc.
    - "Ibuprofeno 400mg" -> "IBUP001"
    - "Vitamina C 1g" -> "VITC001"
    """
    # Limpiar y procesar el nombre
    nombre_limpio = limpiar_nombre(nombre_producto)
    
    # Extraer prefijo base
    prefijo_base = extraer_prefijo(nombre_limpio)
    
    # Generar código único
    codigo_unico = generar_codigo_unico(prefijo_base)
    
    return codigo_unico

def limpiar_nombre(nombre: str) -> str:
    """Limpia el nombre eliminando caracteres especiales y normalizando"""
    # Convertir a mayúsculas
    nombre = nombre.upper()
    
    # Remover caracteres especiales y números de dosis
    nombre = re.sub(r'\d+MG|\d+G|\d+ML|\d+%', '', nombre)
    nombre = re.sub(r'[^A-Z\s]', '', nombre)
    
    # Remover palabras comunes
    palabras_comunes = ['FORTE', 'EXTRA', 'PLUS', 'MAX', 'MINI', 'CREMA', 'JARABE', 'TABLETAS', 'CAPSULAS']
    for palabra in palabras_comunes:
        nombre = nombre.replace(palabra, '')
    
    # Limpiar espacios extra
    nombre = ' '.join(nombre.split())
    
    return nombre.strip()

def extraer_prefijo(nombre_limpio: str) -> str:
    """Extrae un prefijo de 4 letras del nombre limpio"""
    palabras = nombre_limpio.split()
    
    if not palabras:
        return "PROD"
    
    if len(palabras) == 1:
        # Una sola palabra: tomar primeras 4 letras
        palabra = palabras[0]
        if len(palabra) >= 4:
            return palabra[:4]
        else:
            return palabra.ljust(4, 'X')  # Rellenar con X si es muy corta
    
    elif len(palabras) == 2:
        # Dos palabras: 2 letras de cada una
        p1, p2 = palabras[0], palabras[1]
        return (p1[:2] + p2[:2]).ljust(4, 'X')
    
    else:
        # Tres o más palabras: primera letra de cada una (máximo 4)
        prefijo = ''.join([p[0] for p in palabras[:4] if p])
        return prefijo.ljust(4, 'X')

def generar_codigo_unico(prefijo_base: str) -> str:
    """Genera un código único agregando un número secuencial"""
    session = get_session()
    try:
        # Buscar códigos existentes con este prefijo
        codigos_existentes = session.query(Producto.codigo).filter(
            Producto.codigo.like(f"{prefijo_base}%")
        ).all()
        
        # Extraer números existentes
        numeros_usados = set()
        for (codigo,) in codigos_existentes:
            if codigo and len(codigo) >= 7:  # PARA001 = 7 caracteres
                numero_str = codigo[-3:]  # Últimos 3 caracteres
                try:
                    numero = int(numero_str)
                    numeros_usados.add(numero)
                except ValueError:
                    continue
        
        # Encontrar el siguiente número disponible
        siguiente_numero = 1
        while siguiente_numero in numeros_usados:
            siguiente_numero += 1
        
        # Generar código final
        codigo_final = f"{prefijo_base}{siguiente_numero:03d}"
        return codigo_final
        
    finally:
        session.close()

def actualizar_productos_sin_codigo():
    """Actualiza todos los productos existentes que no tienen código"""
    session = get_session()
    try:
        # Buscar productos sin código
        productos_sin_codigo = session.query(Producto).filter(
            (Producto.codigo == None) | (Producto.codigo == '')
        ).all()
        
        print(f"Encontrados {len(productos_sin_codigo)} productos sin código")
        
        for producto in productos_sin_codigo:
            nuevo_codigo = generar_codigo_producto(producto.nombre)
            producto.codigo = nuevo_codigo
            print(f"Producto: {producto.nombre} -> Código: {nuevo_codigo}")
        
        session.commit()
        print("✅ Códigos generados exitosamente")
        
        return len(productos_sin_codigo)
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error al generar códigos: {e}")
        raise e
    finally:
        session.close()

# Ejemplos de uso y testing
if __name__ == "__main__":
    # Probar generación de códigos
    ejemplos = [
        "Paracetamol 500mg",
        "Amoxicilina 500mg", 
        "Antigripal Forte",
        "Vitamina C 1g",
        "Crema Hidratante",
        "Omeprazol 20mg",
        "Ibuprofeno 400mg",
        "Gel Antibacterial"
    ]
    
    print("🧪 Probando generación de códigos:")
    for nombre in ejemplos:
        codigo = generar_codigo_producto(nombre)
        print(f"{nombre:<25} -> {codigo}")
    
    print("\n" + "="*50)
    print("Para actualizar productos existentes, ejecuta:")
    print("actualizar_productos_sin_codigo()")