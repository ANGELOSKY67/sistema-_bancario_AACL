"""Conversión y formato de importes.

Los importes se manejan internamente como ENTEROS en centavos para evitar
los errores de redondeo de los números flotantes (0.1 + 0.2 != 0.3).
"""
import re

from .excepciones import ImporteInvalido

MAXIMO_CENTAVOS = 99_999_999_999  # $999,999,999.99

# Acepta: 1000 | 1000.5 | 1000.50 | 1,000.50 | $1,000.50
_PATRON_IMPORTE = re.compile(
    r"^\$?\s*([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.([0-9]{1,2}))?$"
)


def importe_a_centavos(texto):
    """Convierte el texto capturado a centavos (int) o lanza ImporteInvalido.

    Reglas: solo dígitos, importe mayor que cero y máximo dos decimales.
    """
    if texto is None or not str(texto).strip():
        raise ImporteInvalido("Escribe un importe.")
    coincidencia = _PATRON_IMPORTE.match(str(texto).strip())
    if not coincidencia:
        raise ImporteInvalido(
            "Importe inválido: usa solo números positivos con hasta dos "
            "decimales (ej. 1250.50)."
        )
    enteros = int(coincidencia.group(1).replace(",", ""))
    decimales = int((coincidencia.group(2) or "").ljust(2, "0"))
    centavos = enteros * 100 + decimales
    if centavos <= 0:
        raise ImporteInvalido("El importe debe ser mayor que $0.00.")
    if centavos > MAXIMO_CENTAVOS:
        raise ImporteInvalido(
            f"El importe excede el máximo permitido ({formatear_dinero(MAXIMO_CENTAVOS)})."
        )
    return centavos


def formatear_dinero(centavos):
    """Devuelve el importe con formato monetario: 65000 -> '$650.00'."""
    return f"${centavos // 100:,}.{centavos % 100:02d}"
