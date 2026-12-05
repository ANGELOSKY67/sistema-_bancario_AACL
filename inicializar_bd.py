"""Crea la base de datos vacía (tablas e índices) sin abrir la interfaz.

Uso:  python inicializar_bd.py [ruta]      (por defecto datos/banco.db)
Es idempotente: si la base ya existe, conserva sus datos.
"""
import sys
from pathlib import Path

from banco.repositorio import RepositorioBancario

ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "datos" / "banco.db"
repositorio = RepositorioBancario(ruta)
repositorio.cerrar()
print(f"Base de datos lista en: {ruta}")
