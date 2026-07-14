-- Habilitar llaves foráneas
PRAGMA foreign_keys = ON;

-- 1. Tabla de Partidos
CREATE TABLE IF NOT EXISTS partidos (
    codpar INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

-- 2. Tabla de Candidatos
CREATE TABLE IF NOT EXISTS candidatos (
    id_candidato INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    codpar INTEGER NOT NULL,
    corporacion TEXT NOT NULL CHECK(corporacion IN ('CAMARA', 'SENADO')),
    FOREIGN KEY (codpar) REFERENCES partidos(codpar) ON DELETE CASCADE
);

-- 3. Tabla Transaccional de Escrutinio (Hechos con Dimensiones Degeneradas)
-- Se eliminó el CHECK de municipios para permitir escalabilidad (Bonus)
CREATE TABLE IF NOT EXISTS escrutinio_mesas (
    municipio TEXT NOT NULL,
    mesa INTEGER NOT NULL,
    id_candidato INTEGER NOT NULL,
    votos INTEGER NOT NULL DEFAULT 0 CHECK(votos >= 0),
    PRIMARY KEY (municipio, mesa, id_candidato),
    FOREIGN KEY (id_candidato) REFERENCES candidatos(id_candidato)
);

-- 4. Tabla de Logs de Carga
CREATE TABLE IF NOT EXISTS carga_log (
    id_log INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_ejecucion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    filas_insertadas INTEGER NOT NULL,
    filas_omitidas INTEGER NOT NULL
);

-- Índices de optimización (+2 pts)
CREATE INDEX IF NOT EXISTS idx_escrutinio_cand ON escrutinio_mesas(id_candidato);
CREATE INDEX IF NOT EXISTS idx_candidatos_partido ON candidatos(codpar);
-- Nuevo índice recomendado al no tener tabla de municipios separada
CREATE INDEX IF NOT EXISTS idx_escrutinio_mun_mesa ON escrutinio_mesas(municipio, mesa);