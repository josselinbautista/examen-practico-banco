import datetime
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk


class BancoRepositorio:
    """acceso a datos responsable de la conexión y persistencia en SQLite."""
    def __init__(self, nombre_bd="banco.db"):
        self.nombre_bd = nombre_bd
        self.crear_tablas()

    def conectar(self):
        conexion = sqlite3.connect(self.nombre_bd)
        conexion.execute("PRAGMA foreign_keys = ON")
        return conexion

    def crear_tablas(self):
        conexion = self.conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cuentas (
                numero_cuenta TEXT PRIMARY KEY,
                titular TEXT NOT NULL,
                saldo REAL NOT NULL CHECK (saldo >= 0)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_cuenta TEXT NOT NULL,
                tipo_operacion TEXT NOT NULL CHECK (tipo_operacion IN ('Depósito', 'Retiro')),
                importe REAL NOT NULL CHECK (importe > 0),
                saldo_resultante REAL NOT NULL CHECK (saldo_resultante >= 0),
                fecha TEXT NOT NULL,
                FOREIGN KEY (numero_cuenta) REFERENCES cuentas(numero_cuenta)
            )
        """)

        conexion.commit()
        conexion.close()

    def generar_numero_cuenta(self):
        conexion = self.conectar()
        cursor = conexion.cursor()
        cursor.execute("SELECT numero_cuenta FROM cuentas")
        filas = cursor.fetchall()
        conexion.close()

        mayor = 0
        for fila in filas:
            numero = fila[0]
            if numero.isdigit():
                if int(numero) > mayor:
                    mayor = int(numero)

        return f"{mayor + 1:04d}"

    def crear_cuenta(self, titular):
        conexion = self.conectar()
        cursor = conexion.cursor()
        try:
            cursor.execute("BEGIN IMMEDIATE")
            numero = self.generar_numero_cuenta()
            cursor.execute(
                "INSERT INTO cuentas (numero_cuenta, titular, saldo) VALUES (?, ?, ?)",
                (numero, titular, 0.0)
            )
            conexion.commit()
            return (numero, titular, 0.0)
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def buscar_cuenta(self, numero_cuenta):
        conexion = self.conectar()
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT numero_cuenta, titular, saldo FROM cuentas WHERE numero_cuenta = ?",
            (numero_cuenta,)
        )
        cuenta = cursor.fetchone()
        conexion.close()
        return cuenta

    def registrar_operacion(self, numero_cuenta, tipo_operacion, importe):
        fecha_actual = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        conexion = self.conectar()
        cursor = conexion.cursor()

        try:
            cursor.execute("BEGIN IMMEDIATE")

            cursor.execute(
                "SELECT numero_cuenta, titular, saldo FROM cuentas WHERE numero_cuenta = ?",
                (numero_cuenta,)
            )
            cuenta = cursor.fetchone()

            if not cuenta:
                raise ValueError("La cuenta no existe.")

            saldo_actual = round(float(cuenta[2]), 2)

            if tipo_operacion == "Depósito":
                nuevo_saldo = round(saldo_actual + importe, 2)
            elif tipo_operacion == "Retiro":
                if importe > saldo_actual:
                    raise ValueError("Saldo insuficiente para realizar el retiro.")
                nuevo_saldo = round(saldo_actual - importe, 2)
            else:
                raise ValueError("Operación no válida.")

            cursor.execute(
                "UPDATE cuentas SET saldo = ? WHERE numero_cuenta = ?",
                (nuevo_saldo, numero_cuenta)
            )

            cursor.execute(
                """
                INSERT INTO movimientos (
                    numero_cuenta, tipo_operacion, importe, saldo_resultante, fecha
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (numero_cuenta, tipo_operacion, importe, nuevo_saldo, fecha_actual)
            )

            conexion.commit()
            return (cuenta[0], cuenta[1], nuevo_saldo)
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def obtener_movimientos(self, numero_cuenta):
        conexion = self.conectar()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT fecha, tipo_operacion, importe, saldo_resultante
            FROM movimientos
            WHERE numero_cuenta = ?
            ORDER BY id ASC
            """,
            (numero_cuenta,)
        )
        registros = cursor.fetchall()
        conexion.close()

        lista_formateada = []
        for reg in registros:
            lista_formateada.append((
                reg[0],
                reg[1],
                f"${float(reg[2]):,.2f}",
                f"${float(reg[3]):,.2f}"
            ))
        return lista_formateada


class BancoServicio:
    """reglas de negocio que valida datos y coordina las operaciones bancarias."""
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def validar_titular(self, nombre):
        limpio = " ".join(nombre.strip().split())
        if limpio == "":
            raise ValueError("Ingrese el nombre del titular.")
        if len(limpio.split(" ")) < 2:
            raise ValueError("El nombre del titular debe estar completo.")
        return limpio

    def validar_importe(self, texto_importe):
        limpio = texto_importe.strip().replace(",", ".")
        if limpio == "":
            raise ValueError("Ingrese un importe.")

        try:
            valor = float(limpio)
        except ValueError:
            raise ValueError("El importe debe ser un número válido.")

        if valor <= 0:
            raise ValueError("El importe debe ser mayor que $0.00.")

        # Verifica hasta dos decimales
        if "." in limpio:
            parte_decimal = limpio.split(".")[1]
            if len(parte_decimal) > 2:
                raise ValueError("El importe solo puede tener hasta dos decimales.")

        return round(valor, 2)

    def abrir_cuenta(self, titular):
        titular_valido = self.validar_titular(titular)
        return self.repositorio.crear_cuenta(titular_valido)

    def consultar_cuenta(self, numero_cuenta):
        numero = numero_cuenta.strip()
        if numero == "":
            raise ValueError("Ingrese un número de cuenta.")

        cuenta = self.repositorio.buscar_cuenta(numero)
        if not cuenta:
            raise ValueError("La cuenta no existe.")

        return (cuenta[0], cuenta[1], round(float(cuenta[2]), 2))

    def depositar(self, numero_cuenta, texto_importe):
        cuenta = self.consultar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)
        return self.repositorio.registrar_operacion(cuenta[0], "Depósito", importe)

    def retirar(self, numero_cuenta, texto_importe):
        cuenta = self.consultar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)
        if importe > cuenta[2]:
            raise ValueError("Saldo insuficiente para realizar el retiro.")
        return self.repositorio.registrar_operacion(cuenta[0], "Retiro", importe)

    def historial(self, numero_cuenta):
        cuenta = self.consultar_cuenta(numero_cuenta)
        return self.repositorio.obtener_movimientos(cuenta[0])


class BancoApp:
    """interfaz gráfica en Tkinter conectada a BancoServicio."""
    def __init__(self, ventana, servicio):
        self.ventana = ventana
        self.servicio = servicio
        self.ventana.title("Sistema bancario")
        self.ventana.geometry("920x580")
        self.ventana.config(bg="#EEF2F6")

        tk.Label(
            self.ventana,
            text="Operaciones bancarias",
            font=("Arial", 22, "bold"),
            bg="#EEF2F6",
            fg="#1E293B"
        ).pack(anchor="w", padx=20, pady=(16, 10))

        frame_superior = tk.Frame(self.ventana, bg="#EEF2F6")
        frame_superior.pack(pady=5, padx=20, fill="x")

        frame_abrir = tk.LabelFrame(
            frame_superior,
            text="Abrir cuenta",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 11, "bold"),
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            padx=14,
            pady=12
        )
        frame_abrir.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(
            frame_abrir,
            text="Nombre del titular",
            bg="#FFFFFF",
            fg="#475569",
            font=("Arial", 10)
        ).pack(anchor="w")

        self.txt_titular = tk.Entry(
            frame_abrir,
            width=30,
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#1E293B",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.txt_titular.pack(fill="x", pady=(4, 10), ipady=4)

        tk.Button(
            frame_abrir,
            text="Crear cuenta",
            bg="#1D5FA7",
            fg="white",
            activebackground="#154880",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            command=self.crear_cuenta
        ).pack(anchor="w")

        frame_consultar = tk.LabelFrame(
            frame_superior,
            text="Consultar cuenta",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 11, "bold"),
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            padx=14,
            pady=12
        )
        frame_consultar.pack(side="left", fill="both", expand=True, padx=(8, 0))

        tk.Label(
            frame_consultar,
            text="Número de cuenta",
            bg="#FFFFFF",
            fg="#475569",
            font=("Arial", 10)
        ).pack(anchor="w")

        fila_buscar = tk.Frame(frame_consultar, bg="#FFFFFF")
        fila_buscar.pack(fill="x", pady=(4, 8))

        self.txt_num_cuenta = tk.Entry(
            fila_buscar,
            width=20,
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#1E293B",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.txt_num_cuenta.pack(side="left", padx=(0, 8), ipady=4)

        tk.Button(
            fila_buscar,
            text="Buscar",
            bg="#F8FAFC",
            fg="#1E293B",
            activebackground="#E2E8F0",
            activeforeground="#1E293B",
            font=("Arial", 10, "bold"),
            relief="solid",
            bd=1,
            padx=12,
            pady=5,
            command=self.buscar_cuenta
        ).pack(side="left")

        self.lbl_titular = tk.Label(
            frame_consultar,
            text="Titular: —",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 11, "bold")
        )
        self.lbl_titular.pack(anchor="w", pady=(2, 0))

        # Sección media: Saldo e importe
        frame_operaciones = tk.LabelFrame(
            self.ventana,
            text="",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 10),
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            padx=14,
            pady=12
        )
        frame_operaciones.pack(pady=10, padx=20, fill="x")

        tk.Label(
            frame_operaciones,
            text="Saldo disponible",
            bg="#FFFFFF",
            fg="#475569",
            font=("Arial", 10)
        ).grid(row=0, column=0, padx=(0, 24), sticky="w")

        self.lbl_saldo = tk.Label(
            frame_operaciones,
            text="$0.00",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 18, "bold")
        )
        self.lbl_saldo.grid(row=1, column=0, padx=(0, 24), sticky="w")

        tk.Label(
            frame_operaciones,
            text="Importe (MXN)",
            bg="#FFFFFF",
            fg="#475569",
            font=("Arial", 10)
        ).grid(row=0, column=1, padx=6, sticky="w")

        self.txt_importe = tk.Entry(
            frame_operaciones,
            width=18,
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#1E293B",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.txt_importe.grid(row=1, column=1, padx=6, ipady=4)

        tk.Button(
            frame_operaciones,
            text="Depositar",
            width=11,
            bg="#1D5FA7",
            fg="white",
            activebackground="#154880",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=6,
            command=self.depositar
        ).grid(row=1, column=2, padx=6)

        tk.Button(
            frame_operaciones,
            text="Retirar",
            width=11,
            bg="#F8FAFC",
            fg="#1E293B",
            activebackground="#E2E8F0",
            activeforeground="#1E293B",
            font=("Arial", 10, "bold"),
            relief="solid",
            bd=1,
            pady=6,
            command=self.retirar
        ).grid(row=1, column=3, padx=6)

        frame_tabla = tk.LabelFrame(
            self.ventana,
            text="Historial de movimientos",
            bg="#FFFFFF",
            fg="#1E293B",
            font=("Arial", 11, "bold"),
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            padx=12,
            pady=10
        )
        frame_tabla.pack(pady=4, padx=20, fill="both", expand=True)

        estilo = ttk.Style(self.ventana)
        estilo.theme_use("clam")
        estilo.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Arial", 10, "bold")
        )
        estilo.configure(
            "Treeview",
            background="#FFFFFF",
            foreground="#1E293B",
            rowheight=26,
            font=("Arial", 10)
        )

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=("fecha", "operacion", "importe", "saldo"),
            show="headings"
        )
        self.tabla.heading("fecha", text="Fecha y hora")
        self.tabla.heading("operacion", text="Operación")
        self.tabla.heading("importe", text="Importe (MXN)")
        self.tabla.heading("saldo", text="Saldo (MXN)")

        self.tabla.column("fecha", width=180)
        self.tabla.column("operacion", width=140)
        self.tabla.column("importe", width=140, anchor="e")
        self.tabla.column("saldo", width=140, anchor="e")
        self.tabla.pack(fill="both", expand=True)

        self.lbl_estado = tk.Label(
            self.ventana,
            text="Última operación: listo para iniciar.",
            bg="#EEF2F6",
            fg="#2E7D32",
            font=("Arial", 10)
        )
        self.lbl_estado.pack(anchor="w", padx=22, pady=(6, 12))

    def actualizar_estado(self, mensaje, error=False):
        self.lbl_estado.config(
            text=f"Última operación: {mensaje}",
            fg="#C00000" if error else "#2E7D32"
        )

    def mostrar_cuenta(self, cuenta):
        numero, titular, saldo = cuenta
        self.txt_num_cuenta.delete(0, tk.END)
        self.txt_num_cuenta.insert(0, numero)
        self.lbl_titular.config(text=f"Titular: {titular}")
        self.lbl_saldo.config(text=f"${saldo:,.2f}")

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for mov in self.servicio.historial(numero):
            self.tabla.insert("", tk.END, values=mov)

    def crear_cuenta(self):
        try:
            cuenta = self.servicio.abrir_cuenta(self.txt_titular.get())
            self.txt_titular.delete(0, tk.END)
            self.mostrar_cuenta(cuenta)
            self.actualizar_estado(f"cuenta {cuenta[0]} creada con saldo $0.00.")
            messagebox.showinfo(
                "Cuenta creada",
                f"Número de cuenta: {cuenta[0]}\nTitular: {cuenta[1]}\nSaldo: $0.00"
            )
        except ValueError as err:
            self.actualizar_estado(str(err), error=True)
            messagebox.showwarning("Validación", str(err))

    def buscar_cuenta(self):
        try:
            cuenta = self.servicio.consultar_cuenta(self.txt_num_cuenta.get())
            self.mostrar_cuenta(cuenta)
            self.actualizar_estado(f"cuenta {cuenta[0]} consultada.")
        except ValueError as err:
            self.actualizar_estado(str(err), error=True)
            messagebox.showwarning("Consulta", str(err))

    def depositar(self):
        try:
            cuenta = self.servicio.depositar(self.txt_num_cuenta.get(), self.txt_importe.get())
            self.txt_importe.delete(0, tk.END)
            self.mostrar_cuenta(cuenta)
            self.actualizar_estado("depósito registrado correctamente.")
        except ValueError as err:
            self.actualizar_estado(str(err), error=True)
            messagebox.showerror("Error en depósito", str(err))

    def retirar(self):
        try:
            cuenta = self.servicio.retirar(self.txt_num_cuenta.get(), self.txt_importe.get())
            self.txt_importe.delete(0, tk.END)
            self.mostrar_cuenta(cuenta)
            self.actualizar_estado("retiro registrado correctamente.")
        except ValueError as err:
            self.actualizar_estado(str(err), error=True)
            messagebox.showerror("Error en retiro", str(err))


if __name__ == "__main__":
    ventana = tk.Tk()
    repositorio = BancoRepositorio("banco.db")
    servicio = BancoServicio(repositorio)
    app = BancoApp(ventana, servicio)
    ventana.mainloop()