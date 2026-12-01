import math
import re

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from mysql.connector import Error

import db

app = Flask(__name__)
app.secret_key = "cambiar-esta-clave-en-produccion"

POR_PAGINA = 5
REGEX_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@app.errorhandler(404)
def pagina_no_encontrada(e):
    return render_template("404.html"), 404


@app.errorhandler(Error)
def error_de_base_de_datos(e):
    flash(f"Error de base de datos: {e}", "danger")
    return redirect(url_for("listar_carreras"))


@app.route("/")
def inicio():
    return redirect(url_for("listar_carreras"))


def validar_carrera(datos, excluir_id=None):
    errores = []
    if not datos["nombre"]:
        errores.append("El nombre de la carrera es obligatorio.")
    elif len(datos["nombre"]) > 100:
        errores.append("El nombre no puede superar los 100 caracteres.")
    elif db.nombre_carrera_existe(datos["nombre"], excluir_id):
        errores.append("Ya existe una carrera con ese nombre.")
    if len(datos["descripcion"]) > 255:
        errores.append("La descripción no puede superar los 255 caracteres.")
    return errores


def leer_form_carrera():
    return {
        "nombre": request.form.get("nombre", "").strip(),
        "descripcion": request.form.get("descripcion", "").strip(),
    }


@app.route("/carreras")
def listar_carreras():
    return render_template("carreras/lista.html", carreras=db.listar_carreras_con_conteo())


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    datos = {"nombre": "", "descripcion": ""}
    if request.method == "POST":
        datos = leer_form_carrera()
        errores = validar_carrera(datos)
        if not errores:
            db.insertar_carrera(datos["nombre"], datos["descripcion"] or None)
            flash("Carrera creada correctamente.", "success")
            return redirect(url_for("listar_carreras"))
        for e in errores:
            flash(e, "danger")
    return render_template("carreras/form.html", datos=datos, editando=False)


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    datos = {"nombre": carrera["nombre"], "descripcion": carrera["descripcion"] or ""}
    if request.method == "POST":
        datos = leer_form_carrera()
        errores = validar_carrera(datos, excluir_id=id)
        if not errores:
            db.actualizar_carrera(id, datos["nombre"], datos["descripcion"] or None)
            flash("Carrera actualizada correctamente.", "success")
            return redirect(url_for("listar_carreras"))
        for e in errores:
            flash(e, "danger")
    return render_template("carreras/form.html", datos=datos, editando=True, id=id)


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    if db.obtener_carrera(id) is None:
        abort(404)
    if db.borrar_carrera_sin_estudiantes(id):
        flash("Carrera eliminada correctamente.", "success")
    else:
        flash("No se puede eliminar: la carrera tiene estudiantes inscritos.", "warning")
    return redirect(url_for("listar_carreras"))


@app.route("/carreras/<int:id>")
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)
    if carrera is None:
        abort(404)
    estudiantes = db.listar_estudiantes_de_carrera(id)
    return render_template("carreras/detalle.html", carrera=carrera, estudiantes=estudiantes)


def leer_form_estudiante():
    return {
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "correo": request.form.get("correo", "").strip(),
        "carrera_id": request.form.get("carrera_id", "").strip(),
    }


def validar_estudiante(datos, excluir_id=None):
    errores = []
    if not datos["nombre"]:
        errores.append("El nombre es obligatorio.")
    elif len(datos["nombre"]) > 80:
        errores.append("El nombre no puede superar los 80 caracteres.")
    if not datos["apellido"]:
        errores.append("El apellido es obligatorio.")
    elif len(datos["apellido"]) > 80:
        errores.append("El apellido no puede superar los 80 caracteres.")
    if not datos["correo"]:
        errores.append("El correo es obligatorio.")
    elif len(datos["correo"]) > 120:
        errores.append("El correo no puede superar los 120 caracteres.")
    elif not REGEX_CORREO.match(datos["correo"]):
        errores.append("El correo no tiene un formato válido.")
    elif db.correo_existe(datos["correo"], excluir_id):
        errores.append("Ya existe un estudiante con ese correo.")
    if not datos["carrera_id"].isdigit():
        errores.append("Debe elegir una carrera.")
    elif not db.carrera_existe(int(datos["carrera_id"])):
        errores.append("La carrera elegida no existe.")
    return errores


@app.route("/estudiantes")
def listar_estudiantes():
    busqueda = request.args.get("q", "").strip()
    carrera_arg = request.args.get("carrera", "")
    carrera_id = int(carrera_arg) if carrera_arg.isdigit() else None
    pagina = request.args.get("pagina", "1")
    pagina = max(int(pagina), 1) if pagina.isdigit() else 1

    estudiantes, total = db.listar_estudiantes_filtrados(busqueda, carrera_id, pagina, POR_PAGINA)
    total_paginas = max(math.ceil(total / POR_PAGINA), 1)
    if pagina > total_paginas:  # página fuera de rango: ir a la última
        pagina = total_paginas
        estudiantes, total = db.listar_estudiantes_filtrados(busqueda, carrera_id, pagina, POR_PAGINA)

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=db.listar_carreras_simple(),
        q=busqueda,
        carrera_sel=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas,
        total=total,
    )


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    datos = {"nombre": "", "apellido": "", "correo": "", "carrera_id": ""}
    if request.method == "POST":
        datos = leer_form_estudiante()
        errores = validar_estudiante(datos)
        if not errores:
            db.insertar_estudiante(
                datos["nombre"], datos["apellido"], datos["correo"], int(datos["carrera_id"])
            )
            flash("Estudiante creado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))
        for e in errores:
            flash(e, "danger")
    return render_template(
        "estudiantes/form.html", datos=datos, carreras=db.listar_carreras_simple(), editando=False
    )


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    if estudiante is None:
        abort(404)
    datos = {
        "nombre": estudiante["nombre"],
        "apellido": estudiante["apellido"],
        "correo": estudiante["correo"],
        "carrera_id": str(estudiante["carrera_id"]),
    }
    if request.method == "POST":
        datos = leer_form_estudiante()
        errores = validar_estudiante(datos, excluir_id=id)
        if not errores:
            db.actualizar_estudiante(
                id, datos["nombre"], datos["apellido"], datos["correo"], int(datos["carrera_id"])
            )
            flash("Estudiante actualizado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))
        for e in errores:
            flash(e, "danger")
    return render_template(
        "estudiantes/form.html",
        datos=datos,
        carreras=db.listar_carreras_simple(),
        editando=True,
        id=id,
    )


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    if db.borrar_estudiante(id):
        flash("Estudiante eliminado correctamente.", "success")
    else:
        flash("El estudiante no existe.", "danger")
    return redirect(url_for("listar_estudiantes"))


if __name__ == "__main__":
    app.run(debug=True)
