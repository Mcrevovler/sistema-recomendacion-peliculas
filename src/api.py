"""Backend web (Flask) del sistema de recomendación de películas.

No contiene lógica matemática propia: llama a los módulos existentes
(logica, peliculas, recomendador, tabla_verdad, algebra_booleana).
"""
from itertools import product
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from src.algebra_booleana import conjuncion, diferencia_simetrica
from src.algebra_reglas import explicar, resultados_anillo, verificar_identidades
from src.peliculas import CATALOGO
from src.propiedades_algebra import tabla_binaria, verificar_propiedades
from src.recomendador import recomendar
from src.reglas_texto import FORMULAS, VARIABLES, a_texto
from src.tabla_verdad import generar_tabla_verdad

WEB = Path(__file__).resolve().parent.parent / "web"

# Campo del formulario -> proposición del modelo
CAMPOS = {
    "accion": "a",
    "ciencia_ficcion": "c",
    "tolera_terror": "t",
    "mayor_edad": "m",
}

# (clave de generar_tabla_verdad, nombre, símbolo)
OPERACIONES = [
    ("y", "Conjunción (AND)", "∧"),
    ("o", "Disyunción (OR)", "∨"),
    ("no", "Negación (NOT)", "¬"),
    ("implica", "Condicional", "→"),
    ("bicond", "Bicondicional", "↔"),
]


def _error(mensaje, codigo=400):
    return jsonify({"error": mensaje}), codigo


def crear_app():
    app = Flask(__name__, static_folder=str(WEB), static_url_path="/static")
    app.json.ensure_ascii = False
    app.json.sort_keys = False

    @app.get("/")
    def inicio():
        return send_from_directory(WEB, "index.html")

    @app.get("/api/salud")
    def salud():
        return jsonify({"estado": "ok"})

    @app.get("/api/catalogo")
    def catalogo():
        return jsonify({
            "variables": VARIABLES,
            "peliculas": [
                {"nombre": nombre, "formula": a_texto(FORMULAS[nombre])}
                for nombre in CATALOGO
            ],
        })

    @app.post("/api/recomendar")
    def api_recomendar():
        datos = request.get_json(silent=True)
        if not isinstance(datos, dict):
            return _error("Se esperaba un objeto JSON con las cuatro preferencias.")
        faltantes = [campo for campo in CAMPOS if campo not in datos]
        if faltantes:
            return _error("Faltan campos: " + ", ".join(faltantes) + ".")
        invalidos = [campo for campo in CAMPOS if not isinstance(datos[campo], bool)]
        if invalidos:
            return _error("Los campos deben ser true o false: " + ", ".join(invalidos) + ".")

        valores = {letra: datos[campo] for campo, letra in CAMPOS.items()}
        elegidas = recomendar(**valores)

        def ficha(nombre):
            return explicar(nombre, valores)

        return jsonify({
            "entrada": datos,
            "recomendadas": [ficha(n) for n in CATALOGO if n in elegidas],
            "no_recomendadas": [ficha(n) for n in CATALOGO if n not in elegidas],
        })

    @app.get("/api/tablas-verdad")
    def tablas_verdad():
        resultado = []
        for clave, nombre, simbolo in OPERACIONES:
            if clave == "no":
                columnas = ["p", "¬p"]
            else:
                columnas = ["p", "q", f"p {simbolo} q"]
            resultado.append({
                "clave": clave,
                "nombre": nombre,
                "simbolo": simbolo,
                "columnas": columnas,
                "filas": generar_tabla_verdad(clave),
            })
        return jsonify(resultado)

    @app.get("/api/peliculas/<nombre>/tabla-verdad")
    def tabla_pelicula(nombre):
        if nombre not in CATALOGO:
            return _error("Película no encontrada.", 404)
        filas = []
        for a, c, t, m in product((False, True), repeat=4):
            filas.append([a, c, t, m, bool(CATALOGO[nombre](a=a, c=c, t=t, m=m))])
        return jsonify({
            "nombre": nombre,
            "formula": a_texto(FORMULAS[nombre]),
            "columnas": ["a", "c", "t", "m", "¿Se recomienda?"],
            "filas": filas,
            "resultado_anillo": resultados_anillo(nombre),
        })

    @app.get("/api/algebra-booleana")
    def algebra_booleana():
        return jsonify({
            "tablas": [
                {"nombre": "Diferencia simétrica (△)", "columnas": ["p", "q", "p △ q"],
                 "filas": tabla_binaria(diferencia_simetrica)},
                {"nombre": "Conjunción (∧)", "columnas": ["p", "q", "p ∧ q"],
                 "filas": tabla_binaria(conjuncion)},
            ],
            "propiedades": verificar_propiedades(),
            "identidades": verificar_identidades(),
        })

    return app
