USE eco_circulo_db;

INSERT INTO roles_sistema(nombre_rol,descripcion) VALUES
('jugador','Puede jugar, comprar y consultar su propio progreso'),
('moderador','Puede supervisar contenido y actividad de jugadores'),
('administrador','Administra catálogo, cuentas y configuración del sistema'),
('analista','Consulta estadísticas y reportes sin modificar información');

INSERT INTO catalogo_items
(codigo_sku,nombre,tipo_item,descripcion,precio,moneda,bonus_industria,bonus_pueblo,bonus_naturaleza)
VALUES
('ESC-001','Valle industrial','escenario','Escenario con industria desarrollada y presión ambiental.',12000,'COP',10,-5,-10),
('ESC-002','Comunidad sostenible','escenario','Escenario con comunidades organizadas y recursos compartidos.',15000,'COP',-5,12,8),
('ESC-003','Reserva natural','escenario','Escenario con ecosistemas prioritarios y baja intervención.',18000,'COP',-8,3,15),
('MOD-001','Tecnología limpia','modificador','Mejora la eficiencia productiva y reduce impactos.',8000,'COP',8,0,10),
('MOD-002','Programa social','modificador','Fortalece el bienestar y la participación comunitaria.',7000,'COP',0,12,3),
('MOD-003','Producción intensiva','modificador','Aumenta la capacidad industrial con costo ambiental.',5000,'COP',15,-3,-12),
('COS-001','Emblema verde','cosmetico','Elemento visual para el perfil del jugador.',2500,'COP',0,0,0),
('COS-002','Marco comunitario','cosmetico','Marco visual para el perfil del jugador.',2500,'COP',0,0,0),
('COS-003','Insignia pionero','cosmetico','Insignia visual de progreso.',3000,'COP',0,0,0),
('MOD-004','Restauración ecológica','modificador','Inversión en recuperación de ecosistemas.',9000,'COP',-2,3,15);

INSERT INTO eventos_decision(titulo,descripcion,categoria) VALUES
('Expansión de la fábrica','Una empresa propone ampliar su planta de producción en las afueras.','industria'),
('Escasez de agua','La comunidad reporta dificultades de acceso al agua potable.','pueblo'),
('Incendio forestal','Un incendio amenaza una zona de alto valor ecológico.','naturaleza'),
('Nuevo corredor vial','Se propone una vía que conectaría zonas productivas y residenciales.','mixto'),
('Empleo o conservación','Una inversión promete empleos, pero requiere intervenir un ecosistema.','mixto'),
('Jornada de reciclaje','Organizaciones locales proponen un programa de aprovechamiento de residuos.','pueblo'),
('Energía renovable','Existe financiación para instalar generación solar comunitaria.','industria'),
('Protección de humedales','Un humedal requiere medidas urgentes de protección.','naturaleza'),
('Transporte público','La ciudad puede ampliar rutas de transporte limpio.','mixto'),
('Conflicto por el suelo','Agricultores y constructoras disputan el uso de un terreno.','mixto');

INSERT INTO opciones_evento
(id_evento,etiqueta,descripcion,delta_industria,delta_pueblo,delta_naturaleza,delta_habitabilidad)
VALUES
(1,'Autorizar expansión','Aprobar la ampliación con controles básicos.',12,-5,-12,-4),
(1,'Exigir tecnología limpia','Autorizar con inversión en mitigación.',5,2,6,4),
(1,'Rechazar proyecto','Priorizar el estado actual del territorio.',-5,1,8,2),
(2,'Construir infraestructura','Invertir en redes de suministro.',-2,10,-2,5),
(2,'Racionamiento temporal','Distribuir el recurso mientras se atiende la emergencia.',0,-4,1,-3),
(2,'Proteger las fuentes','Restringir actividades que afectan las fuentes hídricas.',-3,5,10,6),
(3,'Respuesta inmediata','Movilizar recursos para controlar el incendio.',-2,5,8,5),
(3,'Ignorar alerta','No destinar recursos a la emergencia.',2,-5,-15,-10),
(3,'Restauración integral','Controlar el incendio y recuperar la zona.',-4,4,15,8),
(4,'Construcción acelerada','Construir sin estudios adicionales.',10,-4,-10,-3),
(4,'Diseño sostenible','Incluir pasos de fauna y transporte público.',5,6,7,6),
(4,'Cancelar corredor','Evitar la intervención territorial.',-5,2,5,2),
(5,'Aceptar inversión','Priorizar empleos y crecimiento productivo.',12,5,-15,-5),
(5,'Negociar condiciones','Exigir compensaciones sociales y ambientales.',5,7,5,6),
(5,'Proteger ecosistema','Rechazar la intervención.',-4,1,12,4),
(6,'Implementar programa','Financiar recolección y educación ambiental.',-2,9,8,6),
(6,'Campaña simbólica','Realizar una campaña de bajo presupuesto.',0,3,2,2),
(6,'No intervenir','Mantener el esquema actual.',0,-2,-4,-2),
(7,'Instalar paneles','Financiar generación solar.',6,4,10,7),
(7,'Mantener energía actual','No realizar la inversión.',2,0,-5,-2),
(7,'Alianza público-privada','Compartir costos y beneficios.',8,5,7,6),
(8,'Declarar protección','Restringir actividades de alto impacto.',-3,3,14,7),
(8,'Permitir explotación','Autorizar actividades económicas.',8,-2,-15,-7),
(8,'Restaurar y educar','Combinar recuperación y participación comunitaria.',-2,7,12,8),
(9,'Ampliar rutas limpias','Invertir en transporte público eléctrico.',5,9,8,7),
(9,'Priorizar vehículos privados','Ampliar capacidad vial para automóviles.',8,-3,-9,-4),
(9,'Plan mixto','Combinar transporte público y movilidad activa.',4,7,7,6),
(10,'Favorecer agricultura','Proteger producción local y suelo rural.',-2,8,6,5),
(10,'Favorecer construcción','Permitir desarrollo inmobiliario.',10,-4,-10,-4),
(10,'Mesa de concertación','Negociar un uso equilibrado del terreno.',3,7,4,5);
