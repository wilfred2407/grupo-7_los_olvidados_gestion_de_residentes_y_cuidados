-- USE b1wb0gm9ri14u7s5jq6z; <-- base de datos.
-- Valores de las tablas

insert into personal (nombres, apellidos, telefono, id_cargo) values
('Carla', 'Mamani', '71234501', 2),
('Luis', 'Quispe', '71234502', 3),
('Ana', 'Flores', '71234503', 3),
('Jorge', 'Condori', '71234504', 3),
('Maria', 'Choque', '71234505', 4),
('Pedro', 'Rojas', '71234506', 4),
('Rosa', 'Vargas', '71234507', 4),
('Diego', 'Apaza', '71234508', 4),
('Elena', 'Gutierrez', '61234509', 5),
('Mario', 'Ticona', '61234510', 5);

-- usuario (la contraseña de todos es clave1234)
insert into usuario (nombre_usuario, contrasena, estado, id_rol, id_personal) values
('enfer', sha2('enfer1234', 256), 'activo', 2, 2),
('medic', sha2('medic1234', 256), 'activo', 3, 3),
('cuida', sha2('cuida1234', 256), 'activo', 3, 4);

-- residente
insert into residente (ci_residente, nombres, apellidos, fecha_nac, id_habitacion, cama) values
('1023451', 'Juana', 'Poma', '1940-03-12', 1, 'a'),
('1023452', 'Alberto', 'Lima', '1938-07-25', 2, 'a'),
('1023453', 'Teresa', 'Cruz', '1945-01-09', 3, 'a'),
('1023454', 'Hugo', 'Salinas', '1942-11-30', 4, 'a'),
('1023455', 'Felipa', 'Huanca', '1936-05-18', 5, 'a'),
('1023456', 'Ramiro', 'Soliz', '1948-09-02', 6, 'a'),
('1023457', 'Carmen', 'Nina', '1943-12-14', 7, 'a'),
('1023458', 'Victor', 'Arce', '1939-04-21', 8, 'a'),
('1023459', 'Lidia', 'Paredes', '1947-08-07', 9, 'a'),
('1023460', 'Oscar', 'Medina', '1950-02-16', 10, 'a');

-- plan_atencion
insert into plan_atencion (descripcion, fecha_inicio, fecha_fin, id_residente) values
('Control de presion arterial', '2022-01-10', null, 1),
('Dieta baja en azucar', '2021-02-05', null, 2),
('Fisioterapia de rodillas', '2022-03-12', '2022-09-12', 3),
('Caminatas diarias', '2023-04-01', null, 4),
('Ayuda para alimentarse', '2021-05-15', null, 5),
('Ejercicios de memoria', '2023-06-03', null, 6),
('Control de peso', '2021-07-20', null, 7),
('Terapia respiratoria', '2021-08-08', '2026-11-08', 8),
('Cuidado de la piel', '2022-09-01', null, 9),
('Control de la vista', '2023-10-14', null, 10);

-- cuidado
insert into cuidado (descripcion, horario, id_residente, id_personal) values
('Tomar la presion arterial', '08:00, 20:00', 1, 3),
('Medir el azucar en la sangre', '07:00', 2, 4),
('Ejercicios para las rodillas', '10:00', 3, 5),
('Acompañar en la caminata', '16:00', 4, 6),
('Ayudar en las comidas', '08:00, 13:00, 19:00', 5, 7),
('Juegos de memoria', '15:00', 6, 8),
('Registrar el peso', '09:00', 7, 9),
('Nebulizacion indicada', '11:00, 17:00', 8, 3),
('Aplicar crema hidratante', '09:00, 21:00', 9, 6),
('Limpiar y revisar los lentes', '08:30', 10, 7);

-- asignacion_turno (quedan con id 1 al 10)
insert into asignacion_turno (fecha, id_personal, id_turno) values
('2026-12-07', 3, 1),
('2026-12-07', 4, 2),
('2026-12-07', 5, 3),
('2026-12-08', 6, 1),
('2026-12-08', 7, 2),
('2026-12-08', 8, 3),
('2026-12-09', 9, 1),
('2026-12-09', 3, 2),
('2026-12-10', 4, 1),
('2026-12-10', 6, 3);

-- asistencia
insert into asistencia (id_asignacion, hora_ingreso, hora_salida, motivo) values
(1, '06:00', '14:00', null),
(2, '14:00', '22:00', null),
(3, '22:00', '06:00', null),
(4, '06:00', '14:00', null),
(5, '14:00', '18:00', 'permiso'),
(6, '22:00', '06:00', null),
(7, '06:00', '14:00', null),
(8, '14:00', '22:00', null),
(9, '06:00', '10:00', 'emergencia'),
(10, '22:00', '06:00', null);

-- donacion
insert into donacion (fecha, monto, tipo, donante, detalle, id_fuente, id_personal) values
('2026-12-01', 500, 'dinero', 'Julia Perez', null, 2, 1),
('2026-12-02', 1200, 'dinero', null, null, 1, 1),
('2026-12-03', 300, 'especie', 'Carlos Luna', '10 bolsas de arroz', 2, 1),
('2026-12-04', 800, 'especie', null, 'Medicamentos varios', 3, 1),
('2026-12-05', 150, 'dinero', 'Sofia Rios', null, 2, 1),
('2026-12-06', 2000, 'dinero', null, null, 3, 1),
('2026-12-07', 450, 'especie', null, 'Frazadas y ropa', 1, 1),
('2026-12-08', 250, 'especie', 'Marta Vega', 'Pañales para adulto', 2, 1),
('2026-12-09', 1000, 'dinero', null, null, 1, 1),
('2026-12-10', 600, 'especie', null, 'Productos de limpieza', 3, 1);

-- feriado (el script ya tiene 2, con estos 8 son 10)
insert into feriado (fecha) values
('2026-08-06'), ('2026-11-02'), ('2027-01-22'), ('2027-05-01'),
('2027-06-21'), ('2027-08-06'), ('2027-11-02'), ('2027-12-25');
