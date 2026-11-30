USE eco_circulo_db;
DELIMITER $$

-- Habitabilidad se actualiza a partir del valor anterior y del impacto real
-- de los cambios en los tres pilares, más el ajuste específico del evento.
CREATE FUNCTION fn_calcular_habitabilidad(
    p_hab_actual DECIMAL(5,2),
    p_delta_ind INT,
    p_delta_pue INT,
    p_delta_nat INT,
    p_delta_evento DECIMAL(5,2)
) RETURNS DECIMAL(5,2)
DETERMINISTIC
NO SQL
BEGIN
    DECLARE v_resultado DECIMAL(7,2);
    SET v_resultado = p_hab_actual
        + (p_delta_ind * 0.20)
        + (p_delta_pue * 0.30)
        + (p_delta_nat * 0.50)
        + p_delta_evento;

    IF v_resultado < 0 THEN SET v_resultado = 0; END IF;
    IF v_resultado > 100 THEN SET v_resultado = 100; END IF;

    RETURN ROUND(v_resultado,2);
END$$

CREATE FUNCTION fn_total_gastado_jugador(p_id_jugador INT)
RETURNS DECIMAL(14,2)
READS SQL DATA
BEGIN
    DECLARE v_total DECIMAL(14,2) DEFAULT 0;
    SELECT COALESCE(SUM(monto),0)
      INTO v_total
      FROM transacciones
     WHERE id_jugador = p_id_jugador
       AND estado_pago = 'completada';
    RETURN v_total;
END$$

DELIMITER ;
