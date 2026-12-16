import random
import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_URL = "http://127.0.0.1:5000"


import unicodedata

def limpiar_texto(txt):
    if not isinstance(txt, str):
        return txt
    for _ in range(2):
        try:
            txt = txt.encode("latin1").decode("utf-8")
        except Exception:
            break
    return "".join(c for c in unicodedata.normalize("NFD", txt) if unicodedata.category(c) != "Mn")


class EcoCirculoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Eco Círculo")
        self.root.geometry("820x620")
        self.root.minsize(760, 560)
        self.root.configure(bg="#1b262c")

        self.id_jugador = None
        self.nombre_jugador = ""
        self.id_partida = None
        self.eventos = []
        self.eventos_usados = set()

        self._configurar_estilos()

        self.contenedor = ttk.Frame(self.root, padding=20, style="Main.TFrame")
        self.contenedor.pack(fill="both", expand=True)

        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)

        if self._verificar_api():
            self.mostrar_pantalla_jugadores()

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Main.TFrame", background="#1b262c")
        style.configure("Card.TFrame", background="#22303c", relief="flat")
        style.configure("Title.TLabel", background="#1b262c", foreground="#e8f5e9", font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background="#1b262c", foreground="#a5d6a7", font=("Segoe UI", 11))
        style.configure("CardTitle.TLabel", background="#22303c", foreground="#ffffff", font=("Segoe UI", 13, "bold"))
        style.configure("CardText.TLabel", background="#22303c", foreground="#d8e3e7", font=("Segoe UI", 10))
        style.configure("Primary.TButton", background="#2e7d32", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(12, 7))
        style.map("Primary.TButton", background=[("active", "#388e3c")])
        style.configure("Secondary.TButton", background="#3282b8", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(12, 7))
        style.map("Secondary.TButton", background=[("active", "#4595cc")])
        style.configure("Danger.TButton", background="#c62828", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(12, 7))
        style.map("Danger.TButton", background=[("active", "#d32f2f")])
        style.configure("Option.TButton", background="#2c3e50", foreground="#ffffff", font=("Segoe UI", 10), padding=(14, 10), anchor="w")
        style.map("Option.TButton", background=[("active", "#3b536b")])
        style.configure("Treeview", background="#22303c", foreground="#ffffff", fieldbackground="#22303c", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#0f4c75", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2e7d32")])

    def _verificar_api(self) -> bool:
        try:
            r = requests.get(f"{API_URL}/jugadores", timeout=5)
            r.raise_for_status()
            return True
        except Exception as e:
            messagebox.showerror("Error de conexión HTTP", f"No se pudo conectar con el backend en {API_URL}:\n{e}")
            self.root.destroy()
            return False

    def _limpiar_pantalla(self):
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def cerrar_aplicacion(self):
        self.root.destroy()

    def mostrar_pantalla_jugadores(self):
        self._limpiar_pantalla()
        self.id_jugador = None
        self.id_partida = None

        ttk.Label(self.contenedor, text="ECO CÍRCULO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.contenedor, text="Selecciona tu jugador o registra uno nuevo para comenzar.", style="Subtitle.TLabel").pack(anchor="w", pady=(0, 15))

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
        ttk.Button(botones, text="Ingresar con jugador seleccionado", style="Primary.TButton", command=self._seleccionar_jugador).pack(side="left")
        ttk.Button(botones, text="Registrar nuevo jugador", style="Secondary.TButton", command=self._abrir_dialogo_registro).pack(side="left", padx=(10, 0))

    def _cargar_jugadores(self):
        for item in self.tree_jugadores.get_children():
            self.tree_jugadores.delete(item)
        try:
            r = requests.get(f"{API_URL}/jugadores", timeout=5)
            for j in r.json():
                self.tree_jugadores.insert("", "end", values=(j["id_jugador"], limpiar_texto(j["nombre_usuario"]), j["correo"], j["estado_cuenta"]))
        except Exception as e:
            messagebox.showerror("Error HTTP", str(e))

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
            r = requests.post(f"{API_URL}/jugadores", json={"nombre_usuario": nombre, "correo": correo}, timeout=5)
            datos = r.json()
            if r.status_code == 201:
                self.id_jugador = datos["id_jugador"]
                self.nombre_jugador = nombre
                messagebox.showinfo("Registro exitoso", f"Jugador '{nombre}' creado correctamente.", parent=ventana)
                ventana.destroy()
                self.mostrar_pantalla_tienda()
            else:
                messagebox.showerror("Error BD", datos.get("error", "Error al registrar."), parent=ventana)

        ttk.Button(frame, text="Crear jugador", style="Primary.TButton", command=guardar).pack(fill="x")

    def mostrar_pantalla_tienda(self):
        self._limpiar_pantalla()
        self.id_partida = None

        header = ttk.Frame(self.contenedor, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="TIENDA DE ARTÍCULOS", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text=f"Jugador: {self.nombre_jugador}", style="Subtitle.TLabel").pack(side="right", pady=6)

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
        ttk.Button(botones, text="Comprar artículo seleccionado", style="Secondary.TButton", command=self._comprar_articulo).pack(side="left")
        ttk.Button(botones, text="Iniciar / Retomar partida", style="Primary.TButton", command=self._preparar_partida).pack(side="left", padx=(10, 0))
        ttk.Button(botones, text="Cambiar jugador", style="Danger.TButton", command=self.mostrar_pantalla_jugadores).pack(side="right")

    def _cargar_tienda(self):
        for item in self.tree_tienda.get_children():
            self.tree_tienda.delete(item)
        r = requests.get(f"{API_URL}/catalogo", params={"id_jugador": self.id_jugador}, timeout=5)
        for it in r.json():
            bonos = f"Ind:{it['bonus_industria']:+d}, Pue:{it['bonus_pueblo']:+d}, Nat:{it['bonus_naturaleza']:+d}"
            self.tree_tienda.insert("", "end", values=(it["id_item"], limpiar_texto(it["nombre"]), it["tipo_item"], f"{it['precio']} {it['moneda']}", bonos, it["estado"]))

    def _comprar_articulo(self):
        seleccion = self.tree_tienda.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Selecciona un artículo para comprar.")
            return
        id_item = int(self.tree_tienda.item(seleccion[0], "values")[0])
        ref = f"REF_HTTP_{self.id_jugador}_{id_item}_{random.randint(1000, 9999)}"
        r = requests.post(f"{API_URL}/compras", json={"id_jugador": self.id_jugador, "id_item": id_item, "metodo_pago": "tarjeta", "referencia_externa": ref}, timeout=5)
        datos = r.json()
        if r.status_code == 201:
            messagebox.showinfo("Compra exitosa", f"Compra registrada correctamente.\nMonto: {datos['monto']} {datos['moneda']}")
            self._cargar_tienda()
        else:
            messagebox.showerror("Bloqueo BD", datos.get("error", "No se pudo completar la compra."))

    def _cerrar_partida_en_bd(self, id_partida_objetivo):
        try:
            requests.post(
                f"{API_URL}/partidas/{id_partida_objetivo}/abandonar",
                json={"id_jugador": self.id_jugador},
                timeout=5,
            )
        except Exception:
            pass

    def _preparar_partida(self):
        r = requests.get(f"{API_URL}/jugadores/{self.id_jugador}/partida-activa", timeout=5)
        partida = r.json().get("partida")
        if partida:
            turno_bd = int(partida["turno_actual"])
            # Si la BD dejó una partida activa con turno > 10 (ya terminada), se libera para permitir una nueva
            if turno_bd > 10 or partida["estado_partida"] != "activa":
                self._cerrar_partida_en_bd(partida["id_partida"])
            else:
                self.id_partida = partida["id_partida"]
                messagebox.showinfo("Partida activa", f"Retomando partida en curso (Turno {turno_bd} / 10).")
                self._iniciar_bucle_juego()
                return

        inv = requests.get(f"{API_URL}/jugadores/{self.id_jugador}/inventario", timeout=5).json()
        if not inv:
            messagebox.showinfo("Sin artículos", "No tienes artículos en tu inventario. Se iniciará con valores base (50).")
            self._crear_partida(None)
        else:
            self._mostrar_seleccion_equipamiento(inv)

    def _mostrar_seleccion_equipamiento(self, inventario):
        self._limpiar_pantalla()
        ttk.Label(self.contenedor, text="CREAR NUEVA PARTIDA", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.contenedor, text="Elige un artículo de tu inventario para equipar antes de iniciar:", style="Subtitle.TLabel").pack(anchor="w", pady=(0, 15))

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
            self._crear_partida(int(tree_inv.item(sel[0], "values")[0]))

        ttk.Button(botones, text="Equipar seleccionado y jugar", style="Primary.TButton", command=equipar_y_crear).pack(side="left")
        ttk.Button(botones, text="Jugar sin equipar artículo", style="Secondary.TButton", command=lambda: self._crear_partida(None)).pack(side="left", padx=(10, 0))
        ttk.Button(botones, text="Volver a la tienda", style="Danger.TButton", command=self.mostrar_pantalla_tienda).pack(side="right")

    def _crear_partida(self, id_inv_elegido):
        r = requests.post(f"{API_URL}/partidas", json={"id_jugador": self.id_jugador, "id_inventario": id_inv_elegido}, timeout=5)
        datos = r.json()
        if r.status_code == 201:
            self.id_partida = datos["id_partida"]
            messagebox.showinfo(
                "Partida iniciada",
                f"Industria: {datos['industria']} | Pueblo: {datos['pueblo']}\nNaturaleza: {datos['naturaleza']} | Habitabilidad: {datos['habitabilidad']}",
            )
            self._iniciar_bucle_juego()
        else:
            messagebox.showerror("Error BD", datos.get("error", "No se pudo crear partida."))

    def _iniciar_bucle_juego(self):
        self.eventos = requests.get(f"{API_URL}/eventos", timeout=5).json()
        self.eventos_usados = set()
        self._renderizar_turno()

    def _renderizar_turno(self):
        self._limpiar_pantalla()
        p = requests.get(f"{API_URL}/partidas/{self.id_partida}", timeout=5).json()

        turno_actual = int(p["turno_actual"])
        completada_por_turnos = p["estado_partida"] == "activa" and turno_actual > 10
        partida_terminada = p["estado_partida"] != "activa" or turno_actual > 10
        turno_mostrado = min(turno_actual, 10)
        estado_mostrado = "GANADA" if completada_por_turnos else p["estado_partida"].upper()

        header = ttk.Frame(self.contenedor, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text=f"ECO CÍRCULO  |  TURNO {turno_mostrado} / 10", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text=f"Estado: {estado_mostrado}", style="Subtitle.TLabel").pack(side="right", pady=6)

        stats_card = ttk.Frame(self.contenedor, padding=15, style="Card.TFrame")
        stats_card.pack(fill="x", pady=(0, 15))

        metricas = [("Industria", p["puntaje_industria"]), ("Pueblo", p["puntaje_pueblo"]), ("Naturaleza", p["puntaje_naturaleza"]), ("Habitabilidad", p["habitabilidad"])]
        for col, (etiqueta, valor) in enumerate(metricas):
            stats_card.columnconfigure(col, weight=1)
            box = ttk.Frame(stats_card, style="Card.TFrame")
            box.grid(row=0, column=col, padx=8, sticky="ew")
            ttk.Label(box, text=f"{etiqueta}: {valor}", style="CardTitle.TLabel").pack(anchor="w")
            barra = ttk.Progressbar(box, orient="horizontal", mode="determinate", maximum=100)
            barra["value"] = max(0, min(100, float(valor)))
            barra.pack(fill="x", pady=(6, 0))

        if partida_terminada:
            if completada_por_turnos:
                self._cerrar_partida_en_bd(self.id_partida)
            self.id_partida = None

            fin_card = ttk.Frame(self.contenedor, padding=24, style="Card.TFrame")
            fin_card.pack(fill="both", expand=True)
            if p["estado_partida"] == "ganada" or completada_por_turnos:
                titulo = "¡FELICIDADES! HAS GANADO LA PARTIDA"
                mensaje = "Has logrado mantener el equilibrio ecológico durante los 10 turnos."
            else:
                titulo = f"FIN DE LA PARTIDA ({p['estado_partida'].upper()})"
                motivo = limpiar_texto(p["motivo_derrota"]) or "Sin motivo registrado."
                mensaje = f"Motivo: {motivo}"
            ttk.Label(fin_card, text=titulo, style="CardTitle.TLabel").pack(anchor="w", pady=(0, 10))
            ttk.Label(fin_card, text=mensaje, style="CardText.TLabel", wraplength=720).pack(anchor="w", pady=(0, 20))
            ttk.Button(fin_card, text="Volver a la tienda", style="Primary.TButton", command=self.mostrar_pantalla_tienda).pack(anchor="w")
            return

        disponibles = [e for e in self.eventos if e["id_evento"] not in self.eventos_usados]
        if not disponibles:
            self.eventos_usados.clear()
            disponibles = self.eventos

        evento = random.choice(disponibles)
        self.eventos_usados.add(evento["id_evento"])

        evento_card = ttk.Frame(self.contenedor, padding=18, style="Card.TFrame")
        evento_card.pack(fill="both", expand=True)
        ttk.Label(evento_card, text=f"EVENTO: {limpiar_texto(evento['titulo'])}", style="CardTitle.TLabel", wraplength=730).pack(anchor="w", pady=(0, 8))
        ttk.Label(evento_card, text=limpiar_texto(evento["descripcion"]), style="CardText.TLabel", wraplength=730, justify="left").pack(anchor="w", pady=(0, 18))

        for idx, op in enumerate(evento["opciones"], start=1):
            ttk.Button(
                evento_card,
                text=f"[{idx}]  {limpiar_texto(op['etiqueta'])}",
                style="Option.TButton",
                command=lambda id_ev=evento["id_evento"], id_op=op["id_opcion"], turno=turno_actual: self._aplicar_decision(id_ev, id_op, turno),
            ).pack(fill="x", pady=5)

        footer = ttk.Frame(self.contenedor, style="Main.TFrame")
        footer.pack(fill="x", pady=(14, 0))
        ttk.Button(footer, text="Abandonar partida", style="Danger.TButton", command=self._abandonar_partida).pack(side="right")

    def _aplicar_decision(self, id_evento, id_opcion, turno_actual):
        r = requests.post(f"{API_URL}/partidas/{self.id_partida}/decision", json={"id_evento": id_evento, "id_opcion": id_opcion, "numero_turno": turno_actual}, timeout=5)
        if r.status_code != 200:
            messagebox.showerror("Error BD", r.json().get("error", "Error al aplicar decisión."))
        self._renderizar_turno()

    def _abandonar_partida(self):
        if not messagebox.askyesno("Abandonar partida", "¿Seguro que deseas abandonar la partida actual?"):
            return
        r = requests.post(f"{API_URL}/partidas/{self.id_partida}/abandonar", json={"id_jugador": self.id_jugador}, timeout=5)
        if r.status_code == 200:
            self.id_partida = None
            messagebox.showinfo("Partida abandonada", "Has abandonado la partida.")
            self.mostrar_pantalla_tienda()
        else:
            messagebox.showerror("Error BD", r.json().get("error", "No se pudo abandonar."))