CREATE DATABASE IF NOT EXISTS rutasur_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'admin_rutasur_db'@'localhost' IDENTIFIED BY '2026';

GRANT ALL PRIVILEGES ON rutasur_db.* TO 'admin_rutasur_db'@'localhost' WITH GRANT OPTION;
FLUSH PRIVILEGES;

USE rutasur_db;

CREATE TABLE taller_cliente (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  rut VARCHAR(12) NOT NULL UNIQUE,
  nombre VARCHAR(100) NOT NULL,
  correo VARCHAR(254) NOT NULL UNIQUE,
  telefono VARCHAR(20) NOT NULL
);

CREATE TABLE taller_categoriaservicio (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL UNIQUE,
  descripcion LONGTEXT NOT NULL,
  activa TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE taller_vehiculo (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  patente VARCHAR(10) NOT NULL UNIQUE,
  marca VARCHAR(50) NOT NULL,
  modelo VARCHAR(50) NOT NULL,
  anio INT NOT NULL,
  propietario_id BIGINT NOT NULL,
  FOREIGN KEY (propietario_id) REFERENCES taller_cliente (id) ON DELETE CASCADE
);

CREATE TABLE taller_ordentrabajo (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  folio VARCHAR(20) NOT NULL UNIQUE,
  diagnostico LONGTEXT NOT NULL,
  costo_total DECIMAL(10,2) NOT NULL,
  estado VARCHAR(20) NOT NULL DEFAULT 'INGRESADA',
  fecha_creacion DATETIME(6) NOT NULL,
  vehiculo_id BIGINT NOT NULL,
  categoria_id BIGINT NOT NULL,
  FOREIGN KEY (vehiculo_id) REFERENCES taller_vehiculo (id),
  FOREIGN KEY (categoria_id) REFERENCES taller_categoriaservicio (id)
);

INSERT INTO taller_cliente (id, rut, nombre, correo, telefono) VALUES
(1, '17602934-K', 'Valentina Araya Pizarro', 'valentina.araya@correo.cl', '+56976543210'),
(2, '76120045-3', 'Logística Austral Ltda.', 'operaciones@logisticaaustral.cl', '+56652345678'),
(3, '18904567-0', 'Diego Navarrete Cárcamo', 'diego.navarrete@correo.cl', '+56998761234');

INSERT INTO taller_categoriaservicio (id, nombre, descripcion, activa) VALUES
(1, 'Cambio de Aceite y Filtros', 'Cambio de aceite de motor, filtro de aceite, aire y combustible según pauta del fabricante.', 1),
(2, 'Suspensión y Dirección', 'Revisión de amortiguadores, rótulas, terminales de dirección y bujes.', 1),
(3, 'Carga de Aire Acondicionado', 'Recarga de gas refrigerante y revisión del sistema de climatización (servicio suspendido por falta de técnico certificado).', 0);

INSERT INTO taller_vehiculo (id, patente, marca, modelo, anio, propietario_id) VALUES
(1, 'KLRT45', 'Nissan', 'Navara', 2022, 1),
(2, 'BWXZ81', 'Ford', 'Ranger', 2018, 2),
(3, 'JPDV27', 'Suzuki', 'Swift', 2015, 3),
(4, 'RFHS93', 'Volkswagen', 'Crafter', 2024, 2);

INSERT INTO taller_ordentrabajo (id, folio, vehiculo_id, categoria_id, diagnostico, costo_total, estado, fecha_creacion) VALUES
(1, 'RS-1001', 1, 1, 'Cambio de aceite 5W-30 y filtros a los 40.000 km. Se recomienda revisar pastillas en la próxima visita.', 72500.00, 'FINALIZADA', '2026-12-02 13:40:00'),
(2, 'RS-1002', 2, 2, 'Amortiguadores traseros con filtración de aceite. Se reemplaza el par y se alinea la dirección.', 264000.00, 'FINALIZADA', '2026-12-04 19:10:00'),
(3, 'RS-1003', 4, 1, 'Furgón de reparto ingresa para mantención de flota de los 15.000 km.', 118000.00, 'EN_REPARACION', '2026-12-09 12:05:00'),
(4, 'RS-1004', 3, 2, 'Golpe seco en la dirección al pasar por baches.', 89900.00, 'EN_REPARACION', '2026-12-11 17:30:00'),
(5, 'RS-1005', 1, 2, 'Vibración en el volante sobre 80 km/h.', 35000.00, 'INGRESADA', '2026-12-15 14:50:00'),
(6, 'RS-1006', 2, 1, 'Cambio de aceite y filtros programado por kilometraje.', 68000.00, 'INGRESADA', '2026-12-16 20:25:00');
