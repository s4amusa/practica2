CREATE DATABASE IF NOT EXISTS academico
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE academico;

CREATE TABLE IF NOT EXISTS carreras (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  nombre      VARCHAR(100) NOT NULL UNIQUE,
  descripcion VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS estudiantes (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  nombre     VARCHAR(80)  NOT NULL,
  apellido   VARCHAR(80)  NOT NULL,
  correo     VARCHAR(120) NOT NULL UNIQUE,
  carrera_id INT NOT NULL,
  CONSTRAINT fk_estudiante_carrera
    FOREIGN KEY (carrera_id) REFERENCES carreras(id)
) ENGINE=InnoDB;
