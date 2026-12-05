-- Esquema de la base de datos del sistema bancario (SQLite).
-- Se ejecuta de forma idempotente cada vez que arranca la aplicación.
-- Los importes se guardan como enteros en centavos.

CREATE TABLE IF NOT EXISTS cuentas (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    numero          TEXT    NOT NULL UNIQUE,
    titular         TEXT    NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos  INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
    creada_en       TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS movimientos (
    id                         INTEGER PRIMARY KEY AUTOINCREMENT,
    cuenta_id                  INTEGER NOT NULL REFERENCES cuentas (id),
    tipo                       TEXT    NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
    importe_centavos           INTEGER NOT NULL CHECK (importe_centavos > 0),
    saldo_resultante_centavos  INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
    fecha                      TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_movimientos_cuenta ON movimientos (cuenta_id, id);
