"""Interfaz gráfica Tkinter. Solo presentación: no contiene reglas bancarias.

La ventana pide datos al usuario, se los pasa al ServicioBancario y
muestra el resultado o el mensaje del error.
"""
import logging
import tkinter as tk
from tkinter import ttk

from .dinero import formatear_dinero
from .excepciones import ErrorBancario

LOG = logging.getLogger(__name__)

COLOR_FONDO = "#f5f7fb"
COLOR_TEXTO = "#1b2a41"
COLOR_PRIMARIO = "#22529a"
COLOR_EXITO = "#1f6b45"
COLOR_ERROR = "#b3261e"


class AplicacionBancaria:
    """Ventana principal: abrir cuenta, consultar, depositar, retirar, historial."""

    def __init__(self, raiz, servicio):
        self._raiz = raiz
        self._servicio = servicio
        self._numero_actual = None  # cuenta seleccionada actualmente

        self._var_titular = tk.StringVar()
        self._var_numero = tk.StringVar()
        self._var_importe = tk.StringVar()
        self._var_titular_cuenta = tk.StringVar(value="Titular: —")
        self._var_saldo = tk.StringVar(value="—")
        self._var_mensaje = tk.StringVar()

        raiz.title("Sistema bancario")
        raiz.minsize(780, 560)
        raiz.configure(background=COLOR_FONDO)
        self._configurar_estilos()
        self._construir_interfaz()
        self._actualizar_estado_operaciones()

    # ------------------------------------------------------------ construcción
    def _configurar_estilos(self):
        estilo = ttk.Style(self._raiz)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")
        estilo.configure("TFrame", background=COLOR_FONDO)
        estilo.configure("TLabelframe", background=COLOR_FONDO)
        estilo.configure("TLabelframe.Label", background=COLOR_FONDO,
                         foreground=COLOR_TEXTO, font=("TkDefaultFont", 12, "bold"))
        estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO)
        estilo.configure("Titulo.TLabel", font=("TkDefaultFont", 20, "bold"))
        estilo.configure("Saldo.TLabel", font=("TkDefaultFont", 20, "bold"))
        estilo.configure("Titular.TLabel", font=("TkDefaultFont", 11, "bold"))
        estilo.configure("Primario.TButton", background=COLOR_PRIMARIO,
                         foreground="white", font=("TkDefaultFont", 10, "bold"))
        estilo.map("Primario.TButton",
                   background=[("disabled", "#9db1d1"), ("active", "#1a4180")])
        estilo.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))

    def _construir_interfaz(self):
        marco = ttk.Frame(self._raiz, padding=16)
        marco.pack(fill="both", expand=True)
        marco.columnconfigure(0, weight=1)
        marco.columnconfigure(1, weight=1)
        marco.rowconfigure(2, weight=1)

        ttk.Label(marco, text="Operaciones bancarias",
                  style="Titulo.TLabel").grid(row=0, column=0, columnspan=2,
                                              sticky="w", pady=(0, 10))

        # --- Abrir cuenta
        abrir = ttk.LabelFrame(marco, text="Abrir cuenta", padding=10)
        abrir.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        abrir.columnconfigure(0, weight=1)
        ttk.Label(abrir, text="Nombre del titular").grid(row=0, column=0, sticky="w")
        entrada_titular = ttk.Entry(abrir, textvariable=self._var_titular)
        entrada_titular.grid(row=1, column=0, sticky="ew", pady=4)
        entrada_titular.bind("<Return>", lambda _e: self._crear_cuenta())
        ttk.Button(abrir, text="Crear cuenta", style="Primario.TButton",
                   command=self._crear_cuenta).grid(row=2, column=0,
                                                    sticky="w", pady=(4, 0))

        # --- Consultar cuenta
        consultar = ttk.LabelFrame(marco, text="Consultar cuenta", padding=10)
        consultar.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        consultar.columnconfigure(0, weight=1)
        ttk.Label(consultar, text="Número de cuenta").grid(row=0, column=0, sticky="w")
        entrada_numero = ttk.Entry(consultar, textvariable=self._var_numero)
        entrada_numero.grid(row=1, column=0, sticky="ew", pady=4)
        entrada_numero.bind("<Return>", lambda _e: self._buscar_cuenta())
        ttk.Button(consultar, text="Buscar",
                   command=self._buscar_cuenta).grid(row=1, column=1, padx=(8, 0))
        ttk.Label(consultar, textvariable=self._var_titular_cuenta,
                  style="Titular.TLabel").grid(row=2, column=0, columnspan=2,
                                               sticky="w", pady=(6, 0))

        # --- Saldo y operaciones
        operaciones = ttk.LabelFrame(marco, text="Saldo y operaciones", padding=10)
        operaciones.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Label(operaciones, text="Saldo disponible").grid(row=0, column=0, sticky="w")
        ttk.Label(operaciones, textvariable=self._var_saldo,
                  style="Saldo.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 40))
        ttk.Label(operaciones, text="Importe (MXN)").grid(row=0, column=1, sticky="w")
        entrada_importe = ttk.Entry(operaciones, textvariable=self._var_importe, width=22)
        entrada_importe.grid(row=1, column=1, sticky="w", padx=(0, 12))
        self._boton_depositar = ttk.Button(
            operaciones, text="Depositar", style="Primario.TButton",
            command=self._depositar)
        self._boton_depositar.grid(row=1, column=2, padx=(0, 8))
        self._boton_retirar = ttk.Button(
            operaciones, text="Retirar", command=self._retirar)
        self._boton_retirar.grid(row=1, column=3)

        # --- Historial
        historial = ttk.LabelFrame(marco, text="Historial de movimientos", padding=10)
        historial.grid(row=3, column=0, columnspan=2, sticky="nsew")
        marco.rowconfigure(3, weight=1)
        historial.columnconfigure(0, weight=1)
        historial.rowconfigure(0, weight=1)
        columnas = ("fecha", "operacion", "importe", "saldo")
        self._tabla = ttk.Treeview(historial, columns=columnas,
                                   show="headings", height=7)
        encabezados = {"fecha": "Fecha y hora", "operacion": "Operación",
                       "importe": "Importe (MXN)", "saldo": "Saldo (MXN)"}
        for columna in columnas:
            self._tabla.heading(columna, text=encabezados[columna])
            self._tabla.column(columna, anchor="w", width=150)
        barra = ttk.Scrollbar(historial, orient="vertical", command=self._tabla.yview)
        self._tabla.configure(yscrollcommand=barra.set)
        self._tabla.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")

        # --- Línea de mensajes
        self._etiqueta_mensaje = ttk.Label(marco, textvariable=self._var_mensaje)
        self._etiqueta_mensaje.grid(row=4, column=0, columnspan=2,
                                    sticky="w", pady=(8, 0))
        marco.rowconfigure(4, weight=0)

    # ---------------------------------------------------------------- acciones
    def _crear_cuenta(self):
        def accion():
            cuenta = self._servicio.abrir_cuenta(self._var_titular.get())
            self._var_titular.set("")
            self._seleccionar_cuenta(cuenta.numero)
            self._mostrar_exito(
                f"Cuenta {cuenta.numero} creada para {cuenta.titular} "
                f"con saldo {formatear_dinero(0)}.")
        self._ejecutar(accion)

    def _buscar_cuenta(self):
        def accion():
            cuenta = self._servicio.buscar_cuenta(self._var_numero.get())
            self._seleccionar_cuenta(cuenta.numero)
            self._mostrar_exito(f"Cuenta {cuenta.numero} encontrada.")
        self._ejecutar(accion)

    def _depositar(self):
        def accion():
            self._servicio.depositar(self._numero_actual, self._var_importe.get())
            self._var_importe.set("")
            self._refrescar()
            self._mostrar_exito("Última operación: depósito registrado correctamente.")
        self._ejecutar(accion)

    def _retirar(self):
        def accion():
            self._servicio.retirar(self._numero_actual, self._var_importe.get())
            self._var_importe.set("")
            self._refrescar()
            self._mostrar_exito("Última operación: retiro registrado correctamente.")
        self._ejecutar(accion)

    def _ejecutar(self, accion):
        """Ejecuta una acción y traduce cualquier error a un mensaje en pantalla."""
        try:
            accion()
        except ErrorBancario as error:
            self._mostrar_error(str(error))
        except Exception:  # error inesperado: se registra y no se cierra la app
            LOG.exception("Error inesperado en la interfaz")
            self._mostrar_error("Ocurrió un error inesperado. Revisa el registro.")

    # ----------------------------------------------------------------- estado
    def _seleccionar_cuenta(self, numero):
        self._numero_actual = numero
        self._var_numero.set(numero)
        self._refrescar()
        self._actualizar_estado_operaciones()

    def _refrescar(self):
        """Relee saldo e historial desde la base de datos (fuente de verdad)."""
        cuenta = self._servicio.buscar_cuenta(self._numero_actual)
        self._var_titular_cuenta.set(f"Titular: {cuenta.titular}")
        self._var_saldo.set(formatear_dinero(cuenta.saldo_centavos))
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)
        for mov in self._servicio.historial(cuenta.numero):
            self._tabla.insert("", "end", values=(
                mov.fecha.strftime("%d/%m/%Y %H:%M"),
                mov.tipo.etiqueta,
                formatear_dinero(mov.importe_centavos),
                formatear_dinero(mov.saldo_resultante_centavos),
            ))

    def _actualizar_estado_operaciones(self):
        """Habilita Depositar/Retirar solo si hay una cuenta seleccionada."""
        estado = "normal" if self._numero_actual else "disabled"
        self._boton_depositar.configure(state=estado)
        self._boton_retirar.configure(state=estado)

    def _mostrar_exito(self, texto):
        self._etiqueta_mensaje.configure(foreground=COLOR_EXITO)
        self._var_mensaje.set(texto)

    def _mostrar_error(self, texto):
        self._etiqueta_mensaje.configure(foreground=COLOR_ERROR)
        self._var_mensaje.set(f"Error: {texto}")
