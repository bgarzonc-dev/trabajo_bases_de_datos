import hashlib
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import random
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "port": 3307,
    "user": "eco_backend",
    "password": "Clave_de_seguridad",
    "database": "eco_circulo_db",
    "charset": "utf8mb4"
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

def seleccionar_o_crear_jugador(conn):
    cur = conn.cursor(dictionary=True)
    while True:
        print("\n=== BIENVENIDO A ECO CÍRCULO (PROTOTIPO CONSOLA) ===")
        cur.execute("SELECT id_jugador, nombre_usuario, correo, estado_cuenta FROM jugadores")
        jugadores = cur.fetchall()
        for j in jugadores:
            print(f"  [{j['id_jugador']}] {limpiar_texto(j['nombre_usuario'])} ({j['correo']}) - {j['estado_cuenta']}")
        print("  [0] Registrar nuevo jugador")

        opcion = input("\nElige el ID de tu jugador o 0 para crear uno nuevo: ").strip()
        if opcion == "0":
            nombre = input("Nombre de usuario: ").strip()
            correo = input("Correo electrónico: ").strip()
            try:
                cur.execute(
                    "INSERT INTO jugadores (nombre_usuario, correo, contrasena_hash) VALUES (%s, %s, %s)",
                    (nombre, correo, hashlib.sha256(b"demo123").hexdigest())
                )
                nuevo_id = cur.lastrowid
                cur.execute("SELECT id_rol FROM roles_sistema WHERE nombre_rol = 'jugador'")
                rol = cur.fetchone()
                if rol:
                    cur.execute("INSERT INTO jugador_roles (id_jugador, id_rol) VALUES (%s, %s)", (nuevo_id, rol["id_rol"]))
                conn.commit()
                print(f"\n[OK] Jugador '{nombre}' creado con ID {nuevo_id}.")
                return nuevo_id
            except Error as e:
                conn.rollback()
                print(f"\n[ERROR BD] {limpiar_texto(e.msg)}")
        elif opcion.isdigit() and any(j["id_jugador"] == int(opcion) for j in jugadores):
            return int(opcion)
        else:
            print("Opción no válida.")

def menu_tienda(conn, id_jugador):
    cur = conn.cursor(dictionary=True)
    while True:
        print("\n--- TIENDA DE ARTÍCULOS ---")
        cur.execute("""
            SELECT c.id_item, c.nombre, c.tipo_item, c.precio, c.moneda,
                   c.bonus_industria, c.bonus_pueblo, c.bonus_naturaleza,
                   CASE WHEN i.id_inventario IS NOT NULL THEN 'COMPRADO' ELSE 'DISPONIBLE' END AS estado
            FROM catalogo_items c
            LEFT JOIN inventario_jugador i ON i.id_item = c.id_item AND i.id_jugador = %s
            WHERE c.disponible = TRUE
        """, (id_jugador,))
        items = cur.fetchall()
        for it in items:
            print(f"  [{it['id_item']}] {limpiar_texto(it['nombre'])} ({it['tipo_item']}) - {it['precio']} {it['moneda']} "
                  f"| Bonos (Ind:{it['bonus_industria']:+d}, Pue:{it['bonus_pueblo']:+d}, Nat:{it['bonus_naturaleza']:+d}) -> [{it['estado']}]")
        print("  [0] Volver / Iniciar partida")

        eleccion = input("\nIngresa el ID del artículo a comprar (o 0 para continuar): ").strip()
        if eleccion == "0":
            break
        if eleccion.isdigit():
            ref = f"REF_CONSOLA_{id_jugador}_{eleccion}_{random.randint(1000,9999)}"
            try:
                cur.callproc("sp_registrar_compra", (id_jugador, int(eleccion), "tarjeta", ref))
                for res in cur.stored_results():
                    fila = res.fetchone()
                    print(f"\n[COMPRA EXITOSA] Transacción #{fila['id_transaccion']} | Inventario #{fila['id_inventario']} | Monto: {fila['monto']} {fila['moneda']}")
                conn.commit()
            except Error as e:
                conn.rollback()
                print(f"\n[BLOQUEO BD] {limpiar_texto(e.msg)}")
        else:
            print("Entrada no válida.")

def obtener_o_crear_partida(conn, id_jugador):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM partidas WHERE id_jugador = %s AND estado_partida = 'activa'", (id_jugador,))
    partida = cur.fetchone()
    if partida:
        print(f"\n[INFO] Retomando partida activa #{partida['id_partida']} (Turno {partida['turno_actual']}).")
        return partida["id_partida"]

    print("\n--- CREAR NUEVA PARTIDA ---")
    cur.execute("""
        SELECT i.id_inventario, c.nombre, c.tipo_item, c.bonus_industria, c.bonus_pueblo, c.bonus_naturaleza
        FROM inventario_jugador i
        JOIN catalogo_items c ON c.id_item = i.id_item
        WHERE i.id_jugador = %s
    """, (id_jugador,))
    inv = cur.fetchall()

    while True:
        id_inv_elegido = None
        if inv:
            print("\nArtículos en tu inventario:")
            for idx, item in enumerate(inv, start=1):
                print(f"  [{idx}] {limpiar_texto(item['nombre'])} ({item['tipo_item']}) "
                      f"-> Ind:{item['bonus_industria']:+d}, Pue:{item['bonus_pueblo']:+d}, Nat:{item['bonus_naturaleza']:+d}")
            print("  [0] Jugar sin equipar artículo")
            sel = input(f"Elige una opción (1-{len(inv)} o 0): ").strip()
            if sel == "0":
                id_inv_elegido = None
            elif sel.isdigit() and 1 <= int(sel) <= len(inv):
                id_inv_elegido = inv[int(sel) - 1]["id_inventario"]
            else:
                print(f"[OPCIÓN INVÁLIDA] Ingresa un número entre 1 y {len(inv)}, o 0.")
                continue
        else:
            print("No tienes artículos en tu inventario. Se iniciará con valores base (50).")

        try:
            cur.callproc("sp_crear_partida", (id_jugador, id_inv_elegido))
            for res in cur.stored_results():
                fila = res.fetchone()
                print(f"\n[PARTIDA CREADA #{fila['id_partida']}] Industria: {fila['industria']} | Pueblo: {fila['pueblo']} | Naturaleza: {fila['naturaleza']} | Habitabilidad: {fila['habitabilidad']}")
                conn.commit()
                return fila["id_partida"]
        except Error as e:
            conn.rollback()
            print(f"\n[ERROR BD] {limpiar_texto(e.msg)}")

def jugar_partida(conn, id_jugador, id_partida):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM eventos_decision WHERE activo = TRUE")
    eventos = cur.fetchall()
    eventos_usados = set()

    while True:
        cur.execute("SELECT * FROM partidas WHERE id_partida = %s", (id_partida,))
        p = cur.fetchone()

        print("\n==================================================")
        print(f"TURNO {p['turno_actual']} / 10 | Estado: {p['estado_partida'].upper()}")
        print(f"Industria: {p['puntaje_industria']} | Pueblo: {p['puntaje_pueblo']} | Naturaleza: {p['puntaje_naturaleza']} | Habitabilidad: {p['habitabilidad']}")
        print("==================================================")

        if p["estado_partida"] != "activa":
            if p["estado_partida"] == "ganada":
                print("\n¡FELICIDADES! Has logrado mantener el equilibrio ecológico y ganaste la partida.")
            else:
                print(f"\nFIN DE LA PARTIDA ({p['estado_partida'].upper()}). Motivo: {limpiar_texto(p['motivo_derrota'])}")
            break

        disponibles = [e for e in eventos if e["id_evento"] not in eventos_usados]
        if not disponibles:
            eventos_usados.clear()
            disponibles = eventos

        evento = random.choice(disponibles)
        eventos_usados.add(evento["id_evento"])

        print(f"\nEVENTO: {limpiar_texto(evento['titulo'])}")
        print(f"Descripción: {limpiar_texto(evento['descripcion'])}\n")

        cur.execute("SELECT * FROM opciones_evento WHERE id_evento = %s ORDER BY id_opcion", (evento["id_evento"],))
        opciones = cur.fetchall()
        for idx, op in enumerate(opciones, start=1):
            texto = op.get("etiqueta") or op.get("descripcion") or op.get("opcion_texto") or str(op)
            print(f"  [{idx}] {limpiar_texto(texto)}")
        print("  [0] Abandonar partida")

        while True:
            decision = input(f"\nElige una opción (1-{len(opciones)} o 0): ").strip()
            if decision == "0":
                try:
                    cur.callproc("sp_abandonar_partida", (id_partida, id_jugador))
                    conn.commit()
                    print("\nHas abandonado la partida.")
                except Error as e:
                    print(f"\n[ERROR BD] {limpiar_texto(e.msg)}")
                return

            if decision.isdigit() and 1 <= int(decision) <= len(opciones):
                opcion_elegida = opciones[int(decision) - 1]
                try:
                    cur.callproc("sp_aplicar_decision_turno", (
                        id_partida,
                        evento["id_evento"],
                        opcion_elegida["id_opcion"],
                        p["turno_actual"]
                    ))
                    conn.commit()
                    break
                except Error as e:
                    conn.rollback()
                    print(f"\n[ERROR BD] {limpiar_texto(e.msg)}")
                    break
            else:
                print(f"[OPCIÓN INVÁLIDA] No puedes saltar el evento. Ingresa un número entre 1 y {len(opciones)}, o 0 para abandonar.")

def main():
    try:
        conn = conectar()
        id_jugador = seleccionar_o_crear_jugador(conn)
        menu_tienda(conn, id_jugador)
        id_partida = obtener_o_crear_partida(conn, id_jugador)
        if id_partida:
            jugar_partida(conn, id_jugador, id_partida)
        conn.close()
    except Error as e:
        print(f"[ERROR DE CONEXIÓN] {e}")

if __name__ == "__main__":
    main()