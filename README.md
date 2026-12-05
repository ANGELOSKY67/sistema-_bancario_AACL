# Sistema bancario de escritorio 
# Angel Antonio Carranco Lopez 3IRD1MBIS
Aplicación en **Python + Tkinter + SQLite** (solo biblioteca estándar, sin dependencias
externas). Permite abrir cuentas, depositar, retirar, consultar el saldo y ver el historial
de movimientos. **Todos los datos son ficticios.**

## Ejecución rápida

```bash
python main.py            # Windows: py main.py
```

Requiere Python 3.8 o superior con Tkinter. Instrucciones completas desde cero:
[`docs/GUIA_INSTALACION.md`](docs/GUIA_INSTALACION.md).

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/MANUAL_USUARIO.md`](docs/MANUAL_USUARIO.md) | Cómo usar la aplicación, formatos y mensajes |
| [`docs/GUIA_INSTALACION.md`](docs/GUIA_INSTALACION.md) | Instalación y ejecución desde cero, pruebas, publicar en Git |
| [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) | Capas, clases y cómo colaboran (guion para la presentación) |
| [`evidencia/resultado_pruebas.md`](evidencia/resultado_pruebas.md) | Pruebas mínimas: esperado vs. obtenido |
| [`evidencia/resultado_pruebas_unitarias.txt`](evidencia/resultado_pruebas_unitarias.txt) | Salida de la suite automática |

## Estructura

```
main.py                    Punto de entrada (arma las capas y abre la ventana)
inicializar_bd.py          Crea la base de datos vacía sin abrir la interfaz
banco/
  interfaz.py              Capa de presentación (Tkinter)
  servicio.py              Reglas bancarias y orquestación (ServicioBancario)
  modelos.py               Entidades: Cuenta, Movimiento, TipoMovimiento
  repositorio.py           Acceso a datos SQLite (RepositorioBancario)
  schema.sql               Inicialización de la base de datos (tablas, restricciones)
  dinero.py                Conversión/formato de importes (enteros en centavos)
  validaciones.py          Validación del nombre del titular
  excepciones.py           Errores del dominio con mensajes para el usuario
tests/                     Pruebas automáticas (unittest)
pruebas/prueba_aceptacion.py   Casos mínimos del examen → evidencia/resultado_pruebas.md
datos/                     Aquí se crea banco.db (no se sube a Git)
```

## Pruebas

```bash
python -m unittest discover -s tests -t . -v     # suite automática (31 pruebas)
python pruebas/prueba_aceptacion.py              # casos mínimos del examen + evidencia
```

## Decisiones de diseño

- **Importes en centavos enteros** (nunca `float`): `0.10 × 10` suma exactamente `$1.00`.
- **Saldo y movimiento en una sola transacción** (`BEGIN IMMEDIATE … COMMIT/ROLLBACK`):
  una operación rechazada o interrumpida no deja rastro.
- **Consultas parametrizadas** (`?`): ningún dato del usuario se concatena al SQL.
- **Restricciones en la propia BD** (`CHECK saldo >= 0`, `UNIQUE numero`, claves foráneas)
  como segunda línea de defensa.
- **Número de cuenta**: consecutivo de 4 dígitos (`0001`, `0002`…), único por restricción
  `UNIQUE`. Se acepta buscar con `1` o `0001`.
- **Titular válido**: al menos dos palabras (nombre y apellido), solo letras/acentos,
  apóstrofo, punto o guion.
