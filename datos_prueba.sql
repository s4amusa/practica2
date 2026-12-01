-- Datos de prueba: 3 carreras y 15 estudiantes (Práctica Nro2, INF-133)
-- Ejecutar DESPUÉS de database.sql. Se puede ejecutar varias veces:
-- primero limpia las tablas y reinicia los AUTO_INCREMENT.
USE academico;

DELETE FROM estudiantes;
DELETE FROM carreras;
ALTER TABLE estudiantes AUTO_INCREMENT = 1;
ALTER TABLE carreras AUTO_INCREMENT = 1;

INSERT INTO carreras (id, nombre, descripcion) VALUES
(1, 'Informática',  'Desarrollo de software, bases de datos y redes.'),
(2, 'Matemática',   'Álgebra, análisis y matemática aplicada.'),
(3, 'Estadística',  'Análisis de datos, probabilidad e inferencia.');

INSERT INTO estudiantes (nombre, apellido, correo, carrera_id) VALUES
('Juan',     'Mamani',    'juan.mamani@umsa.bo',      1),
('María',    'Quispe',    'maria.quispe@umsa.bo',     1),
('Carlos',   'Condori',   'carlos.condori@umsa.bo',   1),
('Ana',      'Flores',    'ana.flores@umsa.bo',       1),
('Luis',     'Choque',    'luis.choque@umsa.bo',      1),
('Rosa',     'Apaza',     'rosa.apaza@umsa.bo',       1),
('Pedro',    'Huanca',    'pedro.huanca@umsa.bo',     2),
('Lucía',    'Vargas',    'lucia.vargas@umsa.bo',     2),
('Diego',    'Gutiérrez', 'diego.gutierrez@umsa.bo',  2),
('Sofía',    'Rojas',     'sofia.rojas@umsa.bo',      2),
('Miguel',   'Torrez',    'miguel.torrez@umsa.bo',    2),
('Valeria',  'Mendoza',   'valeria.mendoza@umsa.bo',  3),
('Andrés',   'Calle',     'andres.calle@umsa.bo',     3),
('Camila',   'Limachi',   'camila.limachi@umsa.bo',   3),
('Fernando', 'Poma',      'fernando.poma@umsa.bo',    3);
