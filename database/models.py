from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Date, Numeric
from datetime import datetime
from sqlalchemy.orm import relationship
from database.base import Base

class Cliente(Base):
    __tablename__ = "cliente"
    
    id_cliente = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    dni = Column(String(20), unique=True, nullable=False)
    telefono = Column(String(20), nullable=True)
    
    # Relaciones
    recetas = relationship("Receta", back_populates="cliente")
    atenciones = relationship("AtencionCliente", back_populates="cliente")
    
    def __repr__(self):
        return f"<Cliente(id={self.id_cliente}, nombre='{self.nombre} {self.apellido}')>"

class Distrito(Base):
    __tablename__ = "distrito"
    
    id_distrito = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    codigo_postal = Column(String(10), nullable=True)
    
    # Relaciones
    sucursales = relationship("Sucursal", back_populates="distrito")
    proveedores = relationship("Proveedor", back_populates="distrito")
    
    def __repr__(self):
        return f"<Distrito(id={self.id_distrito}, nombre='{self.nombre}')>"

class Sucursal(Base):
    __tablename__ = "sucursal"
    
    id_sucursal = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    direccion = Column(String(200), nullable=False)
    telefono = Column(String(20), nullable=True)
    id_distrito = Column(Integer, ForeignKey("distrito.id_distrito"), nullable=False)
    
    # Relaciones
    distrito = relationship("Distrito", back_populates="sucursales")
    empleados = relationship("Empleado", back_populates="sucursal")
    almacenes = relationship("Almacen", back_populates="sucursal")
    inventarios = relationship("Inventario", back_populates="sucursal")
    
    def __repr__(self):
        return f"<Sucursal(id={self.id_sucursal}, nombre='{self.nombre}')>"

class Empleado(Base):
    __tablename__ = "empleado"
    
    id_empleado = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    dni = Column(String(20), unique=True, nullable=False)
    cajas = relationship("Caja", back_populates="empleado")
    id_sucursal = Column(Integer, ForeignKey("sucursal.id_sucursal"), nullable=False)
    
    # Relaciones
    sucursal = relationship("Sucursal", back_populates="empleados")
    ventas = relationship("Venta", back_populates="empleado")
    turnos = relationship("TurnoEmpleado", back_populates="empleado")
    
    def __repr__(self):
        return f"<Empleado(id={self.id_empleado}, nombre='{self.nombre} {self.apellido}')>"

class Proveedor(Base):
    __tablename__ = "proveedor"
    
    id_proveedor = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(20), nullable=True)
    ruc = Column(String(20), unique=True, nullable=False)
    email = Column(String(100), nullable=True)
    direccion = Column(String(200), nullable=True)  
    observaciones = Column(Text, nullable=True) 
    id_distrito = Column(Integer, ForeignKey("distrito.id_distrito"), nullable=False)
    
    # Relaciones
    distrito = relationship("Distrito", back_populates="proveedores")
    compras = relationship("Compra", back_populates="proveedor")
    
    def __repr__(self):
        return f"<Proveedor(id={self.id_proveedor}, nombre='{self.nombre}')>"

class Almacen(Base):
    __tablename__ = "almacen"

    id_almacen = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    ubicacion = Column(String(200), nullable=False)
    descripcion = Column(String(100), nullable=True) 
    capacidad = Column(Integer, nullable=False)
    estado = Column(String(50), nullable=False, default="Activo")
    tipo_almacen = Column(String(50), nullable=False, default="Principal")  # 👈 nuevo
    id_sucursal = Column(Integer, ForeignKey("sucursal.id_sucursal"), nullable=False)

    # Relaciones
    sucursal = relationship("Sucursal", back_populates="almacenes")
    categorias = relationship("CategoriaProducto", back_populates="almacen")

    def __repr__(self):
        return f"<Almacen(id={self.id_almacen}, nombre='{self.nombre}')>"


class CategoriaProducto(Base):
    __tablename__ = "categoria_producto"
    
    id_categoria = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=True)
    tipo = Column(String(50), nullable=False)
    estado = Column(String(20), default="Activo")
    id_almacen = Column(Integer, ForeignKey("almacen.id_almacen"), nullable=False)  # ✅ ESTA LÍNEA

    # Relaciones
    almacen = relationship("Almacen", back_populates="categorias")
    productos = relationship("Producto", back_populates="categoria")
    
    def __repr__(self):
        return f"<CategoriaProducto(id={self.id_categoria}, nombre='{self.nombre}')>"


class Producto(Base):
    __tablename__ = "producto"
    
    id_producto = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    precio = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    id_categoria = Column(Integer, ForeignKey("categoria_producto.id_categoria"), nullable=False)

    
    # Relaciones
    categoria = relationship("CategoriaProducto", back_populates="productos")
    promociones = relationship("Promocion", back_populates="producto")
    inventarios = relationship("Inventario", back_populates="producto")
    detalles_venta = relationship("DetalleVenta", back_populates="producto")
    detalles_compra = relationship("DetalleCompra", back_populates="producto")
    recetas_producto = relationship("RecetaProducto", back_populates="producto")
    
    @property
    def necesita_restock(self):
        """Indica si el producto necesita reposición (stock <= 10)"""
        return self.stock <= 10
    
    def __repr__(self):
        return f"<Producto(id={self.id_producto}, nombre='{self.nombre}', stock={self.stock})>"

class Promocion(Base):
    __tablename__ = "promocion"
    
    id_promocion = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descuento = Column(Float, nullable=False)
    fecha_inicio = Column(String(20), nullable=False)
    fecha_fin = Column(String(20), nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    
    # ✨ NUEVOS CAMPOS (opcionales, con valores por defecto)
    descripcion = Column(String(500), nullable=True, default="")
    tipo_promocion = Column(String(50), nullable=True, default="Descuento Porcentaje") 
    estado = Column(String(20), nullable=True, default="Activa")
    
    # Relaciones
    producto = relationship("Producto", back_populates="promociones")

class Inventario(Base):
    __tablename__ = "inventario"
    
    id_inventario = Column(Integer, primary_key=True, index=True)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    fecha_actualizacion = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    ubicacion = Column(String(100), nullable=False)
    id_sucursal = Column(Integer, ForeignKey("sucursal.id_sucursal"), nullable=False)
    
    # Relaciones
    producto = relationship("Producto", back_populates="inventarios")
    sucursal = relationship("Sucursal", back_populates="inventarios")
    
    def __repr__(self):
        return f"<Inventario(id={self.id_inventario}, producto_id={self.id_producto}, cantidad={self.cantidad})>"

class Venta(Base):
    __tablename__ = "venta"
    
    id_venta = Column(Integer, primary_key=True, index=True)
    fecha = Column(String(20), nullable=False)
    total = Column(Float, nullable=False)
    id_empleado = Column(Integer, ForeignKey("empleado.id_empleado"), nullable=False)
    observaciones = Column(Text, nullable=True)
    
    # Relaciones
    empleado = relationship("Empleado", back_populates="ventas")
    detalles = relationship("DetalleVenta", back_populates="venta")
    pagos = relationship("Pago", back_populates="venta")
    devoluciones = relationship("Devolucion", back_populates="venta")
    deliverys = relationship("Delivery", back_populates="venta")
    
    def __repr__(self):
        return f"<Venta(id={self.id_venta}, fecha='{self.fecha}', total={self.total})>"

class Compra(Base):
    __tablename__ = "compra"

    # ✅ CORREGIDO: Agregado autoincrement=True
    id_compra = Column(Integer, primary_key=True, autoincrement=True, index=True)
    fecha = Column(Date, nullable=True)  # ✅ Corregido: Date en lugar de String
    costo_total = Column(Numeric(10, 2), nullable=True)  # ✅ Corregido: Numeric para decimales
    id_proveedor = Column(Integer, ForeignKey("proveedor.id_proveedor"), nullable=True)
    observaciones = Column(String(100), nullable=True)  # ✅ Corregido: String(100) como en la BD
    estado = Column(String(20), default="Pendiente")

    tipo_compra = Column(String(50), nullable=True)  # NUEVO
    condiciones_pago = Column(String(50), nullable=True)  # NUEVO
    descuento = Column(Float, nullable=True)  # NUEVO

    proveedor = relationship("Proveedor", back_populates="compras")
    detalles = relationship("DetalleCompra", back_populates="compra")

class Pago(Base):
    __tablename__ = "pago"
    
    id_pago = Column(Integer, primary_key=True, index=True)
    fecha = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    monto = Column(Float, nullable=False)
    metodo_pago = Column(String(50), nullable=False)
    id_venta = Column(Integer, ForeignKey("venta.id_venta"), nullable=False)
    
    # Relaciones
    venta = relationship("Venta", back_populates="pagos")
    
    def __repr__(self):
        return f"<Pago(id={self.id_pago}, monto={self.monto}, metodo='{self.metodo_pago}')>"

class Devolucion(Base):
    __tablename__ = "devolucion"
    
    id_devolucion = Column(Integer, primary_key=True, index=True)
    motivo = Column(Text, nullable=False)
    fecha = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    monto = Column(Float, nullable=False)
    id_venta = Column(Integer, ForeignKey("venta.id_venta"), nullable=False)
    
    # Relaciones
    venta = relationship("Venta", back_populates="devoluciones")
    
    def __repr__(self):
        return f"<Devolucion(id={self.id_devolucion}, monto={self.monto}, motivo='{self.motivo[:30]}...')>"

class Delivery(Base):
    __tablename__ = "delivery"
    
    id_delivery = Column(Integer, primary_key=True, index=True)
    direccion_entrega = Column(String(200), nullable=False)
    fecha_entrega = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    costo = Column(Float, nullable=False)
    id_venta = Column(Integer, ForeignKey("venta.id_venta"), nullable=False)
    
    # Relaciones
    venta = relationship("Venta", back_populates="deliverys")
    
    def __repr__(self):
        return f"<Delivery(id={self.id_delivery}, direccion='{self.direccion_entrega[:30]}...', costo={self.costo})>"

class Receta(Base):
    __tablename__ = "receta"
    
    id_receta = Column(Integer, primary_key=True, index=True)
    descripcion = Column(Text, nullable=False)
    fecha = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    id_cliente = Column(Integer, ForeignKey("cliente.id_cliente"), nullable=False)
    
    # Relaciones
    cliente = relationship("Cliente", back_populates="recetas")
    productos = relationship("RecetaProducto", back_populates="receta")
    
    def __repr__(self):
        return f"<Receta(id={self.id_receta}, cliente_id={self.id_cliente}, fecha='{self.fecha}')>"

class AtencionCliente(Base):
    __tablename__ = "atencioncliente"
    
    id_atencion = Column(Integer, primary_key=True, index=True)
    descripcion = Column(Text, nullable=False)
    fecha = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    tipo = Column(String(50), nullable=False)
    id_cliente = Column(Integer, ForeignKey("cliente.id_cliente"), nullable=False)
    
    # Relaciones
    cliente = relationship("Cliente", back_populates="atenciones")
    
    def __repr__(self):
        return f"<AtencionCliente(id={self.id_atencion}, tipo='{self.tipo}', cliente_id={self.id_cliente})>"

class DetalleVenta(Base):
    __tablename__ = "detalle_venta"
    
    id_detalle = Column(Integer, primary_key=True, index=True)
    id_venta = Column(Integer, ForeignKey("venta.id_venta"), nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)
    
    # Relaciones
    venta = relationship("Venta", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_venta")
    
    @property
    def subtotal(self):
        """Calcula el subtotal del detalle"""
        return self.cantidad * self.precio_unitario
    
    def __repr__(self):
        return f"<DetalleVenta(id={self.id_detalle}, venta_id={self.id_venta}, cantidad={self.cantidad})>"

class DetalleCompra(Base):
    __tablename__ = "detalle_compra"
    
    id_detalle = Column(Integer, primary_key=True, autoincrement=True, index=True)
    id_compra = Column(Integer, ForeignKey("compra.id_compra"), nullable=False)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), nullable=False)
    cantidad = Column(Integer, nullable=False)
    costo_unitario = Column(Numeric(10, 2), nullable=False)  # ✅ Opcional: para mayor precisión
    
    # Relaciones
    compra = relationship("Compra", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_compra")
    
    @property
    def subtotal(self):
        """Calcula el subtotal del detalle"""
        return self.cantidad * self.costo_unitario
    
    def __repr__(self):
        return f"<DetalleCompra(id={self.id_detalle}, compra_id={self.id_compra}, cantidad={self.cantidad})>"
    
class RecetaProducto(Base):
    __tablename__ = "receta_producto"
    
    id_receta = Column(Integer, ForeignKey("receta.id_receta"), primary_key=True)
    id_producto = Column(Integer, ForeignKey("producto.id_producto"), primary_key=True)
    dosis = Column(String(50), nullable=False)
    frecuencia = Column(String(50), nullable=False)
    duracion = Column(String(50), nullable=False)
    
    # Relaciones
    receta = relationship("Receta", back_populates="productos")
    producto = relationship("Producto", back_populates="recetas_producto")
    
    def __repr__(self):
        return f"<RecetaProducto(receta_id={self.id_receta}, producto_id={self.id_producto}, dosis='{self.dosis}')>"

class TurnoEmpleado(Base):
    __tablename__ = "turno_empleado"
    
    id_turno = Column(Integer, primary_key=True, index=True)
    id_empleado = Column(Integer, ForeignKey("empleado.id_empleado"), nullable=False)
    fecha = Column(String(20), nullable=False)  # Podrías cambiar a DateTime
    hora_inicio = Column(String(10), nullable=False)  # Podrías cambiar a Time
    hora_fin = Column(String(10), nullable=False)
    turno = Column(String(20), nullable=False)
    
    # Relaciones
    empleado = relationship("Empleado", back_populates="turnos")
    
    def __repr__(self):
        return f"<TurnoEmpleado(id={self.id_turno}, empleado_id={self.id_empleado}, turno='{self.turno}')>"

class Caja(Base):
    __tablename__ = "caja"

    id_caja = Column(Integer, primary_key=True, index=True)
    id_empleado = Column(Integer, ForeignKey("empleado.id_empleado"), nullable=False)
    saldo_inicial = Column(Float, nullable=False)
    saldo_final = Column(Float, nullable=True)
    fecha_apertura = Column(DateTime, nullable=False)
    fecha_cierre = Column(DateTime, nullable=True)
    estado = Column(String(20), nullable=False)  # 'abierta' o 'cerrada'

    empleado = relationship("Empleado", back_populates="cajas")
def __repr__(self):
    return (f"<Caja(id_caja={self.id_caja}, id_empleado={self.id_empleado}, "
            f"saldo_inicial={self.saldo_inicial}, saldo_final={self.saldo_final}, "
            f"estado='{self.estado}', fecha_apertura={self.fecha_apertura}, fecha_cierre={self.fecha_cierre})>")
