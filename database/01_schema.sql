-- ============================================================================
-- PROYECTO FINAL DE BASE DE DATOS - SEMESTRE 2026-II
-- Universidad Nacional de Colombia
-- Sistema: Eco-Circulo (Industria, Pueblo y Naturaleza)
-- Archivo: 01_schema.sql
-- Motor: MySQL 8.0+ (InnoDB, utf8mb4)
-- ============================================================================

DROP DATABASE IF EXISTS eco_circulo_db;
CREATE DATABASE eco_circulo_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE eco_circulo_db;

-- 1. Jugadores reales
CREATE TABLE jugadores (
    id_jugador INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(30) NOT NULL UNIQUE,
    correo VARCHAR(120) NOT NULL UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    estado_cuenta VARCHAR(15) NOT NULL DEFAULT 'activo',
    fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_jugadores_usuario CHECK (CHAR_LENGTH(TRIM(nombre_usuario)) >= 3),
    CONSTRAINT chk_jugadores_correo CHECK (CHAR_LENGTH(correo) >= 6 AND correo LIKE '%@%.%'),
    CONSTRAINT chk_jugadores_hash CHECK (CHAR_LENGTH(contrasena_hash) >= 20),
    CONSTRAINT chk_jugadores_estado CHECK (estado_cuenta IN ('activo', 'suspendido'))
) ENGINE=InnoDB;

-- 2. Roles de aplicacion
CREATE TABLE roles_sistema (
    id_rol INT AUTO_INCREMENT PRIMARY KEY,
    nombre_rol VARCHAR(25) NOT NULL UNIQUE,
    descripcion VARCHAR(200) NOT NULL,
    CONSTRAINT chk_roles_nombre CHECK (CHAR_LENGTH(nombre_rol) >= 3),
    CONSTRAINT chk_roles_desc CHECK (CHAR_LENGTH(descripcion) >= 5)
) ENGINE=InnoDB;

-- 3. Relacion N:M Jugadores <-> Roles
CREATE TABLE jugador_roles (
    id_jugador INT NOT NULL,
    id_rol INT NOT NULL,
    fecha_asignacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_jugador, id_rol),
    CONSTRAINT fk_jr_jugador FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE CASCADE,
    CONSTRAINT fk_jr_rol FOREIGN KEY (id_rol) REFERENCES roles_sistema(id_rol) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 4. Catalogo de tienda (escenarios, modificadores y cosmeticos)
CREATE TABLE catalogo_items (
    id_item INT AUTO_INCREMENT PRIMARY KEY,
    codigo_sku VARCHAR(30) NOT NULL UNIQUE,
    nombre VARCHAR(80) NOT NULL,
    tipo_item VARCHAR(15) NOT NULL,
    precio DECIMAL(12,2) NOT NULL,
    moneda CHAR(3) NOT NULL DEFAULT 'COP',
    bonus_industria INT NOT NULL DEFAULT 0,
    bonus_pueblo INT NOT NULL DEFAULT 0,
    bonus_naturaleza INT NOT NULL DEFAULT 0,
    disponible BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_items_sku CHECK (CHAR_LENGTH(codigo_sku) >= 3),
    CONSTRAINT chk_items_nombre CHECK (CHAR_LENGTH(nombre) >= 3),
    CONSTRAINT chk_items_tipo CHECK (tipo_item IN ('escenario', 'modificador', 'cosmetico')),
    CONSTRAINT chk_items_precio CHECK (precio >= 0.00),
    CONSTRAINT chk_items_moneda CHECK (moneda IN ('COP', 'USD')),
    CONSTRAINT chk_items_b_ind CHECK (bonus_industria BETWEEN -50 AND 50),
    CONSTRAINT chk_items_b_pue CHECK (bonus_pueblo BETWEEN -50 AND 50),
    CONSTRAINT chk_items_b_nat CHECK (bonus_naturaleza BETWEEN -50 AND 50)
) ENGINE=InnoDB;

-- 5. Transacciones reales de compra
CREATE TABLE transacciones (
    id_transaccion INT AUTO_INCREMENT PRIMARY KEY,
    id_jugador INT NOT NULL,
    id_item INT NOT NULL,
    monto DECIMAL(12,2) NOT NULL,
    moneda CHAR(3) NOT NULL DEFAULT 'COP',
    metodo_pago VARCHAR(25) NOT NULL,
    estado_pago VARCHAR(15) NOT NULL DEFAULT 'pendiente',
    referencia_externa VARCHAR(80) NOT NULL UNIQUE,
    fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tx_jugador FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE RESTRICT,
    CONSTRAINT fk_tx_item FOREIGN KEY (id_item) REFERENCES catalogo_items(id_item) ON DELETE RESTRICT,
    CONSTRAINT chk_tx_monto CHECK (monto >= 0.00),
    CONSTRAINT chk_tx_moneda CHECK (moneda IN ('COP', 'USD')),
    CONSTRAINT chk_tx_metodo CHECK (metodo_pago IN ('tarjeta', 'pse', 'billetera', 'promo')),
    CONSTRAINT chk_tx_estado CHECK (estado_pago IN ('pendiente', 'completada', 'fallida', 'reembolsada')),
    CONSTRAINT chk_tx_ref CHECK (CHAR_LENGTH(referencia_externa) >= 5)
) ENGINE=InnoDB;

-- 6. Auditoria de cambios en transacciones
CREATE TABLE auditoria_transacciones (
    id_auditoria INT AUTO_INCREMENT PRIMARY KEY,
    id_transaccion INT NOT NULL,
    estado_anterior VARCHAR(15) NOT NULL,
    estado_nuevo VARCHAR(15) NOT NULL,
    fecha_cambio DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_aud_tx FOREIGN KEY (id_transaccion) REFERENCES transacciones(id_transaccion) ON DELETE CASCADE,
    CONSTRAINT chk_aud_ant CHECK (estado_anterior IN ('pendiente', 'completada', 'fallida', 'reembolsada')),
    CONSTRAINT chk_aud_nvo CHECK (estado_nuevo IN ('pendiente', 'completada', 'fallida', 'reembolsada'))
) ENGINE=InnoDB;

-- 7. Inventario adquirido por el jugador (Relacion N:M Jugadores <-> Items via compra)
CREATE TABLE inventario_jugador (
    id_inventario INT AUTO_INCREMENT PRIMARY KEY,
    id_jugador INT NOT NULL,
    id_item INT NOT NULL,
    id_transaccion INT NOT NULL UNIQUE,
    fecha_adquisicion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_inv_jugador FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE RESTRICT,
    CONSTRAINT fk_inv_item FOREIGN KEY (id_item) REFERENCES catalogo_items(id_item) ON DELETE RESTRICT,
    CONSTRAINT fk_inv_tx FOREIGN KEY (id_transaccion) REFERENCES transacciones(id_transaccion) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 8. Partidas (habitabilidad inicial en 70.00; derrota critica <= 15.00)
CREATE TABLE partidas (
    id_partida INT AUTO_INCREMENT PRIMARY KEY,
    id_jugador INT NOT NULL,
    id_inventario_activo INT NULL,
    turno_actual INT NOT NULL DEFAULT 1,
    puntaje_industria INT NOT NULL DEFAULT 50,
    puntaje_pueblo INT NOT NULL DEFAULT 50,
    puntaje_naturaleza INT NOT NULL DEFAULT 50,
    habitabilidad DECIMAL(5,2) NOT NULL DEFAULT 70.00,
    estado_partida VARCHAR(25) NOT NULL DEFAULT 'activa',
    motivo_derrota VARCHAR(200) NULL,
    fecha_inicio DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_fin DATETIME NULL,
    CONSTRAINT fk_par_jugador FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE RESTRICT,
    CONSTRAINT fk_par_inv FOREIGN KEY (id_inventario_activo) REFERENCES inventario_jugador(id_inventario) ON DELETE SET NULL,
    CONSTRAINT chk_par_turno CHECK (turno_actual >= 1),
    CONSTRAINT chk_par_ind CHECK (puntaje_industria BETWEEN 0 AND 100),
    CONSTRAINT chk_par_pue CHECK (puntaje_pueblo BETWEEN 0 AND 100),
    CONSTRAINT chk_par_nat CHECK (puntaje_naturaleza BETWEEN 0 AND 100),
    CONSTRAINT chk_par_hab CHECK (habitabilidad BETWEEN 0.00 AND 100.00),
    CONSTRAINT chk_par_estado CHECK (estado_partida IN ('activa', 'perdida_inhabitable', 'ganada', 'abandonada')),
    CONSTRAINT chk_par_motivo CHECK (motivo_derrota IS NULL OR CHAR_LENGTH(motivo_derrota) >= 5),
    CONSTRAINT chk_par_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
) ENGINE=InnoDB;

-- 9. Eventos de decision
CREATE TABLE eventos_decision (
    id_evento INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(100) NOT NULL,
    descripcion TEXT NOT NULL,
    categoria VARCHAR(15) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_ev_titulo CHECK (CHAR_LENGTH(titulo) >= 4),
    CONSTRAINT chk_ev_desc CHECK (CHAR_LENGTH(descripcion) >= 10),
    CONSTRAINT chk_ev_cat CHECK (categoria IN ('industria', 'pueblo', 'naturaleza', 'mixto'))
) ENGINE=InnoDB;

-- 10. Opciones por evento
CREATE TABLE opciones_evento (
    id_opcion INT AUTO_INCREMENT PRIMARY KEY,
    id_evento INT NOT NULL,
    etiqueta VARCHAR(120) NOT NULL,
    delta_industria INT NOT NULL DEFAULT 0,
    delta_pueblo INT NOT NULL DEFAULT 0,
    delta_naturaleza INT NOT NULL DEFAULT 0,
    delta_habitabilidad DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    CONSTRAINT fk_op_evento FOREIGN KEY (id_evento) REFERENCES eventos_decision(id_evento) ON DELETE CASCADE,
    CONSTRAINT chk_op_etiq CHECK (CHAR_LENGTH(etiqueta) >= 3),
    CONSTRAINT chk_op_d_ind CHECK (delta_industria BETWEEN -50 AND 50),
    CONSTRAINT chk_op_d_pue CHECK (delta_pueblo BETWEEN -50 AND 50),
    CONSTRAINT chk_op_d_nat CHECK (delta_naturaleza BETWEEN -50 AND 50),
    CONSTRAINT chk_op_d_hab CHECK (delta_habitabilidad BETWEEN -50.00 AND 50.00)
) ENGINE=InnoDB;

-- 11. Historial de decisiones tomadas en cada turno
CREATE TABLE historial_decisiones (
    id_historial INT AUTO_INCREMENT PRIMARY KEY,
    id_partida INT NOT NULL,
    id_evento INT NOT NULL,
    id_opcion INT NOT NULL,
    numero_turno INT NOT NULL,
    habitabilidad_resultante DECIMAL(5,2) NOT NULL,
    fecha_decision DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_his_partida FOREIGN KEY (id_partida) REFERENCES partidas(id_partida) ON DELETE CASCADE,
    CONSTRAINT fk_his_evento FOREIGN KEY (id_evento) REFERENCES eventos_decision(id_evento) ON DELETE RESTRICT,
    CONSTRAINT fk_his_opcion FOREIGN KEY (id_opcion) REFERENCES opciones_evento(id_opcion) ON DELETE RESTRICT,
    CONSTRAINT chk_his_turno CHECK (numero_turno >= 1),
    CONSTRAINT chk_his_hab CHECK (habitabilidad_resultante BETWEEN 0.00 AND 100.00)
) ENGINE=InnoDB;