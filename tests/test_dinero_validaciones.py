"""Pruebas de conversión de importes y validación de titular."""
import unittest

from banco.dinero import formatear_dinero, importe_a_centavos
from banco.excepciones import ImporteInvalido, TitularInvalido
from banco.validaciones import validar_titular


class PruebasImporte(unittest.TestCase):
    def test_importes_validos(self):
        casos = {"1000": 100000, "1000.5": 100050, "1000.50": 100050,
                 "1,000.00": 100000, "$350": 35000, "0.01": 1, " 650.00 ": 65000}
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(importe_a_centavos(texto), esperado)

    def test_importes_invalidos(self):
        casos = ["", "   ", "abc", "-5", "+5", "0", "0.00", "10.999", "1e3",
                 "1.2.3", "1,00", "12 34", "NaN", "inf", "١٢٣", "1000.", ".50",
                 "1000000000.00"]
        for texto in casos:
            with self.subTest(texto=texto):
                with self.assertRaises(ImporteInvalido):
                    importe_a_centavos(texto)

    def test_none_es_invalido(self):
        with self.assertRaises(ImporteInvalido):
            importe_a_centavos(None)

    def test_formato(self):
        self.assertEqual(formatear_dinero(0), "$0.00")
        self.assertEqual(formatear_dinero(65000), "$650.00")
        self.assertEqual(formatear_dinero(100000), "$1,000.00")
        self.assertEqual(formatear_dinero(5), "$0.05")


class PruebasTitular(unittest.TestCase):
    def test_titulares_validos(self):
        for texto, esperado in {"Ana López": "Ana López",
                                "  José   Luis  Pérez ": "José Luis Pérez",
                                "María de la Cruz": "María de la Cruz",
                                "Ana-Sofía O'Brien": "Ana-Sofía O'Brien"}.items():
            with self.subTest(texto=texto):
                self.assertEqual(validar_titular(texto), esperado)

    def test_titulares_invalidos(self):
        for texto in ["", "   ", None, "Ana", "A B", "Ana 123", "Ana López!",
                      "'; DROP TABLE cuentas;--", "Ana " + "L" * 90]:
            with self.subTest(texto=texto):
                with self.assertRaises(TitularInvalido):
                    validar_titular(texto)


if __name__ == "__main__":
    unittest.main()
