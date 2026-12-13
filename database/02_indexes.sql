USE eco_circulo_db; 
-- 1. Acelera la consulta de compras por jugador filtradas por estado (usado en fn_total_gastado_jugador y vw_resumen_ventas_jugador) y ordenadas por fecha. 
CREATE INDEX idx_tx_jugador_estado_fecha ON transacciones(id_jugador, estado_pago, fecha_creacion); 

-- 2. Optimiza los reportes de ventas por artículo del catálogo y el análisis temporal de demanda por ítem. 
CREATE INDEX idx_tx_item_fecha ON transacciones(id_item, fecha_creacion); 

-- 3. Agiliza la carga del inventario propio de cada jugador ordenado cronológicamente por fecha de adquisición. 
CREATE INDEX idx_inv_jugador ON inventario_jugador(id_jugador, fecha_adquisicion); 

-- 4. Optimiza la validación de partida activa única por jugador en sp_crear_partida y la consulta de historial de partidas por usuario. 
CREATE INDEX idx_partidas_jugador_estado ON partidas(id_jugador, estado_partida, fecha_inicio); 

-- 5. Acelera el filtrado de partidas activas en vw_resumen_partidas_activas y la búsqueda de partidas por nivel de habitabilidad. 
CREATE INDEX idx_partidas_estado_hab ON partidas(estado_partida, habitabilidad); 

-- 6. Optimiza la reconstrucción cronológica de decisiones turno a turno dentro de una partida específica. 
CREATE INDEX idx_historial_partida_turno ON historial_decisiones(id_partida, numero_turno); 

-- 7. Acelera la selección de eventos habilitados (activo = TRUE) filtrados por categoría temática durante el juego. 
CREATE INDEX idx_eventos_activos_categoria ON eventos_decision(activo, categoria); 

-- 8. Optimiza el JOIN y la búsqueda de opciones disponibles para un evento dado al mostrar decisiones o validar en sp_aplicar_decision_turno. 
CREATE INDEX idx_opciones_evento ON opciones_evento(id_evento);