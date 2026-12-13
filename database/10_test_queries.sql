USE eco_circulo_db;

-- 1. Inventario por jugador (JOIN)
SELECT j.nombre_usuario,
       c.nombre,
       c.tipo_item,
       i.fecha_adquisicion
FROM inventario_jugador i
JOIN jugadores j ON j.id_jugador = i.id_jugador
JOIN catalogo_items c ON c.id_item = i.id_item
ORDER BY j.nombre_usuario, i.fecha_adquisicion;

-- 2. Partidas activas (vista)
SELECT *
FROM vw_resumen_partidas_activas;

-- 3. Ranking de supervivencia (vista)
SELECT *
FROM vw_ranking_supervivencia
ORDER BY partidas_ganadas DESC, max_turnos_superados DESC;

-- 4. Resumen de ventas por jugador (vista)
SELECT *
FROM vw_resumen_ventas_jugador;

-- 5. Historial cronológico de una partida (JOIN)
SELECT h.numero_turno,
       e.titulo,
       o.etiqueta,
       h.habitabilidad_resultante,
       h.fecha_decision
FROM historial_decisiones h
JOIN eventos_decision e ON e.id_evento = h.id_evento
JOIN opciones_evento o ON o.id_opcion = h.id_opcion
WHERE h.id_partida = 1
ORDER BY h.numero_turno;

-- 6. Gasto de un jugador específico (función)
SELECT fn_total_gastado_jugador(id_jugador) AS total_gastado
FROM jugadores
WHERE nombre_usuario = 'jugador_demo';

-- 7. Auditoría de cambios en transacciones (JOIN)
SELECT a.*,
       t.referencia_externa
FROM auditoria_transacciones a
JOIN transacciones t ON t.id_transaccion = a.id_transaccion
ORDER BY a.fecha_cambio DESC;

-- 8. Ingresos y ventas completadas por tipo de artículo (JOIN + agregación)
SELECT c.tipo_item,
       COUNT(t.id_transaccion) AS total_ventas,
       SUM(t.monto) AS ingresos_totales,
       ROUND(AVG(t.monto), 2) AS ticket_promedio
FROM transacciones t
JOIN catalogo_items c ON c.id_item = t.id_item
WHERE t.estado_pago = 'completada'
GROUP BY c.tipo_item
ORDER BY ingresos_totales DESC;

-- 9. Eventos más frecuentes e impacto promedio en habitabilidad (JOIN + agregación)
SELECT e.titulo,
       e.categoria,
       COUNT(h.id_historial) AS veces_jugado,
       ROUND(AVG(h.habitabilidad_resultante), 2) AS habitabilidad_promedio
FROM historial_decisiones h
JOIN eventos_decision e ON e.id_evento = h.id_evento
GROUP BY e.id_evento, e.titulo, e.categoria
ORDER BY veces_jugado DESC, habitabilidad_promedio DESC;

-- 10. Resumen general de partidas por estado (agregación)
SELECT estado_partida,
       COUNT(*) AS cantidad_partidas,
       ROUND(AVG(habitabilidad), 2) AS habitabilidad_promedio,
       ROUND(AVG(turno_actual), 2) AS turno_promedio
FROM partidas
GROUP BY estado_partida
ORDER BY cantidad_partidas DESC;
