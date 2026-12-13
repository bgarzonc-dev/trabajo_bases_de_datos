import hashlib
import random
import warnings
import tkinter as tk
from tkinter import ttk, messagebox

warnings.filterwarnings("ignore", category=DeprecationWarning)
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "100.118.1.124",
    "port": 3307,
    "user": "eco_backend",
    "password": "Clave_de_seguridad",
    "database": "eco_circulo_db",
    "charset": "utf8mb4",
}


def limpiar_texto(txt):
    if not isinstance(txt, str):
        return txt
    try:
        return txt.encode("latin1").decode("utf-8")
    except Exception:
        return txt


def conectar():
    return mysql.connector.connect(**DB_CONFIG)


class EcoCirculoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Eco Círculo")
        self.root.geometry("820x620")
        self.root.minsize(760, 560)
        self.root.configure(bg="#1b262c")

        self.conn = None
        self.id_jugador = None
        self.nombre_jugador = ""
        self.id_partida = None
        self.eventos = []
        self.eventos_usados = set()

        self._configurar_estilos()

        self.contenedor = ttk.Frame(self.root, padding=20, style="Main.TFrame")
        self.contenedor.pack(fill="both", expand=True)

        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)

        if self._conectar_bd():
            self.mostrar_pantalla_jugadores()

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Main.TFrame", background="#1b262c")
        style.configure("Card.TFrame", background="#22303c", relief="flat")
        style.configure(
            "Title.TLabel",
            background="#1b262c",
            foreground="#e8f5e9",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#1b262c",
            foreground="#a5d6a7",
            font=("Segoe UI", 11),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#22303c",
            foreground="#ffffff",
            font=("Segoe UI", 13, "bold"),
        )
        style.configure(
            "CardText.TLabel",
            background="#22303c",
            foreground="#d8e3e7",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Primary.TButton",
            background="#2e7d32",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
        )
        style.map("Primary.TButton", background=[("active", "#388e3c")])

        style.configure(
            "Secondary.TButton",
            background="#3282b8",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
        )
        style.map("Secondary.TButton", background=[("active", "#4595cc")])

        style.configure(
            "Danger.TButton",
            background="#c62828",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
        )
        style.map("Danger.TButton", background=[("active", "#d32f2f")])

        style.configure(
            "Option.TButton",
            background="#2c3e50",
            foreground="#ffffff",
            font=("Segoe UI", 10),
            padding=(14, 10),
            anchor="w",
        )
        style.map("Option.TButton", background=[("active", "#3b536b")])

        style.configure(
            "Treeview",
            background="#22303c",
            foreground="#ffffff",
            fieldbackground="#22303c",
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#0f4c75",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Treeview", background=[("selected", "#2e7d32")])

    def _conectar_bd(self) -> bool:
        try:
            self.conn = conectar()
            return True
        except Error as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos:\n{e}")
            self.root.destroy()
            return False

    def _limpiar_pantalla(self):
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def _consumir_resultados(self, cur):
        resultados = []
        for res in cur.stored_results():
            resultados.append(res.fetchall())
        return resultados

    def cerrar_aplicacion(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()
        self.root.destroy()

    # ==========================================================
    # 1. SELECCIÓN Y REGISTRO DE JUGADOR
    # ==========================================================
    def mostrar_pantalla_jugadores(self):
        self._limpiar_pantalla()
        self.id_jugador = None
        self.id_partida = None

        ttk.Label(self.contenedor, text="ECO CÍRCULO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            self.contenedor,
            text="Selecciona tu jugador o registra uno nuevo para comenzar.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(0, 15))

        tabla_frame = ttk.Frame(self.contenedor, style="Main.TFrame")
        tabla_frame.pack(fill="both", expand=True)

        cols = ("id", "usuario", "correo", "estado")
        self.tree_jugadores = ttk.Treeview(tabla_frame, columns=cols, show="headings", selectmode="browse")
        self.tree_jugadores.heading("id", text="ID")
        self.tree_jugadores.heading("usuario", text="Usuario")
        self.tree_jugadores.heading("correo", text="Correo")
        self.tree_jugadores.heading("estado", text="Estado")

        self.tree_jugadores.column("id", width=60, anchor="center")
        self.tree_jugadores.column("usuario", width=180)
        self.tree_jugadores.column("correo", width=260)
        self.tree_jugadores.column("estado", width=120, anchor="center")

        scroll = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree_jugadores.yview)
        self.tree_jugadores.configure(yscrollcommand=scroll.set)
        self.tree_jugadores.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self._cargar_jugadores()

        botones = ttk.Frame(self.contenedor, style="Main.TFrame")
        botones.pack(fill="x", pady=(15, 0))

        ttk.Button(
            botones, text="Ingresar con jugador seleccionado", style="Primary.TButton", command=self._seleccionar_jugador
        ).pack(side="left")

        ttk.Button(
            botones, text="Registrar nuevo jugador", style="Secondary.TButton", command=self._abrir_dialogo_registro
        ).pack(side="left", padx=(10, 0))

    def _cargar_jugadores(self):
        for item in self.tree_jugadores.get_children():
            self.tree_jugadores.delete(item)

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT id_jugador, nombre_usuario, correo, estado_cuenta FROM jugadores")
            for j in cur.fetchall():
                self.tree_jugadores.insert(
                    "",
                    "end",
                    values=(
                        j["id_jugador"],
                        limpiar_texto(j["nombre_usuario"]),
                        j["correo"],
                        j["estado_cuenta"],
                    ),
                )
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
        finally:
            cur.close()

    def _seleccionar_jugador(self):
        seleccion = self.tree_jugadores.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Selecciona un jugador de la lista.")
            return
        valores = self.tree_jugadores.item(seleccion[0], "values")
        self.id_jugador = int(valores[0])
        self.nombre_jugador = valores[1]
        self.mostrar_pantalla_tienda()

    def _abrir_dialogo_registro(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar nuevo jugador")
        ventana.geometry("380x220")
        ventana.resizable(False, False)
        ventana.configure(bg="#22303c")
        ventana.transient(self.root)
        ventana.grab_set()

        frame = ttk.Frame(ventana, padding=20, style="Card.TFrame")
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Nombre de usuario:", style="CardText.TLabel").pack(anchor="w")
        entry_nombre = ttk.Entry(frame, width=38)
        entry_nombre.pack(fill="x", pady=(4, 12))

        ttk.Label(frame, text="Correo electrónico:", style="CardText.TLabel").pack(anchor="w")
        entry_correo = ttk.Entry(frame, width=38)
        entry_correo.pack(fill="x", pady=(4, 16))

        def guardar():
            nombre = entry_nombre.get().strip()
            correo = entry_correo.get().strip()
            if not nombre or not correo:
                messagebox.showwarning("Datos incompletos", "Ingresa nombre de usuario y correo.", parent=ventana)
                return

            cur = self.conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "INSERT INTO jugadores (nombre_usuario, correo, contrasena_hash) VALUES (%s, %s, %s)",
                    (nombre, correo, hashlib.sha256(b"demo123").hexdigest()),
                )
                nuevo_id = cur.lastrowid
                cur.execute("SELECT id_rol FROM roles_sistema WHERE nombre_rol = 'jugador'")
                rol = cur.fetchone()
                if rol:
                    cur.execute(
                        "INSERT INTO jugador_roles (id_jugador, id_rol) VALUES (%s, %s)",
                        (nuevo_id, rol["id_rol"]),
                    )
                self.conn.commit()
                self.id_jugador = nuevo_id
                self.nombre_jugador = nombre
                messagebox.showinfo("Registro exitoso", f"Jugador '{nombre}' creado con ID {nuevo_id}.", parent=ventana)
                ventana.destroy()
                self.mostrar_pantalla_tienda()
            except Error as e:
                self.conn.rollback()
                messagebox.showerror("Error BD", limpiar_texto(e.msg), parent=ventana)
            finally:
                cur.close()

        ttk.Button(frame, text="Crear jugador", style="Primary.TButton", command=guardar).pack(fill="x")

    # ==========================================================
    # 2. TIENDA DE ARTÍCULOS
    # ==========================================================
    def mostrar_pantalla_tienda(self):
        self._limpiar_pantalla()

        header = ttk.Frame(self.contenedor, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(header, text="TIENDA DE ARTÍCULOS", style="Title.TLabel").pack(side="left")
        ttk.Label(
            header, text=f"Jugador: {self.nombre_jugador} (ID {self.id_jugador})", style="Subtitle.TLabel"
        ).pack(side="right", pady=6)

        tabla_frame = ttk.Frame(self.contenedor, style="Main.TFrame")
        tabla_frame.pack(fill="both", expand=True)

        cols = ("id", "nombre", "tipo", "precio", "bonos", "estado")
        self.tree_tienda = ttk.Treeview(tabla_frame, columns=cols, show="headings", selectmode="browse")
        self.tree_tienda.heading("id", text="ID")
        self.tree_tienda.heading("nombre", text="Artículo")
        self.tree_tienda.heading("tipo", text="Tipo")
        self.tree_tienda.heading("precio", text="Precio")
        self.tree_tienda.heading("bonos", text="Bonos (Ind / Pue / Nat)")
        self.tree_tienda.heading("estado", text="Estado")

        self.tree_tienda.column("id", width=50, anchor="center")
        self.tree_tienda.column("nombre", width=190)
        self.tree_tienda.column("tipo", width=100, anchor="center")
        self.tree_tienda.column("precio", width=100, anchor="center")
        self.tree_tienda.column("bonos", width=170, anchor="center")
        self.tree_tienda.column("estado", width=100, anchor="center")

        scroll = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree_tienda.yview)
        self.tree_tienda.configure(yscrollcommand=scroll.set)
        self.tree_tienda.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self._cargar_tienda()

        botones = ttk.Frame(self.contenedor, style="Main.TFrame")
        botones.pack(fill="x", pady=(15, 0))

        ttk.Button(
            botones, text="Comprar artículo seleccionado", style="Secondary.TButton", command=self._comprar_articulo
        ).pack(side="left")

        ttk.Button(
            botones, text="Iniciar / Retomar partida", style="Primary.TButton", command=self._preparar_partida
        ).pack(side="left", padx=(10, 0))

        ttk.Button(
            botones, text="Cambiar jugador", style="Danger.TButton", command=self.mostrar_pantalla_jugadores
        ).pack(side="right")

    def _cargar_tienda(self):
        for item in self.tree_tienda.get_children():
            self.tree_tienda.delete(item)

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT c.id_item, c.nombre, c.tipo_item, c.precio, c.moneda,
                       c.bonus_industria, c.bonus_pueblo, c.bonus_naturaleza,
                       CASE WHEN i.id_inventario IS NOT NULL THEN 'COMPRADO' ELSE 'DISPONIBLE' END AS estado
                FROM catalogo_items c
                LEFT JOIN inventario_jugador i ON i.id_item = c.id_item AND i.id_jugador = %s
                WHERE c.disponible = TRUE
                """,
                (self.id_jugador,),
            )
            for it in cur.fetchall():
                bonos = f"Ind:{it['bonus_industria']:+d}, Pue:{it['bonus_pueblo']:+d}, Nat:{it['bonus_naturaleza']:+d}"
                self.tree_tienda.insert(
                    "",
                    "end",
                    values=(
                        it["id_item"],
                        limpiar_texto(it["nombre"]),
                        it["tipo_item"],
                        f"{it['precio']} {it['moneda']}",
                        bonos,
                        it["estado"],
                    ),
                )
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
        finally:
            cur.close()

    def _comprar_articulo(self):
        seleccion = self.tree_tienda.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Selecciona un artículo para comprar.")
            return

        valores = self.tree_tienda.item(seleccion[0], "values")
        id_item = int(valores[0])
        ref = f"REF_GUI_{self.id_jugador}_{id_item}_{random.randint(1000, 9999)}"

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.callproc("sp_registrar_compra", (self.id_jugador, id_item, "tarjeta", ref))
            resultados = self._consumir_resultados(cur)
            self.conn.commit()
            if resultados and resultados[0]:
                fila = resultados[0][0]
                messagebox.showinfo(
                    "Compra exitosa",
                    f"Transacción #{fila['id_transaccion']}\n"
                    f"Inventario #{fila['id_inventario']}\n"
                    f"Monto: {fila['monto']} {fila['moneda']}",
                )
            self._cargar_tienda()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Bloqueo BD", limpiar_texto(e.msg))
        finally:
            cur.close()

    # ==========================================================
    # 3. PREPARAR O CREAR PARTIDA
    # ==========================================================
    def _preparar_partida(self):
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT * FROM partidas WHERE id_jugador = %s AND estado_partida = 'activa'",
                (self.id_jugador,),
            )
            partida = cur.fetchone()
            if partida:
                self.id_partida = partida["id_partida"]
                messagebox.showinfo(
                    "Partida activa",
                    f"Retomando partida #{partida['id_partida']} (Turno {partida['turno_actual']}).",
                )
                self._iniciar_bucle_juego()
                return

            cur.execute(
                """
                SELECT i.id_inventario, c.nombre, c.tipo_item,
                       c.bonus_industria, c.bonus_pueblo, c.bonus_naturaleza
                FROM inventario_jugador i
                JOIN catalogo_items c ON c.id_item = i.id_item
                WHERE i.id_jugador = %s
                """,
                (self.id_jugador,),
            )
            inventario = cur.fetchall()
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
            return
        finally:
            cur.close()

        if not inventario:
            messagebox.showinfo("Sin artículos", "No tienes artículos en tu inventario. Se iniciará con valores base (50).")
            self._crear_partida(None)
        else:
            self._mostrar_seleccion_equipamiento(inventario)

    def _mostrar_seleccion_equipamiento(self, inventario):
        self._limpiar_pantalla()

        ttk.Label(self.contenedor, text="CREAR NUEVA PARTIDA", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            self.contenedor,
            text="Elige un artículo de tu inventario para equipar antes de iniciar:",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(0, 15))

        tabla_frame = ttk.Frame(self.contenedor, style="Main.TFrame")
        tabla_frame.pack(fill="both", expand=True)

        cols = ("id_inv", "nombre", "tipo", "bonos")
        tree_inv = ttk.Treeview(tabla_frame, columns=cols, show="headings", selectmode="browse")
        tree_inv.heading("id_inv", text="ID Inv.")
        tree_inv.heading("nombre", text="Artículo")
        tree_inv.heading("tipo", text="Tipo")
        tree_inv.heading("bonos", text="Bonos")

        tree_inv.column("id_inv", width=80, anchor="center")
        tree_inv.column("nombre", width=220)
        tree_inv.column("tipo", width=120, anchor="center")
        tree_inv.column("bonos", width=220, anchor="center")

        for item in inventario:
            bonos = f"Ind:{item['bonus_industria']:+d}, Pue:{item['bonus_pueblo']:+d}, Nat:{item['bonus_naturaleza']:+d}"
            tree_inv.insert("", "end", values=(item["id_inventario"], limpiar_texto(item["nombre"]), item["tipo_item"], bonos))

        tree_inv.pack(fill="both", expand=True)

        botones = ttk.Frame(self.contenedor, style="Main.TFrame")
        botones.pack(fill="x", pady=(15, 0))

        def equipar_y_crear():
            sel = tree_inv.selection()
            if not sel:
                messagebox.showwarning("Selección requerida", "Selecciona un artículo o elige jugar sin equipar.")
                return
            id_inv = int(tree_inv.item(sel[0], "values")[0])
            self._crear_partida(id_inv)

        ttk.Button(botones, text="Equipar seleccionado y jugar", style="Primary.TButton", command=equipar_y_crear).pack(
            side="left"
        )
        ttk.Button(
            botones, text="Jugar sin equipar artículo", style="Secondary.TButton", command=lambda: self._crear_partida(None)
        ).pack(side="left", padx=(10, 0))
        ttk.Button(botones, text="Volver a la tienda", style="Danger.TButton", command=self.mostrar_pantalla_tienda).pack(
            side="right"
        )

    def _crear_partida(self, id_inv_elegido):
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.callproc("sp_crear_partida", (self.id_jugador, id_inv_elegido))
            resultados = self._consumir_resultados(cur)
            self.conn.commit()
            if resultados and resultados[0]:
                fila = resultados[0][0]
                self.id_partida = fila["id_partida"]
                messagebox.showinfo(
                    f"Partida creada #{fila['id_partida']}",
                    f"Industria: {fila['industria']} | Pueblo: {fila['pueblo']}\n"
                    f"Naturaleza: {fila['naturaleza']} | Habitabilidad: {fila['habitabilidad']}",
                )
                self._iniciar_bucle_juego()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
        finally:
            cur.close()

    # ==========================================================
    # 4. PANTALLA DE PARTIDA
    # ==========================================================
    def _iniciar_bucle_juego(self):
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM eventos_decision WHERE activo = TRUE")
            self.eventos = cur.fetchall()
            self.eventos_usados = set()
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
            return
        finally:
            cur.close()

        self._renderizar_turno()

    def _renderizar_turno(self):
        self._limpiar_pantalla()

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM partidas WHERE id_partida = %s", (self.id_partida,))
            p = cur.fetchone()
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
            cur.close()
            return
        finally:
            cur.close()

        # Encabezado de turno
        header = ttk.Frame(self.contenedor, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(
            header,
            text=f"PARTIDA #{self.id_partida}  |  TURNO {p['turno_actual']} / 10",
            style="Title.TLabel",
        ).pack(side="left")

        ttk.Label(
            header,
            text=f"Estado: {p['estado_partida'].upper()}",
            style="Subtitle.TLabel",
        ).pack(side="right", pady=6)

        # Panel de indicadores
        stats_card = ttk.Frame(self.contenedor, padding=15, style="Card.TFrame")
        stats_card.pack(fill="x", pady=(0, 15))

        metricas = [
            ("Industria", p["puntaje_industria"]),
            ("Pueblo", p["puntaje_pueblo"]),
            ("Naturaleza", p["puntaje_naturaleza"]),
            ("Habitabilidad", p["habitabilidad"]),
        ]

        for col, (etiqueta, valor) in enumerate(metricas):
            stats_card.columnconfigure(col, weight=1)
            box = ttk.Frame(stats_card, style="Card.TFrame")
            box.grid(row=0, column=col, padx=8, sticky="ew")

            ttk.Label(box, text=f"{etiqueta}: {valor}", style="CardTitle.TLabel").pack(anchor="w")
            barra = ttk.Progressbar(box, orient="horizontal", mode="determinate", maximum=100)
            barra["value"] = max(0, min(100, float(valor)))
            barra.pack(fill="x", pady=(6, 0))

        # Verificar fin de partida
        if p["estado_partida"] != "activa":
            fin_card = ttk.Frame(self.contenedor, padding=24, style="Card.TFrame")
            fin_card.pack(fill="both", expand=True)

            if p["estado_partida"] == "ganada":
                titulo = "¡FELICIDADES! HAS GANADO LA PARTIDA"
                mensaje = "Has logrado mantener el equilibrio ecológico durante los 10 turnos."
            else:
                titulo = f"FIN DE LA PARTIDA ({p['estado_partida'].upper()})"
                mensaje = f"Motivo: {limpiar_texto(p['motivo_derrota'])}"

            ttk.Label(fin_card, text=titulo, style="CardTitle.TLabel").pack(anchor="w", pady=(0, 10))
            ttk.Label(fin_card, text=mensaje, style="CardText.TLabel", wraplength=720).pack(anchor="w", pady=(0, 20))

            ttk.Button(
                fin_card, text="Volver a la tienda", style="Primary.TButton", command=self.mostrar_pantalla_tienda
            ).pack(anchor="w")
            return

        # Selección de evento aleatorio sin repetir
        disponibles = [e for e in self.eventos if e["id_evento"] not in self.eventos_usados]
        if not disponibles:
            self.eventos_usados.clear()
            disponibles = self.eventos

        evento = random.choice(disponibles)
        self.eventos_usados.add(evento["id_evento"])

        # Tarjeta del evento
        evento_card = ttk.Frame(self.contenedor, padding=18, style="Card.TFrame")
        evento_card.pack(fill="both", expand=True)

        ttk.Label(
            evento_card,
            text=f"EVENTO: {limpiar_texto(evento['titulo'])}",
            style="CardTitle.TLabel",
            wraplength=730,
        ).pack(anchor="w", pady=(0, 8))

        ttk.Label(
            evento_card,
            text=limpiar_texto(evento["descripcion"]),
            style="CardText.TLabel",
            wraplength=730,
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT * FROM opciones_evento WHERE id_evento = %s ORDER BY id_opcion",
                (evento["id_evento"],),
            )
            opciones = cur.fetchall()
        except Error as e:
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
            cur.close()
            return
        finally:
            cur.close()

        for idx, op in enumerate(opciones, start=1):
            texto = op.get("etiqueta") or op.get("descripcion") or op.get("opcion_texto") or str(op)
            ttk.Button(
                evento_card,
                text=f"[{idx}]  {limpiar_texto(texto)}",
                style="Option.TButton",
                command=lambda id_ev=evento["id_evento"], id_op=op["id_opcion"], turno=p["turno_actual"]: self._aplicar_decision(
                    id_ev, id_op, turno
                ),
            ).pack(fill="x", pady=5)

        # Pie de página con abandonar partida
        footer = ttk.Frame(self.contenedor, style="Main.TFrame")
        footer.pack(fill="x", pady=(14, 0))

        ttk.Button(
            footer, text="Abandonar partida", style="Danger.TButton", command=self._abandonar_partida
        ).pack(side="right")

    def _aplicar_decision(self, id_evento, id_opcion, turno_actual):
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.callproc("sp_aplicar_decision_turno", (self.id_partida, id_evento, id_opcion, turno_actual))
            self._consumir_resultados(cur)
            self.conn.commit()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
        finally:
            cur.close()

        self._renderizar_turno()

    def _abandonar_partida(self):
        if not messagebox.askyesno("Abandonar partida", "¿Seguro que deseas abandonar la partida actual?"):
            return

        cur = self.conn.cursor(dictionary=True)
        try:
            cur.callproc("sp_abandonar_partida", (self.id_partida, self.id_jugador))
            self._consumir_resultados(cur)
            self.conn.commit()
            messagebox.showinfo("Partida abandonada", "Has abandonado la partida.")
            self.mostrar_pantalla_tienda()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error BD", limpiar_texto(e.msg))
        finally:
            cur.close()