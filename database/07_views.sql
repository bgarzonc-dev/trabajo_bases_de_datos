USE eco_circulo_db;

CREATE OR REPLACE VIEW vw_resumen_partidas_activas AS
SELECT p.id_partida,p.id_jugador,j.nombre_usuario,p.turno_actual,
       p.puntaje_industria,p.puntaje_pueblo,p.puntaje_naturaleza,
       p.habitabilidad,p.fecha_inicio
FROM partidas p
JOIN jugadores j ON j.id_jugador=p.id_jugador
WHERE p.estado_partida='activa';

CREATE OR REPLACE VIEW vw_ranking_supervivencia AS
SELECT j.id_jugador,j.nombre_usuario,
       COUNT(p.id_partida) AS partidas_totales,
       SUM(p.estado_partida='ganada') AS partidas_ganadas,
       SUM(p.estado_partida='perdida_inhabitable') AS partidas_perdidas,
       COALESCE(MAX(p.turno_actual-1),0) AS max_turnos_superados,
       COALESCE(MAX(p.habitabilidad),0) AS mejor_habitabilidad,
       COALESCE(SUM(p.estado_partida='ganada'),0)*100
         / NULLIF(COUNT(p.id_partida),0) AS porcentaje_victorias
FROM jugadores j
LEFT JOIN partidas p ON p.id_jugador=j.id_jugador
GROUP BY j.id_jugador,j.nombre_usuario;

CREATE OR REPLACE VIEW vw_resumen_ventas_jugador AS
SELECT j.id_jugador,j.nombre_usuario,
       COUNT(t.id_transaccion) AS compras_registradas,
       SUM(t.estado_pago='completada') AS compras_completadas,
       SUM(t.estado_pago='pendiente') AS compras_pendientes,
       SUM(t.estado_pago='fallida') AS compras_fallidas,
       SUM(t.estado_pago='reembolsada') AS compras_reembolsadas,
       COALESCE(SUM(CASE WHEN t.estado_pago='completada' THEN t.monto ELSE 0 END),0)
         AS total_gastado
FROM jugadores j
LEFT JOIN transacciones t ON t.id_jugador=j.id_jugador
GROUP BY j.id_jugador,j.nombre_usuario;
