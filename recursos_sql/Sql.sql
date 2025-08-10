
CREATE DATABASE SistemaGRE;
USE SistemaGRE;

CREATE TABLE Cliente (
    id_cliente INT PRIMARY KEY,
    nombre VARCHAR(50),
    apellido VARCHAR(50),
    dni CHAR(8),
    telefono VARCHAR(15)
);

CREATE TABLE Distrito (
    id_distrito INT PRIMARY KEY,
    nombre VARCHAR(40),
    codigo_postal VARCHAR(4)
);

CREATE TABLE Sucursal (
    id_sucursal INT PRIMARY KEY,
    nombre VARCHAR(50),
    direccion VARCHAR(100),
    telefono VARCHAR(15),
    id_distrito INT,
    FOREIGN KEY (id_distrito) REFERENCES Distrito(id_distrito)
);

CREATE TABLE Empleado (
    id_empleado INT PRIMARY KEY,
    nombre VARCHAR(50),
    apellido VARCHAR(50),
    dni CHAR(8),
    id_sucursal INT,
    FOREIGN KEY (id_sucursal) REFERENCES Sucursal(id_sucursal)
);

CREATE TABLE Proveedor (
    id_proveedor INT PRIMARY KEY,
    nombre VARCHAR(50),
    telefono VARCHAR(15),
    ruc CHAR(11),
    email VARCHAR(50),
    id_distrito INT,
    FOREIGN KEY (id_distrito) REFERENCES Distrito(id_distrito)
);

CREATE TABLE Almacen (
    id_almacen INT PRIMARY KEY,
    nombre VARCHAR(50),
    ubicacion VARCHAR(100),
    capacidad INT,
    id_sucursal INT,
    FOREIGN KEY (id_sucursal) REFERENCES Sucursal(id_sucursal)
);

CREATE TABLE Categoria_Producto (
    id_categoria INT PRIMARY KEY,
    nombre VARCHAR(40),
    descripcion VARCHAR(100),
    tipo VARCHAR(30),
    estado VARCHAR(20),
    id_almacen INT,
    FOREIGN KEY (id_almacen) REFERENCES Almacen(id_almacen)
);

CREATE TABLE Producto (
    id_producto INT PRIMARY KEY,
    nombre VARCHAR(50),
    precio DECIMAL(10,2),
    stock INT,
    id_categoria INT,
    FOREIGN KEY (id_categoria) REFERENCES Categoria_Producto(id_categoria)
);

CREATE TABLE Promocion (
    id_promocion INT PRIMARY KEY,
    nombre VARCHAR(50),
    descuento DECIMAL(5,2),
    fecha_inicio DATE,
    fecha_fin DATE,
    id_producto INT,
    FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
);

CREATE TABLE Inventario (
    id_inventario INT PRIMARY KEY,
    id_producto INT,
    cantidad INT,
    fecha_actualizacion DATE,
    ubicacion VARCHAR(50),
    id_sucursal INT,
    FOREIGN KEY (id_producto) REFERENCES Producto(id_producto),
    FOREIGN KEY (id_sucursal) REFERENCES Sucursal(id_sucursal)
);

CREATE TABLE Venta (
    id_venta INT PRIMARY KEY,
    fecha DATE,
    total DECIMAL(10,2),
    id_empleado INT,
    observaciones VARCHAR(100),
    FOREIGN KEY (id_empleado) REFERENCES Empleado(id_empleado)
);

CREATE TABLE Compra (
    id_compra INT PRIMARY KEY,
    fecha DATE,
    costo_total DECIMAL(10,2),
    id_proveedor INT,
    observaciones VARCHAR(100),
    FOREIGN KEY (id_proveedor) REFERENCES Proveedor(id_proveedor)
);

CREATE TABLE Pago (
    id_pago INT PRIMARY KEY,
    fecha DATE,
    monto DECIMAL(10,2),
    metodo_pago VARCHAR(30),
    id_venta INT,
    FOREIGN KEY (id_venta) REFERENCES Venta(id_venta)
);

CREATE TABLE Devolucion (
    id_devolucion INT PRIMARY KEY,
    motivo VARCHAR(100),
    fecha DATE,
    monto DECIMAL(10,2),
    id_venta INT,
    FOREIGN KEY (id_venta) REFERENCES Venta(id_venta)
);

CREATE TABLE Delivery (
    id_delivery INT PRIMARY KEY,
    direccion_entrega VARCHAR(100),
    fecha_entrega DATE,
    costo DECIMAL(10,2),
    id_venta INT,
    FOREIGN KEY (id_venta) REFERENCES Venta(id_venta)
);

CREATE TABLE Receta (
    id_receta INT PRIMARY KEY,
    descripcion VARCHAR(100),
    fecha DATE,
    id_cliente INT,
    FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente)
);

CREATE TABLE AtencionCliente (
    id_atencion INT PRIMARY KEY,
    descripcion VARCHAR(100),
    fecha DATE,
    tipo VARCHAR(30),
    id_cliente INT,
    FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente)
);

CREATE TABLE Detalle_Venta (
    id_detalle INT PRIMARY KEY,
    id_venta INT,
    id_producto INT,
    cantidad INT,
    precio_unitario DECIMAL(10,2),
    FOREIGN KEY (id_venta) REFERENCES Venta(id_venta),
    FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
);

CREATE TABLE Detalle_Compra (
    id_detalle INT PRIMARY KEY,
    id_compra INT,
    id_producto INT,
    cantidad INT,
    costo_unitario DECIMAL(10,2),
    FOREIGN KEY (id_compra) REFERENCES Compra(id_compra),
    FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
);

CREATE TABLE Receta_Producto (
    id_receta INT,
    id_producto INT,
    dosis VARCHAR(50),
    frecuencia VARCHAR(50),
    duracion VARCHAR(50),
    PRIMARY KEY (id_receta, id_producto),
    FOREIGN KEY (id_receta) REFERENCES Receta(id_receta),
    FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
);

CREATE TABLE Turno_Empleado (
    id_turno INT PRIMARY KEY,
    id_empleado INT,
    fecha DATE,
    hora_inicio TIME,
    hora_fin TIME,
    turno VARCHAR(20),
    FOREIGN KEY (id_empleado) REFERENCES Empleado(id_empleado)
);

INSERT INTO Cliente VALUES (1, 'Juan', 'Pérez', '12345678', '987654321');
INSERT INTO Cliente VALUES (2, 'María', 'González', '87654321', '987567890');
INSERT INTO Cliente VALUES (3, 'Pedro', 'Sánchez', '11223344', '987876543');
INSERT INTO Cliente VALUES (4, 'Ana', 'López', '55667788', '987234567');
INSERT INTO Cliente VALUES (5, 'Carlos', 'Ramírez', '99887766', '987112233');
INSERT INTO Cliente VALUES (6, 'Laura', 'Martínez', '44332211', '987443322');
INSERT INTO Cliente VALUES (7, 'David', 'Torres', '66778899', '987654987');
INSERT INTO Cliente VALUES (8, 'Sofía', 'Hernández', '77889900', '987765432');
INSERT INTO Cliente VALUES (9, 'Roberto', 'Paredes', '88990011', '987876012');
INSERT INTO Cliente VALUES (10, 'Elena', 'Gutiérrez', '99001122', '987332211');
INSERT INTO Cliente VALUES (11, 'Luis', 'Rojas', '11112222', '987123456');
INSERT INTO Cliente VALUES (12, 'Patricia', 'Cruz', '22223333', '987234567');
INSERT INTO Cliente VALUES (13, 'Jorge', 'Salas', '33334444', '987345678');
INSERT INTO Cliente VALUES (14, 'Lucía', 'Delgado', '44445555', '987456789');
INSERT INTO Cliente VALUES (15, 'Miguel', 'Ortega', '55556666', '987567890');

INSERT INTO Distrito VALUES (1, 'Miraflores', '1574');
INSERT INTO Distrito VALUES (2, 'San Isidro', '1507');
INSERT INTO Distrito VALUES (3, 'Surco', '1503');
INSERT INTO Distrito VALUES (4, 'La Molina', '1026');
INSERT INTO Distrito VALUES (5, 'San Borja', '1506');
INSERT INTO Distrito VALUES (6, 'Lince', '1546');
INSERT INTO Distrito VALUES (7, 'Jesús María', '1572');
INSERT INTO Distrito VALUES (8, 'Pueblo Libre', '1084');
INSERT INTO Distrito VALUES (9, 'Callao', '0701');
INSERT INTO Distrito VALUES (10, 'San Miguel', '1088');
INSERT INTO Distrito VALUES (11, 'Barranco', '1563');
INSERT INTO Distrito VALUES (12, 'Chorrillos', '1564');
INSERT INTO Distrito VALUES (13, 'Villa El Salvador', '1507');
INSERT INTO Distrito VALUES (14, 'Comas', '1536');
INSERT INTO Distrito VALUES (15, 'Los Olivos', '1534');

INSERT INTO Sucursal VALUES (1, 'Sucursal Miraflores', 'Av. Larco 123', '987654321', 1);
INSERT INTO Sucursal VALUES (2, 'Sucursal San Isidro', 'Calle Los Laureles 456', '987567890', 2);
INSERT INTO Sucursal VALUES (3, 'Sucursal Surco', 'Av. Caminos del Inca 789', '987876543', 3);
INSERT INTO Sucursal VALUES (4, 'Sucursal La Molina', 'Av. Javier Prado 321', '987234567', 4);
INSERT INTO Sucursal VALUES (5, 'Sucursal San Borja', 'Av. San Borja Norte 456', '987112233', 5);
INSERT INTO Sucursal VALUES (6, 'Sucursal Lince', 'Jr. Risso 123', '987443322', 6);
INSERT INTO Sucursal VALUES (7, 'Sucursal Jesús María', 'Av. Arenales 234', '987654987', 7);
INSERT INTO Sucursal VALUES (8, 'Sucursal Pueblo Libre', 'Av. Bolívar 345', '987765432', 8);
INSERT INTO Sucursal VALUES (9, 'Sucursal Callao', 'Av. Sáenz Peña 567', '987876012', 9);
INSERT INTO Sucursal VALUES (10, 'Sucursal San Miguel', 'Av. La Marina 678', '987332211', 10);
INSERT INTO Sucursal VALUES (11, 'Sucursal Barranco', 'Av. Grau 111', '987221133', 11);
INSERT INTO Sucursal VALUES (12, 'Sucursal Chorrillos', 'Av. Huaylas 222', '987442255', 12);
INSERT INTO Sucursal VALUES (13, 'Sucursal Villa El Salvador', 'Av. El Sol 333', '987553366', 13);
INSERT INTO Sucursal VALUES (14, 'Sucursal Comas', 'Av. Universitaria 444', '987664477', 14);
INSERT INTO Sucursal VALUES (15, 'Sucursal Los Olivos', 'Av. Izaguirre 555', '987775588', 15);

INSERT INTO Empleado VALUES (1, 'Carlos', 'Ramírez', '12345678', 1);
INSERT INTO Empleado VALUES (2, 'Lucía', 'Gonzales', '23456789', 2);
INSERT INTO Empleado VALUES (3, 'José', 'Fernández', '34567890', 3);
INSERT INTO Empleado VALUES (4, 'María', 'Torres', '45678901', 4);
INSERT INTO Empleado VALUES (5, 'Andrés', 'Vega', '56789012', 5);
INSERT INTO Empleado VALUES (6, 'Paola', 'Sánchez', '67890123', 6);
INSERT INTO Empleado VALUES (7, 'Diego', 'Quispe', '78901234', 7);
INSERT INTO Empleado VALUES (8, 'Valeria', 'Morales', '89012345', 8);
INSERT INTO Empleado VALUES (9, 'Jorge', 'Paredes', '90123456', 9);
INSERT INTO Empleado VALUES (10, 'Diana', 'Ortega', '01234567', 10);
INSERT INTO Empleado VALUES (11, 'Raúl', 'Medina', '87654321', 11);
INSERT INTO Empleado VALUES (12, 'Fiorella', 'Ríos', '76543210', 12);
INSERT INTO Empleado VALUES (13, 'Marco', 'Cruz', '65432109', 13);
INSERT INTO Empleado VALUES (14, 'Sandra', 'Lozano', '54321098', 14);
INSERT INTO Empleado VALUES (15, 'Luis', 'Herrera', '43210987', 15);


INSERT INTO Proveedor VALUES (1, 'Farmindustria', '987654321', '20123456789', 'info@farmindustria.com',2);
INSERT INTO Proveedor VALUES (2, 'Química Suiza', '987567890', '20234567890', 'contacto@quimicasuiza.com',1);
INSERT INTO Proveedor VALUES (3, 'La Victoria Pharma', '987876543', '20345678901', 'ventas@victoriapharma.com',3);
INSERT INTO Proveedor VALUES (4, 'Distribuciones del Perú', '987234567', '20456789012', 'info@diperu.com',4);
INSERT INTO Proveedor VALUES (5, 'Medifarma', '987112233', '20567890123', 'ventas@medifarma.pe',10);
INSERT INTO Proveedor VALUES (6, 'PeruFarma', '987443322', '20678901234', 'contacto@perufarma.com',5);
INSERT INTO Proveedor VALUES (7, 'PharmaLima', '987654987', '20789012345', 'ventas@pharmalima.com',11);
INSERT INTO Proveedor VALUES (8, 'Droguería Andina', '987765432', '20890123456', 'info@andina.pe',15);
INSERT INTO Proveedor VALUES (9, 'Laboratorios Unión', '987876012', '20901234567', 'union@labunion.com',9);
INSERT INTO Proveedor VALUES (10, 'BioGenética', '987332211', '21012345678', 'biogen@genetica.pe',14);
INSERT INTO Proveedor VALUES (11, 'Genfarma', '987222111', '21123456789', 'info@genfarma.pe',6);
INSERT INTO Proveedor VALUES (12, 'FarmaSalud', '987333222', '21234567890', 'ventas@farmasalud.com',7);
INSERT INTO Proveedor VALUES (13, 'FarmaPlus', '987444333', '21345678901', 'contacto@farmaplus.pe',12);
INSERT INTO Proveedor VALUES (14, 'VitaPharma', '987555444', '21456789012', 'info@vitapharma.com',8);
INSERT INTO Proveedor VALUES (15, 'InkaMedic', '987666555', '21567890123', 'atencion@inkamedic.pe',13);

INSERT INTO Almacen VALUES (1, 'Almacén Miraflores', 'Depósito Av. Larco 100', 500, 1);
INSERT INTO Almacen VALUES (2, 'Almacén San Isidro', 'Calle Central 101', 480, 2);
INSERT INTO Almacen VALUES (3, 'Almacén Surco', 'Av. Caminos del Inca 102', 470, 3);
INSERT INTO Almacen VALUES (4, 'Almacén La Molina', 'Jr. Prado 103', 460, 4);
INSERT INTO Almacen VALUES (5, 'Almacén San Borja', 'Av. Norte 104', 450, 5);
INSERT INTO Almacen VALUES (6, 'Almacén Lince', 'Pasaje Comercio 105', 440, 6);
INSERT INTO Almacen VALUES (7, 'Almacén Jesús María', 'Av. Arenales 106', 430, 7);
INSERT INTO Almacen VALUES (8, 'Almacén Pueblo Libre', 'Av. Bolívar 107', 420, 8);
INSERT INTO Almacen VALUES (9, 'Almacén Callao', 'Av. Costanera 108', 410, 9);
INSERT INTO Almacen VALUES (10, 'Almacén San Miguel', 'Calle Marina 109', 400, 10);
INSERT INTO Almacen VALUES (11, 'Almacén Barranco', 'Av. Grau 110', 390, 11);
INSERT INTO Almacen VALUES (12, 'Almacén Chorrillos', 'Av. Huaylas 111', 380, 12);
INSERT INTO Almacen VALUES (13, 'Almacén Villa El Salvador', 'Av. El Sol 112', 370, 13);
INSERT INTO Almacen VALUES (14, 'Almacén Comas', 'Av. Universitaria 113', 360, 14);
INSERT INTO Almacen VALUES (15, 'Almacén Los Olivos', 'Av. Izaguirre 114', 350, 15);

INSERT INTO Categoria_Producto VALUES (1, 'Analgésicos', 'Medicamentos para el dolor', 'Fármaco', 'Activo', 1);
INSERT INTO Categoria_Producto VALUES (2, 'Antibióticos', 'Combaten infecciones bacterianas', 'Fármaco', 'Activo', 2);
INSERT INTO Categoria_Producto VALUES (3, 'Antigripales', 'Tratamiento para la gripe', 'Fármaco', 'Activo', 3);
INSERT INTO Categoria_Producto VALUES (4, 'Vitaminas', 'Suplementos nutricionales', 'Suplemento', 'Activo', 4);
INSERT INTO Categoria_Producto VALUES (5, 'Dermocosmética', 'Cuidado de la piel', 'Cosmético', 'Activo', 5);
INSERT INTO Categoria_Producto VALUES (6, 'Digestivos', 'Para trastornos digestivos', 'Fármaco', 'Activo', 6);
INSERT INTO Categoria_Producto VALUES (7, 'Cardiovasculares', 'Medicinas para el corazón', 'Fármaco', 'Activo', 7);
INSERT INTO Categoria_Producto VALUES (8, 'Antiinflamatorios', 'Reducción de inflamaciones', 'Fármaco', 'Activo', 8);
INSERT INTO Categoria_Producto VALUES (9, 'Antialérgicos', 'Para alergias', 'Fármaco', 'Activo', 9);
INSERT INTO Categoria_Producto VALUES (10, 'Cuidado Personal', 'Higiene y aseo personal', 'Producto', 'Activo', 10);
INSERT INTO Categoria_Producto VALUES (11, 'Enjuagues Bucales', 'Higiene dental', 'Producto', 'Activo', 11);
INSERT INTO Categoria_Producto VALUES (12, 'Anticonceptivos', 'Métodos de planificación', 'Fármaco', 'Activo', 12);
INSERT INTO Categoria_Producto VALUES (13, 'Antimicóticos', 'Contra hongos', 'Fármaco', 'Activo', 13);
INSERT INTO Categoria_Producto VALUES (14, 'Naturales', 'Productos a base de plantas', 'Natural', 'Activo', 14);
INSERT INTO Categoria_Producto VALUES (15, 'Pediátricos', 'Para niños', 'Fármaco', 'Activo', 15);

INSERT INTO Producto VALUES (1, 'Paracetamol 500mg', 3.50, 100, 1);
INSERT INTO Producto VALUES (2, 'Amoxicilina 500mg', 8.90, 80, 2);
INSERT INTO Producto VALUES (3, 'Antigripal Forte', 6.20, 60, 3);
INSERT INTO Producto VALUES (4, 'Vitamina C 1g', 5.00, 70, 4);
INSERT INTO Producto VALUES (5, 'Crema Hidratante', 15.90, 50, 5);
INSERT INTO Producto VALUES (6, 'Omeprazol 20mg', 7.80, 90, 6);
INSERT INTO Producto VALUES (7, 'Losartán 50mg', 9.50, 40, 7);
INSERT INTO Producto VALUES (8, 'Ibuprofeno 400mg', 4.20, 110, 8);
INSERT INTO Producto VALUES (9, 'Loratadina 10mg', 4.80, 85, 9);
INSERT INTO Producto VALUES (10, 'Gel Antibacterial', 3.00, 120, 10);
INSERT INTO Producto VALUES (11, 'Listerine Cool Mint', 10.00, 45, 11);
INSERT INTO Producto VALUES (12, 'Pastillas Anticonceptivas', 16.50, 30, 12);
INSERT INTO Producto VALUES (13, 'Clotrimazol Crema', 8.70, 55, 13);
INSERT INTO Producto VALUES (14, 'Té Detox Natural', 6.00, 75, 14);
INSERT INTO Producto VALUES (15, 'Jarabe Infantil', 9.90, 65, 15);

INSERT INTO Promocion VALUES (1, 'Descuento 10%', 10.00, '2025-06-01', '2025-06-30', 1);
INSERT INTO Promocion VALUES (2, '2x1 Vitaminas', 50.00, '2025-06-05', '2025-06-15', 4);
INSERT INTO Promocion VALUES (3, 'Semana del Cliente', 15.00, '2025-06-10', '2025-06-17', 3);
INSERT INTO Promocion VALUES (4, 'Oferta Analgésicos', 20.00, '2025-06-01', '2025-06-20', 1);
INSERT INTO Promocion VALUES (5, 'Promo Inmunidad', 12.00, '2025-06-08', '2025-06-25', 14);
INSERT INTO Promocion VALUES (6, 'Descuento Antigripal', 18.00, '2025-06-03', '2025-06-13', 3);
INSERT INTO Promocion VALUES (7, 'Productos Naturales', 10.00, '2025-06-10', '2025-06-20', 14);
INSERT INTO Promocion VALUES (8, 'Descuento Estomacales', 17.00, '2025-06-07', '2025-06-17', 6);
INSERT INTO Promocion VALUES (9, 'Semana Nutricional', 22.00, '2025-06-05', '2025-06-12', 4);
INSERT INTO Promocion VALUES (10, 'Ofertas Cardiovasculares', 25.00, '2025-06-02', '2025-06-15', 7);
INSERT INTO Promocion VALUES (11, 'Promoción Dermocosmética', 14.00, '2025-06-09', '2025-06-19', 5);
INSERT INTO Promocion VALUES (12, '2x1 Digestivos', 50.00, '2025-06-11', '2025-06-21', 6);
INSERT INTO Promocion VALUES (13, 'Cuidado Personal', 10.00, '2025-06-04', '2025-06-14', 10);
INSERT INTO Promocion VALUES (14, 'Descuento Enjuagues', 30.00, '2025-06-06', '2025-06-16', 11);
INSERT INTO Promocion VALUES (15, 'Especial Día del Padre', 15.00, '2025-06-15', '2025-06-20', 15);

INSERT INTO Inventario VALUES (1, 1, 100, '2025-06-18', 'Estante A1', 1);
INSERT INTO Inventario VALUES (2, 2, 80, '2025-06-18', 'Estante A2', 2);
INSERT INTO Inventario VALUES (3, 3, 120, '2025-06-18', 'Estante B1', 3);
INSERT INTO Inventario VALUES (4, 4, 90, '2025-06-18', 'Estante B2', 4);
INSERT INTO Inventario VALUES (5, 5, 60, '2025-06-18', 'Estante C1', 5);
INSERT INTO Inventario VALUES (6, 6, 75, '2025-06-18', 'Estante C2', 6);
INSERT INTO Inventario VALUES (7, 7, 85, '2025-06-18', 'Estante D1', 7);
INSERT INTO Inventario VALUES (8, 8, 95, '2025-06-18', 'Estante D2', 8);
INSERT INTO Inventario VALUES (9, 9, 100, '2025-06-18', 'Estante E1', 9);
INSERT INTO Inventario VALUES (10, 10, 70, '2025-06-18', 'Estante E2', 10);
INSERT INTO Inventario VALUES (11, 11, 60, '2025-06-18', 'Estante F1', 11);
INSERT INTO Inventario VALUES (12, 12, 65, '2025-06-18', 'Estante F2', 12);
INSERT INTO Inventario VALUES (13, 13, 50, '2025-06-18', 'Estante G1', 13);
INSERT INTO Inventario VALUES (14, 14, 110, '2025-06-18', 'Estante G2', 14);
INSERT INTO Inventario VALUES (15, 15, 75, '2025-06-18', 'Estante H1', 15);

INSERT INTO Venta VALUES (1, '2025-06-10', 25.00, 1, 'Venta sin observaciones');
INSERT INTO Venta VALUES (2, '2025-06-11', 40.50, 2, 'Pago con tarjeta');
INSERT INTO Venta VALUES (3, '2025-06-11', 15.00, 3, 'Promoción aplicada');
INSERT INTO Venta VALUES (4, '2025-06-12', 30.00, 4, 'Cliente frecuente');
INSERT INTO Venta VALUES (5, '2025-06-12', 60.90, 5, 'Pago en efectivo');
INSERT INTO Venta VALUES (6, '2025-06-13', 22.00, 6, 'Entrega rápida');
INSERT INTO Venta VALUES (7, '2025-06-13', 55.00, 7, 'Sin incidencias');
INSERT INTO Venta VALUES (8, '2025-06-14', 18.50, 8, 'Consulta por producto');
INSERT INTO Venta VALUES (9, '2025-06-14', 75.00, 9, 'Venta mayorista');
INSERT INTO Venta VALUES (10, '2025-06-15', 33.30, 10, 'Descuento aplicado');
INSERT INTO Venta VALUES (11, '2025-06-15', 90.00, 11, 'Con receta médica');
INSERT INTO Venta VALUES (12, '2025-06-16', 12.00, 12, 'Producto devuelto');
INSERT INTO Venta VALUES (13, '2025-06-16', 47.25, 13, 'Recargo por delivery');
INSERT INTO Venta VALUES (14, '2025-06-17', 28.00, 14, 'Cliente nuevo');
INSERT INTO Venta VALUES (15, '2025-06-17', 36.70, 15, 'Pago con Yape');

INSERT INTO Compra VALUES (1, '2025-06-01', 120.00, 1, 'Compra mensual de analgésicos');
INSERT INTO Compra VALUES (2, '2025-06-02', 95.50, 2, 'Pedido de antibióticos urgente');
INSERT INTO Compra VALUES (3, '2025-06-03', 80.00, 3, 'Compra por reposición de stock');
INSERT INTO Compra VALUES (4, '2025-06-04', 145.75, 4, 'Ingreso de productos con promoción');
INSERT INTO Compra VALUES (5, '2025-06-05', 210.00, 5, 'Compra trimestral con descuento');
INSERT INTO Compra VALUES (6, '2025-06-06', 130.00, 6, 'Reabastecimiento de digestivos');
INSERT INTO Compra VALUES (7, '2025-06-07', 175.25, 7, 'Pedido programado del mes');
INSERT INTO Compra VALUES (8, '2025-06-08', 88.00, 8, 'Compra extraordinaria de vitaminas');
INSERT INTO Compra VALUES (9, '2025-06-09', 195.00, 9, 'Reposición por alta demanda');
INSERT INTO Compra VALUES (10, '2025-06-10', 60.50, 10, 'Compra de prueba');
INSERT INTO Compra VALUES (11, '2025-06-11', 155.80, 11, 'Ingreso para nuevo almacén');
INSERT INTO Compra VALUES (12, '2025-06-12', 115.00, 12, 'Compra con precio especial');
INSERT INTO Compra VALUES (13, '2025-06-13', 140.90, 13, 'Reposición de pediátricos');
INSERT INTO Compra VALUES (14, '2025-06-14', 105.20, 14, 'Pedido regular semanal');
INSERT INTO Compra VALUES (15, '2025-06-15', 98.75, 15, 'Stock de productos naturales');

INSERT INTO Pago VALUES (1, '2025-06-10', 25.00, 'Efectivo', 1);
INSERT INTO Pago VALUES (2, '2025-06-11', 40.50, 'Tarjeta', 2);
INSERT INTO Pago VALUES (3, '2025-06-11', 15.00, 'Yape', 3);
INSERT INTO Pago VALUES (4, '2025-06-12', 30.00, 'Efectivo', 4);
INSERT INTO Pago VALUES (5, '2025-06-12', 60.90, 'Plin', 5);
INSERT INTO Pago VALUES (6, '2025-06-13', 22.00, 'Tarjeta', 6);
INSERT INTO Pago VALUES (7, '2025-06-13', 55.00, 'Yape', 7);
INSERT INTO Pago VALUES (8, '2025-06-14', 18.50, 'Efectivo', 8);
INSERT INTO Pago VALUES (9, '2025-06-14', 75.00, 'Tarjeta', 9);
INSERT INTO Pago VALUES (10, '2025-06-15', 33.30, 'Plin', 10);
INSERT INTO Pago VALUES (11, '2025-06-15', 90.00, 'Tarjeta', 11);
INSERT INTO Pago VALUES (12, '2025-06-16', 12.00, 'Efectivo', 12);
INSERT INTO Pago VALUES (13, '2025-06-16', 47.25, 'Yape', 13);
INSERT INTO Pago VALUES (14, '2025-06-17', 28.00, 'Efectivo', 14);
INSERT INTO Pago VALUES (15, '2025-06-17', 36.70, 'Tarjeta', 15);

INSERT INTO Devolucion VALUES (1, 'Producto vencido', '2025-06-11', 5.00, 1);
INSERT INTO Devolucion VALUES (2, 'Error en el producto entregado', '2025-06-11', 10.00, 2);
INSERT INTO Devolucion VALUES (3, 'Producto defectuoso', '2025-06-11', 7.50, 3);
INSERT INTO Devolucion VALUES (4, 'Reacción alérgica del cliente', '2025-06-12', 8.00, 4);
INSERT INTO Devolucion VALUES (5, 'Falla en la presentación', '2025-06-12', 6.50, 5);
INSERT INTO Devolucion VALUES (6, 'Producto no autorizado por receta', '2025-06-13', 12.00, 6);
INSERT INTO Devolucion VALUES (7, 'Cliente cambió de opinión', '2025-06-13', 4.00, 7);
INSERT INTO Devolucion VALUES (8, 'Dosis incorrecta enviada', '2025-06-14', 9.50, 8);
INSERT INTO Devolucion VALUES (9, 'Empaque dañado', '2025-06-14', 5.75, 9);
INSERT INTO Devolucion VALUES (10, 'Producto duplicado en compra', '2025-06-15', 6.25, 10);
INSERT INTO Devolucion VALUES (11, 'El cliente no necesitaba el producto', '2025-06-15', 3.00, 11);
INSERT INTO Devolucion VALUES (12, 'Compra realizada por error', '2025-06-16', 8.20, 12);
INSERT INTO Devolucion VALUES (13, 'Cambio por otro producto', '2025-06-16', 4.80, 13);
INSERT INTO Devolucion VALUES (14, 'Mal almacenamiento detectado', '2025-06-17', 6.00, 14);
INSERT INTO Devolucion VALUES (15, 'Producto en mal estado', '2025-06-17', 7.70, 15);

INSERT INTO Delivery VALUES (1, 'Av. Primavera 123 - Surco', '2025-06-11', 5.00, 1);
INSERT INTO Delivery VALUES (2, 'Calle Los Robles 456 - Miraflores', '2025-06-11', 6.50, 2);
INSERT INTO Delivery VALUES (3, 'Jr. Ayacucho 789 - San Isidro', '2025-06-12', 4.00, 3);
INSERT INTO Delivery VALUES (4, 'Av. El Polo 321 - La Molina', '2025-06-12', 5.50, 4);
INSERT INTO Delivery VALUES (5, 'Calle Las Flores 654 - San Borja', '2025-06-12', 6.00, 5);
INSERT INTO Delivery VALUES (6, 'Av. Canadá 111 - Lince', '2025-06-13', 4.80, 6);
INSERT INTO Delivery VALUES (7, 'Av. Arequipa 222 - Jesús María', '2025-06-13', 5.20, 7);
INSERT INTO Delivery VALUES (8, 'Calle Bolívar 333 - Pueblo Libre', '2025-06-14', 4.70, 8);
INSERT INTO Delivery VALUES (9, 'Av. Sáenz Peña 444 - Callao', '2025-06-14', 6.30, 9);
INSERT INTO Delivery VALUES (10, 'Av. La Marina 555 - San Miguel', '2025-06-15', 5.90, 10);
INSERT INTO Delivery VALUES (11, 'Av. Grau 666 - Barranco', '2025-06-15', 4.50, 11);
INSERT INTO Delivery VALUES (12, 'Av. Huaylas 777 - Chorrillos', '2025-06-16', 5.00, 12);
INSERT INTO Delivery VALUES (13, 'Av. El Sol 888 - Villa El Salvador', '2025-06-16', 5.60, 13);
INSERT INTO Delivery VALUES (14, 'Av. Universitaria 999 - Comas', '2025-06-17', 4.90, 14);
INSERT INTO Delivery VALUES (15, 'Av. Izaguirre 101 - Los Olivos', '2025-06-17', 6.20, 15);

INSERT INTO Receta VALUES (1, 'Tratamiento para dolor muscular', '2025-06-01', 1);
INSERT INTO Receta VALUES (2, 'Infección respiratoria leve', '2025-06-02', 2);
INSERT INTO Receta VALUES (3, 'Suplemento vitamínico', '2025-06-03', 3);
INSERT INTO Receta VALUES (4, 'Tratamiento para gastritis', '2025-06-04', 4);
INSERT INTO Receta VALUES (5, 'Desinflamante para articulaciones', '2025-06-05', 5);
INSERT INTO Receta VALUES (6, 'Antialérgico infantil', '2025-06-06', 6);
INSERT INTO Receta VALUES (7, 'Infección urinaria', '2025-06-07', 7);
INSERT INTO Receta VALUES (8, 'Suplementación pediátrica', '2025-06-08', 8);
INSERT INTO Receta VALUES (9, 'Tónico natural revitalizante', '2025-06-09', 9);
INSERT INTO Receta VALUES (10, 'Vitaminas prenatales', '2025-06-10', 10);
INSERT INTO Receta VALUES (11, 'Control de colesterol', '2025-06-11', 11);
INSERT INTO Receta VALUES (12, 'Tratamiento de hongos dérmicos', '2025-06-12', 12);
INSERT INTO Receta VALUES (13, 'Anticonceptivos orales', '2025-06-13', 13);
INSERT INTO Receta VALUES (14, 'Enjuague bucal antibacteriano', '2025-06-14', 14);
INSERT INTO Receta VALUES (15, 'Control de presión arterial', '2025-06-15', 15);

INSERT INTO AtencionCliente VALUES (1, 'Consulta sobre efectos secundarios del medicamento', '2025-06-01', 'Consulta', 1);
INSERT INTO AtencionCliente VALUES (2, 'Reclamo por medicamento vencido', '2025-06-02', 'Reclamo', 2);
INSERT INTO AtencionCliente VALUES (3, 'Sugerencia para mejorar atención en caja', '2025-06-03', 'Sugerencia', 3);
INSERT INTO AtencionCliente VALUES (4, 'Felicitación al personal de atención', '2025-06-04', 'Felicitación', 4);
INSERT INTO AtencionCliente VALUES (5, 'Consulta sobre interacciones de medicamentos', '2025-06-05', 'Consulta', 5);
INSERT INTO AtencionCliente VALUES (6, 'Reclamo por demora en la entrega', '2025-06-06', 'Reclamo', 6);
INSERT INTO AtencionCliente VALUES (7, 'Sugerencia para añadir más productos naturales', '2025-06-07', 'Sugerencia', 7);
INSERT INTO AtencionCliente VALUES (8, 'Consulta sobre uso correcto del inhalador', '2025-06-08', 'Consulta', 8);
INSERT INTO AtencionCliente VALUES (9, 'Felicitación por la limpieza del local', '2025-06-09', 'Felicitación', 9);
INSERT INTO AtencionCliente VALUES (10, 'Reclamo por producto mal etiquetado', '2025-06-10', 'Reclamo', 10);
INSERT INTO AtencionCliente VALUES (11, 'Sugerencia sobre mejores horarios de atención', '2025-06-11', 'Sugerencia', 11);
INSERT INTO AtencionCliente VALUES (12, 'Consulta sobre dosis infantil', '2025-06-12', 'Consulta', 12);
INSERT INTO AtencionCliente VALUES (13, 'Reclamo por atención telefónica deficiente', '2025-06-13', 'Reclamo', 13);
INSERT INTO AtencionCliente VALUES (14, 'Felicitación por promociones útiles', '2025-06-14', 'Felicitación', 14);
INSERT INTO AtencionCliente VALUES (15, 'Consulta sobre compatibilidad de tratamientos', '2025-06-15', 'Consulta', 15);

INSERT INTO Detalle_Venta VALUES (1, 1, 1, 2, 12.50);
INSERT INTO Detalle_Venta VALUES (2, 2, 2, 1, 40.50);
INSERT INTO Detalle_Venta VALUES (3, 3, 3, 3, 5.00);
INSERT INTO Detalle_Venta VALUES (4, 4, 4, 2, 15.00);
INSERT INTO Detalle_Venta VALUES (5, 5, 5, 1, 60.90);
INSERT INTO Detalle_Venta VALUES (6, 6, 6, 4, 5.50);
INSERT INTO Detalle_Venta VALUES (7, 7, 7, 2, 27.50);
INSERT INTO Detalle_Venta VALUES (8, 8, 8, 3, 6.17);
INSERT INTO Detalle_Venta VALUES (9, 9, 9, 1, 75.00);
INSERT INTO Detalle_Venta VALUES (10, 10, 10, 2, 16.65);
INSERT INTO Detalle_Venta VALUES (11, 11, 11, 1, 90.00);
INSERT INTO Detalle_Venta VALUES (12, 12, 12, 2, 6.00);
INSERT INTO Detalle_Venta VALUES (13, 13, 13, 3, 15.75);
INSERT INTO Detalle_Venta VALUES (14, 14, 14, 2, 14.00);
INSERT INTO Detalle_Venta VALUES (15, 15, 15, 1, 36.70);

INSERT INTO Detalle_Compra VALUES (1, 1, 1, 10, 10.00);
INSERT INTO Detalle_Compra VALUES (2, 2, 2, 8, 11.90);
INSERT INTO Detalle_Compra VALUES (3, 3, 3, 12, 6.50);
INSERT INTO Detalle_Compra VALUES (4, 4, 4, 15, 9.70);
INSERT INTO Detalle_Compra VALUES (5, 5, 5, 5, 12.00);
INSERT INTO Detalle_Compra VALUES (6, 6, 6, 20, 4.00);
INSERT INTO Detalle_Compra VALUES (7, 7, 7, 7, 17.50);
INSERT INTO Detalle_Compra VALUES (8, 8, 8, 9, 6.80);
INSERT INTO Detalle_Compra VALUES (9, 9, 9, 6, 13.00);
INSERT INTO Detalle_Compra VALUES (10, 10, 10, 4, 15.10);
INSERT INTO Detalle_Compra VALUES (11, 11, 11, 8, 8.20);
INSERT INTO Detalle_Compra VALUES (12, 12, 12, 10, 5.50);
INSERT INTO Detalle_Compra VALUES (13, 13, 13, 11, 7.00);
INSERT INTO Detalle_Compra VALUES (14, 14, 14, 13, 5.80);
INSERT INTO Detalle_Compra VALUES (15, 15, 15, 6, 14.50);

INSERT INTO Receta_Producto VALUES (1, 1, '500 mg', 'Cada 8 horas', '5 días');
INSERT INTO Receta_Producto VALUES (2, 2, '1 cápsula', 'Cada 12 horas', '7 días');
INSERT INTO Receta_Producto VALUES (3, 3, '1 tableta', 'Diario', '30 días');
INSERT INTO Receta_Producto VALUES (4, 4, '10 ml', 'Cada 6 horas', '3 días');
INSERT INTO Receta_Producto VALUES (5, 5, '1 tableta', 'Cada 8 horas', '10 días');
INSERT INTO Receta_Producto VALUES (6, 6, '5 ml', 'Cada 12 horas', '7 días');
INSERT INTO Receta_Producto VALUES (7, 7, '1 cápsula', 'Cada 8 horas', '10 días');
INSERT INTO Receta_Producto VALUES (8, 8, '1 sobre', 'Cada 12 horas', '3 días');
INSERT INTO Receta_Producto VALUES (9, 9, '1 tableta', 'Diaria', '15 días');
INSERT INTO Receta_Producto VALUES (10, 10, '1 cápsula', 'Diaria', '60 días');
INSERT INTO Receta_Producto VALUES (11, 11, '1 tableta', 'Cada 24 horas', '20 días');
INSERT INTO Receta_Producto VALUES (12, 12, 'Aplicación tópica', '2 veces al día', '10 días');
INSERT INTO Receta_Producto VALUES (13, 13, '1 pastilla', 'Diaria', '28 días');
INSERT INTO Receta_Producto VALUES (14, 14, 'Enjuagar 10 ml', '2 veces al día', '14 días');
INSERT INTO Receta_Producto VALUES (15, 15, '1 tableta', 'Cada 12 horas', '30 días');

INSERT INTO Turno_Empleado VALUES (1, 1, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (2, 2, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (3, 3, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (4, 4, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (5, 5, '2025-06-18', '20:00:00', '02:00:00', 'Noche');
INSERT INTO Turno_Empleado VALUES (6, 6, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (7, 7, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (8, 8, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (9, 9, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (10, 10, '2025-06-18', '20:00:00', '02:00:00', 'Noche');
INSERT INTO Turno_Empleado VALUES (11, 11, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (12, 12, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (13, 13, '2025-06-18', '08:00:00', '14:00:00', 'Mañana');
INSERT INTO Turno_Empleado VALUES (14, 14, '2025-06-18', '14:00:00', '20:00:00', 'Tarde');
INSERT INTO Turno_Empleado VALUES (15, 15, '2025-06-18', '20:00:00', '02:00:00', 'Noche');



-- ================================
-- 1. ALTER TABLE - AGREGAR COLUMNAS
-- ================================
ALTER TABLE almacen ADD COLUMN estado VARCHAR(50) NOT NULL DEFAULT 'Activo';
ALTER TABLE almacen ADD COLUMN tipo_almacen VARCHAR(50) NOT NULL DEFAULT 'Principal';
ALTER TABLE almacen ADD COLUMN descripcion VARCHAR(100);

ALTER TABLE compra ADD COLUMN tipo_compra VARCHAR(50);
ALTER TABLE compra ADD COLUMN condiciones_pago VARCHAR(50);
ALTER TABLE compra ADD COLUMN descuento FLOAT;
ALTER TABLE compra ADD COLUMN estado VARCHAR(20) DEFAULT 'Pendiente';

ALTER TABLE proveedor ADD COLUMN direccion VARCHAR(200);
ALTER TABLE proveedor ADD COLUMN observaciones TEXT;

-- ================================
-- 2. ALTER TABLE - MODIFICAR COLUMNAS
-- ================================
ALTER TABLE categoria_producto MODIFY COLUMN id_almacen INT NULL;
ALTER TABLE almacen MODIFY id_almacen INT NOT NULL AUTO_INCREMENT;
ALTER TABLE categoria_producto MODIFY COLUMN id_categoria INT NOT NULL AUTO_INCREMENT;
ALTER TABLE compra MODIFY COLUMN id_compra INT AUTO_INCREMENT;
ALTER TABLE detalle_compra MODIFY COLUMN id_detalle INT AUTO_INCREMENT;
ALTER TABLE proveedor MODIFY id_proveedor INT NOT NULL AUTO_INCREMENT;
ALTER TABLE empleado MODIFY id_empleado INT NOT NULL AUTO_INCREMENT;

-- ================================
-- 3. ELIMINAR FOREIGN KEYS EXISTENTES
-- ================================
ALTER TABLE detalle_compra DROP FOREIGN KEY detalle_compra_ibfk_1;
ALTER TABLE producto DROP FOREIGN KEY producto_ibfk_1;
ALTER TABLE categoria_producto DROP FOREIGN KEY categoria_producto_ibfk_1;
ALTER TABLE compra DROP FOREIGN KEY compra_ibfk_1;
ALTER TABLE venta DROP FOREIGN KEY venta_ibfk_1;
ALTER TABLE turno_empleado DROP FOREIGN KEY turno_empleado_ibfk_1;

-- ================================
-- 4. AGREGAR FOREIGN KEYS NUEVAS
-- ================================
ALTER TABLE producto 
ADD CONSTRAINT producto_ibfk_1 FOREIGN KEY (id_categoria) REFERENCES categoria_producto(id_categoria);

ALTER TABLE categoria_producto 
ADD CONSTRAINT categoria_producto_ibfk_1 FOREIGN KEY (id_almacen) REFERENCES almacen (id_almacen);

ALTER TABLE detalle_compra 
ADD CONSTRAINT detalle_compra_ibfk_1 FOREIGN KEY (id_compra) REFERENCES compra(id_compra) ON DELETE CASCADE ON UPDATE CASCADE;

ALTER TABLE compra 
ADD CONSTRAINT compra_ibfk_1 FOREIGN KEY (id_proveedor) REFERENCES proveedor (id_proveedor);

ALTER TABLE venta 
ADD CONSTRAINT venta_ibfk_1 FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado);

ALTER TABLE turno_empleado 
ADD CONSTRAINT turno_empleado_ibfk_1 FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado);



-- ================================
-- 5. UPDATE - ACTUALIZAR REGISTROS
-- ================================
UPDATE almacen SET estado = 'Activo' WHERE estado IS NULL;
UPDATE almacen SET tipo_almacen = 'Principal' WHERE tipo_almacen IS NULL;

UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Miraflores' WHERE id_almacen = 1;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal San Isidro' WHERE id_almacen = 2;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Surco' WHERE id_almacen = 3;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal La Molina' WHERE id_almacen = 4;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal San Borja' WHERE id_almacen = 5;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Lince' WHERE id_almacen = 6;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Jesús María' WHERE id_almacen = 7;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Pueblo Libre' WHERE id_almacen = 8;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Callao' WHERE id_almacen = 9;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal San Miguel' WHERE id_almacen = 10;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Barranco' WHERE id_almacen = 11;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Chorrillos' WHERE id_almacen = 12;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Villa El Salvador' WHERE id_almacen = 13;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Comas' WHERE id_almacen = 14;
UPDATE almacen SET descripcion = 'Depósito principal de la sucursal Los Olivos' WHERE id_almacen = 15;


UPDATE proveedor SET direccion = 'Av. Arequipa 101 - San Isidro', observaciones = 'Proveedor confiable para analgésicos y medicamentos comunes' WHERE id_proveedor = 1;
UPDATE proveedor SET direccion = 'Calle Los Cedros 210 - Miraflores', observaciones = 'Suministra antibióticos de alta rotación' WHERE id_proveedor = 2;
UPDATE proveedor SET direccion = 'Av. Aviación 450 - Surco', observaciones = 'Proveedor regular de productos antigripales' WHERE id_proveedor = 3;
UPDATE proveedor SET direccion = 'Jr. Las Magnolias 85 - La Molina', observaciones = 'Entrega puntual y precios competitivos' WHERE id_proveedor = 4;
UPDATE proveedor SET direccion = 'Av. La Marina 300 - San Miguel', observaciones = 'Proveedor exclusivo de dermocosmética' WHERE id_proveedor = 5;
UPDATE proveedor SET direccion = 'Av. San Borja Norte 560 - San Borja', observaciones = 'Distribuye medicamentos digestivos y suplementos' WHERE id_proveedor = 6;
UPDATE proveedor SET direccion = 'Av. Grau 120 - Barranco', observaciones = 'Suministra productos cardiovasculares' WHERE id_proveedor = 7;
UPDATE proveedor SET direccion = 'Av. Izaguirre 450 - Los Olivos', observaciones = 'Proveedor de vitaminas y suplementos' WHERE id_proveedor = 8;
UPDATE proveedor SET direccion = 'Av. Sáenz Peña 500 - Callao', observaciones = 'Mayorista en medicamentos antialérgicos' WHERE id_proveedor = 9;
UPDATE proveedor SET direccion = 'Av. Universitaria 650 - Comas', observaciones = 'Proveedor con descuentos por compras grandes' WHERE id_proveedor = 10;
UPDATE proveedor SET direccion = 'Jr. Risso 333 - Lince', observaciones = 'Entrega rápida en zonas céntricas' WHERE id_proveedor = 11;
UPDATE proveedor SET direccion = 'Av. Arenales 222 - Jesús María', observaciones = 'Suministra productos pediátricos' WHERE id_proveedor = 12;
UPDATE proveedor SET direccion = 'Av. Huaylas 410 - Chorrillos', observaciones = 'Proveedor de antimicóticos y cosméticos' WHERE id_proveedor = 13;
UPDATE proveedor SET direccion = 'Av. Bolívar 900 - Pueblo Libre', observaciones = 'Especializado en productos naturales' WHERE id_proveedor = 14;
UPDATE proveedor SET direccion = 'Av. El Sol 1200 - Villa El Salvador', observaciones = 'Suministra jarabes y productos infantiles' WHERE id_proveedor = 15;

-- ================================
-- 6. INSERT - NUEVOS REGISTROS
-- ================================
INSERT INTO almacen (id_almacen, nombre, ubicacion, capacidad, id_sucursal, estado, tipo_almacen, descripcion) 
VALUES (1, 'Almacén Miraflores', 'Depósito Av. Larco 100', 500, 1, 'Activo', 'Principal', 'Depósito principal de la sucursal Miraflores');



-- ================================
-- 7. CREATE VIEW - VISTA PRODUCTOS
-- ================================
CREATE VIEW vista_productos_almacen AS
SELECT 
    p.id_producto,
    p.nombre AS producto_nombre,
    p.precio,
    p.stock,
    c.id_categoria,
    c.nombre AS categoria_nombre,
    a.id_almacen,
    a.nombre AS almacen_nombre,
    a.ubicacion AS almacen_ubicacion
FROM producto p
INNER JOIN categoria_producto c ON p.id_categoria = c.id_categoria
INNER JOIN almacen a ON c.id_almacen = a.id_almacen;


SHOW CREATE TABLE producto;

-- ================================
-- 8. PRODUCTOS
-- ================================
SET FOREIGN_KEY_CHECKS=0;

ALTER TABLE promocion DROP FOREIGN KEY promocion_ibfk_1;
ALTER TABLE inventario DROP FOREIGN KEY inventario_ibfk_1;
ALTER TABLE detalle_venta DROP FOREIGN KEY detalle_venta_ibfk_2;
ALTER TABLE receta_producto DROP FOREIGN KEY receta_producto_ibfk_2;
ALTER TABLE detalle_compra DROP FOREIGN KEY detalle_compra_ibfk_2;

ALTER TABLE producto MODIFY COLUMN id_producto INT NOT NULL AUTO_INCREMENT;

ALTER TABLE promocion ADD CONSTRAINT promocion_ibfk_1 FOREIGN KEY (id_producto) REFERENCES producto(id_producto);
ALTER TABLE inventario ADD CONSTRAINT inventario_ibfk_1 FOREIGN KEY (id_producto) REFERENCES producto(id_producto);
ALTER TABLE detalle_venta ADD CONSTRAINT detalle_venta_ibfk_2 FOREIGN KEY (id_producto) REFERENCES producto(id_producto);
ALTER TABLE receta_producto ADD CONSTRAINT receta_producto_ibfk_2 FOREIGN KEY (id_producto) REFERENCES producto(id_producto);
ALTER TABLE detalle_compra ADD CONSTRAINT detalle_compra_ibfk_2 FOREIGN KEY (id_producto) REFERENCES producto(id_producto);

SET FOREIGN_KEY_CHECKS=1;


ALTER TABLE receta_producto
DROP FOREIGN KEY receta_producto_ibfk_2,
ADD CONSTRAINT receta_producto_ibfk_2
FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
ON DELETE CASCADE;

ALTER TABLE receta_producto DROP FOREIGN KEY receta_producto_ibfk_2;

ALTER TABLE receta_producto
ADD CONSTRAINT receta_producto_ibfk_2
FOREIGN KEY (id_producto) REFERENCES producto(id_producto)
ON DELETE CASCADE;

ALTER TABLE promocion ADD COLUMN descripcion VARCHAR(500) DEFAULT '';
ALTER TABLE promocion ADD COLUMN tipo_promocion VARCHAR(50) DEFAULT 'Descuento Porcentaje';
ALTER TABLE promocion ADD COLUMN estado VARCHAR(20) DEFAULT 'Activa';

ALTER TABLE promocion 
MODIFY id_promocion INT NOT NULL AUTO_INCREMENT;

CREATE TABLE caja (
    id_caja INT AUTO_INCREMENT PRIMARY KEY,
    id_empleado INT NOT NULL,
    saldo_inicial DECIMAL(10, 2) NOT NULL,
    saldo_final DECIMAL(10, 2) DEFAULT NULL,
    fecha_apertura DATETIME NOT NULL,
    fecha_cierre DATETIME DEFAULT NULL,
    estado VARCHAR(20) NOT NULL,
    FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado)
);

INSERT INTO caja (id_caja, id_empleado, saldo_inicial, saldo_final, fecha_apertura, fecha_cierre, estado) VALUES
(1, 1, 1000.00, 1500.50, '2025-08-01 08:00:00', '2025-08-01 17:00:00', 'cerrada'),
(2, 2, 1200.00, 1800.00, '2025-08-02 08:00:00', '2025-08-02 17:00:00', 'cerrada'),
(3, 3, 900.00, 1400.75, '2025-08-03 08:00:00', '2025-08-03 17:00:00', 'cerrada'),
(4, 4, 1100.00, 1600.20, '2025-08-04 08:00:00', '2025-08-04 17:00:00', 'cerrada'),
(5, 5, 950.00, NULL,    '2025-08-05 08:00:00', NULL,                  'abierta'),
(6, 6, 1300.00, 1900.00, '2025-08-06 08:00:00', '2025-08-06 17:00:00', 'cerrada'),
(7, 7, 1000.00, NULL,    '2025-08-07 08:00:00', NULL,                  'abierta'),
(8, 8, 1150.00, 1650.80, '2025-08-08 08:00:00', '2025-08-08 17:00:00', 'cerrada'),
(9, 9, 980.00, 1475.30,  '2025-08-09 08:00:00', '2025-08-09 17:00:00', 'cerrada'),
(10, 10, 1050.00, NULL,  '2025-08-10 08:00:00', NULL,                  'abierta'),
(11, 11, 1025.00, 1525.60, '2025-08-11 08:00:00', '2025-08-11 17:00:00', 'cerrada'),
(12, 12, 970.00, 1450.00, '2025-08-12 08:00:00', '2025-08-12 17:00:00', 'cerrada'),
(13, 13, 1000.00, 1500.00, '2025-08-13 08:00:00', '2025-08-13 17:00:00', 'cerrada'),
(14, 14, 1100.00, NULL,   '2025-08-14 08:00:00', NULL,                  'abierta'),
(15, 15, 1200.00, 1700.00, '2025-08-15 08:00:00', '2025-08-15 17:00:00', 'cerrada');

ALTER TABLE producto ADD COLUMN codigo VARCHAR(50) UNIQUE AFTER id_producto;