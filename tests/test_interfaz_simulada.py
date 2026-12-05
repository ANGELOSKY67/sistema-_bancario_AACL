"""Prueba del flujo de la interfaz con un Tkinter SIMULADO (sin ventana real).

Sirve para comprobar, incluso en equipos sin pantalla, que los botones
llaman correctamente al servicio, actualizan saldo/historial y muestran
los mensajes. No sustituye la prueba manual con la ventana real.
"""
import importlib
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

from banco.repositorio import RepositorioBancario
from banco.servicio import ServicioBancario


class Variable:
    def __init__(self, value=""):
        self._v = value

    def get(self):
        return self._v

    def set(self, value):
        self._v = value


class Widget:
    def __init__(self, *args, **kwargs):
        self.opts = dict(kwargs)

    def configure(self, **kwargs):
        self.opts.update(kwargs)

    def __getattr__(self, nombre):  # grid, pack, bind, columnconfigure, ...
        return lambda *a, **k: None


class Tabla(Widget):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.filas = []

    def insert(self, _padre, _pos, values=()):
        self.filas.append(tuple(values))
        return str(len(self.filas))

    def get_children(self):
        return [str(i) for i in range(len(self.filas))]

    def delete(self, *_ids):
        self.filas.clear()


class Estilo(Widget):
    def theme_names(self):
        return ("clam",)

    def configure(self, *_args, **_kwargs):  # ttk.Style.configure(estilo, **opciones)
        pass


def tk_simulado():
    tk = types.ModuleType("tkinter")
    tk.StringVar = Variable
    tk.Tk = Widget
    ttk = types.ModuleType("tkinter.ttk")
    for nombre in ("Frame", "Label", "LabelFrame", "Entry", "Button", "Scrollbar"):
        setattr(ttk, nombre, Widget)
    ttk.Treeview = Tabla
    ttk.Style = Estilo
    tk.ttk = ttk
    return tk, ttk


class PruebasInterfazSimulada(unittest.TestCase):
    def setUp(self):
        tk, ttk = tk_simulado()
        patcher = mock.patch.dict(sys.modules, {"tkinter": tk, "tkinter.ttk": ttk})
        patcher.start()
        self.addCleanup(patcher.stop)
        sys.modules.pop("banco.interfaz", None)
        self.addCleanup(sys.modules.pop, "banco.interfaz", None)
        modulo = importlib.import_module("banco.interfaz")

        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.repo = RepositorioBancario(os.path.join(self._dir.name, "ui.db"))
        self.addCleanup(self.repo.cerrar)
        self.app = modulo.AplicacionBancaria(Widget(), ServicioBancario(self.repo))

    def mensaje(self):
        return self.app._var_mensaje.get()

    def test_botones_deshabilitados_sin_cuenta(self):
        self.assertEqual(self.app._boton_depositar.opts["state"], "disabled")
        self.assertEqual(self.app._boton_retirar.opts["state"], "disabled")

    def test_flujo_completo(self):
        app = self.app
        app._var_titular.set("Ana López")
        app._crear_cuenta()
        self.assertIn("Cuenta 0001 creada", self.mensaje())
        self.assertEqual(app._var_saldo.get(), "$0.00")
        self.assertEqual(app._var_titular_cuenta.get(), "Titular: Ana López")
        self.assertEqual(app._boton_depositar.opts["state"], "normal")

        app._var_importe.set("1000.00")
        app._depositar()
        app._var_importe.set("350.00")
        app._retirar()
        self.assertEqual(app._var_saldo.get(), "$650.00")
        self.assertEqual([f[1:] for f in app._tabla.filas],
                         [("Depósito", "$1,000.00", "$1,000.00"),
                          ("Retiro", "$350.00", "$650.00")])
        self.assertEqual(self.mensaje(),
                         "Última operación: retiro registrado correctamente.")

    def test_errores_se_muestran_y_conservan_datos(self):
        app = self.app
        app._var_titular.set("Ana López")
        app._crear_cuenta()
        app._var_importe.set("100")
        app._depositar()

        app._var_importe.set("700")
        app._retirar()
        self.assertTrue(self.mensaje().startswith("Error: Saldo insuficiente"))
        app._var_importe.set("abc")
        app._depositar()
        self.assertTrue(self.mensaje().startswith("Error: Importe inválido"))
        self.assertEqual(app._var_saldo.get(), "$100.00")
        self.assertEqual(len(app._tabla.filas), 1)

    def test_titular_incompleto_y_cuenta_inexistente(self):
        app = self.app
        app._var_titular.set("Ana")
        app._crear_cuenta()
        self.assertIn("Nombre incompleto", self.mensaje())
        app._var_numero.set("0042")
        app._buscar_cuenta()
        self.assertIn("no existe", self.mensaje())
        self.assertEqual(app._boton_retirar.opts["state"], "disabled")

    def test_buscar_cuenta_existente(self):
        app = self.app
        app._var_titular.set("Ana López")
        app._crear_cuenta()
        app._var_numero.set("1")
        app._buscar_cuenta()
        self.assertEqual(self.mensaje(), "Cuenta 0001 encontrada.")

    def test_error_inesperado_no_cierra_la_app(self):
        app = self.app
        with mock.patch.object(app._servicio, "abrir_cuenta",
                               side_effect=RuntimeError("boom")):
            with self.assertLogs("banco.interfaz", level="ERROR"):
                app._crear_cuenta()
        self.assertIn("error inesperado", self.mensaje())


if __name__ == "__main__":
    unittest.main()
