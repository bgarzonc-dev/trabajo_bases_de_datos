USE eco_circulo_db;

-- CUENTAS FICTICIAS DE PRUEBA. SHA2 aquí solo permite probar el CHECK de longitud.
-- En producción, las contraseñas deben procesarse con Argon2id o bcrypt desde el backend.
INSERT INTO jugadores(nombre_usuario,correo,contrasena_hash) VALUES
('jugador_demo','demo1@example.com',SHA2('clave-demo-1',256)),
('jugador_prueba','demo2@example.com',SHA2('clave-demo-2',256)),
('analista_demo','demo3@example.com',SHA2('clave-demo-3',256));

INSERT INTO jugador_roles(id_jugador,id_rol)
SELECT j.id_jugador,r.id_rol
FROM jugadores j CROSS JOIN roles_sistema r
WHERE (j.nombre_usuario IN ('jugador_demo','jugador_prueba') AND r.nombre_rol='jugador')
   OR (j.nombre_usuario='analista_demo' AND r.nombre_rol='analista');

-- Las compras de prueba se crean mediante el procedimiento para mantener consistencia.
SELECT id_jugador INTO @id_jugador_demo
FROM jugadores WHERE nombre_usuario='jugador_demo';

SELECT id_jugador INTO @id_jugador_prueba
FROM jugadores WHERE nombre_usuario='jugador_prueba';

SELECT id_item INTO @id_escenario
FROM catalogo_items WHERE codigo_sku='ESC-002';

SELECT id_item INTO @id_modificador
FROM catalogo_items WHERE codigo_sku='MOD-001';

SELECT id_item INTO @id_cosmetico
FROM catalogo_items WHERE codigo_sku='COS-001';

CALL sp_registrar_compra(@id_jugador_demo,@id_escenario,'promo','DEMO-COMPRA-0001');
CALL sp_registrar_compra(@id_jugador_demo,@id_modificador,'tarjeta','DEMO-COMPRA-0002');
CALL sp_registrar_compra(@id_jugador_prueba,@id_cosmetico,'billetera','DEMO-COMPRA-0003');

SELECT id_inventario INTO @id_inv_escenario
FROM inventario_jugador
WHERE id_jugador=@id_jugador_demo AND id_item=@id_escenario
ORDER BY id_inventario DESC LIMIT 1;

CALL sp_crear_partida(@id_jugador_demo,@id_inv_escenario);
