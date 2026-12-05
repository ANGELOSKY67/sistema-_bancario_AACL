"""Excepciones del dominio bancario.

Todas heredan de ErrorBancario para que la interfaz pueda capturarlas
con un solo ``except`` y mostrar el mensaje al usuario.
"""


class ErrorBancario(Exception):
    """Error base: su mensaje (str) siempre es apto para mostrarse al usuario."""


class TitularInvalido(ErrorBancario):
    """El nombre del titular está vacío o incompleto."""


class ImporteInvalido(ErrorBancario):
    """El importe no es un número positivo con hasta dos decimales."""


class CuentaInexistente(ErrorBancario):
    """El número de cuenta no existe (o no se capturó)."""


class SaldoInsuficiente(ErrorBancario):
    """El retiro excede el saldo disponible."""


class ErrorBaseDatos(ErrorBancario):
    """Falla al acceder a SQLite (el detalle técnico queda en __cause__)."""
