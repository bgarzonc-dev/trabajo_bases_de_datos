USE eco_circulo_db;
DELIMITER $$

CREATE PROCEDURE sp_registrar_compra(
    IN p_id_jugador INT,
    IN p_id_item INT,
    IN p_metodo_pago VARCHAR(25),
    IN p_referencia VARCHAR(80)
)
BEGIN
    DECLARE v_precio DECIMAL(12,2);
    DECLARE v_moneda CHAR(3);
    DECLARE v_disponible BOOLEAN;
    DECLARE v_id_tx INT;
    DECLARE v_id_inv INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM jugadores
                    WHERE id_jugador=p_id_jugador AND estado_cuenta='activo') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Jugador inexistente o suspendido.';
    END IF;

    IF EXISTS (SELECT 1 FROM inventario_jugador
                WHERE id_jugador=p_id_jugador AND id_item=p_id_item) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El jugador ya posee este artículo en su inventario.';
    END IF;

    SELECT precio,moneda,disponible
      INTO v_precio,v_moneda,v_disponible
      FROM catalogo_items
     WHERE id_item=p_id_item
     FOR UPDATE;

    IF v_disponible IS NULL OR v_disponible=FALSE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Artículo inexistente o no disponible.';
    END IF;

    IF p_metodo_pago NOT IN ('tarjeta','pse','billetera','promo') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Método de pago no válido.';
    END IF;

    IF p_referencia IS NULL OR CHAR_LENGTH(p_referencia)<5 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Referencia externa no válida.';
    END IF;

    INSERT INTO transacciones
      (id_jugador,id_item,monto,moneda,metodo_pago,estado_pago,referencia_externa)
    VALUES
      (p_id_jugador,p_id_item,v_precio,v_moneda,p_metodo_pago,'completada',p_referencia);

    SET v_id_tx=LAST_INSERT_ID();

    INSERT INTO inventario_jugador(id_jugador,id_item,id_transaccion)
    VALUES(p_id_jugador,p_id_item,v_id_tx);

    SET v_id_inv=LAST_INSERT_ID();

    COMMIT;

    SELECT v_id_tx AS id_transaccion,v_id_inv AS id_inventario,
           v_precio AS monto,v_moneda AS moneda,'completada' AS estado;
END$$

CREATE PROCEDURE sp_crear_partida(
    IN p_id_jugador INT,
    IN p_id_inventario INT
)
BEGIN
    DECLARE v_ind INT DEFAULT 0;
    DECLARE v_pue INT DEFAULT 0;
    DECLARE v_nat INT DEFAULT 0;
    DECLARE v_tipo VARCHAR(15);
    DECLARE v_id_partida INT;
    DECLARE v_hab DECIMAL(5,2);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM jugadores
                    WHERE id_jugador=p_id_jugador AND estado_cuenta='activo') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Jugador inexistente o suspendido.';
    END IF;

    IF EXISTS (SELECT 1 FROM partidas
                WHERE id_jugador=p_id_jugador AND estado_partida='activa') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El jugador ya tiene una partida activa en curso.';
    END IF;

    IF p_id_inventario IS NOT NULL THEN
        SELECT c.bonus_industria,c.bonus_pueblo,c.bonus_naturaleza,c.tipo_item
          INTO v_ind,v_pue,v_nat,v_tipo
          FROM inventario_jugador i
          JOIN catalogo_items c ON c.id_item=i.id_item
         WHERE i.id_inventario=p_id_inventario
           AND i.id_jugador=p_id_jugador
         FOR UPDATE;

        IF v_tipo IS NULL THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El artículo no pertenece al jugador.';
        END IF;
        IF v_tipo='cosmetico' THEN
            SET v_ind=0; SET v_pue=0; SET v_nat=0;
        END IF;
    END IF;

    SET v_ind=GREATEST(0,LEAST(100,50+v_ind));
    SET v_pue=GREATEST(0,LEAST(100,50+v_pue));
    SET v_nat=GREATEST(0,LEAST(100,50+v_nat));
    SET v_hab=fn_calcular_habitabilidad(70,
        v_ind-50,v_pue-50,v_nat-50,0);

    INSERT INTO partidas
      (id_jugador,id_inventario_activo,puntaje_industria,puntaje_pueblo,
       puntaje_naturaleza,habitabilidad)
    VALUES
      (p_id_jugador,p_id_inventario,v_ind,v_pue,v_nat,v_hab);

    SET v_id_partida=LAST_INSERT_ID();
    COMMIT;

    SELECT v_id_partida AS id_partida,'activa' AS estado_partida,
           v_ind AS industria,v_pue AS pueblo,v_nat AS naturaleza,
           v_hab AS habitabilidad;
END$$

CREATE PROCEDURE sp_aplicar_decision_turno(
    IN p_id_partida INT,
    IN p_id_evento INT,
    IN p_id_opcion INT,
    IN p_numero_turno INT
)
BEGIN
    DECLARE v_estado VARCHAR(25);
    DECLARE v_turno INT;
    DECLARE v_ind INT;
    DECLARE v_pue INT;
    DECLARE v_nat INT;
    DECLARE v_hab DECIMAL(5,2);
    DECLARE v_di INT;
    DECLARE v_dp INT;
    DECLARE v_dn INT;
    DECLARE v_dh DECIMAL(5,2);
    DECLARE v_nind INT;
    DECLARE v_npue INT;
    DECLARE v_nnat INT;
    DECLARE v_nhab DECIMAL(5,2);
    DECLARE v_hab_final DECIMAL(5,2);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT estado_partida,turno_actual,puntaje_industria,puntaje_pueblo,
           puntaje_naturaleza,habitabilidad
      INTO v_estado,v_turno,v_ind,v_pue,v_nat,v_hab
      FROM partidas
     WHERE id_partida=p_id_partida
     FOR UPDATE;

    IF v_estado IS NULL OR v_estado<>'activa' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='La partida no existe o no está activa.';
    END IF;

    IF p_numero_turno<>v_turno THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El número de turno no coincide con el turno actual.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM eventos_decision
                    WHERE id_evento=p_id_evento AND activo=TRUE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Evento inexistente o inactivo.';
    END IF;

    SELECT delta_industria,delta_pueblo,delta_naturaleza,delta_habitabilidad
      INTO v_di,v_dp,v_dn,v_dh
      FROM opciones_evento
     WHERE id_opcion=p_id_opcion AND id_evento=p_id_evento;

    IF v_di IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='La opción no pertenece al evento indicado.';
    END IF;

    SET v_nind=GREATEST(0,LEAST(100,v_ind+v_di));
    SET v_npue=GREATEST(0,LEAST(100,v_pue+v_dp));
    SET v_nnat=GREATEST(0,LEAST(100,v_nat+v_dn));

    SET v_nhab=fn_calcular_habitabilidad(
        v_hab,v_nind-v_ind,v_npue-v_pue,v_nnat-v_nat,v_dh
    );

    UPDATE partidas
       SET puntaje_industria=v_nind,
           puntaje_pueblo=v_npue,
           puntaje_naturaleza=v_nnat,
           habitabilidad=v_nhab,
           turno_actual=turno_actual+1
     WHERE id_partida=p_id_partida;

    SELECT habitabilidad,estado_partida
      INTO v_hab_final,v_estado
      FROM partidas WHERE id_partida=p_id_partida;

    INSERT INTO historial_decisiones
      (id_partida,id_evento,id_opcion,numero_turno,habitabilidad_resultante)
    VALUES
      (p_id_partida,p_id_evento,p_id_opcion,p_numero_turno,v_hab_final);

    -- Victoria: completar 10 decisiones y mantener los cuatro indicadores >= 60.
    IF v_estado='activa' AND p_numero_turno>=10 THEN
        IF v_nind>=60 AND v_npue>=60 AND v_nnat>=60 AND v_hab_final>=60 THEN
            UPDATE partidas
                SET estado_partida='ganada',turno_actual=10,fecha_fin=CURRENT_TIMESTAMP
            WHERE id_partida=p_id_partida;
        ELSE
            UPDATE partidas
                SET estado_partida='perdida_inhabitable',turno_actual=10,
                    motivo_derrota='Se completaron los 10 turnos sin alcanzar >= 60 en los 4 indicadores.',
                    fecha_fin=CURRENT_TIMESTAMP
            WHERE id_partida=p_id_partida;
        END IF;
    END IF;

    COMMIT;

    SELECT id_partida,turno_actual,puntaje_industria,puntaje_pueblo,
           puntaje_naturaleza,habitabilidad,estado_partida,fecha_fin
      FROM partidas WHERE id_partida=p_id_partida;
END$$

CREATE PROCEDURE sp_abandonar_partida(IN p_id_partida INT, IN p_id_jugador INT)
BEGIN
    UPDATE partidas
       SET estado_partida='abandonada',
           motivo_derrota='Partida abandonada por el jugador.',
           fecha_fin=CURRENT_TIMESTAMP
     WHERE id_partida=p_id_partida
       AND id_jugador=p_id_jugador
       AND estado_partida='activa';

    IF ROW_COUNT()=0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='No se pudo abandonar: partida inexistente, ajena o finalizada.';
    END IF;
END$$

CREATE PROCEDURE sp_marcar_transaccion_fallida(IN p_id_transaccion INT)
BEGIN
    DECLARE v_estado VARCHAR(15);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    START TRANSACTION;
    SELECT estado_pago INTO v_estado
      FROM transacciones WHERE id_transaccion=p_id_transaccion FOR UPDATE;
    IF v_estado IS NULL OR v_estado<>'pendiente' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Solo se pueden marcar como fallidas transacciones pendientes.';
    END IF;
    UPDATE transacciones SET estado_pago='fallida'
     WHERE id_transaccion=p_id_transaccion;
    COMMIT;
END$$

CREATE PROCEDURE sp_reembolsar_compra(IN p_id_transaccion INT)
BEGIN
    DECLARE v_estado VARCHAR(15);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    START TRANSACTION;
    SELECT estado_pago INTO v_estado
      FROM transacciones WHERE id_transaccion=p_id_transaccion FOR UPDATE;
    IF v_estado IS NULL OR v_estado<>'completada' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Solo se pueden reembolsar compras completadas.';
    END IF;

    -- Eliminar la entrega revoca el artículo; partidas que lo tenían equipado
    -- quedan con id_inventario_activo NULL por ON DELETE SET NULL.
    DELETE FROM inventario_jugador WHERE id_transaccion=p_id_transaccion;
    UPDATE transacciones
       SET estado_pago='reembolsada'
     WHERE id_transaccion=p_id_transaccion;
    COMMIT;
    SELECT p_id_transaccion AS id_transaccion,'reembolsada' AS estado;
END$$

DELIMITER ;

