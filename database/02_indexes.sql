USE eco_circulo_db;

CREATE INDEX idx_tx_jugador_estado_fecha
  ON transacciones(id_jugador,estado_pago,fecha_creacion);
CREATE INDEX idx_tx_item_fecha
  ON transacciones(id_item,fecha_creacion);
CREATE INDEX idx_inv_jugador
  ON inventario_jugador(id_jugador,fecha_adquisicion);
CREATE INDEX idx_partidas_jugador_estado
  ON partidas(id_jugador,estado_partida,fecha_inicio);
CREATE INDEX idx_partidas_estado_hab
  ON partidas(estado_partida,habitabilidad);
CREATE INDEX idx_historial_partida_turno
  ON historial_decisiones(id_partida,numero_turno);
CREATE INDEX idx_eventos_activos_categoria
  ON eventos_decision(activo,categoria);
CREATE INDEX idx_opciones_evento
  ON opciones_evento(id_evento);
