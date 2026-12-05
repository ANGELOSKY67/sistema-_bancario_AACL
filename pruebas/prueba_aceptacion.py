"""Pruebas mínimas del examen, con resultados esperados y obtenidos.

Ejecuta el escenario completo contra una base SQLite NUEVA en archivo
(incluye el reinicio de la aplicación) y genera:
    evidencia/resultado_pruebas.md   (tabla esperado vs obtenido + volcado de la BD)

Uso (desde la raíz del proyecto):   python pruebas/prueba_aceptacion.py
Termina con código 0 si todo coincide y 1 si algo falla.
"""
import sqlite3
import sys
import tempfile
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from banco.dinero import formatear_dinero  # noqa: E402
from banco.excepciones import ErrorBancario  # noqa: E402
from banco.repositorio import RepositorioBancario  # noqa: E402
from banco.servicio import ServicioBancario  # noqa: E402

resultados = []  # (n, prueba, esperado, obtenido, ok)


def registrar(prueba, esperado, obtenido):
    ok = esperado == obtenido
    resultados.append((len(resultados) + 1, prueba, esperado, obtenido, ok))
    print(f"[{'OK ' if ok else 'FALLA'}] {len(resultados)}. {prueba}\n"
          f"        esperado: {esperado}\n        obtenido: {obtenido}")


def estado(servicio, numero="0001"):
    """Texto con saldo e historial actuales (leídos desde la base de datos)."""
    saldo = formatear_dinero(servicio.buscar_cuenta(numero).saldo_centavos)
    return f"saldo {saldo}, {len(servicio.historial(numero))} movimiento(s)"


def intentar(operacion, *args):
    """Ejecuta una operación y devuelve 'aceptada' o 'rechazada (TipoError)'."""
    try:
        operacion(*args)
        return "aceptada"
    except ErrorBancario as error:
        return f"rechazada ({type(error).__name__})"


def volcar_bd(ruta):
    con = sqlite3.connect(ruta)
    try:
        lineas = ["-- cuentas (numero | titular | saldo_centavos)"]
        lineas += [" | ".join(map(str, f)) for f in con.execute(
            "SELECT numero, titular, saldo_centavos FROM cuentas")]
        lineas += ["", "-- movimientos (id | cuenta_id | tipo | importe_centavos | "
                       "saldo_resultante_centavos | fecha)"]
        lineas += [" | ".join(map(str, f)) for f in con.execute(
            "SELECT id, cuenta_id, tipo, importe_centavos, "
            "saldo_resultante_centavos, fecha FROM movimientos ORDER BY id")]
        return "\n".join(lineas)
    finally:
        con.close()


def main():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "aceptacion.db"
        repo = RepositorioBancario(ruta)
        servicio = ServicioBancario(repo)

        # 1. Apertura
        cuenta = servicio.abrir_cuenta("Ana López")
        registrar("Abrir cuenta 'Ana López' (inicia en $0.00)",
                  "cuenta 0001, saldo $0.00, 0 movimiento(s)",
                  f"cuenta {cuenta.numero}, " + estado(servicio))

        # 2. Depósito y retiro válidos
        servicio.depositar("0001", "1000.00")
        registrar("Depositar $1,000.00", "saldo $1,000.00, 1 movimiento(s)",
                  estado(servicio))
        servicio.retirar("0001", "350.00")
        registrar("Retirar $350.00", "saldo $650.00, 2 movimiento(s)",
                  estado(servicio))

        # 3. Rechazos que conservan saldo e historial
        registrar("Retirar $700.00 (saldo insuficiente) conserva saldo e historial",
                  "rechazada (SaldoInsuficiente) | saldo $650.00, 2 movimiento(s)",
                  f"{intentar(servicio.retirar, '0001', '700.00')} | {estado(servicio)}")
        for invalido in ("abc", "-50", "0", "10.999", ""):
            registrar(f"Depositar importe inválido {invalido!r} conserva saldo e historial",
                      "rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s)",
                      f"{intentar(servicio.depositar, '0001', invalido)} | {estado(servicio)}")
        registrar("Depositar en cuenta inexistente 0099",
                  "rechazada (CuentaInexistente)",
                  intentar(servicio.depositar, "0099", "10"))

        # 4. Reinicio de la aplicación (se cierra y se reabre la base de datos)
        repo.cerrar()
        repo = RepositorioBancario(ruta)
        servicio = ServicioBancario(repo)
        registrar("Reiniciar la aplicación: persisten saldo y movimientos",
                  "saldo $650.00, 2 movimiento(s)", estado(servicio))
        tipos = [m.tipo.etiqueta for m in servicio.historial("0001")]
        registrar("Historial tras reiniciar (orden cronológico)",
                  "['Depósito', 'Retiro']", str(tipos))

        # 5. Retiro por el saldo exacto
        servicio.retirar("0001", "650.00")
        registrar("Retirar exactamente $650.00 deja el saldo en $0.00",
                  "saldo $0.00, 3 movimiento(s)", estado(servicio))

        volcado = volcar_bd(ruta)
        repo.cerrar()

    fallidas = [r for r in resultados if not r[4]]
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    md = [f"# Evidencia de pruebas de aceptación", "",
          f"Ejecutado el {fecha} con `python pruebas/prueba_aceptacion.py` "
          "(base de datos SQLite nueva en archivo; el reinicio cierra y reabre la BD).", "",
          "| # | Prueba | Resultado esperado | Resultado obtenido | Estado |",
          "|---|--------|--------------------|--------------------|--------|"]
    for n, prueba, esperado, obtenido, ok in resultados:
        md.append(f"| {n} | {prueba} | {esperado} | {obtenido} | "
                  f"{'✅ Aprobada' if ok else '❌ Falla'} |")
    md += ["", f"**Resumen: {len(resultados) - len(fallidas)} de {len(resultados)} "
               "pruebas aprobadas.**", "",
           "## Contenido final de la base de datos", "", "```", volcado, "```", ""]
    destino = RAIZ / "evidencia" / "resultado_pruebas.md"
    destino.write_text("\n".join(md), encoding="utf-8")
    print(f"\nResumen: {len(resultados) - len(fallidas)}/{len(resultados)} aprobadas. "
          f"Evidencia en {destino.relative_to(RAIZ)}")
    return 1 if fallidas else 0


if __name__ == "__main__":
    sys.exit(main())
