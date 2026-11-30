USE eco_circulo_db;

-- 1. Inventario por jugador
SELECT j.nombre_usuario,c.nombre,c.tipo_item,i.fecha_adquisicion
FROM inventario_jugador i
JOIN jugadores j ON j.id_jugador=i.id_jugador
JOIN catalogo_items c ON c.id_item=i.id_item
ORDER BY j.nombre_usuario,i.fecha_adquisicion;

-- 2. Partidas activas
SELECT * FROM vw_resumen_partidas_activas;

-- 3. Ranking
SELECT * FROM vw_ranking_supervivencia
ORDER BY partidas_ganadas DESC,max_turnos_superados DESC;

-- 4. Resumen de ventas
SELECT * FROM vw_resumen_ventas_jugador;

-- 5. Historial cronológico de una partida
SELECT h.numero_turno,e.titulo,o.etiqueta,h.habitabilidad_resultante,h.fecha_decision
FROM historial_decisiones h
JOIN eventos_decision e ON e.id_evento=h.id_evento
JOIN opciones_evento o ON o.id_opcion=h.id_opcion
WHERE h.id_partida=1
ORDER BY h.numero_turno;

-- 6. Gasto de un jugador
SELECT fn_total_gastado_jugador(id_jugador) AS total_gastado
FROM jugadores
WHERE nombre_usuario='jugador_demo';

-- 7. Auditoría
SELECT a.*,t.referencia_externa
FROM auditoria_transacciones a
JOIN transacciones t ON t.id_transaccion=a.id_transaccion
ORDER BY a.fecha_cambio DESC;
