USE eco_circulo_db;
DELIMITER $$

-- Impide equipar inventario que pertenezca a otro jugador.
CREATE TRIGGER trg_partida_validar_inventario_insert
BEFORE INSERT ON partidas
FOR EACH ROW
BEGIN
    DECLARE v_dueno INT;
    IF NEW.id_inventario_activo IS NOT NULL THEN
        SELECT id_jugador INTO v_dueno
          FROM inventario_jugador
         WHERE id_inventario = NEW.id_inventario_activo;
        IF v_dueno <> NEW.id_jugador THEN
            SIGNAL SQLSTATE '45000'
              SET MESSAGE_TEXT = 'El inventario equipado no pertenece al jugador.';
        END IF;
    END IF;
END$$

CREATE TRIGGER trg_partida_validar_inventario_update
BEFORE UPDATE ON partidas
FOR EACH ROW
BEGIN
    DECLARE v_dueno INT;
    IF NEW.id_inventario_activo IS NOT NULL THEN
        SELECT id_jugador INTO v_dueno
          FROM inventario_jugador
         WHERE id_inventario = NEW.id_inventario_activo;
        IF v_dueno <> NEW.id_jugador THEN
            SIGNAL SQLSTATE '45000'
              SET MESSAGE_TEXT = 'El inventario equipado no pertenece al jugador.';
        END IF;
    END IF;

    -- Derrota automática por habitabilidad crítica.
    IF NEW.habitabilidad <= 15 AND OLD.estado_partida = 'activa' THEN
        SET NEW.estado_partida = 'perdida_inhabitable';
        SET NEW.motivo_derrota = 'La habitabilidad descendió a 15 o menos.';
        SET NEW.fecha_fin = CURRENT_TIMESTAMP;
    ELSEIF (NEW.puntaje_industria = 0 OR NEW.puntaje_pueblo = 0 OR NEW.puntaje_naturaleza = 0) AND OLD.estado_partida = 'activa' THEN
        SET NEW.estado_partida = 'perdida_inhabitable';
        SET NEW.motivo_derrota = 'Colapso total (0) de uno de los tres pilares del ecosistema.';
        SET NEW.fecha_fin = CURRENT_TIMESTAMP;
    END IF;

    -- Las partidas finalizadas no pueden reabrirse.
    IF OLD.estado_partida <> 'activa' AND NEW.estado_partida <> OLD.estado_partida THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = 'No se puede cambiar el estado de una partida finalizada.';
    END IF;
END$$

CREATE TRIGGER trg_auditoria_transacciones
AFTER UPDATE ON transacciones
FOR EACH ROW
BEGIN
    IF OLD.estado_pago <> NEW.estado_pago THEN
        INSERT INTO auditoria_transacciones
          (id_transaccion,estado_anterior,estado_nuevo)
        VALUES
          (NEW.id_transaccion,OLD.estado_pago,NEW.estado_pago);
    END IF;
END$$

-- Una transacción reembolsada o fallida no puede conservar un artículo en inventario.
CREATE TRIGGER trg_transaccion_proteger_inventario
BEFORE UPDATE ON transacciones
FOR EACH ROW
BEGIN
    IF NEW.estado_pago IN ('reembolsada','fallida')
       AND OLD.estado_pago = 'completada'
       AND EXISTS (SELECT 1 FROM inventario_jugador
                    WHERE id_transaccion = OLD.id_transaccion) THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = 'Retire o gestione el artículo del inventario antes de cambiar el estado de pago.';
    END IF;
END$$

DELIMITER ;

