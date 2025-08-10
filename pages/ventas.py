import streamlit as st
from services.producto_service import producto_service
from services.venta_service import crear_venta, obtener_productos_por_nombre_o_codigo
from services.caja_services import obtener_caja_abierta
from services.cliente_service import crear_cliente
from datetime import datetime
import pandas as pd

# Nota: Necesitarás crear services/cliente_service.py con la función obtener_cliente_por_dni(dni)

def barra_superior(cajero_nombre, turno):
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        pass
    with col2:
        st.markdown(f"### Cajero: {cajero_nombre} | Turno: {turno}")
    with col3:
        if st.button("Cerrar Sesión"):
            st.session_state.clear()
            st.rerun()

def verificar_caja_abierta(id_empleado):
    """Verifica si el empleado tiene una caja abierta"""
    try:
        caja = obtener_caja_abierta(id_empleado)
        return caja is not None
    except Exception as e:
        st.error(f"Error al verificar caja: {e}")
        return False

def buscar_cliente_por_dni(dni):
    """Busca cliente por DNI usando tu servicio real"""
    try:
        from services.cliente_service import obtener_cliente_por_dni
        return obtener_cliente_por_dni(dni)
    except ImportError:
        st.error("Servicio de clientes no encontrado. Implementa services/cliente_service.py")
        return None
    except Exception as e:
        st.error(f"Error al buscar cliente: {e}")
        return None

def registro_venta():
    st.header("🛒 Registro de Venta")
    
    # Verificar que hay caja abierta
    id_empleado = 1  # Aquí deberías obtener el id del cajero autenticado
    
    if not verificar_caja_abierta(id_empleado):
        st.error("❌ **No puedes realizar ventas sin abrir caja primero**")
        st.info("Ve al módulo de **Caja** para abrir caja antes de realizar ventas.")
        return

    # Inicializar variables de sesión
    if 'carrito' not in st.session_state:
        st.session_state.carrito = []
    if 'cliente_data' not in st.session_state:
        st.session_state.cliente_data = {"nombre": "", "dni": "", "direccion": ""}

    # ========== SECCIÓN DE CLIENTE ==========
    st.subheader("👤 Datos del Cliente")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        dni_cliente = st.text_input(
            "DNI del Cliente **(Obligatorio)**", 
            value=st.session_state.cliente_data["dni"],
            key="dni_input",
            help="Ingrese el DNI para buscar cliente o registrar uno nuevo"
        )
    
    with col2:
        st.write("")  # Espaciado
        if st.button("🔍 Buscar Cliente", type="secondary"):
            if dni_cliente:
                cliente_encontrado = buscar_cliente_por_dni(dni_cliente)
                if cliente_encontrado:
                    st.session_state.cliente_data = {
                        "dni": dni_cliente,
                        "nombre": cliente_encontrado["nombre"],
                        "id_cliente": cliente_encontrado["id_cliente"]
                    }
                    st.success(f"✅ Cliente encontrado: {cliente_encontrado['nombre']}")
                    st.rerun()
                else:
                    st.warning("⚠️ Cliente no encontrado. ¿Desea registrarlo?")
                    if st.button("➕ Registrar Cliente Nuevo", type="secondary"):
                        st.session_state.mostrar_form_cliente = True
            else:
                st.error("❌ Ingrese un DNI para buscar")

    # Actualizar DNI en session state
    st.session_state.cliente_data["dni"] = dni_cliente

    # Formulario para registrar cliente nuevo (si es necesario)
    if st.session_state.get('mostrar_form_cliente', False):
        with st.expander("➕ Registrar Cliente Nuevo", expanded=True):
            with st.form("form_cliente_rapido"):
                col1, col2 = st.columns(2)
                with col1:
                    nombre_nuevo = st.text_input("Nombre *", key="cliente_nombre_nuevo")
                with col2:
                    apellido_nuevo = st.text_input("Apellido *", key="cliente_apellido_nuevo")
                
                telefono_nuevo = st.text_input("Teléfono (opcional)", key="cliente_telefono_nuevo")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("✅ Registrar y Continuar", type="primary"):
                        if nombre_nuevo and apellido_nuevo:
                            try:
                                datos_cliente = {
                                    "nombre": nombre_nuevo.strip(),
                                    "apellido": apellido_nuevo.strip(),
                                    "dni": dni_cliente,
                                    "telefono": telefono_nuevo.strip() if telefono_nuevo else None
                                }
                                
                                id_cliente = crear_cliente(datos_cliente)
                                st.session_state.cliente_data = {
                                    "dni": dni_cliente,
                                    "nombre": f"{nombre_nuevo} {apellido_nuevo}",
                                    "id_cliente": id_cliente
                                }
                                st.session_state.mostrar_form_cliente = False
                                st.success("✅ Cliente registrado correctamente")
                                st.rerun()
                                
                            except Exception as e:
                                st.error(f"❌ Error al registrar cliente: {e}")
                        else:
                            st.error("❌ Complete nombre y apellido")
                
                with col2:
                    if st.form_submit_button("❌ Cancelar"):
                        st.session_state.mostrar_form_cliente = False
                        st.rerun()

    # Campos de cliente
    nombre_cliente = st.text_input(
        "Nombre del Cliente **(Obligatorio)**", 
        value=st.session_state.cliente_data.get("nombre", ""),
        key="nombre_input",
        disabled=bool(st.session_state.cliente_data.get("nombre"))
    )
    if not st.session_state.cliente_data.get("nombre"):
        st.session_state.cliente_data["nombre"] = nombre_cliente

    # ========== BÚSQUEDA DE PRODUCTOS CON AUTOCOMPLETADO ==========
    st.divider()
    st.subheader("🔍 Buscar Producto")
    
    # Input de búsqueda con autocompletado mejorado
    busqueda = st.text_input(
        "Escriba nombre o código del producto", 
        key="busqueda_producto",
        help="Comience a escribir y verá las opciones disponibles"
    )

    # Mostrar productos encontrados en tiempo real
    if busqueda and len(busqueda) >= 2:  # Buscar después de 2 caracteres
        try:
            productos = obtener_productos_por_nombre_o_codigo(busqueda)
            if productos:
                st.write("**Productos encontrados:**")
                
                # Mostrar cada producto como una tarjeta
                for producto in productos[:5]:  # Mostrar máximo 5 resultados
                    with st.container():
                        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                        
                        with col1:
                            # Mostrar descuentos/promociones si existen
                            descuento_texto = ""
                            if hasattr(producto, 'descuento') and producto.descuento > 0:
                                descuento_texto = f" 🏷️ **{producto.descuento}% OFF**"
                            elif hasattr(producto, 'promocion') and producto.promocion:
                                descuento_texto = f" 🎁 **{producto.promocion}**"
                            
                            st.write(f"**{producto.nombre}** (Código: {getattr(producto, 'codigo', 'N/A')}){descuento_texto}")
                        
                        with col2:
                            precio_original = producto.precio
                            precio_con_descuento = precio_original
                            
                            if hasattr(producto, 'descuento') and producto.descuento > 0:
                                precio_con_descuento = precio_original * (1 - producto.descuento/100)
                                st.write(f"~~S/. {precio_original:.2f}~~")
                                st.write(f"**S/. {precio_con_descuento:.2f}**")
                            else:
                                st.write(f"**S/. {precio_original:.2f}**")
                        
                        with col3:
                            stock_color = "🟢" if producto.stock > 10 else "🟡" if producto.stock > 0 else "🔴"
                            st.write(f"{stock_color} Stock: {producto.stock}")
                        
                        with col4:
                            if producto.stock <= 0:
                                st.write("❌ Sin stock")
                            else:
                                cantidad = st.number_input(
                                    "Cant.", 
                                    min_value=1, 
                                    max_value=producto.stock, 
                                    value=1,
                                    key=f"cant_prod_{producto.id_producto}"
                                )
                                if st.button("➕", key=f"add_{producto.id_producto}", help="Agregar al carrito"):
                                    agregar_al_carrito(producto, cantidad, precio_con_descuento)
                        
                        st.divider()
            else:
                st.info("🔍 No se encontraron productos. Intente con otro término.")
        except Exception as e:
            st.error(f"Error al buscar productos: {e}")

    # ========== MOSTRAR CARRITO ==========
    mostrar_carrito()

    # ========== RESUMEN Y FINALIZACIÓN ==========
    if st.session_state.carrito:
        st.divider()
        mostrar_resumen_y_finalizacion(id_empleado)

def agregar_al_carrito(producto, cantidad, precio_final):
    """Agrega un producto al carrito con precio ya calculado con descuentos"""
    for item in st.session_state.carrito:
        if item['id_producto'] == producto.id_producto:
            item['cantidad'] += cantidad
            item['subtotal'] = item['cantidad'] * item['precio']
            st.success(f"✅ Se agregaron {cantidad} unidades más de **{producto.nombre}**")
            st.rerun()
            return
    
    # Si no existe en el carrito, agregarlo
    st.session_state.carrito.append({
        'id_producto': producto.id_producto,
        'codigo': getattr(producto, 'codigo', 'N/A'),
        'nombre': producto.nombre,
        'precio': precio_final,  # Precio ya con descuento aplicado
        'precio_original': producto.precio,
        'cantidad': cantidad,
        'subtotal': cantidad * precio_final
    })
    st.success(f"✅ **{producto.nombre}** agregado al carrito")
    st.rerun()

def mostrar_carrito():
    """Muestra los productos en el carrito como una tabla profesional"""
    if not st.session_state.carrito:
        st.info("🛒 El carrito está vacío")
        return

    st.subheader("🛒 Productos en el Carrito")
    
    # Crear DataFrame para mejor visualización
    carrito_data = []
    for i, item in enumerate(st.session_state.carrito):
        carrito_data.append({
            'Código': item['codigo'],
            'Producto': item['nombre'],
            'Precio Unit.': f"S/. {item['precio']:.2f}",
            'Cantidad': item['cantidad'],
            'Subtotal': f"S/. {item['subtotal']:.2f}"
        })
    
    if carrito_data:
        df = pd.DataFrame(carrito_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Botones de acciones rápidas
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("🗑️ Limpiar Carrito", type="secondary"):
                st.session_state.carrito = []
                st.rerun()
        
        with col2:
            # Botón para editar cantidades (expandir sección)
            if st.button("✏️ Editar Cantidades"):
                st.session_state.mostrar_edicion = not st.session_state.get('mostrar_edicion', False)
        
        # Sección de edición (solo si está activada)
        if st.session_state.get('mostrar_edicion', False):
            st.write("**Editar cantidades:**")
            for i, item in enumerate(st.session_state.carrito):
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"**{item['nombre']}**")
                with col2:
                    nueva_cantidad = st.number_input(
                        "Cantidad", 
                        min_value=1, 
                        value=item['cantidad'], 
                        key=f"edit_cant_{i}"
                    )
                    if nueva_cantidad != item['cantidad']:
                        st.session_state.carrito[i]['cantidad'] = nueva_cantidad
                        st.session_state.carrito[i]['subtotal'] = nueva_cantidad * item['precio']
                        st.rerun()
                with col3:
                    if st.button("🗑️", key=f"del_{i}", help="Eliminar"):
                        st.session_state.carrito.pop(i)
                        st.rerun()

def mostrar_resumen_y_finalizacion(id_empleado):
    """Muestra el resumen final y permite finalizar la venta"""
    if not st.session_state.carrito:
        return
    
    # Validar datos obligatorios
    cliente_valido = (st.session_state.cliente_data.get("dni") and 
                     st.session_state.cliente_data.get("nombre"))
    
    if not cliente_valido:
        st.error("❌ **Complete los datos del cliente (DNI y Nombre son obligatorios)**")
        return

    # Cálculos
    subtotal = sum(item['subtotal'] for item in st.session_state.carrito)
    
    # Descuento adicional
    col1, col2 = st.columns(2)
    with col1:
        descuento_adicional = st.number_input(
            "Descuento adicional (%)", 
            min_value=0.0, 
            max_value=50.0, 
            value=0.0, 
            step=0.5,
            key="descuento_adicional"
        )
    
    descuento_monto = subtotal * (descuento_adicional / 100)
    subtotal_con_descuento = subtotal - descuento_monto
    igv = subtotal_con_descuento * 0.18
    total = subtotal_con_descuento + igv

    # Mostrar resumen como boleta
    st.subheader("🧾 Resumen de Compra")
    
    with st.container():
        st.markdown("---")
        
        # Datos del cliente
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Cliente:** {st.session_state.cliente_data['nombre']}")
            st.write(f"**DNI:** {st.session_state.cliente_data['dni']}")
        with col2:
            st.write(f"**Fecha:** {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            st.write(f"**Cajero:** {usuario['nombre']}")  # Usar datos reales del usuario
        
        st.markdown("---")
        
        # Resumen de montos
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write(f"**Subtotal:** S/. {subtotal:.2f}")
            if descuento_adicional > 0:
                st.write(f"**Descuento ({descuento_adicional}%):** -S/. {descuento_monto:.2f}")
            st.write(f"**IGV (18%):** S/. {igv:.2f}")
            st.markdown(f"### **TOTAL: S/. {total:.2f}**")
        
        with col2:
            metodo_pago = st.selectbox(
                "💳 Método de Pago", 
                ["Efectivo", "Tarjeta de Crédito", "Tarjeta de Débito", "Yape", "Plin", "Transferencia"],
                key="metodo_pago"
            )
            
            if metodo_pago == "Efectivo":
                monto_recibido = st.number_input(
                    "Monto recibido", 
                    min_value=total, 
                    value=total,
                    step=0.50,
                    key="monto_recibido"
                )
                vuelto = monto_recibido - total
                if vuelto > 0:
                    st.success(f"💰 **Vuelto: S/. {vuelto:.2f}**")

    # Botón finalizar venta
    st.markdown("---")
    if st.button("🎯 **FINALIZAR VENTA**", type="primary", use_container_width=True):
        finalizar_venta(total, descuento_adicional, metodo_pago, id_empleado)

def finalizar_venta(total, descuento, metodo_pago, id_empleado):
    """Procesa y finaliza la venta"""
    if not st.session_state.carrito:
        st.error("❌ El carrito está vacío")
        return
    
    # Preparar datos de venta con cliente real
    id_cliente = st.session_state.cliente_data.get("id_cliente")
    cliente_info = f"Cliente: {st.session_state.cliente_data['nombre']} (DNI: {st.session_state.cliente_data['dni']}) ID: {id_cliente}"
    observaciones = f"{cliente_info}, Pago: {metodo_pago}"
    if descuento > 0:
        observaciones += f", Descuento adicional: {descuento}%"
    
    venta_data = {
        'id_empleado': id_empleado,  # ID real del usuario logueado
        'id_cliente': id_cliente,     # ID del cliente si tu modelo lo soporta
        'total': total,
        'observaciones': observaciones
    }
    
    try:
        # Crear la venta
        id_venta = crear_venta(venta_data, st.session_state.carrito)
        
        # Mostrar mensaje de éxito
        st.success(f"🎉 **¡Venta #{id_venta} registrada correctamente!**")
        st.balloons()
        
        # Mostrar boleta final
        generar_boleta_final(id_venta, total, metodo_pago)
        
        # Limpiar datos
        st.session_state.carrito = []
        st.session_state.cliente_data = {"nombre": "", "dni": "", "id_cliente": None}
        st.session_state.mostrar_edicion = False
        st.session_state.mostrar_form_cliente = False
        
        # Opción de imprimir o nueva venta
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🖨️ Imprimir Boleta", type="secondary"):
                st.info("Función de impresión pendiente de implementar")
        with col2:
            if st.button("🆕 Nueva Venta", type="primary"):
                st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error al finalizar venta: {str(e)}")
        st.write("**Detalles del error:**")
        st.write(f"- Verifica que todos los productos tengan stock suficiente")
        st.write(f"- Error técnico: {e}")

def generar_boleta_final(id_venta, total, metodo_pago):
    """Genera la boleta final de venta"""
    st.markdown("---")
    st.subheader("🧾 BOLETA DE VENTA")
    
    with st.container():
        # Encabezado
        st.markdown("**TIENDA XYZ S.A.C.**")
        st.write("RUC: 20123456789")
        st.write("Av. Principal 123 - Lima, Perú")
        st.write("Tel: (01) 123-4567")
        
        st.markdown("---")
        
        # Información de venta
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**BOLETA:** B001-{id_venta:06d}")
            st.write(f"**Fecha:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        with col2:
            st.write(f"**Cliente:** {st.session_state.cliente_data['nombre']}")
            st.write(f"**DNI:** {st.session_state.cliente_data['dni']}")
        
        st.markdown("---")
        
        # Detalle de productos
        st.write("**DETALLE DE PRODUCTOS:**")
        for item in st.session_state.carrito:
            st.write(f"• {item['codigo']} - {item['nombre']}")
            st.write(f"  {item['cantidad']} x S/. {item['precio']:.2f} = S/. {item['subtotal']:.2f}")
        
        st.markdown("---")
        
        # Totales
        subtotal = sum(item['subtotal'] for item in st.session_state.carrito)
        igv = subtotal * 0.18
        
        st.write(f"**Subtotal:** S/. {subtotal:.2f}")
        st.write(f"**IGV (18%):** S/. {igv:.2f}")
        st.markdown(f"### **TOTAL: S/. {total:.2f}**")
        st.write(f"**Método de pago:** {metodo_pago}")
        
        st.markdown("---")
        st.write("*¡Gracias por su compra!*")

def main():
    """Función principal del módulo de ventas"""
    # La autenticación se maneja en el main.py principal
    registro_venta()

# Función auxiliar para verificar caja
def verificar_caja_abierta(id_empleado):
    """Verifica si el empleado tiene una caja abierta"""
    try:
        caja = obtener_caja_abierta(id_empleado)
        return caja is not None
    except Exception as e:
        st.error(f"Error al verificar caja: {e}")
        return False

if __name__ == "__main__":
    main()