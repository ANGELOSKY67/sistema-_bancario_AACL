# Evidencia de pruebas de aceptación

Ejecutado el 04/12/2026 23:07 con `python pruebas/prueba_aceptacion.py` (base de datos SQLite nueva en archivo; el reinicio cierra y reabre la BD).

| # | Prueba | Resultado esperado | Resultado obtenido | Estado |
|---|--------|--------------------|--------------------|--------|
| 1 | Abrir cuenta 'Ana López' (inicia en $0.00) | cuenta 0001, saldo $0.00, 0 movimiento(s) | cuenta 0001, saldo $0.00, 0 movimiento(s) | ✅ Aprobada |
| 2 | Depositar $1,000.00 | saldo $1,000.00, 1 movimiento(s) | saldo $1,000.00, 1 movimiento(s) | ✅ Aprobada |
| 3 | Retirar $350.00 | saldo $650.00, 2 movimiento(s) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 4 | Retirar $700.00 (saldo insuficiente) conserva saldo e historial | rechazada (SaldoInsuficiente) | saldo $650.00, 2 movimiento(s) | rechazada (SaldoInsuficiente) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 5 | Depositar importe inválido 'abc' conserva saldo e historial | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 6 | Depositar importe inválido '-50' conserva saldo e historial | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 7 | Depositar importe inválido '0' conserva saldo e historial | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 8 | Depositar importe inválido '10.999' conserva saldo e historial | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 9 | Depositar importe inválido '' conserva saldo e historial | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | rechazada (ImporteInvalido) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 10 | Depositar en cuenta inexistente 0099 | rechazada (CuentaInexistente) | rechazada (CuentaInexistente) | ✅ Aprobada |
| 11 | Reiniciar la aplicación: persisten saldo y movimientos | saldo $650.00, 2 movimiento(s) | saldo $650.00, 2 movimiento(s) | ✅ Aprobada |
| 12 | Historial tras reiniciar (orden cronológico) | ['Depósito', 'Retiro'] | ['Depósito', 'Retiro'] | ✅ Aprobada |
| 13 | Retirar exactamente $650.00 deja el saldo en $0.00 | saldo $0.00, 3 movimiento(s) | saldo $0.00, 3 movimiento(s) | ✅ Aprobada |

**Resumen: 13 de 13 pruebas aprobadas.**

## Contenido final de la base de datos

```
-- cuentas (numero | titular | saldo_centavos)
0001 | Ana López | 0

-- movimientos (id | cuenta_id | tipo | importe_centavos | saldo_resultante_centavos | fecha)
1 | 1 | DEPOSITO | 100000 | 100000 | 2026-12-04 23:07:12
2 | 1 | RETIRO | 35000 | 65000 | 2026-12-04 23:07:12
3 | 1 | RETIRO | 65000 | 0 | 2026-12-04 23:07:12
```
