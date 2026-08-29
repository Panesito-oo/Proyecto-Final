CREATE DATABASE IF NOT EXISTS cuidado_mascotas;
USE cuidado_mascotas;

CREATE TABLE IF NOT EXISTS mascotas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    raza VARCHAR(50),
    fecha_nacimiento DATE NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vacunas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mascota_id INT NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    fecha_aplicada DATE NOT NULL,
    intervalo_minimo_dias INT NOT NULL,
    proxima_dosis DATE,
    FOREIGN KEY (mascota_id) REFERENCES mascotas(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS visitas_veterinarias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mascota_id INT NOT NULL,
    fecha DATE NOT NULL,
    motivo VARCHAR(255) NOT NULL,
    diagnostico TEXT,
    costo DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (mascota_id) REFERENCES mascotas(id) ON DELETE CASCADE
);

-- Datos iniciales de mascotas
INSERT INTO mascotas (id, nombre, especie, raza, fecha_nacimiento, activo) VALUES
(1, 'Chino', 'Perro', 'Poddle', '2014-07-01', 1),
(2, 'China', 'Perro', 'Poddle', '2015-04-25', 1),
(3, 'Chiquita', 'Perro', 'Poddle', '2016-04-28', 1),
(4, 'Hachi', 'Perro', 'Poddle', '2018-04-28', 1),
(5, 'Pollito', 'Ave', 'Perico Australiano', '2025-11-30', 1)
ON DUPLICATE KEY UPDATE nombre=VALUES(nombre), especie=VALUES(especie), raza=VALUES(raza), fecha_nacimiento=VALUES(fecha_nacimiento);

-- Vacunas de ejemplo asociadas a las mascotas
INSERT INTO vacunas (id, mascota_id, tipo, fecha_aplicada, intervalo_minimo_dias, proxima_dosis) VALUES
(1, 1, 'Rabia', '2025-08-10', 365, '2026-08-10'),
(2, 1, 'Polivalente Canina', '2025-09-01', 365, '2026-09-01'),
(3, 2, 'Rabia', '2025-08-10', 365, '2026-08-10'),
(4, 3, 'Rabia', '2025-08-15', 365, '2026-08-15'),
(5, 4, 'Rabia', '2025-08-15', 365, '2026-08-15')
ON DUPLICATE KEY UPDATE tipo=VALUES(tipo), fecha_aplicada=VALUES(fecha_aplicada), proxima_dosis=VALUES(proxima_dosis);

-- Visitas veterinarias de ejemplo
INSERT INTO visitas_veterinarias (id, mascota_id, fecha, motivo, diagnostico, costo) VALUES
(1, 1, '2025-08-10', 'Chequeo anual y vacuna', 'Mascota sana y en buen peso', 450.00),
(2, 2, '2025-08-10', 'Revisión dental y vacuna', 'Limpieza dental recomendada a futuro', 400.00),
(3, 3, '2025-08-15', 'Vacunación y corte de uñas', 'Todo en orden', 350.00),
(4, 4, '2025-08-15', 'Control general y vacuna', 'Excelente estado físico', 350.00),
(5, 5, '2026-01-10', 'Revisión preventiva de plumaje', 'Plumaje y peso saludables', 200.00)
ON DUPLICATE KEY UPDATE motivo=VALUES(motivo), diagnostico=VALUES(diagnostico), costo=VALUES(costo);
