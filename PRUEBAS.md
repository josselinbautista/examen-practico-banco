# Registro de Pruebas — Sistema Bancario

## Resumen de ejecución
* **Aplicación probada:** Sistema Bancario en Python (`banco.py` con Tkinter y SQLite)
* **Base de datos:** `banco.db` inicializada automáticamente al ejecutar el sistema
* **Cuenta utilizada:** `0001` (Titular: Brian Gutierrez)
* **Casos ejecutados:** 7 casos (alta de cuenta, depósito válido, retiro válido, validación de importe inválido, validación de saldo insuficiente, persistencia tras reinicio y retiro exacto a `$0.00`)

---

## Caso de prueba CP-01: Crear cuenta nueva
* **Módulo / capas:** Alta de cuenta (`BancoApp` -> `BancoServicio` -> `BancoRepositorio`)
* **Precondición:** La aplicación está abierta y `banco.db` está inicializada.
* **Datos de entrada:** Titular registrado para la cuenta `0001`.
* **Resultado esperado:** Se crea la cuenta con saldo inicial `$0.00`, aparece la confirmación en pantalla y se guarda en `banco.db`.
* **Resultado obtenido:** Cumplió con lo esperado; se creó la cuenta `0001` con saldo inicial `$0.00`.
* **Evidencia:**

![Evidencia CP-01: Crear cuenta](evidencias/cp-01-crear-cuenta.png)

## Caso de prueba CP-02: Realizar depósito válido
* **Módulo / capas:** Depósito (`BancoApp` -> `BancoServicio` -> `BancoRepositorio`)
* **Precondición:** Cuenta `0001` activa con saldo `$0.00`.
* **Datos de entrada:** Importe: `1000.00`.
* **Resultado esperado:** El saldo aumenta a `$1,000.00` y se registra el movimiento de `Depósito` en el historial.
* **Resultado obtenido:** Cumplió con lo esperado; el saldo quedó en `$1,000.00` y se reflejó en el historial.
* **Evidencia:**

![Evidencia CP-02: Depósito válido](evidencias/cp-02-deposito-valido.png)

## Caso de prueba CP-03: Realizar retiro válido
* **Módulo / capas:** Retiro (`BancoApp` -> `BancoServicio` -> `BancoRepositorio`)
* **Precondición:** Cuenta `0001` activa con saldo disponible de `$1,000.00`.
* **Datos de entrada:** Importe: `350.00`.
* **Resultado esperado:** El saldo baja a `$650.00` y se agrega el movimiento de `Retiro` por `$350.00` en el historial.
* **Resultado obtenido:** Cumplió con lo esperado; el saldo quedó en `$650.00` y se guardó el retiro.
* **Evidencia:**

![Evidencia CP-03: Retiro válido](evidencias/cp-03-retiro-valido.png)

## Caso de prueba CP-04: Rechazar depósito con importe negativo / no válido
* **Módulo / capas:** Validación de depósito (`BancoServicio` / `BancoApp`)
* **Precondición:** Cuenta `0001` activa con saldo disponible de `$650.00`.
* **Datos de entrada:** Importe: `-60`.
* **Resultado esperado:** El sistema rechaza la operación con mensaje de error, no agrega movimientos y conserva el saldo en `$650.00`.
* **Resultado obtenido:** Cumplió con lo esperado; mostró *"El importe debe ser mayor que $0.00."* y mantuvo el saldo en `$650.00`.
* **Evidencia:**

![Evidencia CP-04: Error por importe inválido](evidencias/cp-04-error-monto-invalido.png)

## Caso de prueba CP-05: Rechazar retiro por saldo insuficiente
* **Módulo / capas:** Validación de retiro (`BancoServicio` / `BancoApp`)
* **Precondición:** Cuenta `0001` activa con saldo disponible de `$650.00`.
* **Datos de entrada:** Importe: `700`.
* **Resultado esperado:** El sistema rechaza el retiro, no registra movimiento y mantiene el saldo en `$650.00`.
* **Resultado obtenido:** Cumplió con lo esperado; mostró *"Saldo insuficiente para realizar el retiro."* y conservó el saldo de `$650.00`.
* **Evidencia:**

![Evidencia CP-05: Error por saldo insuficiente](evidencias/cp-05-error-saldo-insuficiente.png)

## Caso de prueba CP-06: Verificar persistencia tras reiniciar la aplicación
* **Módulo / capas:** Persistencia y consulta (`BancoApp` -> `BancoServicio` -> `BancoRepositorio` / `banco.db`)
* **Precondición:** Existen movimientos previos en la cuenta `0001` con saldo de `$650.00`.
* **Datos de entrada:** Cerrar la aplicación, volver a ejecutarla y consultar la cuenta `0001`.
* **Resultado esperado:** Se conservan tanto el saldo de `$650.00` como el historial de movimientos almacenado en `banco.db`.
* **Resultado obtenido:** Cumplió con lo esperado; tras reiniciar y consultar la cuenta `0001`, se mantuvieron el saldo y el historial.
* **Evidencia:**

![Evidencia CP-06: Persistencia tras reinicio](evidencias/cp-06-persistencia-reinicio.png)

## Caso de prueba CP-07: Retirar el saldo exacto restante ($650.00)
* **Módulo / capas:** Retiro total (`BancoApp` -> `BancoServicio` -> `BancoRepositorio`)
* **Precondición:** Cuenta `0001` activa con saldo disponible exacto de `$650.00`.
* **Datos de entrada:** Importe: `650.00`.
* **Resultado esperado:** El sistema aprueba el retiro, el saldo queda en `$0.00` y se registra el movimiento de retiro en el historial.
* **Resultado obtenido:** Cumplió con lo esperado; el saldo quedó en `$0.00` y el movimiento quedó asentado en el historial.
* **Evidencia:**

![Evidencia CP-07: Retiro exacto a $0.00](evidencias/cp-07-retiro-exacto-cero.png)