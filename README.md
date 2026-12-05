# Sistema Bancario — Examen Práctico

Aplicación de escritorio en Python con interfaz gráfica en Tkinter y base de datos SQLite, estructurada en tres capas (`BancoRepositorio`, `BancoServicio` y `BancoApp`).

## Requisitos previos
* **Python 3.10 o superior** (incluye `tkinter` y `sqlite3` en la biblioteca estándar).
* No requiere instalar dependencias externas con `pip`.

## Estructura del proyecto
* `banco.py`: Código fuente principal con la capa de datos, lógica de negocio e interfaz gráfica.
* `banco.db`: Base de datos SQLite (se crea e inicializa automáticamente al ejecutar el sistema por primera vez).
* `MANUAL_USUARIO.md`: Instrucciones de uso de las operaciones bancarias.
* `PRUEBAS.md`: Registro de casos de prueba ejecutados y evidencias.

## Instalación y ejecución desde cero
1. Descarga el proyecto:
   ```bash
   git clone https://github.com/josselinbautista/examen-practico-banco.git
   
2. Entra a la carpeta del proyecto desde una terminal o abre el proyecto en tu editor (como PyCharm):
   ```bash
   cd examen-practico-banco

3. Ejecuta la aplicación:
      ```bash
   python banco.py
   ```