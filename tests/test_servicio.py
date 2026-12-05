"""Pruebas del servicio bancario con una base SQLite real en archivo temporal."""
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime
from unittest import mock

from banco.excepciones import (CuentaInexistente, ErrorBaseDatos, ImporteInvalido,
                               SaldoInsuficiente, TitularInvalido)
from banco.repositorio import RepositorioBancario
from banco.servicio import ServicioBancario

FECHA = datetime(2026, 12, 2, 10, 15, 0)


class BaseServicio(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self._dir.name, "prueba.db")
        self.repo = RepositorioBancario(self.ruta)
        self.servicio = ServicioBancario(self.repo, reloj=lambda: FECHA)
        self.addCleanup(self._dir.cleanup)
        self.addCleanup(self._cerrar)

    def _cerrar(self):
        try:
            self.repo.cerrar()
        except sqlite3.Error:
            pass

    def saldo(self, numero="0001"):
        return self.servicio.buscar_cuenta(numero).saldo_centavos


class PruebasApertura(BaseServicio):
    def test_cuenta_nueva_inicia_en_cero(self):
        cuenta = self.servicio.abrir_cuenta("Ana López")
        self.assertEqual((cuenta.numero, cuenta.titular, cuenta.saldo_centavos),
                         ("0001", "Ana López", 0))

    def test_numeros_unicos_y_consecutivos(self):
        numeros = [self.servicio.abrir_cuenta(f"Cliente Numero{n}").numero
                   for n in "ABCDE"]
        self.assertEqual(numeros, ["0001", "0002", "0003", "0004", "0005"])
        self.assertEqual(len(set(numeros)), 5)

    def test_titular_incompleto_no_crea_cuenta(self):
        for texto in ["", "Ana", "123 456"]:
            with self.assertRaises(TitularInvalido):
                self.servicio.abrir_cuenta(texto)
        with self.assertRaises(CuentaInexistente):
            self.servicio.buscar_cuenta("1")

    def test_busqueda_por_numero(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.abrir_cuenta("Luis Pérez")
        for texto in ("2", "0002", " 0002 "):
            self.assertEqual(self.servicio.buscar_cuenta(texto).titular, "Luis Pérez")

    def test_busqueda_invalida(self):
        for texto in ["", "  ", "9999", "abc", "1; DROP TABLE cuentas"]:
            with self.subTest(texto=texto), self.assertRaises(CuentaInexistente):
                self.servicio.buscar_cuenta(texto)

    def test_inyeccion_sql_se_guarda_como_texto_o_se_rechaza(self):
        with self.assertRaises(TitularInvalido):
            self.servicio.abrir_cuenta("Ana'); DROP TABLE cuentas;--")
        self.servicio.abrir_cuenta("Ana López")  # la tabla sigue existiendo


class PruebasOperaciones(BaseServicio):
    def setUp(self):
        super().setUp()
        self.servicio.abrir_cuenta("Ana López")

    def test_deposito_y_retiro(self):
        self.servicio.depositar("0001", "1000.00")
        self.servicio.retirar("0001", "350.00")
        self.assertEqual(self.saldo(), 65000)

    def test_importes_invalidos_conservan_saldo_e_historial(self):
        self.servicio.depositar("0001", "100")
        for texto in ["", "abc", "-1", "0", "0.00", "1.234", "1e3"]:
            for operar in (self.servicio.depositar, self.servicio.retirar):
                with self.subTest(texto=texto), self.assertRaises(ImporteInvalido):
                    operar("0001", texto)
        self.assertEqual(self.saldo(), 10000)
        self.assertEqual(len(self.servicio.historial("0001")), 1)

    def test_saldo_insuficiente_conserva_saldo_e_historial(self):
        self.servicio.depositar("0001", "650")
        with self.assertRaises(SaldoInsuficiente) as ctx:
            self.servicio.retirar("0001", "700")
        self.assertIn("$650.00", str(ctx.exception))
        self.assertEqual(self.saldo(), 65000)
        self.assertEqual(len(self.servicio.historial("0001")), 1)

    def test_retiro_exacto_deja_saldo_en_cero(self):
        self.servicio.depositar("0001", "650.00")
        self.servicio.retirar("0001", "650.00")
        self.assertEqual(self.saldo(), 0)

    def test_retiro_con_saldo_cero_es_rechazado(self):
        with self.assertRaises(SaldoInsuficiente):
            self.servicio.retirar("0001", "0.01")

    def test_cuenta_inexistente(self):
        for operar in (self.servicio.depositar, self.servicio.retirar):
            with self.assertRaises(CuentaInexistente):
                operar("0099", "10")

    def test_centavos_exactos_sin_error_de_flotantes(self):
        for _ in range(10):
            self.servicio.depositar("0001", "0.10")
        self.assertEqual(self.saldo(), 100)  # exactamente $1.00

    def test_movimiento_registra_cuenta_tipo_importe_y_fecha(self):
        self.servicio.depositar("0001", "1000")
        self.servicio.retirar("0001", "350")
        d, r = self.servicio.historial("0001")
        self.assertEqual((d.tipo.value, d.importe_centavos, d.saldo_resultante_centavos),
                         ("DEPOSITO", 100000, 100000))
        self.assertEqual((r.tipo.value, r.importe_centavos, r.saldo_resultante_centavos),
                         ("RETIRO", 35000, 65000))
        self.assertEqual((d.cuenta_numero, d.fecha), ("0001", FECHA))

    def test_historial_separado_por_cuenta(self):
        self.servicio.abrir_cuenta("Luis Pérez")
        self.servicio.depositar("0001", "10")
        self.servicio.depositar("0002", "20")
        self.servicio.depositar("0002", "30")
        self.assertEqual(len(self.servicio.historial("0001")), 1)
        self.assertEqual(len(self.servicio.historial("0002")), 2)


class PruebasPersistenciaYAtomicidad(BaseServicio):
    def test_datos_sobreviven_al_reinicio(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.depositar("0001", "1000")
        self.servicio.retirar("0001", "350")
        self.repo.cerrar()

        repo2 = RepositorioBancario(self.ruta)  # "reinicio" de la aplicación
        self.addCleanup(repo2.cerrar)
        servicio2 = ServicioBancario(repo2)
        self.assertEqual(servicio2.buscar_cuenta("1").saldo_centavos, 65000)
        self.assertEqual([m.tipo.value for m in servicio2.historial("1")],
                         ["DEPOSITO", "RETIRO"])
        self.assertEqual(servicio2.abrir_cuenta("Luis Pérez").numero, "0002")

    def test_falla_al_guardar_movimiento_revierte_el_saldo(self):
        """Si insertar el movimiento falla, el saldo NO debe quedar cambiado."""
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.depositar("0001", "500")
        with mock.patch.object(
                self.repo, "insertar_movimiento",
                side_effect=ErrorBaseDatos("fallo simulado")):
            with self.assertRaises(ErrorBaseDatos):
                self.servicio.depositar("0001", "100")
        self.assertEqual(self.saldo(), 50000)
        self.assertEqual(len(self.servicio.historial("0001")), 1)

    def test_restricciones_de_la_base_protegen_los_datos(self):
        """Aunque el código fallara, la BD rechaza saldos negativos."""
        self.servicio.abrir_cuenta("Ana López")
        conexion = sqlite3.connect(self.ruta)
        self.addCleanup(conexion.close)
        with self.assertRaises(sqlite3.IntegrityError):
            conexion.execute("UPDATE cuentas SET saldo_centavos = -1")

    def test_inicializar_esquema_es_idempotente(self):
        self.servicio.abrir_cuenta("Ana López")
        self.repo.cerrar()
        repo2 = RepositorioBancario(self.ruta)
        self.addCleanup(repo2.cerrar)
        self.assertEqual(ServicioBancario(repo2).buscar_cuenta("1").titular, "Ana López")


if __name__ == "__main__":
    unittest.main()
