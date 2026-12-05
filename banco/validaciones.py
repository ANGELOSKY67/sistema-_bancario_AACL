"""Validaciones de datos capturados por el usuario."""
import re

from .excepciones import TitularInvalido

_PALABRA = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ'.\-]+$")
LONGITUD_MAXIMA_TITULAR = 80


def validar_titular(texto):
    """Valida que el nombre esté completo y devuelve la versión normalizada.

    Se considera completo si tiene al menos dos palabras (nombre y apellido),
    cada una de al menos dos caracteres, formadas por letras (con acentos),
    apóstrofo, punto o guion. Se eliminan espacios sobrantes.
    """
    if texto is None or not str(texto).strip():
        raise TitularInvalido("Escribe el nombre del titular.")
    palabras = str(texto).split()
    nombre = " ".join(palabras)
    if len(palabras) < 2:
        raise TitularInvalido("Nombre incompleto: escribe nombre y apellido.")
    if len(nombre) > LONGITUD_MAXIMA_TITULAR:
        raise TitularInvalido(
            f"El nombre no puede exceder {LONGITUD_MAXIMA_TITULAR} caracteres."
        )
    if not all(_PALABRA.match(p) for p in palabras):
        raise TitularInvalido(
            "El nombre solo puede contener letras, espacios, apóstrofos, "
            "puntos y guiones (mínimo 2 caracteres por palabra)."
        )
    return nombre
