import mysql.connector
from mysql.connector import Error

CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "academico",
}


def get_connection():
    return mysql.connector.connect(**CONFIG)


def _consultar(sql, params=(), uno=False):
    conn = get_connection()
    cur = None
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchone() if uno else cur.fetchall()
    finally:
        if cur:
            cur.close()
        conn.close()


def _modificar(sql, params=()):
    conn = get_connection()
    cur = None
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid, cur.rowcount
    except Error:
        conn.rollback()
        raise
    finally:
        if cur:
            cur.close()
        conn.close()


def _escapar_like(texto):
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def listar_carreras_con_conteo():
    return _consultar(
        """SELECT c.id, c.nombre, c.descripcion, COUNT(e.id) AS total_estudiantes
           FROM carreras c
           LEFT JOIN estudiantes e ON e.carrera_id = c.id
           GROUP BY c.id, c.nombre, c.descripcion
           ORDER BY c.nombre"""
    )


def listar_carreras_simple():
    return _consultar("SELECT id, nombre FROM carreras ORDER BY nombre")


def obtener_carrera(id):
    return _consultar(
        "SELECT id, nombre, descripcion FROM carreras WHERE id = %s", (id,), uno=True
    )


def nombre_carrera_existe(nombre, excluir_id=None):
    fila = _consultar(
        "SELECT id FROM carreras WHERE nombre = %s AND id <> %s",
        (nombre, excluir_id or 0),
        uno=True,
    )
    return fila is not None


def insertar_carrera(nombre, descripcion):
    _modificar(
        "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)",
        (nombre, descripcion),
    )


def actualizar_carrera(id, nombre, descripcion):
    _modificar(
        "UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s",
        (nombre, descripcion, id),
    )


def borrar_carrera_sin_estudiantes(id):
    """Borra solo si no tiene estudiantes (en una sola sentencia atómica).
    Devuelve True si se borró."""
    _, filas = _modificar(
        """DELETE FROM carreras
           WHERE id = %s
             AND NOT EXISTS (SELECT 1 FROM estudiantes WHERE carrera_id = %s)""",
        (id, id),
    )
    return filas > 0


def listar_estudiantes_de_carrera(carrera_id):
    return _consultar(
        """SELECT id, nombre, apellido, correo
           FROM estudiantes WHERE carrera_id = %s
           ORDER BY apellido, nombre""",
        (carrera_id,),
    )


def listar_estudiantes_filtrados(busqueda="", carrera_id=None, pagina=1, por_pagina=5):
    """Devuelve (filas, total) con búsqueda por apellido/correo + filtro por carrera."""
    condiciones, params = [], []
    if busqueda:
        patron = f"%{_escapar_like(busqueda)}%"
        condiciones.append("(e.apellido LIKE %s OR e.correo LIKE %s)")
        params += [patron, patron]
    if carrera_id:
        condiciones.append("e.carrera_id = %s")
        params.append(carrera_id)
    where = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""

    total = _consultar(
        f"SELECT COUNT(*) AS n FROM estudiantes e {where}", tuple(params), uno=True
    )["n"]

    offset = (pagina - 1) * por_pagina
    filas = _consultar(
        f"""SELECT e.id, e.nombre, e.apellido, e.correo, c.nombre AS carrera
            FROM estudiantes e
            JOIN carreras c ON c.id = e.carrera_id
            {where}
            ORDER BY e.apellido, e.nombre
            LIMIT %s OFFSET %s""",
        tuple(params) + (por_pagina, offset),
    )
    return filas, total


def obtener_estudiante(id):
    return _consultar(
        """SELECT id, nombre, apellido, correo, carrera_id
           FROM estudiantes WHERE id = %s""",
        (id,),
        uno=True,
    )


def correo_existe(correo, excluir_id=None):
    fila = _consultar(
        "SELECT id FROM estudiantes WHERE correo = %s AND id <> %s",
        (correo, excluir_id or 0),
        uno=True,
    )
    return fila is not None


def carrera_existe(carrera_id):
    return obtener_carrera(carrera_id) is not None


def insertar_estudiante(nombre, apellido, correo, carrera_id):
    _modificar(
        """INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
           VALUES (%s, %s, %s, %s)""",
        (nombre, apellido, correo, carrera_id),
    )


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    _modificar(
        """UPDATE estudiantes
           SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
           WHERE id = %s""",
        (nombre, apellido, correo, carrera_id, id),
    )


def borrar_estudiante(id):
    _, filas = _modificar("DELETE FROM estudiantes WHERE id = %s", (id,))
    return filas > 0
