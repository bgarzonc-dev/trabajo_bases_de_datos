USE eco_circulo_db;

-- ============================================================================
-- 1. CUENTAS FICTICIAS DE PRUEBA (10 jugadores)
-- SHA2 aquí solo permite probar el CHECK de longitud.
-- En producción, las contraseñas deben procesarse con Argon2id o bcrypt desde el backend.
-- ============================================================================
INSERT INTO jugadores (nombre_usuario, correo, contrasena_hash) VALUES
('jugador_demo',   'demo1@example.com',     SHA2('clave-demo-1', 256)),
('jugador_prueba', 'demo2@example.com',     SHA2('clave-demo-2', 256)),
('analista_demo',  'demo3@example.com',     SHA2('clave-demo-3', 256)),
('eco_ana',        'ana@example.com',       SHA2('clave-demo-4', 256)),
('eco_carlos',     'carlos@example.com',    SHA2('clave-demo-5', 256)),
('eco_laura',      'laura@example.com',     SHA2('clave-demo-6', 256)),
('eco_mateo',      'mateo@example.com',     SHA2('clave-demo-7', 256)),
('eco_sofia',      'sofia@example.com',     SHA2('clave-demo-8', 256)),
('eco_diego',      'diego@example.com',     SHA2('clave-demo-9', 256)),
('eco_valentina',  'valentina@example.com', SHA2('clave-demo-10', 256));

-- ============================================================================
-- 2. ASIGNACIÓN DE ROLES (10 registros en jugador_roles)
-- ============================================================================
INSERT INTO jugador_roles (id_jugador, id_rol)
SELECT j.id_jugador, r.id_rol
FROM jugadores j
CROSS JOIN roles_sistema r
WHERE (
        j.nombre_usuario IN (
            'jugador_demo', 'jugador_prueba', 'eco_ana', 'eco_carlos',
            'eco_laura', 'eco_mateo', 'eco_sofia', 'eco_diego', 'eco_valentina'
        )
        AND r.nombre_rol = 'jugador'
      )
   OR (
        j.nombre_usuario = 'analista_demo'
        AND r.nombre_rol = 'analista'
      );

-- ============================================================================
-- 3. VARIABLES DE APOYO PARA COMPRAS Y PARTIDAS
-- ============================================================================
SELECT id_jugador INTO @id_jugador_demo   FROM jugadores WHERE nombre_usuario = 'jugador_demo';
SELECT id_jugador INTO @id_jugador_prueba FROM jugadores WHERE nombre_usuario = 'jugador_prueba';
SELECT id_jugador INTO @id_analista       FROM jugadores WHERE nombre_usuario = 'analista_demo';
SELECT id_jugador INTO @id_ana            FROM jugadores WHERE nombre_usuario = 'eco_ana';
SELECT id_jugador INTO @id_carlos         FROM jugadores WHERE nombre_usuario = 'eco_carlos';
SELECT id_jugador INTO @id_laura          FROM jugadores WHERE nombre_usuario = 'eco_laura';
SELECT id_jugador INTO @id_mateo          FROM jugadores WHERE nombre_usuario = 'eco_mateo';
SELECT id_jugador INTO @id_sofia          FROM jugadores WHERE nombre_usuario = 'eco_sofia';
SELECT id_jugador INTO @id_diego          FROM jugadores WHERE nombre_usuario = 'eco_diego';
SELECT id_jugador INTO @id_valentina      FROM jugadores WHERE nombre_usuario = 'eco_valentina';

SELECT id_item INTO @id_esc_1       FROM catalogo_items WHERE codigo_sku = 'ESC-001';
SELECT id_item INTO @id_escenario   FROM catalogo_items WHERE codigo_sku = 'ESC-002';
SELECT id_item INTO @id_esc_3       FROM catalogo_items WHERE codigo_sku = 'ESC-003';
SELECT id_item INTO @id_modificador FROM catalogo_items WHERE codigo_sku = 'MOD-001';
SELECT id_item INTO @id_mod_2       FROM catalogo_items WHERE codigo_sku = 'MOD-002';
SELECT id_item INTO @id_mod_3       FROM catalogo_items WHERE codigo_sku = 'MOD-003';
SELECT id_item INTO @id_mod_4       FROM catalogo_items WHERE codigo_sku = 'MOD-004';
SELECT id_item INTO @id_cosmetico   FROM catalogo_items WHERE codigo_sku = 'COS-001';
SELECT id_item INTO @id_cos_2       FROM catalogo_items WHERE codigo_sku = 'COS-002';
SELECT id_item INTO @id_cos_3       FROM catalogo_items WHERE codigo_sku = 'COS-003';

-- ============================================================================
-- 4. COMPRAS DE PRUEBA (11 completadas -> 10 activas en inventario tras reembolso)
-- ============================================================================
CALL sp_registrar_compra(@id_jugador_demo,   @id_escenario,   'promo',     'DEMO-COMPRA-0001');
CALL sp_registrar_compra(@id_jugador_demo,   @id_modificador, 'tarjeta',   'DEMO-COMPRA-0002');
CALL sp_registrar_compra(@id_jugador_prueba, @id_cosmetico,   'billetera', 'DEMO-COMPRA-0003');
CALL sp_registrar_compra(@id_ana,            @id_esc_1,       'tarjeta',   'DEMO-COMPRA-0004');
CALL sp_registrar_compra(@id_carlos,         @id_esc_3,       'pse',       'DEMO-COMPRA-0005');
CALL sp_registrar_compra(@id_laura,          @id_mod_2,       'billetera', 'DEMO-COMPRA-0006');
CALL sp_registrar_compra(@id_mateo,          @id_mod_3,       'tarjeta',   'DEMO-COMPRA-0007');
CALL sp_registrar_compra(@id_sofia,          @id_mod_4,       'pse',       'DEMO-COMPRA-0008');
CALL sp_registrar_compra(@id_diego,          @id_cos_2,       'promo',     'DEMO-COMPRA-0009');
CALL sp_registrar_compra(@id_valentina,      @id_cos_3,       'billetera', 'DEMO-COMPRA-0010');
CALL sp_registrar_compra(@id_ana,            @id_mod_2,       'tarjeta',   'DEMO-COMPRA-0011');

-- ============================================================================
-- 5. PRUEBA DE REEMBOLSO Y TRANSACCIÓN FALLIDA (genera auditoría automática)
-- ============================================================================
SELECT id_transaccion INTO @id_tx_reembolso
FROM transacciones
WHERE referencia_externa = 'DEMO-COMPRA-0011';

CALL sp_reembolsar_compra(@id_tx_reembolso);

INSERT INTO transacciones (id_jugador, id_item, monto, moneda, metodo_pago, estado_pago, referencia_externa)
VALUES (@id_carlos, @id_cos_2, 2500.00, 'COP', 'pse', 'pendiente', 'DEMO-FALLO-0012');

SET @id_tx_fallida = LAST_INSERT_ID();
CALL sp_marcar_transaccion_fallida(@id_tx_fallida);

-- ============================================================================
-- 6. CREACIÓN DE 10 PARTIDAS DE PRUEBA
-- ============================================================================
SELECT id_inventario INTO @id_inv_escenario
FROM inventario_jugador
WHERE id_jugador = @id_jugador_demo AND id_item = @id_escenario
ORDER BY id_inventario DESC LIMIT 1;

SELECT id_inventario INTO @inv_prueba    FROM inventario_jugador WHERE id_jugador = @id_jugador_prueba LIMIT 1;
SELECT id_inventario INTO @inv_ana       FROM inventario_jugador WHERE id_jugador = @id_ana            LIMIT 1;
SELECT id_inventario INTO @inv_carlos    FROM inventario_jugador WHERE id_jugador = @id_carlos         LIMIT 1;
SELECT id_inventario INTO @inv_laura     FROM inventario_jugador WHERE id_jugador = @id_laura          LIMIT 1;
SELECT id_inventario INTO @inv_mateo     FROM inventario_jugador WHERE id_jugador = @id_mateo          LIMIT 1;
SELECT id_inventario INTO @inv_sofia     FROM inventario_jugador WHERE id_jugador = @id_sofia          LIMIT 1;
SELECT id_inventario INTO @inv_diego     FROM inventario_jugador WHERE id_jugador = @id_diego          LIMIT 1;
SELECT id_inventario INTO @inv_valentina FROM inventario_jugador WHERE id_jugador = @id_valentina      LIMIT 1;

CALL sp_crear_partida(@id_jugador_demo,   @id_inv_escenario);
CALL sp_crear_partida(@id_jugador_prueba, @inv_prueba);
CALL sp_crear_partida(@id_ana,            @inv_ana);
CALL sp_crear_partida(@id_carlos,         @inv_carlos);
CALL sp_crear_partida(@id_laura,          @inv_laura);
CALL sp_crear_partida(@id_mateo,          @inv_mateo);
CALL sp_crear_partida(@id_sofia,          @inv_sofia);
CALL sp_crear_partida(@id_diego,          @inv_diego);
CALL sp_crear_partida(@id_valentina,      @inv_valentina);
CALL sp_crear_partida(@id_analista,       NULL);

-- Marcar la partida de analista_demo como abandonada para tener variedad de estados
SELECT id_partida INTO @id_partida_analista
FROM partidas
WHERE id_jugador = @id_analista AND estado_partida = 'activa'
LIMIT 1;

CALL sp_abandonar_partida(@id_partida_analista, @id_analista);

-- ============================================================================
-- 7. SIMULACIÓN DE 10 TURNOS EN LA PARTIDA 1 (10 filas en historial_decisiones)
-- ============================================================================
CALL sp_aplicar_decision_turno(1,  1,  2,  1);
CALL sp_aplicar_decision_turno(1,  2,  4,  2);
CALL sp_aplicar_decision_turno(1,  3,  7,  3);
CALL sp_aplicar_decision_turno(1,  4, 11,  4);
CALL sp_aplicar_decision_turno(1,  5, 14,  5);
CALL sp_aplicar_decision_turno(1,  6, 16,  6);
CALL sp_aplicar_decision_turno(1,  7, 21,  7);
CALL sp_aplicar_decision_turno(1,  8, 24,  8);
CALL sp_aplicar_decision_turno(1,  9, 25,  9);
CALL sp_aplicar_decision_turno(1, 10, 30, 10);
