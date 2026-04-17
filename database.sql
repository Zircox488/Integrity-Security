

create database Integrity_Security;
Use Integrity_Security;


Create table Usuarios(
IdUsuario INT Primary key auto_increment,
Nombre varchar(50) not null,
Apellido varchar(50) Not null,
Correo varchar(100) Unique not null,
Contraseña text Not null,
Rol enum ("Administrador", "Usuario") not null, 
Estado enum ("Activo", "Inactivo") not null
); 

Create table Sucesos(
IdSuceso int primary key auto_increment,
IdValidador int,
Titulo varchar(40) not null,
Descripcion text not null,
DescripcionValidacion Text,
FechaHora DATETIME not null,
FechaHoraValidacion datetime,
Direccion varchar(255) not null,
Estado ENUM ('pendiente', 'validado', 'rechazado') default "pendiente" not null,
NombreCategoria Enum ('Violencia', 'Robo', 'Venta ilegal', 'Accidentes', 'Otros') Not null,
Prioridad Enum ("Alta", "Media", "Baja", "sin prioridad", "sin clasificar") default "sin clasificar" not null,
IdUsuario int,
foreign key (IdUsuario) References Usuarios (IdUsuario)
);

ALTER TABLE Sucesos ADD COLUMN Latitud DOUBLE;
ALTER TABLE Sucesos ADD COLUMN Longitud DOUBLE;

Create TABLE Seguimientos(
IdSeguimiento int primary key auto_increment,
Titulo Varchar(40) Not null,
Descripcion text not null,
FechaHora datetime not null,
Direccion varchar(255) not null,
IdUsuario INT not null,
IdSuceso int not null,
foreign key (IdUsuario) references Usuarios (IdUsuario),
foreign key (IdSuceso) references Sucesos (IdSuceso)
);

ALTER TABLE Seguimientos ADD COLUMN Latitud DOUBLE;
ALTER TABLE Seguimientos ADD COLUMN Longitud DOUBLE;

CREATE TABLE notificaciones (
    IdNotificacion INTEGER PRIMARY KEY auto_increment,
    IdUsuario INT,
    mensaje TEXT,
    leida BOOLEAN DEFAULT 0,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdUsuario) REFERENCES Usuarios (IdUsuario)
);


ALTER TABLE Usuarios ADD COLUMN fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE seguimientos ADD COLUMN fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP;

CREATE VIEW Administradores AS
SELECT IdUsuario
FROM Usuarios 
WHERE Rol = 'Administrador';


-- Administradores
INSERT INTO Usuarios (Nombre, Apellido, Correo, Contraseña, Rol, Estado) VALUES
('Ana', 'Martínez', 'ana.martinez@admin.com', 'admin123', 'Administrador', 'Activo'),  -- ID 1
('Carlos', 'Rivas', 'carlos.rivas@admin.com', 'secure456', 'Administrador', 'Activo'); -- ID 2

-- Usuarios normales
INSERT INTO Usuarios (Nombre, Apellido, Correo, Contraseña, Rol, Estado) VALUES
('Laura', 'Gómez', 'laura.gomez@user.com', 'userpass1', 'Usuario', 'Activo'),         -- ID 3
('Juan', 'Pérez', 'juan.perez@user.com', 'mypassword', 'Usuario', 'Activo');          -- ID 4

-- Suceso 1: Reportado por usuario, validado por admin
INSERT INTO Sucesos (
    IdValidador, Titulo, Descripcion, DescripcionValidacion,
    FechaHora, FechaHoraValidacion, Direccion, Estado,
    NombreCategoria, Prioridad, IdUsuario
) VALUES (
    1,
    'Atentado político',
    'Intento de atentado contra político local.',
    'Confirmado por cámaras de seguridad.',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 1 HOUR),
    'Plaza Central, Ciudad X',
    'validado',
    'Violencia',
    'Alta',
    3
);

-- Suceso 2: Robo reportado por usuario, validado por admin
INSERT INTO Sucesos (
    IdValidador, Titulo, Descripcion, DescripcionValidacion,
    FechaHora, FechaHoraValidacion, Direccion, Estado,
    NombreCategoria, Prioridad, IdUsuario
) VALUES (
    2,
    'Robo en tienda',
    'Saqueo en tienda El Ahorro.',
    'Cámara de seguridad captó el acto.',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 2 HOUR),
    'Calle 10 #45-22, Ciudad X',
    'validado',
    'Robo',
    'Alta',
    4
);

-- Suceso 3: Reportado por admin, validado por otro admin
INSERT INTO Sucesos (
    IdValidador, Titulo, Descripcion, DescripcionValidacion,
    FechaHora, FechaHoraValidacion, Direccion, Estado,
    NombreCategoria, Prioridad, IdUsuario
) VALUES (
    1,
    'Venta ilegal',
    'Medicamentos sin licencia en zona comercial.',
    'Confirmado por decomiso policial.',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 3 HOUR),
    'Mercado Central, Ciudad X',
    'validado',
    'Venta ilegal',
    'Media',
    2
);

-- Suceso 4: Reportado por admin, validado por otro admin
INSERT INTO Sucesos (
    IdValidador, Titulo, Descripcion, DescripcionValidacion,
    FechaHora, FechaHoraValidacion, Direccion, Estado,
    NombreCategoria, Prioridad, IdUsuario
) VALUES (
    2,
    'Choque múltiple',
    'Accidente vial con tres vehículos involucrados.',
    'Agentes de tránsito lo confirman.',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 4 HOUR),
    'Autopista Norte, salida 7, Ciudad X',
    'validado',
    'Accidentes',
    'Alta',
    1
);

-- Suceso 5: Reportado por usuario, validado por admin
INSERT INTO Sucesos (
    IdValidador, Titulo, Descripcion, DescripcionValidacion,
    FechaHora, FechaHoraValidacion, Direccion, Estado,
    NombreCategoria, Prioridad, IdUsuario
) VALUES (
    1,
    'Disturbios en protesta',
    'Quema de contenedores y daños a vitrinas.',
    'Confirmado por la policía.',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 2 HOUR),
    'Avenida Central, Ciudad X',
    'validado',
    'Violencia',
    'Alta',
    4
);

UPDATE Seguimientos SET Latitud = 4.6533, Longitud = -74.0837 WHERE IdSeguimiento = 1;
UPDATE Seguimientos SET Latitud = 4.6097, Longitud = -74.0817 WHERE IdSeguimiento = 2;
UPDATE Seguimientos SET Latitud = 4.9533, Longitud = -74.0837 WHERE IdSeguimiento = 3;
UPDATE Seguimientos SET Latitud = 4.2097, Longitud = -74.0317 WHERE IdSeguimiento = 4;
UPDATE Seguimientos SET Latitud = 4.4888, Longitud = -74.0637 WHERE IdSeguimiento = 5;

-- Seguimiento 1: Reunión por atentado
INSERT INTO Seguimientos (
    Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso
) VALUES (
    'Reunión de seguridad',
    'Análisis de medidas para protección de figuras públicas.',
    DATE_ADD(NOW(), INTERVAL 1 DAY),
    'Gobernación, Ciudad X',
    1,
    1
);

-- Seguimiento 2: Reunión comerciantes tras robo
INSERT INTO Seguimientos (
    Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso
) VALUES (
    'Junta de comerciantes',
    'Discusión de seguridad en la zona comercial.',
    DATE_ADD(NOW(), INTERVAL 2 DAY),
    'Centro Comunitario, Ciudad X',
    2,
    2
);

-- Seguimiento 3: Operativo por venta ilegal
INSERT INTO Seguimientos (
    Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso
) VALUES (
    'Operativo antidroga',
    'Planificación de inspecciones sanitarias.',
    DATE_ADD(NOW(), INTERVAL 3 DAY),
    'Estación Policía Norte, Ciudad X',
    1,
    3
);

-- Seguimiento 4: Comité vial tras accidente
INSERT INTO Seguimientos (
    Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso
) VALUES (
    'Comité de movilidad',
    'Evaluación de señalización y semáforos.',
    DATE_ADD(NOW(), INTERVAL 4 DAY),
    'Secretaría de Tránsito, Ciudad X',
    2,
    4
);

-- Seguimiento 5: Plan de contención post-protesta
INSERT INTO Seguimientos (
    Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso
) VALUES (
    'Reunión de contención',
    'Definir protocolos para futuras manifestaciones.',
    DATE_ADD(NOW(), INTERVAL 5 DAY),
    'Alcaldía, Ciudad X',
    1,
    5
);

INSERT INTO notificaciones (IdUsuario, mensaje, leida)
VALUES (3, 'Tu suceso "Atentado político" ha sido validado.', 0);
UPDATE notificaciones SET leida = 1 WHERE IdNotificacion = 1;

UPDATE Sucesos SET Latitud = 4.6533, Longitud = -74.0837 WHERE IdSuceso = 1;
UPDATE Sucesos SET Latitud = 4.6097, Longitud = -74.0817 WHERE IdSuceso = 2;
UPDATE Sucesos SET Latitud = 4.6486, Longitud = -74.2479 WHERE IdSuceso = 3;
UPDATE Sucesos SET Latitud = 4.6233, Longitud = -74.0837 WHERE IdSuceso = 4;
UPDATE Sucesos SET Latitud = 4.6488, Longitud = -74.0488 WHERE IdSuceso = 5;