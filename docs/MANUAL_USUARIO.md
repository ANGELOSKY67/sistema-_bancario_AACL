# Manual de usuario

Aplicación bancaria de práctica. Todos los datos son ficticios.

## 1. Iniciar

Ejecuta `python main.py`. Se abre la ventana **Sistema bancario** con cuatro zonas:

1. **Abrir cuenta** (arriba a la izquierda)
2. **Consultar cuenta** (arriba a la derecha)
3. **Saldo y operaciones** (centro)
4. **Historial de movimientos** (abajo) y, al pie, la línea de **mensajes**

Los botones **Depositar** y **Retirar** están desactivados hasta que haya una cuenta
seleccionada (recién creada o encontrada con *Buscar*).

## 2. Abrir una cuenta

1. Escribe el **nombre completo** del titular (nombre y apellido), por ejemplo `Ana López`.
2. Pulsa **Crear cuenta** (o Enter).
3. El sistema genera un **número único** (`0001`, `0002`…), inicia el saldo en **$0.00**,
   selecciona la cuenta y muestra: *"Cuenta 0001 creada para Ana López con saldo $0.00."*
   Anota el número: lo necesitarás para volver a consultarla.

El nombre debe tener al menos dos palabras formadas por letras (se permiten acentos,
apóstrofo, punto y guion) y máximo 80 caracteres.

## 3. Consultar una cuenta

1. Escribe el **número de cuenta** (`0001` o simplemente `1`).
2. Pulsa **Buscar** (o Enter).
3. Se muestran el **titular**, el **saldo disponible** y el **historial** de esa cuenta.

## 4. Depositar y retirar

1. Selecciona la cuenta (sección 2 o 3).
2. Escribe el **importe** en MXN.
3. Pulsa **Depositar** o **Retirar**.
4. El saldo y el historial se actualizan y aparece *"Última operación: … registrado correctamente."*

**Formato del importe**: números positivos con **hasta dos decimales**. Se aceptan
`1000`, `1000.5`, `1000.50`, `1,000.00` y `$350`. Un retiro por el saldo disponible
completo deja la cuenta en **$0.00**.

## 5. Historial

Cada operación válida se registra con **fecha y hora**, **operación** (Depósito/Retiro),
**importe** y **saldo resultante**, en orden cronológico (la más antigua arriba). El
historial y el saldo se conservan al cerrar y volver a abrir la aplicación.

## 6. Mensajes de error

Los errores aparecen en **rojo** en la línea inferior, empiezan con `Error:` y **no
modifican** el saldo ni el historial.

| Mensaje | Qué pasó | Qué hacer |
|---|---|---|
| Escribe el nombre del titular. | Campo de nombre vacío | Escribe el nombre |
| Nombre incompleto: escribe nombre y apellido. | Una sola palabra | Agrega el apellido |
| El nombre solo puede contener letras… | Números o símbolos en el nombre | Corrige el nombre |
| Escribe un número de cuenta. | Búsqueda con el campo vacío | Escribe el número |
| Número de cuenta inválido: usa solo dígitos | Letras o símbolos en el número | Usa solo dígitos |
| La cuenta 0042 no existe. | No hay cuenta con ese número | Verifica el número |
| Escribe un importe. | Importe vacío | Escribe un importe |
| Importe inválido: usa solo números positivos con hasta dos decimales | Letras, negativos, 3+ decimales, etc. | Corrige el importe |
| El importe debe ser mayor que $0.00. | Importe en cero | Escribe un importe mayor |
| El importe excede el máximo permitido ($999,999,999.99). | Importe demasiado grande | Reduce el importe |
| Saldo insuficiente: disponible $650.00, solicitado $700.00. | Retiro mayor al saldo | Retira un importe ≤ saldo |
| No se pudo acceder a la base de datos… | Falla al leer/escribir el archivo | Cierra y reabre; revisa permisos de `datos/` |

## 7. Ejemplo guiado (pruebas mínimas)

1. Abre una cuenta para `Ana López` → saldo **$0.00**.
2. Deposita `1000.00` y retira `350.00` → saldo **$650.00**.
3. Intenta retirar `700.00` → error de saldo insuficiente; el saldo sigue en $650.00.
4. Intenta depositar `abc` → error de importe inválido; el saldo sigue en $650.00.
5. Cierra la aplicación y ábrela de nuevo; escribe `1` y pulsa **Buscar** → sigue en $650.00 con 2 movimientos.
6. Retira `650.00` → saldo **$0.00**.
