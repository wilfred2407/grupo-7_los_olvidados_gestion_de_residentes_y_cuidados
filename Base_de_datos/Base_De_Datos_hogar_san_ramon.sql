-- =====================================================
-- Base de datos: Hogar San Ramón (VERSION NUEVA)
-- Script con las 13 tablas
-- CAMBIOS DE ESTA VERSION:
--  1) Tabla NUEVA asignacion_turno: guarda la FECHA, la persona y el turno asignado.
--     (el turno sigue siendo una lista fija: Mañana, Tarde, Noche)
--  2) La tabla asistencia ya NO tiene fecha: ahora apunta a una asignacion_turno
--     (la fecha se ve en la asignacion). Se agrega el campo "motivo".
--  3) Regla de las 6 horas: no se puede guardar una asistencia con menos de 6 horas
--     trabajadas, salvo que tenga motivo (licencia, permiso o emergencia).
--  4) La tabla personal ya NO tiene id_turno (el turno se asigna por fecha).
--  5) Tablas NUEVAS: fuente_donacion y donacion (con sus validaciones).
-- =====================================================

-- base de datos: hogar san ramon;
-- USE b1wb0gm9ri14u7s5jq6z;



-- ----------------- BORRAR TABLAS (para poder volver a ejecutar el script) -----------------
-- se desactiva la revision de llaves foraneas solo para poder borrar en cualquier orden
-- Esto borra todos los datos de las tablas
SET FOREIGN_KEY_CHECKS = 0;
drop table if exists donacion;
drop table if exists fuente_donacion;
drop table if exists asistencia;
drop table if exists asignacion_turno;
drop table if exists cuidado;
drop table if exists plan_atencion;
drop table if exists residente;
drop table if exists usuario;
drop table if exists personal;
drop table if exists turno;
drop table if exists habitacion;
drop table if exists cargo;
drop table if exists rol;
SET FOREIGN_KEY_CHECKS = 1;

-- primero se crean las tablas que no dependen de otras
-- y despues las que tienen llaves foraneas (foreign key)

-- ----------------- TABLA 1: rol -----------------
create table rol (
id_rol int primary key auto_increment,
nombre_rol varchar (15) not null unique,
CONSTRAINT chk_rol_nombre_largo CHECK (CHAR_LENGTH(TRIM(nombre_rol)) >= 7)
);
-- 15 en nombre_rol porque los nombres de los roles son cortos (administración, enfermeria, cuidador)

-- ----------------- TABLA 2: cargo -----------------
create table cargo (
id_cargo int primary key auto_increment,
nombre_cargo varchar (25) not null unique,
CONSTRAINT chk_cargo_nombre_largo CHECK (CHAR_LENGTH(TRIM(nombre_cargo)) >= 5)
);
-- 25 en nombre_cargo porque los cargos no tienen nombres muy largos

-- ----------------- TABLA 3: habitacion -----------------
create table habitacion (
id_habitacion int primary key auto_increment,
numero int not null unique,
CONSTRAINT chk_habitacion_numero CHECK (numero > 0 AND numero <= 300)
);
-- el numero de habitacion es unico, no puede haber dos habitaciones con el mismo número
-- y debe estar entre 1 y 300

-- ----------------- TABLA 4: turno -----------------
create table turno (
id_turno int primary key auto_increment,
nombre_turno varchar (15) not null unique,
hora_inicio time not null,
hora_fin time not null,
CONSTRAINT chk_turno_nombre_largo CHECK (CHAR_LENGTH(TRIM(nombre_turno)) >= 4),
CONSTRAINT chk_turno_horas CHECK (hora_inicio <> hora_fin)
);
-- el turno es un horario fijo (Mañana, Tarde, Noche): es una lista, NO tiene fecha
-- (la fecha va en la tabla asignacion_turno, así no se repite Mañana, Tarde y Noche todos los dias)
-- la hora de inicio debe ser diferente de la hora de finalizacion
-- (el turno de noche termina al dia siguiente, por eso no se compara que fin sea mayor que inicio)

-- ----------------- TABLA 5: personal -----------------
create table personal (
id_personal int primary key auto_increment,
nombres varchar (40) not null,
apellidos varchar (30) not null,
telefono varchar (8) not null,
id_cargo int not null,
foreign key (id_cargo) references cargo (id_cargo),
CONSTRAINT chk_personal_nombres_largo CHECK (CHAR_LENGTH(TRIM(nombres)) >= 3),
CONSTRAINT chk_personal_apellidos_largo CHECK (CHAR_LENGTH(TRIM(apellidos)) >= 3),
CONSTRAINT chk_personal_telefono CHECK (telefono REGEXP '^[67][0-9]{7}$')
);
-- 40 en nombres porque algunos tienen hasta 3 nombres, 30 en apellidos y 8 en telefono
-- el cargo es una tabla aparte (normalizacion)
-- el turno de cada persona ya no se guarda aqui: se asigna por fecha en asignacion_turno

-- ----------------- TABLA 6: usuario -----------------
create table usuario (
id_usuario int primary key auto_increment,
nombre_usuario varchar (15) not null unique,
contrasena varchar (64) not null,
estado varchar (10) not null,
id_rol int not null,
id_personal int not null unique,
foreign key (id_rol) references rol (id_rol),
foreign key (id_personal) references personal (id_personal),
CONSTRAINT chk_usuario_nombre_largo CHECK (CHAR_LENGTH(TRIM(nombre_usuario)) >= 4),
CONSTRAINT chk_usuario_contrasena_largo CHECK (CHAR_LENGTH(TRIM(contrasena)) >= 8),
CONSTRAINT chk_usuario_estado CHECK (estado IN ('activo', 'inactivo'))
);
-- 64 en contrasena porque se guarda encriptada con sha2 (la encriptacion ocupa 64 caracteres)
-- estado es "activo" o "inactivo", por eso 10
-- id_personal es unico: cada persona del personal tiene un solo usuario (relacion 1 a 1)

-- ----------------- TABLA 7: residente -----------------
create table residente (
id_residente int primary key auto_increment,
ci_residente varchar (11) not null unique,
nombres varchar (40) not null,
apellidos varchar (30) not null,
fecha_nac date not null,
id_habitacion int not null,
cama char (1) not null,
foreign key (id_habitacion) references habitacion (id_habitacion),
CONSTRAINT uq_residente_cama UNIQUE (id_habitacion, cama),
CONSTRAINT chk_residente_cama CHECK (cama IN ('a', 'b', 'c', 'd')),
CONSTRAINT chk_residente_ci CHECK (ci_residente REGEXP '^[0-9]{6,8}([A-Za-z][A-Za-z0-9]{1,2}|[0-9][A-Za-z][A-Za-z0-9]?|[0-9][0-9][A-Za-z])?$'),
CONSTRAINT chk_residente_nombres_largo CHECK (CHAR_LENGTH(TRIM(nombres)) >= 3),
CONSTRAINT chk_residente_apellidos_largo CHECK (CHAR_LENGTH(TRIM(apellidos)) >= 3),
CONSTRAINT chk_residente_fecha_nac CHECK (fecha_nac < '2000-01-01')
);
-- 11 en ci porque algunos carnets tienen extension, y el carnet no se puede repetir
-- la habitacion es una tabla aparte (normalizacion)
-- una habitacion admite maximo 4 residentes: cada uno ocupa una cama (a, b, c o d), por ejemplo 1a, 1b, 1c, 1d
-- el par (id_habitacion, cama) es unico: dos residentes no pueden ocupar la misma cama de la misma habitacion

-- ----------------- TABLA 8: plan_atencion -----------------
create table plan_atencion (
id_plan int primary key auto_increment,
descripcion varchar (200) not null,
fecha_inicio date not null,
fecha_fin date null,
id_residente int not null,
foreign key (id_residente) references residente (id_residente),
CONSTRAINT chk_plan_descripcion_largo CHECK (CHAR_LENGTH(TRIM(descripcion)) >= 5),
CONSTRAINT chk_plan_fecha_inicio CHECK (fecha_inicio BETWEEN '2020-01-01' AND '2030-12-31'),
CONSTRAINT chk_plan_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);
-- un residente puede tener varios planes de atencion con el tiempo (relacion 1 a muchos)
-- la fecha de inicio tiene un limite: debe estar entre 2020-01-01 y 2030-12-31
-- fecha_fin puede quedar vacia si el plan todavia sigue vigente
-- si se registra una fecha de finalizacion, no puede ser anterior a la fecha de inicio

-- ----------------- TABLA 9: cuidado -----------------
create table cuidado (
id_cuidado int primary key auto_increment,
descripcion varchar (250) not null,
horario varchar (30) not null,                 -- hasta 4 horas HH:MM separadas por coma (ejemplo 08:00, 14:00, 20:00)
id_residente int not null,
id_personal int not null,
foreign key (id_residente) references residente (id_residente),
foreign key (id_personal) references personal (id_personal),
CONSTRAINT chk_cuidado_descripcion_largo CHECK (CHAR_LENGTH(TRIM(descripcion)) >= 10),
CONSTRAINT chk_cuidado_horario_largo CHECK (CHAR_LENGTH(TRIM(horario)) >= 5)
);
-- 250 en descripcion para poder escribir bien que cuidado se le aplica al residente
-- y que persona del personal es la responsable de aplicarlo

-- ----------------- TABLA 10 (NUEVA): asignacion_turno -----------------
create table asignacion_turno (
id_asignacion int primary key auto_increment,
fecha date not null,
id_personal int not null,
id_turno int not null,
foreign key (id_personal) references personal (id_personal),
foreign key (id_turno) references turno (id_turno),
CONSTRAINT uq_asignacion_persona_dia UNIQUE (id_personal, fecha),
CONSTRAINT chk_asignacion_fecha CHECK (fecha BETWEEN '2020-01-01' AND '2030-12-31')
);
-- aqui se guarda QUE FECHA y EN QUE TURNO se le asigna a cada persona
-- una persona solo puede tener un turno por dia (el par id_personal + fecha es unico)
-- la fecha debe estar entre 2020-01-01 y 2030-12-31
-- esta tabla sirve para ver cuantas personas cubren cada turno (parte de matematicas)

-- ----------------- TABLA 11: asistencia (MODIFICADA) -----------------
create table asistencia (
id_asistencia int primary key auto_increment,
id_asignacion int not null,
hora_ingreso time not null,
hora_salida time null,
motivo varchar (10) null,
foreign key (id_asignacion) references asignacion_turno (id_asignacion),
CONSTRAINT uq_asistencia_asignacion UNIQUE (id_asignacion),
CONSTRAINT chk_asistencia_motivo CHECK (motivo IS NULL OR motivo IN ('licencia', 'permiso', 'emergencia')),
CONSTRAINT chk_asistencia_horas CHECK (hora_salida IS NULL OR hora_ingreso <> hora_salida),
CONSTRAINT chk_asistencia_minimo_6h CHECK (hora_salida IS NULL OR motivo IS NOT NULL
    OR MOD(TIME_TO_SEC(hora_salida) - TIME_TO_SEC(hora_ingreso) + 86400, 86400) >= 21600)
);
-- la asistencia ya no tiene fecha: la fecha esta en la asignacion_turno
-- cada asignacion tiene como maximo una asistencia (id_asignacion es unico)
-- hora_salida puede quedar vacia hasta que la persona termine su turno
-- si se registra la hora de salida, no puede ser igual a la hora de ingreso
-- motivo es opcional: licencia, permiso o emergencia
-- REGLA DE LAS 6 HORAS: si hay hora de salida y NO hay motivo, las horas trabajadas deben ser 6 o mas
-- (21600 segundos = 6 horas; el MOD sirve para los turnos de noche que pasan de medianoche)

-- ----------------- TABLA 12 (NUEVA): fuente_donacion -----------------
create table fuente_donacion (
id_fuente int primary key auto_increment,
nombre_fuente varchar (40) not null unique,
CONSTRAINT chk_fuente_nombre_largo CHECK (CHAR_LENGTH(TRIM(nombre_fuente)) >= 5)
);
-- de donde viene la donacion (congregacion, personas, empresas)
-- es una lista aparte para no repetir el nombre en cada donacion (normalizacion)

-- ----------------- TABLA 13 (NUEVA): donacion -----------------
create table donacion (
id_donacion int primary key auto_increment,
fecha date not null,
monto decimal (10,2) not null,
tipo varchar (10) not null,
donante varchar (40) null,
detalle varchar (100) null,
id_fuente int not null,
id_personal int not null,
foreign key (id_fuente) references fuente_donacion (id_fuente),
foreign key (id_personal) references personal (id_personal),
CONSTRAINT chk_donacion_fecha CHECK (fecha BETWEEN '2020-01-01' AND '2030-12-31'),
CONSTRAINT chk_donacion_monto CHECK (monto > 0 AND monto <= 500000),
CONSTRAINT chk_donacion_tipo CHECK (tipo IN ('dinero', 'especie')),
CONSTRAINT chk_donacion_donante CHECK (donante IS NULL OR CHAR_LENGTH(TRIM(donante)) >= 3),
CONSTRAINT chk_donacion_detalle CHECK (tipo = 'dinero' OR (detalle IS NOT NULL AND CHAR_LENGTH(TRIM(detalle)) >= 5))
);
-- monto en bolivianos con 2 decimales: debe ser mayor a 0 y como maximo 500000
-- tipo: "dinero" o "especie" (comida, medicinas, ropa, etc.; en especie el monto es el valor aproximado)
-- donante es opcional (hay personas que prefieren no dar su nombre)
-- si la donacion es en especie, el detalle es obligatorio (que se dono, ejemplo: 10 bolsas de arroz)
-- id_fuente: de que fuente viene (llave foranea)
-- id_personal: quien del personal registro la donacion (llave foranea)

-- ----------------- DATOS INICIALES -----------------
insert into rol (nombre_rol) values ('administrador/a'),('doctor/a'),('enfermero/a'),('cuidador/a'),('limpieza/a');
insert into cargo (nombre_cargo) values ('Administrador/a'),('Doctor/a'),('Enfermero/a'),('Cuidador/a'),('Limpieza/a');
insert into habitacion (numero) values (1),(2),(3),(4),(5),(6),(7),(8),(9),(10);
insert into turno (nombre_turno, hora_inicio, hora_fin)
values ('Mañana', '06:00:00', '14:00:00'),('Tarde', '14:00:00', '22:00:00'),('Noche', '22:00:00', '06:00:00');
insert into fuente_donacion (nombre_fuente)
values ('Congregación religiosa'),('Personas y voluntarios'),('Empresas e instituciones');
insert into personal (nombres, apellidos, telefono, id_cargo)
values ('Admin', 'Sistema', '63124608', 1);
insert into usuario (nombre_usuario, contrasena, estado, id_rol, id_personal)
values ('admin', sha2('admin1234', 256), 'activo', 1, 1);

-- ----------------- CONSULTAS DE PRUEBA -----------------
select * from turno;
select * from personal;
select * from asignacion_turno;
select * from asistencia;
select * from habitacion;
select * from fuente_donacion;
select * from donacion;
