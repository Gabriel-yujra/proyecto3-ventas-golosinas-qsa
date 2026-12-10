-- =====================================================================
-- Proyecto 3: Sistema de Venta de Golosinas (QSA)
-- Esquema relacional para PostgreSQL (compatible con versiones 14 a 17)
-- Cumple RNF-01 (500+ productos), RNF-02 (< 2s con índices) y RNF-03 (ACID)
-- =====================================================================

CREATE TABLE IF NOT EXISTS productos (
    id_producto     SERIAL PRIMARY KEY,
    nombre          VARCHAR(120) NOT NULL,
    precio          NUMERIC(10, 2) NOT NULL CHECK (precio > 0),
    stock           INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_registro  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Unicidad insensible a mayúsculas/espacios (evita golosinas duplicadas)
CREATE UNIQUE INDEX IF NOT EXISTS uq_productos_nombre_lower
    ON productos (LOWER(TRIM(nombre)));

-- Índice para acelerar búsquedas por nombre (RF-02 y RNF-02)
CREATE INDEX IF NOT EXISTS idx_productos_nombre_lower
    ON productos (LOWER(nombre));

CREATE TABLE IF NOT EXISTS ventas (
    id_venta              SERIAL PRIMARY KEY,
    fecha                 TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    subtotal              NUMERIC(10, 2) NOT NULL CHECK (subtotal >= 0),
    porcentaje_descuento  INTEGER NOT NULL DEFAULT 0 CHECK (porcentaje_descuento >= 0 AND porcentaje_descuento <= 100),
    descuento             NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (descuento >= 0),
    total                 NUMERIC(10, 2) NOT NULL CHECK (total >= 0),
    total_unidades        INTEGER NOT NULL CHECK (total_unidades > 0)
);

CREATE INDEX IF NOT EXISTS idx_ventas_fecha
    ON ventas (fecha DESC);

CREATE TABLE IF NOT EXISTS detalle_ventas (
    id_detalle       SERIAL PRIMARY KEY,
    id_venta         INTEGER NOT NULL REFERENCES ventas(id_venta) ON DELETE CASCADE,
    id_producto      INTEGER NOT NULL REFERENCES productos(id_producto) ON DELETE RESTRICT,
    cantidad         INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario  NUMERIC(10, 2) NOT NULL CHECK (precio_unitario > 0),
    subtotal         NUMERIC(10, 2) NOT NULL CHECK (subtotal > 0)
);

CREATE INDEX IF NOT EXISTS idx_detalle_ventas_id_venta
    ON detalle_ventas (id_venta);
