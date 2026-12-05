# Arquitectura: cómo colaboran las clases

## Capas (cada una solo conoce a la de abajo)

```
┌──────────────────────────────────────────────┐
│ AplicacionBancaria      (interfaz.py, Tkinter)│  Presentación: formularios, botones,
│                                               │  tabla de historial, mensajes
└───────────────┬──────────────────────────────┘
                │ llama a (con texto crudo)
┌───────────────▼──────────────────────────────┐
│ ServicioBancario            (servicio.py)    │  Reglas: valida entradas, abre la
│  + dinero.py / validaciones.py               │  transacción, coordina las clases
└───────┬───────────────────────┬──────────────┘
        │ usa                   │ usa
┌───────▼─────────┐   ┌─────────▼────────────────┐
│ Cuenta,         │   │ RepositorioBancario      │  Acceso a datos: SQL parametrizado,
│ Movimiento      │   │ (repositorio.py, SQLite) │  transacciones
│ (modelos.py)    │   └──────────────────────────┘
│ Reglas del      │
│ dominio         │
└─────────────────┘
```

## Responsabilidades

| Clase | Responsabilidad | NO hace |
|---|---|---|
| `AplicacionBancaria` | Mostrar datos, leer campos, mostrar mensajes de éxito/error | Reglas bancarias, SQL |
| `ServicioBancario` | Casos de uso: `abrir_cuenta`, `buscar_cuenta`, `depositar`, `retirar`, `historial`; garantiza que saldo y movimiento se guarden juntos | Dibujar la interfaz, escribir SQL |
| `Cuenta` | Encapsula `depositar()` y `retirar()` y la regla de saldo suficiente | Saber de BD o ventanas |
| `Movimiento` | Registro inmutable de una operación (tipo, importe, saldo resultante, fecha) | — |
| `RepositorioBancario` | Crear cuenta, leer/actualizar saldo, insertar y listar movimientos, `transaccion()` | Decidir si un retiro es válido |
| `excepciones.py` | Errores con mensaje apto para el usuario | — |

## Flujo de un retiro (para explicar en la presentación)

1. El usuario escribe `350.00` y pulsa **Retirar** → `AplicacionBancaria._retirar()`.
2. Llama a `ServicioBancario.retirar("0001", "350.00")`.
3. El servicio convierte el texto a centavos con `importe_a_centavos` (si es inválido,
   lanza `ImporteInvalido` **antes de tocar la base de datos**).
4. Abre `repositorio.transaccion()` (`BEGIN IMMEDIATE`).
5. Lee la cuenta con `obtener_cuenta`; si no existe lanza `CuentaInexistente`.
6. Ejecuta `Cuenta.retirar()`: si el importe excede el saldo lanza `SaldoInsuficiente`
   sin modificar nada; si no, descuenta y devuelve un `Movimiento`.
7. Guarda el nuevo saldo (`actualizar_saldo`) y el movimiento (`insertar_movimiento`).
8. Al salir del bloque `with` se hace **COMMIT**. Si algo falló en cualquier punto,
   **ROLLBACK**: saldo e historial quedan exactamente como estaban.
9. La interfaz captura `ErrorBancario` y muestra el mensaje en rojo, o refresca saldo
   e historial desde la base de datos y muestra el mensaje de éxito.

## Modelo de datos

```
cuentas (id PK, numero UNIQUE, titular, saldo_centavos ≥ 0, creada_en)
   │ 1
   │
   │ N
movimientos (id PK, cuenta_id FK, tipo ∈ {DEPOSITO, RETIRO},
             importe_centavos > 0, saldo_resultante_centavos ≥ 0, fecha)
```
