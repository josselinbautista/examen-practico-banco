# Manual de Usuario — Sistema Bancario

## 1. Abrir una cuenta nueva
1. En el panel **Abrir cuenta**, ingresa el **Nombre del titular** (nombre y apellido, sin números ni caracteres especiales).
2. Haz clic en **Crear cuenta**.
3. El sistema asignará un número de cuenta único, establecerá el saldo inicial en **$0.00** y cargará la cuenta en pantalla.

## 2. Consultar una cuenta existente
1. En el panel **Consultar cuenta**, escribe el **Número de cuenta** (por ejemplo, `0001`).
2. Haz clic en **Buscar**.
3. Se mostrarán el nombre del titular, el saldo disponible actual y la tabla completa con su historial de movimientos.

## 3. Realizar un depósito
1. Con una cuenta activa en pantalla, escribe en el campo **Importe (MXN)** una cantidad mayor a cero con hasta dos decimales (por ejemplo, `1000.00`).
2. Haz clic en **Depositar**.
3. El saldo se actualizará al instante y se agregará el registro correspondiente en el historial.

## 4. Realizar un retiro
1. Con una cuenta consultada, escribe en **Importe (MXN)** el monto a retirar (debe ser mayor a cero y no superar el saldo disponible).
2. Haz clic en **Retirar**.
3. Si el saldo alcanza, se descontará el importe y quedará registrado en el historial; si no, aparecerá un mensaje de error y el saldo no cambiará.

## 5. Historial de movimientos y mensajes de estado
* **Historial de movimientos:** Muestra la fecha y hora, tipo de operación (`Depósito` o `Retiro`), importe y saldo resultante de cada transacción.
* **Última operación:** La barra inferior muestra en verde las operaciones confirmadas y en rojo los errores de validación.