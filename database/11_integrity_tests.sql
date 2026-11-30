USE eco_circulo_db;

-- Consultas de diagnóstico: cada resultado esperado debe ser cero filas,
-- salvo el resumen de conteos de la última consulta.

-- Inventario cuyo jugador/artículo no coincide con la transacción.
SELECT i.*
FROM inventario_jugador i
JOIN transacciones t ON t.id_transaccion=i.id_transaccion
WHERE i.id_jugador<>t.id_jugador OR i.id_item<>t.id_item;

-- Historial cuya opción no pertenece al evento registrado.
SELECT h.*
FROM historial_decisiones h
JOIN opciones_evento o ON o.id_opcion=h.id_opcion
WHERE h.id_evento<>o.id_evento;

-- Partidas con inventario de otro jugador.
SELECT p.*
FROM partidas p
JOIN inventario_jugador i ON i.id_inventario=p.id_inventario_activo
WHERE p.id_jugador<>i.id_jugador;

-- Partidas activas que ya deberían estar finalizadas por habitabilidad.
SELECT *
FROM partidas
WHERE estado_partida='activa' AND habitabilidad<=15;

-- Partidas finalizadas sin fecha de cierre o activas con fecha de cierre.
SELECT *
FROM partidas
WHERE (estado_partida='activa' AND fecha_fin IS NOT NULL)
   OR (estado_partida<>'activa' AND fecha_fin IS NULL);

-- Conteo de registros por tabla principal.
SELECT 'jugadores' tabla,COUNT(*) registros FROM jugadores
UNION ALL SELECT 'roles_sistema',COUNT(*) FROM roles_sistema
UNION ALL SELECT 'jugador_roles',COUNT(*) FROM jugador_roles
UNION ALL SELECT 'catalogo_items',COUNT(*) FROM catalogo_items
UNION ALL SELECT 'transacciones',COUNT(*) FROM transacciones
UNION ALL SELECT 'auditoria_transacciones',COUNT(*) FROM auditoria_transacciones
UNION ALL SELECT 'inventario_jugador',COUNT(*) FROM inventario_jugador
UNION ALL SELECT 'partidas',COUNT(*) FROM partidas
UNION ALL SELECT 'eventos_decision',COUNT(*) FROM eventos_decision
UNION ALL SELECT 'opciones_evento',COUNT(*) FROM opciones_evento
UNION ALL SELECT 'historial_decisiones',COUNT(*) FROM historial_decisiones;
