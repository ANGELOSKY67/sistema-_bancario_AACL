"""Punto de entrada: arma las capas y abre la ventana.

Uso:
    python main.py                  # usa datos/banco.db
    python main.py --db otra.db     # usa otro archivo de base de datos
"""
import argparse
import logging
import sys
from pathlib import Path

from banco.excepciones import ErrorBaseDatos
from banco.repositorio import RepositorioBancario
from banco.servicio import ServicioBancario

RUTA_BD_POR_DEFECTO = Path(__file__).resolve().parent / "datos" / "banco.db"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sistema bancario de escritorio")
    parser.add_argument("--db", default=str(RUTA_BD_POR_DEFECTO),
                        help="ruta del archivo SQLite (por defecto datos/banco.db)")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    try:
        import tkinter as tk
        from banco.interfaz import AplicacionBancaria
    except ImportError:
        print("No se encontró Tkinter. En Ubuntu/Debian instálalo con:\n"
              "    sudo apt install python3-tk", file=sys.stderr)
        return 1

    try:
        repositorio = RepositorioBancario(args.db)
    except ErrorBaseDatos as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    raiz = tk.Tk()
    AplicacionBancaria(raiz, ServicioBancario(repositorio))

    def cerrar():
        repositorio.cerrar()
        raiz.destroy()

    raiz.protocol("WM_DELETE_WINDOW", cerrar)
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
