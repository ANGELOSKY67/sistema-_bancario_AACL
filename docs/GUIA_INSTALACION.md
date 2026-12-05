# Guía de instalación y ejecución desde cero

## 1. Requisitos

- **Python 3.8 o superior** con **Tkinter** (incluido en el instalador oficial de Windows y macOS).
- SQLite viene incluido con Python (módulo `sqlite3`). No hay que instalar paquetes con `pip`.

Verifica tu instalación:

```bash
python --version          # Windows también: py --version
python -c "import tkinter, sqlite3; print('Tkinter y SQLite disponibles')"
```

Si el segundo comando falla con `No module named 'tkinter'`:

| Sistema | Solución |
|---|---|
| Windows | Reinstala Python desde python.org y deja marcada la opción **tcl/tk and IDLE** |
| Ubuntu / Debian | `sudo apt install python3-tk` |
| Fedora | `sudo dnf install python3-tkinter` |
| macOS | Usa el instalador de python.org (el Python de Homebrew requiere `brew install python-tk`) |

## 2. Obtener el proyecto

```bash
git clone <URL-DEL-REPOSITORIO>
cd sistema_bancario
```

(O descomprime el `.zip` y abre una terminal dentro de la carpeta `sistema_bancario`.)

## 3. Inicializar la base de datos (opcional)

La aplicación crea `datos/banco.db` y sus tablas automáticamente al abrir. Si quieres
crearla de forma explícita:

```bash
python inicializar_bd.py
```

El esquema está en `banco/schema.sql` (tablas `cuentas` y `movimientos`). Es idempotente:
ejecutarlo de nuevo **no borra** datos existentes.

## 4. Ejecutar la aplicación

```bash
python main.py
```

Para usar otra base de datos (por ejemplo, para pruebas): `python main.py --db prueba.db`.

Para **empezar de cero**, cierra la aplicación y borra `datos/banco.db`.

## 5. Ejecutar las pruebas

```bash
python -m unittest discover -s tests -t . -v
python pruebas/prueba_aceptacion.py
```

La segunda genera `evidencia/resultado_pruebas.md` con los resultados esperados y obtenidos.
Ambas usan bases de datos temporales y **no** tocan `datos/banco.db`.

## 6. Publicar el repositorio para la evaluación

```bash
git init
git add .
git commit -m "Sistema bancario: Tkinter + SQLite"
git branch -M main
git remote add origin <URL-DEL-REPOSITORIO>
git push -u origin main
```

Comprueba que el repositorio sea **accesible para el evaluador** (público o con permisos
concedidos) y pega el enlace en la asignación de Teams.

## 7. Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `No se encontró Tkinter` | Falta el paquete de Tkinter: ver tabla de la sección 1 |
| `Error: No se pudo abrir ni inicializar la base de datos` | La carpeta `datos/` no tiene permisos de escritura, o el archivo está dañado: bórralo para empezar de cero |
| La ventana no abre en Linux por SSH | No hay entorno gráfico; ejecuta en un equipo con escritorio |
