import hashlib
import os
import datetime
from urllib.parse import quote_plus
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text,
    create_engine, text
)
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "100.118.1.124")
DB_PORT = os.getenv("DB_PORT", "3307")
DB_USER = os.getenv("DB_USER", "eco_backend")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", "Clave_de_seguridad"))
DB_NAME = os.getenv("DB_NAME", "eco_circulo_db")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

app = Flask(__name__)


class Jugador(Base):
    __tablename__ = "jugadores"
    id_jugador = Column(Integer, primary_key=True, autoincrement=True)
    nombre_usuario = Column(String(30), nullable=False, unique=True)
    correo = Column(String(120), nullable=False, unique=True)
    contrasena_hash = Column(String(255), nullable=False)
    estado_cuenta = Column(Enum("activo", "suspendido"), nullable=False, default="activo")
    fecha_registro = Column(DateTime, default=datetime.datetime.utcnow)


class RolSistema(Base):
    __tablename__ = "roles_sistema"
    id_rol = Column(Integer, primary_key=True, autoincrement=True)
    nombre_rol = Column(String(25), nullable=False, unique=True)
    descripcion = Column(String(200), nullable=False)


class JugadorRol(Base):
    __tablename__ = "jugador_roles"
    id_jugador = Column(Integer, ForeignKey("jugadores.id_jugador"), primary_key=True)
    id_rol = Column(Integer, ForeignKey("roles_sistema.id_rol"), primary_key=True)


class CatalogoItem(Base):
    __tablename__ = "catalogo_items"
    id_item = Column(Integer, primary_key=True, autoincrement=True)
    codigo_sku = Column(String(30), nullable=False, unique=True)
    nombre = Column(String(80), nullable=False)
    tipo_item = Column(Enum("escenario", "modificador", "cosmetico"), nullable=False)
    descripcion = Column(String(500), nullable=False)
    precio = Column(Numeric(12, 2), nullable=False)
    moneda = Column(String(3), nullable=False)
    bonus_industria = Column(Integer, nullable=False)
    bonus_pueblo = Column(Integer, nullable=False)
    bonus_naturaleza = Column(Integer, nullable=False)
    disponible = Column(Boolean, nullable=False)


class Partida(Base):
    __tablename__ = "partidas"
    id_partida = Column(Integer, primary_key=True, autoincrement=True)
    id_jugador = Column(Integer, ForeignKey("jugadores.id_jugador"), nullable=False)
    id_inventario_activo = Column(Integer, nullable=True)
    turno_actual = Column(Integer, nullable=False)
    puntaje_industria = Column(Integer, nullable=False)
    puntaje_pueblo = Column(Integer, nullable=False)
    puntaje_naturaleza = Column(Integer, nullable=False)
    habitabilidad = Column(Numeric(5, 2), nullable=False)
    estado_partida = Column(Enum("activa", "perdida_inhabitable", "ganada", "abandonada"), nullable=False)
    motivo_derrota = Column(String(200), nullable=True)
    fecha_inicio = Column(DateTime)
    fecha_fin = Column(DateTime, nullable=True)


class EventoDecision(Base):
    __tablename__ = "eventos_decision"
    id_evento = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=False)
    categoria = Column(Enum("industria", "pueblo", "naturaleza", "mixto"), nullable=False)
    activo = Column(Boolean, nullable=False)


class OpcionEvento(Base):
    __tablename__ = "opciones_evento"
    id_opcion = Column(Integer, primary_key=True, autoincrement=True)
    id_evento = Column(Integer, ForeignKey("eventos_decision.id_evento"), nullable=False)
    etiqueta = Column(String(120), nullable=False)
    descripcion = Column(String(500), nullable=False)
    delta_industria = Column(Integer, nullable=False)
    delta_pueblo = Column(Integer, nullable=False)
    delta_naturaleza = Column(Integer, nullable=False)
    delta_habitabilidad = Column(Numeric(5, 2), nullable=False)


def limpiar_error(err: Exception) -> str:
    msg = getattr(err, "orig", err)
    texto = str(msg)
    if isinstance(msg, OperationalError) and len(msg.args) > 1:
        texto = str(msg.args[1])
    elif hasattr(msg, "args") and len(msg.args) > 1:
        texto = str(msg.args[1])
    try:
        return texto.encode("latin1").decode("utf-8")
    except Exception:
        return texto

@app.get("/jugadores")
def listar_jugadores():
    db = SessionLocal()
    try:
        jugadores = db.query(Jugador).all()
        return jsonify([
            {
                "id_jugador": j.id_jugador,
                "nombre_usuario": j.nombre_usuario,
                "correo": j.correo,
                "estado_cuenta": j.estado_cuenta,
            }
            for j in jugadores
        ])
    finally:
        db.close()


@app.post("/jugadores")
def crear_jugador():
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre_usuario") or "").strip()
    correo = (data.get("correo") or "").strip()
    clave = data.get("contrasena") or "demo123"

    if not nombre or not correo:
        return jsonify({"error": "Nombre de usuario y correo son obligatorios."}), 400

    db = SessionLocal()
    try:
        nuevo = Jugador(
            nombre_usuario=nombre,
            correo=correo,
            contrasena_hash=hashlib.sha256(clave.encode("utf-8")).hexdigest(),
        )
        db.add(nuevo)
        db.flush()

        rol = db.query(RolSistema).filter_by(nombre_rol="jugador").first()
        if rol:
            db.add(JugadorRol(id_jugador=nuevo.id_jugador, id_rol=rol.id_rol))

        db.commit()
        return jsonify({
            "id_jugador": nuevo.id_jugador,
            "nombre_usuario": nuevo.nombre_usuario,
            "correo": nuevo.correo,
        }), 201
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.put("/jugadores/<int:id_jugador>")
def actualizar_jugador(id_jugador):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        jugador = db.query(Jugador).filter_by(id_jugador=id_jugador).first()
        if not jugador:
            return jsonify({"error": "Jugador no encontrado."}), 404

        if "correo" in data:
            jugador.correo = data["correo"].strip()
        if "estado_cuenta" in data:
            jugador.estado_cuenta = data["estado_cuenta"]

        db.commit()
        return jsonify({
            "id_jugador": jugador.id_jugador,
            "nombre_usuario": jugador.nombre_usuario,
            "correo": jugador.correo,
            "estado_cuenta": jugador.estado_cuenta,
        })
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.delete("/jugadores/<int:id_jugador>")
def eliminar_jugador(id_jugador):
    db = SessionLocal()
    try:
        jugador = db.query(Jugador).filter_by(id_jugador=id_jugador).first()
        if not jugador:
            return jsonify({"error": "Jugador no encontrado."}), 404
        db.delete(jugador)
        db.commit()
        return jsonify({"mensaje": f"Jugador {id_jugador} eliminado."})
    except IntegrityError:
        db.rollback()
        return jsonify({"error": "No se puede eliminar un jugador con compras o partidas registradas."}), 409
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.get("/catalogo")
def listar_catalogo():
    id_jugador = request.args.get("id_jugador", type=int)
    db = SessionLocal()
    try:
        items = db.query(CatalogoItem).filter_by(disponible=True).all()
        comprados = set()
        if id_jugador:
            filas = db.execute(
                text("SELECT id_item FROM inventario_jugador WHERE id_jugador = :jid"),
                {"jid": id_jugador},
            ).fetchall()
            comprados = {f[0] for f in filas}

        return jsonify([
            {
                "id_item": it.id_item,
                "codigo_sku": it.codigo_sku,
                "nombre": it.nombre,
                "tipo_item": it.tipo_item,
                "precio": float(it.precio),
                "moneda": it.moneda,
                "bonus_industria": it.bonus_industria,
                "bonus_pueblo": it.bonus_pueblo,
                "bonus_naturaleza": it.bonus_naturaleza,
                "estado": "COMPRADO" if it.id_item in comprados else "DISPONIBLE",
            }
            for it in items
        ])
    finally:
        db.close()


@app.get("/jugadores/<int:id_jugador>/inventario")
def obtener_inventario(id_jugador):
    db = SessionLocal()
    try:
        filas = db.execute(
            text("""
                SELECT i.id_inventario, c.nombre, c.tipo_item,
                       c.bonus_industria, c.bonus_pueblo, c.bonus_naturaleza
                FROM inventario_jugador i
                JOIN catalogo_items c ON c.id_item = i.id_item
                WHERE i.id_jugador = :jid
            """),
            {"jid": id_jugador},
        ).mappings().all()
        return jsonify([dict(f) for f in filas])
    finally:
        db.close()

@app.post("/compras")
def registrar_compra():
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        res = db.execute(
            text("CALL sp_registrar_compra(:jid, :iid, :metodo, :ref)"),
            {
                "jid": data.get("id_jugador"),
                "iid": data.get("id_item"),
                "metodo": data.get("metodo_pago", "tarjeta"),
                "ref": data.get("referencia_externa"),
            },
        ).mappings().first()
        db.commit()
        fila = dict(res)
        fila["monto"] = float(fila["monto"])
        return jsonify(fila), 201
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.post("/compras/<int:id_transaccion>/reembolso")
def reembolsar_compra(id_transaccion):
    db = SessionLocal()
    try:
        res = db.execute(
            text("CALL sp_reembolsar_compra(:txid)"),
            {"txid": id_transaccion},
        ).mappings().first()
        db.commit()
        return jsonify(dict(res))
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.post("/partidas")
def crear_partida():
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        res = db.execute(
            text("CALL sp_crear_partida(:jid, :invid)"),
            {
                "jid": data.get("id_jugador"),
                "invid": data.get("id_inventario"),
            },
        ).mappings().first()
        db.commit()
        fila = dict(res)
        fila["habitabilidad"] = float(fila["habitabilidad"])
        return jsonify(fila), 201
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.get("/partidas/<int:id_partida>")
def obtener_partida(id_partida):
    db = SessionLocal()
    try:
        p = db.query(Partida).filter_by(id_partida=id_partida).first()
        if not p:
            return jsonify({"error": "Partida no encontrada."}), 404
        return jsonify({
            "id_partida": p.id_partida,
            "id_jugador": p.id_jugador,
            "turno_actual": p.turno_actual,
            "puntaje_industria": p.puntaje_industria,
            "puntaje_pueblo": p.puntaje_pueblo,
            "puntaje_naturaleza": p.puntaje_naturaleza,
            "habitabilidad": float(p.habitabilidad),
            "estado_partida": p.estado_partida,
            "motivo_derrota": p.motivo_derrota,
        })
    finally:
        db.close()


@app.get("/jugadores/<int:id_jugador>/partida-activa")
def obtener_partida_activa_jugador(id_jugador):
    db = SessionLocal()
    try:
        p = db.query(Partida).filter_by(id_jugador=id_jugador, estado_partida="activa").first()
        if not p:
            return jsonify({"partida": None})
        return jsonify({
            "partida": {
                "id_partida": p.id_partida,
                "turno_actual": p.turno_actual,
                "puntaje_industria": p.puntaje_industria,
                "puntaje_pueblo": p.puntaje_pueblo,
                "puntaje_naturaleza": p.puntaje_naturaleza,
                "habitabilidad": float(p.habitabilidad),
                "estado_partida": p.estado_partida,
            }
        })
    finally:
        db.close()


@app.post("/partidas/<int:id_partida>/decision")
def aplicar_decision(id_partida):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        res = db.execute(
            text("CALL sp_aplicar_decision_turno(:pid, :evid, :opid, :turno)"),
            {
                "pid": id_partida,
                "evid": data.get("id_evento"),
                "opid": data.get("id_opcion"),
                "turno": data.get("numero_turno"),
            },
        ).mappings().first()
        db.commit()
        fila = dict(res)
        fila["habitabilidad"] = float(fila["habitabilidad"])
        return jsonify(fila)
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.post("/partidas/<int:id_partida>/abandonar")
def abandonar_partida(id_partida):
    data = request.get_json(silent=True) or {}
    db = SessionLocal()
    try:
        db.execute(
            text("CALL sp_abandonar_partida(:pid, :jid)"),
            {"pid": id_partida, "jid": data.get("id_jugador")},
        )
        db.commit()
        return jsonify({"mensaje": "Partida abandonada correctamente."})
    except SQLAlchemyError as e:
        db.rollback()
        return jsonify({"error": limpiar_error(e)}), 400
    finally:
        db.close()


@app.get("/jugadores/<int:id_jugador>/gasto-total")
def gasto_total_jugador(id_jugador):
    db = SessionLocal()
    try:
        total = db.execute(
            text("SELECT fn_total_gastado_jugador(:jid) AS total"),
            {"jid": id_jugador},
        ).scalar()
        return jsonify({"id_jugador": id_jugador, "total_gastado": float(total or 0)})
    finally:
        db.close()


@app.get("/ranking")
def ver_ranking():
    db = SessionLocal()
    try:
        filas = db.execute(text("SELECT * FROM vw_ranking_supervivencia")).mappings().all()
        resultado = []
        for f in filas:
            item = dict(f)
            item["mejor_habitabilidad"] = float(item["mejor_habitabilidad"] or 0)
            item["porcentaje_victorias"] = float(item["porcentaje_victorias"] or 0)
            resultado.append(item)
        return jsonify(resultado)
    finally:
        db.close()


@app.get("/eventos")
def listar_eventos():
    db = SessionLocal()
    try:
        eventos = db.query(EventoDecision).filter_by(activo=True).all()
        salida = []
        for ev in eventos:
            opciones = db.query(OpcionEvento).filter_by(id_evento=ev.id_evento).all()
            salida.append({
                "id_evento": ev.id_evento,
                "titulo": ev.titulo,
                "descripcion": ev.descripcion,
                "categoria": ev.categoria,
                "opciones": [
                    {
                        "id_opcion": op.id_opcion,
                        "etiqueta": op.etiqueta,
                        "descripcion": op.descripcion,
                    }
                    for op in opciones
                ],
            })
        return jsonify(salida)
    finally:
        db.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
