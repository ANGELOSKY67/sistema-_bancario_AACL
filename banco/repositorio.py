"""Acceso a datos: único módulo que conoce SQLite.

Todas las consultas son parametrizadas (marcadores ``?``), nunca se
concatenan datos del usuario en el SQL.
"""
import functools
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .excepciones import ErrorBaseDatos
from .modelos import Cuenta, Movimiento, TipoMovimiento

RUTA_ESQUEMA = Path(__file__).with_name("schema.sql")
_FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def _traducir_errores(funcion):
    """Convierte sqlite3.Error en ErrorBaseDatos (mensaje apto para el usuario)."""

    @functools.wraps(funcion)
    def envoltura(*args, **kwargs):
        try:
            return funcion(*args, **kwargs)
        except sqlite3.Error as error:
            raise ErrorBaseDatos(
                "No se pudo acceder a la base de datos. Intenta de nuevo."
            ) from error

    return envoltura


class RepositorioBancario:
    """Guarda y consulta cuentas y movimientos en un archivo SQLite."""

    def __init__(self, ruta_bd):
        """Abre (o crea) la base de datos e inicializa el esquema."""
        self._ruta = str(ruta_bd)
        if self._ruta != ":memory:":
            Path(self._ruta).parent.mkdir(parents=True, exist_ok=True)
        try:
            # isolation_level=None: las transacciones se controlan a mano
            # (ver transaccion()) para que sean explícitas y atómicas.
            self._conn = sqlite3.connect(self._ruta, isolation_level=None)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._conn.executescript(RUTA_ESQUEMA.read_text(encoding="utf-8"))
        except sqlite3.Error as error:
            raise ErrorBaseDatos(
                "No se pudo abrir ni inicializar la base de datos."
            ) from error

    def cerrar(self):
        self._conn.close()

    # ------------------------------------------------------------ transacción
    @contextmanager
    def transaccion(self):
        """Agrupa varias escrituras en una sola transacción atómica.

        Si el bloque termina bien se hace COMMIT; si lanza cualquier
        excepción se hace ROLLBACK y nada queda guardado. No es reentrante.
        """
        try:
            self._conn.execute("BEGIN IMMEDIATE")
        except sqlite3.Error as error:
            raise ErrorBaseDatos(
                "No se pudo iniciar la operación en la base de datos."
            ) from error
        try:
            yield self
            self._conn.execute("COMMIT")
        except BaseException as error:
            if self._conn.in_transaction:
                self._conn.execute("ROLLBACK")
            if isinstance(error, sqlite3.Error):
                raise ErrorBaseDatos(
                    "No se pudo guardar la operación. No se hicieron cambios."
                ) from error
            raise

    # ---------------------------------------------------------------- cuentas
    @_traducir_errores
    def crear_cuenta(self, titular, fecha):
        """Inserta una cuenta con saldo $0.00 y un número único consecutivo."""
        with self.transaccion():
            fila = self._conn.execute(
                "SELECT COALESCE(MAX(CAST(numero AS INTEGER)), 0) + 1 FROM cuentas"
            ).fetchone()
            numero = f"{fila[0]:04d}"
            self._conn.execute(
                "INSERT INTO cuentas (numero, titular, saldo_centavos, creada_en) "
                "VALUES (?, ?, 0, ?)",
                (numero, titular, fecha.strftime(_FORMATO_FECHA)),
            )
        return Cuenta(numero=numero, titular=titular, saldo_centavos=0)

    @_traducir_errores
    def obtener_cuenta(self, numero):
        """Devuelve la Cuenta con ese número, o None si no existe."""
        fila = self._conn.execute(
            "SELECT numero, titular, saldo_centavos FROM cuentas WHERE numero = ?",
            (numero,),
        ).fetchone()
        if fila is None:
            return None
        return Cuenta(fila["numero"], fila["titular"], fila["saldo_centavos"])

    @_traducir_errores
    def actualizar_saldo(self, cuenta):
        """Guarda el saldo actual de la cuenta (usar dentro de transaccion())."""
        self._conn.execute(
            "UPDATE cuentas SET saldo_centavos = ? WHERE numero = ?",
            (cuenta.saldo_centavos, cuenta.numero),
        )

    # ------------------------------------------------------------- movimientos
    @_traducir_errores
    def insertar_movimiento(self, movimiento):
        """Registra un movimiento (usar dentro de transaccion())."""
        self._conn.execute(
            "INSERT INTO movimientos (cuenta_id, tipo, importe_centavos, "
            "saldo_resultante_centavos, fecha) "
            "SELECT id, ?, ?, ?, ? FROM cuentas WHERE numero = ?",
            (
                movimiento.tipo.value,
                movimiento.importe_centavos,
                movimiento.saldo_resultante_centavos,
                movimiento.fecha.strftime(_FORMATO_FECHA),
                movimiento.cuenta_numero,
            ),
        )

    @_traducir_errores
    def listar_movimientos(self, numero):
        """Movimientos de la cuenta en orden cronológico (el más antiguo primero)."""
        filas = self._conn.execute(
            "SELECT c.numero, m.tipo, m.importe_centavos, "
            "m.saldo_resultante_centavos, m.fecha "
            "FROM movimientos m JOIN cuentas c ON c.id = m.cuenta_id "
            "WHERE c.numero = ? ORDER BY m.id",
            (numero,),
        ).fetchall()
        return [
            Movimiento(
                cuenta_numero=f["numero"],
                tipo=TipoMovimiento(f["tipo"]),
                importe_centavos=f["importe_centavos"],
                saldo_resultante_centavos=f["saldo_resultante_centavos"],
                fecha=datetime.strptime(f["fecha"], _FORMATO_FECHA),
            )
            for f in filas
        ]
