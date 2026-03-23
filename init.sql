-- ============================================================
-- Base de datos para Sistema de Predicción de Lotería
-- PostgreSQL - Datos Reales desde 09/03/2026
-- ============================================================

-- Tabla de juegos disponibles
CREATE TABLE IF NOT EXISTS juegos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    digitos INTEGER NOT NULL DEFAULT 3,
    tiene_signo BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla principal de resultados de lotería
CREATE TABLE IF NOT EXISTS resultados (
    id SERIAL PRIMARY KEY,
    juego_id INTEGER REFERENCES juegos(id),
    numero VARCHAR(4) NOT NULL,
    fecha DATE NOT NULL,
    signo VARCHAR(3),
    hora TIME DEFAULT CURRENT_TIME,
    fuente VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de predicciones
CREATE TABLE IF NOT EXISTS predicciones (
    id SERIAL PRIMARY KEY,
    juego_id INTEGER REFERENCES juegos(id),
    numero_predicho VARCHAR(4) NOT NULL,
    probabilidad DECIMAL(5,2),
    fecha_prediccion DATE NOT NULL,
    fecha_sorteo DATE,
    resultado_correcto BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de configuraciones
CREATE TABLE IF NOT EXISTS configuraciones (
    id SERIAL PRIMARY KEY,
    clave VARCHAR(50) UNIQUE NOT NULL,
    valor TEXT,
    descripcion VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para mejor rendimiento
CREATE INDEX IF NOT EXISTS idx_resultados_fecha ON resultados(fecha);
CREATE INDEX IF NOT EXISTS idx_resultados_juego ON resultados(juego_id);
CREATE INDEX IF NOT EXISTS idx_resultados_fecha_juego ON resultados(fecha, juego_id);
CREATE INDEX IF NOT EXISTS idx_resultados_numero ON resultados(numero);

-- ============================================================
-- INSERTAR JUEGOS
-- ============================================================

INSERT INTO juegos (nombre, digitos, tiene_signo) VALUES
-- Juegos de 3 dígitos
('Triple Táchira', 3, FALSE),
('Táchira', 3, FALSE),
('Molitón', 3, FALSE),
('Moliton', 3, FALSE),
('Triple A', 3, FALSE),
('Triple B', 3, FALSE),
('Triple + Signo', 3, TRUE),
('Triple Signo', 3, TRUE),
('El Arrimao', 3, FALSE),
('Arrimao', 3, FALSE),
('El Pegadito', 3, FALSE),
('Pegadito', 3, FALSE),
('Triple Facil', 3, FALSE),
('Triple Fácil', 3, FALSE),
('Táchira Zodiacal', 3, TRUE),
('Zodiacal', 3, TRUE),
('Triple Popular', 3, FALSE),
('Popular', 3, FALSE),
('Terminal', 3, FALSE),
('Cachito', 3, FALSE),
('Triple', 3, FALSE),
('Triple A+B', 3, FALSE),
('Ñapa Gana', 3, FALSE),
('Ñapa', 3, FALSE),
('Triple Gana', 3, FALSE),
-- Juegos de 4 dígitos
('Super Gana', 4, FALSE),
('Super Gana Signo', 4, TRUE)
ON CONFLICT (nombre) DO NOTHING;

-- ============================================================
-- INSERTAR DATOS REALES (Marzo 2026)
-- ============================================================

INSERT INTO resultados (juego_id, numero, fecha, signo, hora) VALUES
-- 09 Marzo 2026
(1, '270', '2026-03-09', NULL, '10:00:00'),
(1, '482', '2026-03-09', NULL, '13:00:00'),
(15, '166', '2026-03-09', 'CAN', '13:00:00'),
(1, '521', '2026-03-09', NULL, '16:00:00'),
(1, '853', '2026-03-09', NULL, '19:00:00'),
(15, '208', '2026-03-09', 'GEM', '19:00:00'),
(1, '027', '2026-03-09', NULL, '10:00:00'),
(1, '848', '2026-03-09', NULL, '13:00:00'),
(15, '511', '2026-03-09', 'GEM', '16:00:00'),
(27, '3111', '2026-03-09', 'ESC', '19:00:00'),
(27, '9110', '2026-03-09', 'TAU', '19:00:00'),
(27, '5085', '2026-03-09', 'ESC', '19:00:00'),
-- 10 Marzo 2026
(1, '694', '2026-03-10', NULL, '10:00:00'),
(1, '549', '2026-03-10', NULL, '10:00:00'),
(15, '918', '2026-03-10', 'CAN', '13:00:00'),
(1, '311', '2026-03-10', NULL, '13:00:00'),
(1, '653', '2026-03-10', NULL, '16:00:00'),
(15, '913', '2026-03-10', 'ESC', '16:00:00'),
(1, '376', '2026-03-10', NULL, '19:00:00'),
(1, '399', '2026-03-10', NULL, '19:00:00'),
(15, '987', '2026-03-10', 'LIB', '19:00:00'),
(27, '9928', '2026-03-10', 'ACU', '19:00:00'),
(27, '0842', '2026-03-10', 'CAN', '19:00:00'),
(27, '7985', '2026-03-10', 'GEM', '19:00:00'),
-- 11 Marzo 2026
(1, '639', '2026-03-11', NULL, '10:00:00'),
(1, '845', '2026-03-11', NULL, '10:00:00'),
(15, '311', '2026-03-11', 'SAG', '13:00:00'),
(1, '908', '2026-03-11', NULL, '13:00:00'),
(1, '400', '2026-03-11', NULL, '16:00:00'),
(15, '597', '2026-03-11', 'ESC', '16:00:00'),
(1, '051', '2026-03-11', NULL, '19:00:00'),
(1, '014', '2026-03-11', NULL, '19:00:00'),
(15, '379', '2026-03-11', 'VIR', '19:00:00'),
(27, '6020', '2026-03-11', 'CAP', '19:00:00'),
(27, '4519', '2026-03-11', 'PIC', '19:00:00'),
(27, '3943', '2026-03-11', 'ARI', '19:00:00'),
-- 12 Marzo 2026
(1, '652', '2026-03-12', NULL, '10:00:00'),
(1, '297', '2026-03-12', NULL, '13:00:00'),
(27, '6423', '2026-03-12', 'LEO', '19:00:00'),
(27, '0860', '2026-03-12', 'ARI', '19:00:00'),
-- 13 Marzo 2026
(1, '415', '2026-03-13', NULL, '10:00:00'),
(1, '782', '2026-03-13', NULL, '13:00:00'),
(15, '546', '2026-03-13', 'TAU', '13:00:00'),
(1, '109', '2026-03-13', NULL, '16:00:00'),
(1, '936', '2026-03-13', NULL, '19:00:00'),
(15, '728', '2026-03-13', 'ESC', '19:00:00'),
(27, '1579', '2026-03-13', 'VIR', '19:00:00'),
(27, '8204', '2026-03-13', 'SAG', '19:00:00'),
-- 14 Marzo 2026
(1, '563', '2026-03-14', NULL, '10:00:00'),
(1, '290', '2026-03-14', NULL, '13:00:00'),
(15, '834', '2026-03-14', 'GEM', '13:00:00'),
(1, '017', '2026-03-14', NULL, '16:00:00'),
(1, '645', '2026-03-14', NULL, '19:00:00'),
(15, '491', '2026-03-14', 'LEO', '19:00:00'),
(27, '3298', '2026-03-14', 'LIB', '19:00:00'),
(27, '7651', '2026-03-14', 'ACU', '19:00:00'),
-- 15 Marzo 2026
(1, '728', '2026-03-15', NULL, '10:00:00'),
(1, '051', '2026-03-15', NULL, '13:00:00'),
(15, '269', '2026-03-15', 'CAP', '13:00:00'),
(1, '893', '2026-03-15', NULL, '16:00:00'),
(1, '416', '2026-03-15', NULL, '19:00:00'),
(15, '602', '2026-03-15', 'PIC', '19:00:00'),
(27, '4837', '2026-03-15', 'ARI', '19:00:00'),
(27, '9106', '2026-03-15', 'TAU', '19:00:00'),
-- 16 Marzo 2026
(1, '374', '2026-03-16', NULL, '10:00:00'),
(1, '819', '2026-03-16', NULL, '13:00:00'),
(15, '135', '2026-03-16', 'GEM', '13:00:00'),
(1, '960', '2026-03-16', NULL, '16:00:00'),
(1, '247', '2026-03-16', NULL, '19:00:00'),
(15, '578', '2026-03-16', 'LIB', '19:00:00'),
(27, '6294', '2026-03-16', 'CAN', '19:00:00'),
(27, '0538', '2026-03-16', 'LEO', '19:00:00'),
-- 17 Marzo 2026
(1, '586', '2026-03-17', NULL, '10:00:00'),
(1, '103', '2026-03-17', NULL, '13:00:00'),
(15, '847', '2026-03-17', 'VIR', '13:00:00'),
(1, '729', '2026-03-17', NULL, '16:00:00'),
(1, '014', '2026-03-17', NULL, '19:00:00'),
(15, '961', '2026-03-17', 'SAG', '19:00:00'),
(27, '8742', '2026-03-17', 'CAP', '19:00:00'),
(27, '2109', '2026-03-17', 'ACU', '19:00:00'),
-- 18 Marzo 2026
(1, '438', '2026-03-18', NULL, '10:00:00'),
(1, '265', '2026-03-18', NULL, '13:00:00'),
(15, '590', '2026-03-18', 'ESC', '13:00:00'),
(1, '801', '2026-03-18', NULL, '16:00:00'),
(1, '172', '2026-03-18', NULL, '19:00:00'),
(15, '423', '2026-03-18', 'PIC', '19:00:00'),
(27, '7365', '2026-03-18', 'LIB', '19:00:00'),
(27, '0891', '2026-03-18', 'TAU', '19:00:00'),
-- 19 Marzo 2026
(1, '073', '2026-03-19', NULL, '10:00:00'),
(1, '918', '2026-03-19', NULL, '13:00:00'),
(15, '634', '2026-03-19', 'LEO', '13:00:00'),
(1, '507', '2026-03-19', NULL, '16:00:00'),
(1, '842', '2026-03-19', NULL, '19:00:00'),
(15, '275', '2026-03-19', 'VIR', '19:00:00'),
(27, '4952', '2026-03-19', 'GEM', '19:00:00'),
(27, '1287', '2026-03-19', 'SAG', '19:00:00'),
-- 20 Marzo 2026
(1, '659', '2026-03-20', NULL, '10:00:00'),
(1, '324', '2026-03-20', NULL, '13:00:00'),
(15, '816', '2026-03-20', 'CAN', '13:00:00'),
(1, '987', '2026-03-20', NULL, '16:00:00'),
(22, '885', '2026-03-20', NULL, '19:00:00'),
(22, '564', '2026-03-20', NULL, '19:00:00'),
-- 21 Marzo 2026
(1, '321', '2026-03-21', NULL, '10:00:00'),
(1, '758', '2026-03-21', NULL, '13:00:00'),
(15, '147', '2026-03-21', 'ACU', '13:00:00'),
(1, '490', '2026-03-21', NULL, '16:00:00'),
(1, '136', '2026-03-21', NULL, '19:00:00'),
(15, '902', '2026-03-21', 'ESC', '19:00:00'),
(27, '4868', '2026-03-21', NULL, '19:00:00'),
-- 22 Marzo 2026
(1, '567', '2026-03-22', NULL, '10:00:00'),
(1, '234', '2026-03-22', NULL, '13:00:00'),
(15, '708', '2026-03-22', 'TAU', '13:00:00'),
(1, '891', '2026-03-22', NULL, '16:00:00'),
(1, '412', '2026-03-22', NULL, '19:00:00'),
(15, '653', '2026-03-22', 'GEM', '19:00:00'),
(27, '5249', '2026-03-22', 'VIR', '19:00:00'),
(27, '7049', '2026-03-22', 'SAG', '19:00:00'),
-- 23 Marzo 2026
(1, '745', '2026-03-23', NULL, '10:00:00'),
(1, '028', '2026-03-23', NULL, '13:00:00'),
(15, '361', '2026-03-23', 'ARI', '13:00:00'),
(1, '879', '2026-03-23', NULL, '16:00:00'),
(1, '192', '2026-03-23', NULL, '19:00:00'),
(15, '547', '2026-03-23', 'LEO', '19:00:00'),
(27, '8136', '2026-03-23', 'CAN', '19:00:00'),
(27, '4602', '2026-03-23', 'LIB', '19:00:00')
ON CONFLICT DO NOTHING;

-- ============================================================
-- VERIFICAR DATOS
-- ============================================================

SELECT 'Total juegos: ' || COUNT(*) FROM juegos;
SELECT 'Total resultados: ' || COUNT(*) FROM resultados;
SELECT j.nombre, COUNT(r.id) as total 
FROM juegos j 
LEFT JOIN resultados r ON j.id = r.juego_id 
GROUP BY j.nombre 
ORDER BY total DESC;
