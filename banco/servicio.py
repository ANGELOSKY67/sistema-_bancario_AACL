"""Reglas bancarias: valida entradas y orquesta las operaciones.

No conoce Tkinter. Recibe texto crudo de la interfaz, lo valida y
coordina entidades (modelos.py) y repositorio (repositorio.py).
"""
from datetime import datetime

from .dinero import importe_a_centavos
from .excepciones import CuentaInexistente
from .modelos import Cuenta, Movimiento
from .validaciones import validar_titular


class ServicioBancario:
    """Casos de uso del banco: abrir cuenta, buscar, depositar, retirar."""

    def __init__(self, repositorio, reloj=datetime.now):
        """``reloj`` es inyectable para poder fijar la fecha en las pruebas."""
        self._repo = repositorio
        self._reloj = reloj

    def abrir_cuenta(self, titular):
        """Valida el titular y crea una cuenta con número único y saldo $0.00."""
        nombre = validar_titular(titular)
        return self._repo.crear_cuenta(nombre, self._reloj())

    def buscar_cuenta(self, numero):
        """Busca por número de cuenta ('1' y '0001' se tratan igual)."""
        normalizado = self._normalizar_numero(numero)
        cuenta = self._repo.obtener_cuenta(normalizado)
        if cuenta is None:
            raise CuentaInexistente(f"La cuenta {normalizado} no existe.")
        return cuenta

    def depositar(self, numero, importe_texto):
        """Deposita un importe válido y devuelve el Movimiento registrado."""
        return self._operar(numero, importe_texto, Cuenta.depositar)

    def retirar(self, numero, importe_texto):
        """Retira un importe válido con fondos y devuelve el Movimiento."""
        return self._operar(numero, importe_texto, Cuenta.retirar)

    def historial(self, numero):
        """Movimientos de una cuenta existente, del más antiguo al más reciente."""
        cuenta = self.buscar_cuenta(numero)
        return self._repo.listar_movimientos(cuenta.numero)

    # ------------------------------------------------------------- internos
    def _operar(self, numero, importe_texto, operacion):
        """Aplica una operación con saldo y movimiento en UNA transacción.

        Orden: 1) validar el importe (sin tocar la BD), 2) abrir transacción,
        3) leer la cuenta, 4) aplicar la regla (puede rechazar), 5) guardar
        saldo y movimiento. Cualquier error antes del COMMIT deja saldo e
        historial intactos (ROLLBACK).
        """
        importe = importe_a_centavos(importe_texto)
        normalizado = self._normalizar_numero(numero)
        with self._repo.transaccion():
            cuenta = self._repo.obtener_cuenta(normalizado)
            if cuenta is None:
                raise CuentaInexistente(f"La cuenta {normalizado} no existe.")
            movimiento = operacion(cuenta, importe, self._reloj())
            self._repo.actualizar_saldo(cuenta)
            self._repo.insertar_movimiento(movimiento)
        return movimiento

    @staticmethod
    def _normalizar_numero(numero):
        texto = (numero or "").strip()
        if not texto:
            raise CuentaInexistente("Escribe un número de cuenta.")
        if texto.isascii() and texto.isdigit():
            return texto.zfill(4)
        raise CuentaInexistente(
            "Número de cuenta inválido: usa solo dígitos (ej. 0001)."
        )
