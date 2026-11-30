USE eco_circulo_db;

-- Roles de base de datos. Ejecutar con una cuenta administradora.
CREATE ROLE IF NOT EXISTS 'rol_backend_app';
CREATE ROLE IF NOT EXISTS 'rol_analista_lectura';
CREATE ROLE IF NOT EXISTS 'rol_admin_bd';

-- Backend: lectura de datos necesarios y ejecución de operaciones controladas.
GRANT SELECT ON eco_circulo_db.jugadores TO 'rol_backend_app';
GRANT SELECT, INSERT, UPDATE ON eco_circulo_db.jugadores TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.roles_sistema TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.jugador_roles TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.catalogo_items TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.transacciones TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.auditoria_transacciones TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.inventario_jugador TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.partidas TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.eventos_decision TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.opciones_evento TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.historial_decisiones TO 'rol_backend_app';

GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_registrar_compra TO 'rol_backend_app';
GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_crear_partida TO 'rol_backend_app';
GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_aplicar_decision_turno TO 'rol_backend_app';
GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_abandonar_partida TO 'rol_backend_app';
GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_marcar_transaccion_fallida TO 'rol_backend_app';
GRANT EXECUTE ON PROCEDURE eco_circulo_db.sp_reembolsar_compra TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.vw_resumen_partidas_activas TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.vw_ranking_supervivencia TO 'rol_backend_app';
GRANT SELECT ON eco_circulo_db.vw_resumen_ventas_jugador TO 'rol_backend_app';

-- Analista: únicamente vistas y consultas de lectura.
GRANT SELECT ON eco_circulo_db.vw_resumen_partidas_activas TO 'rol_analista_lectura';
GRANT SELECT ON eco_circulo_db.vw_ranking_supervivencia TO 'rol_analista_lectura';
GRANT SELECT ON eco_circulo_db.vw_resumen_ventas_jugador TO 'rol_analista_lectura';

-- Administrador de la aplicación: permisos amplios sobre el esquema.
GRANT ALL PRIVILEGES ON eco_circulo_db.* TO 'rol_admin_bd';

-- Los usuarios concretos se crean en el servidor y se asignan manualmente:
-- CREATE USER 'eco_backend'@'localhost' IDENTIFIED BY 'CAMBIAR_PASSWORD_SEGURA';
-- GRANT 'rol_backend_app' TO 'eco_backend'@'localhost';
-- SET DEFAULT ROLE 'rol_backend_app' TO 'eco_backend'@'localhost';
--
-- CREATE USER 'eco_analista'@'localhost' IDENTIFIED BY 'CAMBIAR_PASSWORD_SEGURA';
-- GRANT 'rol_analista_lectura' TO 'eco_analista'@'localhost';
-- SET DEFAULT ROLE 'rol_analista_lectura' TO 'eco_analista'@'localhost';
--
-- No usar root desde Flask.
