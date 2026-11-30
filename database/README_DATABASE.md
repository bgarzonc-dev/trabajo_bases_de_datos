# Eco-Círculo — Base de datos

## Requisitos
- MySQL 8.0.16 o superior.
- Motor InnoDB.
- Cliente recomendado: MySQL Workbench.
- Ejecutar con un usuario administrador durante la instalación.

## Instalación limpia
Ejecutar los archivos en este orden, cada uno completo:

1. `00_reset_database.sql`
2. `01_schema.sql`
3. `02_indexes.sql`
4. `03_seed_data.sql`
5. `04_functions.sql`
6. `05_triggers.sql`
7. `06_procedures.sql`
8. `07_views.sql`
9. `08_security.sql`
10. `09_test_data.sql`
11. `10_test_queries.sql`
12. `11_integrity_tests.sql`

`00_reset_database.sql` elimina la base de datos existente. No ejecutarlo en una instalación que contenga información que se quiera conservar.

## Reglas de negocio implementadas
- La compra de demostración se registra como completada y genera una fila de inventario en una misma transacción.
- Cada fila de inventario debe corresponder al mismo jugador y artículo de su transacción.
- Solo un jugador activo puede comprar o iniciar partidas.
- Los cosméticos no aportan bonificaciones a los pilares.
- Los pilares están limitados entre 0 y 100.
- La habitabilidad se limita entre 0 y 100.
- La habitabilidad cambia según los deltas efectivos de los pilares: industria 20%, pueblo 30%, naturaleza 50%, más el delta específico del evento.
- Habitabilidad <= 15 provoca derrota automática.
- Una partida gana al completar al menos 10 decisiones y terminar con los tres pilares y la habitabilidad en 60 o más.
- Solo se permite una decisión por turno y la opción debe pertenecer al evento.
- Una partida finalizada no puede reabrirse.
- El ranking se calcula a partir de las partidas registradas.
- El total gastado suma transacciones actualmente completadas.

## Seguridad
- No utilizar root desde el backend.
- Crear usuarios reales con contraseñas seguras y asignarles los roles definidos en `08_security.sql`.
- Los hashes de `09_test_data.sql` son únicamente datos ficticios para pruebas. La aplicación debe usar Argon2id o bcrypt para contraseñas reales.
- Los métodos de pago son simulados; no se integra una pasarela real.

## Notas de implementación
- La función de habitabilidad recibe el valor anterior y los cambios efectivos de los tres pilares.
- El procedimiento de compra simula la aprobación del pago. Una integración real con pasarela requerirá adaptar el flujo de confirmación.
- La eliminación de transacciones con auditoría está restringida para preservar el historial.
- La baja de jugadores no debe borrar transacciones ni auditoría.
- Los procedimientos controlan sus propias transacciones; el backend debe llamarlos como operaciones completas y no envolverlos en otra transacción.
- `CHECK` requiere MySQL 8.0.16 o posterior.
