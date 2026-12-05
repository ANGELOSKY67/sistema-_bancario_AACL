"""Entidades del dominio. No conocen ni SQLite ni Tkinter."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from .dinero import formatear_dinero
from .excepciones import ImporteInvalido, SaldoInsuficiente


class TipoMovimiento(str, Enum):
    """Tipos de operación que se registran en el historial."""

    DEPOSITO = "DEPOSITO"
    RETIRO = "RETIRO"

    @property
    def etiqueta(self):
        return "Depósito" if self is TipoMovimiento.DEPOSITO else "Retiro"


@dataclass(frozen=True)
class Movimiento:
    """Registro inmutable de una operación ya aplicada a una cuenta."""

    cuenta_numero: str
    tipo: TipoMovimiento
    importe_centavos: int
    saldo_resultante_centavos: int
    fecha: datetime


@dataclass
class Cuenta:
    """Cuenta bancaria. Encapsula las operaciones y sus reglas de negocio."""

    numero: str
    titular: str
    saldo_centavos: int = 0

    def depositar(self, importe_centavos, fecha):
        """Suma el importe al saldo y devuelve el Movimiento generado."""
        self._validar_importe(importe_centavos)
        self.saldo_centavos += importe_centavos
        return Movimiento(self.numero, TipoMovimiento.DEPOSITO,
                          importe_centavos, self.saldo_centavos, fecha)

    def retirar(self, importe_centavos, fecha):
        """Resta el importe del saldo y devuelve el Movimiento generado.

        Si el importe excede el saldo lanza SaldoInsuficiente SIN modificar
        el saldo. Retirar exactamente el saldo disponible lo deja en $0.00.
        """
        self._validar_importe(importe_centavos)
        if importe_centavos > self.saldo_centavos:
            raise SaldoInsuficiente(
                "Saldo insuficiente: disponible "
                f"{formatear_dinero(self.saldo_centavos)}, solicitado "
                f"{formatear_dinero(importe_centavos)}."
            )
        self.saldo_centavos -= importe_centavos
        return Movimiento(self.numero, TipoMovimiento.RETIRO,
                          importe_centavos, self.saldo_centavos, fecha)

    @staticmethod
    def _validar_importe(importe_centavos):
        if not isinstance(importe_centavos, int) or importe_centavos <= 0:
            raise ImporteInvalido("El importe debe ser mayor que $0.00.")
