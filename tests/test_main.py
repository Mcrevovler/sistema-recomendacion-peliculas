"""Pruebas del menú e interacción por consola (src/main.py)."""
import itertools

import pytest

from src import main as menu
from src.main import (
    GENEROS, PELICULAS, vector_generos, es_larga, catalogo_modelo,
    leer_si_no, leer_opcion, pedir_preferencias, describir_preferencias,
    recomendar, mostrar_recomendaciones, mostrar_catalogo,
    evaluar_expresiones, tabla_pq, mostrar_tabla_operador, mostrar_tabla_pq,
    cuantificadores, contradicciones, verificar_proposicion_1,
    mostrar_consistencia, preguntar, main,
)
from src.modelo_general import recomendar_general


# ---------------------------------------------------------------------------
# Pruebas del plan del grupo: main() de 4 preguntas con input() simulado
# ---------------------------------------------------------------------------
def simular_respuestas(monkeypatch, respuestas):
    entradas = iter(respuestas)
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))


def test_preguntar_si(monkeypatch):
    simular_respuestas(monkeypatch, ["s"])
    assert preguntar("¿Pregunta?") is True


def test_preguntar_no(monkeypatch):
    simular_respuestas(monkeypatch, ["N"])
    assert preguntar("¿Pregunta?") is False


def test_preguntar_repite_si_respuesta_invalida(monkeypatch, capsys):
    simular_respuestas(monkeypatch, ["talvez", "s"])
    assert preguntar("¿Pregunta?") is True
    assert "Responde solo s o n." in capsys.readouterr().out


def test_main_muestra_recomendaciones(monkeypatch, capsys):
    simular_respuestas(monkeypatch, ["s", "n", "n", "s"])
    main()
    salida = capsys.readouterr().out
    assert "Te recomendamos:" in salida
    assert "Matrix" in salida
    assert "John Wick" in salida


def test_main_sin_recomendaciones(monkeypatch, capsys):
    simular_respuestas(monkeypatch, ["n", "n", "s", "n"])
    main()
    assert "No hay recomendaciones" in capsys.readouterr().out


def test_menu_con_input_real_simulado(monkeypatch, capsys):
    simular_respuestas(monkeypatch, ["6", "s", "n", "n", "s", "0"])
    menu.menu_principal()
    assert "Matrix" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Ayudantes: entrada simulada y captura de salida
# ---------------------------------------------------------------------------
def entrada_falsa(respuestas):
    """Entrada que entrega las respuestas en orden y lanza EOFError al agotarse."""
    cola = iter(respuestas)

    def entrada(_prompt=""):
        try:
            return next(cola)
        except StopIteration:
            raise EOFError
    return entrada


class Salida:
    def __init__(self):
        self.lineas = []

    def __call__(self, texto=""):
        self.lineas.append(str(texto))

    @property
    def texto(self):
        return "\n".join(self.lineas)


def ejecutar(respuestas):
    salida = Salida()
    menu.menu_principal(entrada_falsa(respuestas), salida)
    return salida.texto


def respuestas_preferencias(generos=(), larga=False):
    """Respuestas s/n para G1..G9 y L."""
    return ["s" if i in generos else "n" for i in range(1, 10)] + ["s" if larga else "n"]


# ---------------------------------------------------------------------------
# Datos del dominio
# ---------------------------------------------------------------------------
def test_nueve_generos_como_en_el_informe():
    assert len(GENEROS) == 9
    assert GENEROS[0] == "Acción" and GENEROS[4] == "Ciencia ficción"
    assert GENEROS[8] == "Aventuras"


def test_vector_generos():
    assert vector_generos((1, 8, 9)) == [True, False, False, False, False,
                                         False, False, True, True]
    assert vector_generos(()) == [False] * 9


def test_larga_es_estrictamente_mayor_a_120():
    assert es_larga({"minutos": 121}) is True
    assert es_larga({"minutos": 120}) is False


def test_datos_de_la_tabla_1_del_informe():
    modelo = catalogo_modelo()
    g, l = modelo["Misión Imposible"]
    assert g == vector_generos((1, 8, 9)) and l is True
    g, l = modelo["Titanic"]
    assert g == vector_generos((3, 7)) and l is True


def test_catalogo_bien_formado():
    for nombre, p in PELICULAS.items():
        assert p["generos"] and all(1 <= i <= 9 for i in p["generos"]), nombre
        assert p["minutos"] > 0, nombre


# ---------------------------------------------------------------------------
# Lectura y validación
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("texto,esperado", [
    ("s", True), ("S", True), ("si", True), ("sí", True), (" SI ", True),
    ("n", False), ("N", False), ("no", False),
])
def test_leer_si_no_valido(texto, esperado):
    assert leer_si_no("¿?", entrada_falsa([texto]), Salida()) is esperado


def test_leer_si_no_reintenta_con_entrada_invalida():
    salida = Salida()
    assert leer_si_no("¿?", entrada_falsa(["", "tal vez", "s"]), salida) is True
    assert salida.texto.count("Responde solo s o n.") == 2


def test_leer_opcion_reintenta():
    salida = Salida()
    assert leer_opcion("> ", ["0", "1"], entrada_falsa(["9", "x", "1"]), salida) == "1"
    assert salida.texto.count("Opción no válida") == 2


def test_pedir_preferencias():
    G, L = pedir_preferencias(
        entrada_falsa(respuestas_preferencias(generos=(1, 7), larga=True)), Salida())
    assert G == vector_generos((1, 7))
    assert L is True


def test_describir_preferencias():
    assert describir_preferencias(vector_generos((1, 2)), True) == \
        "Géneros: Acción, Comedia | Duración: larga"
    texto = describir_preferencias(vector_generos(()), False)
    assert "ninguno" in texto and "corta" in texto


# ---------------------------------------------------------------------------
# Recomendación: el menú debe coincidir con el modelo formal
# ---------------------------------------------------------------------------
def test_ejemplo_4_se_recomienda_mision_imposible():
    nombres = [n for n, _, _ in recomendar(vector_generos((1,)), True)]
    assert "Misión Imposible" in nombres


def test_ejemplo_5_no_se_recomienda_por_genero():
    nombres = [n for n, _, _ in recomendar(vector_generos((2,)), False)]
    assert "Misión Imposible" not in nombres


def test_ejemplo_6_titanic_no_se_recomienda_por_duracion():
    nombres = [n for n, _, _ in recomendar(vector_generos((7,)), False)]
    assert "Titanic" not in nombres
    nombres = [n for n, _, _ in recomendar(vector_generos((7,)), True)]
    assert "Titanic" in nombres


def test_mad_max_dura_120_se_trata_como_corta():
    corta = [n for n, _, _ in recomendar(vector_generos((5,)), False)]
    larga = [n for n, _, _ in recomendar(vector_generos((5,)), True)]
    assert "Mad Max: Furia en el camino" in corta
    assert "Mad Max: Furia en el camino" not in larga


def test_recomendar_coincide_con_regla_general_para_todo_el_catalogo():
    modelo = catalogo_modelo()
    for generos in [(), (1,), (2, 7), (4, 8), (5, 9), tuple(range(1, 10))]:
        for L in (True, False):
            G = vector_generos(generos)
            esperado = [n for n, (g, l) in modelo.items()
                        if recomendar_general(G, g, L, l)]
            assert [n for n, _, _ in recomendar(G, L)] == esperado


def test_sin_generos_no_se_recomienda_nada():
    for L in (True, False):
        assert recomendar(vector_generos(()), L) == []


def test_recomendar_incluye_reglas_especificas():
    resultado = {n: reglas for n, _, reglas in recomendar(vector_generos((1, 2)), False)}
    assert resultado["Rush Hour"] == ["Regla 2: comedia corta",
                                      "Regla 4: acción-comedia"]
    resultado = {n: reglas for n, _, reglas in recomendar(vector_generos((5, 9)), True)}
    assert "Regla 5: ciencia ficción con aventuras" in resultado["Interstellar"]


def test_mostrar_recomendaciones_con_resultados():
    salida = Salida()
    resultado = mostrar_recomendaciones(vector_generos((1,)), True, salida)
    assert resultado
    assert "Misión Imposible (130 min)" in salida.texto
    assert "Regla 1: acción larga" in salida.texto


def test_mostrar_recomendaciones_sin_coincidencias():
    salida = Salida()
    assert mostrar_recomendaciones(vector_generos(()), True, salida) == []
    assert "No hay coincidencias" in salida.texto


def test_recomendar_con_catalogo_propio():
    pequeno = {"A": {"generos": (3,), "minutos": 150}}
    assert recomendar(vector_generos((3,)), True, pequeno) == [("A", 150, [])]
    assert recomendar(vector_generos((3,)), False, pequeno) == []


def test_mostrar_catalogo():
    salida = Salida()
    mostrar_catalogo(salida)
    assert f"({len(PELICULAS)} películas)" in salida.texto
    assert "Titanic" in salida.texto and "3-Drama" in salida.texto


# ---------------------------------------------------------------------------
# Expresiones lógicas (Sección 3.5)
# ---------------------------------------------------------------------------
def test_evaluar_expresiones():
    r = [v for _, v in evaluar_expresiones(vector_generos((1,)), True)]
    assert r == [True, False, False]
    r = [v for _, v in evaluar_expresiones(vector_generos((2,)), False)]
    assert r == [False, True, False]
    r = [v for _, v in evaluar_expresiones(vector_generos((8,)), False)]
    assert r == [False, False, True]


# ---------------------------------------------------------------------------
# Tablas de verdad
# ---------------------------------------------------------------------------
def test_tabla_pq_coincide_con_la_tabla_2_del_informe():
    V, F = True, False
    esperado = [
        (V, V, V, V, V, F, F),
        (V, V, F, F, V, V, V),
        (V, F, V, V, V, F, F),
        (V, F, F, F, V, V, V),
        (F, V, V, F, V, F, F),
        (F, V, F, F, V, V, V),
        (F, F, V, F, F, F, F),
        (F, F, F, F, F, V, F),
    ]
    assert tabla_pq() == esperado


def test_tabla_pq_tiene_8_filas():
    assert len(tabla_pq()) == 2 ** 3


@pytest.mark.parametrize("clave", ["1", "2", "3", "4", "5"])
def test_mostrar_tabla_operador(clave):
    salida = Salida()
    mostrar_tabla_operador(clave, salida)
    esperadas = 2 if clave == "3" else 4
    # título + encabezado + filas
    assert len(salida.lineas) == 2 + esperadas


def test_tabla_del_condicional_solo_falsa_en_v_f():
    salida = Salida()
    mostrar_tabla_operador("4", salida)
    assert "  V  F |    F" in salida.texto
    assert salida.texto.count("|    F") == 1


def test_mostrar_tabla_pq():
    salida = Salida()
    mostrar_tabla_pq(salida)
    assert "Tabla 2" in salida.texto
    assert len(salida.lineas) == 2 + 8


# ---------------------------------------------------------------------------
# Predicados y consistencia
# ---------------------------------------------------------------------------
def test_cuantificadores_del_catalogo():
    q = cuantificadores()
    assert all(q.values())
    assert q["∃x (Terror(x) ∧ Larga(x))"] is True
    assert len(q) == 10


def test_cuantificadores_catalogo_sin_terror_largo():
    pequeno = {"A": {"generos": (4,), "minutos": 90}}
    q = cuantificadores(pequeno)
    assert q["∃x Terror(x)"] is True
    assert q["∃x (Terror(x) ∧ Larga(x))"] is False
    assert q["∃x Acción(x)"] is False


def test_no_hay_contradicciones_para_ningun_perfil_representativo():
    for generos in [(), (1,), (1, 2), (5, 9), (2, 7), tuple(range(1, 10))]:
        for L in (True, False):
            assert contradicciones(vector_generos(generos), L) == []


def test_contradicciones_detecta_una_regla_inconsistente(monkeypatch):
    """Si una regla específica se cumpliera sin la general, se reporta."""
    monkeypatch.setattr(menu, "reglas_que_aplican",
                        lambda G, g, L, l: ["Regla falsa"])
    fallos = contradicciones(vector_generos(()), True)
    assert fallos and all(regla == "Regla falsa" for _, regla in fallos)


def test_proposicion_1():
    assert verificar_proposicion_1() == (2, 16)


def test_mostrar_consistencia_con_resultados():
    salida = Salida()
    mostrar_consistencia(vector_generos((1,)), True, salida)
    assert "Sin contradicciones" in salida.texto
    assert "2 de 16" in salida.texto and "se cumple" in salida.texto
    assert "∀x ¬Recomendar(x): F" in salida.texto


def test_mostrar_consistencia_sin_resultados():
    salida = Salida()
    mostrar_consistencia(vector_generos(()), True, salida)
    assert "∀x ¬Recomendar(x): V" in salida.texto


def test_mostrar_consistencia_reporta_contradiccion(monkeypatch):
    monkeypatch.setattr(menu, "contradicciones",
                        lambda G, L, p=None: [("Titanic", "Regla 1")])
    salida = Salida()
    mostrar_consistencia(vector_generos((1,)), True, salida)
    assert "CONTRADICCIÓN" in salida.texto


def test_mostrar_consistencia_proposicion_1_falla(monkeypatch):
    monkeypatch.setattr(menu, "verificar_proposicion_1", lambda: (3, 16))
    salida = Salida()
    mostrar_consistencia(vector_generos((1,)), True, salida)
    assert "NO se cumple" in salida.texto


# ---------------------------------------------------------------------------
# Modo reducido (src/recomendador.py)
# ---------------------------------------------------------------------------
def test_main_simple_con_entrada_inyectada():
    salida = Salida()
    resultado = main(entrada_falsa(["s", "n", "n", "s"]), salida)
    assert "Matrix" in resultado and "John Wick" in resultado
    assert "=== Recomendador de películas ===" in salida.texto
    assert " - Matrix" in salida.texto


def test_main_simple_sin_resultados_inyectado():
    salida = Salida()
    assert main(entrada_falsa(["n", "n", "s", "n"]), salida) == []
    assert "No hay recomendaciones para tus respuestas." in salida.texto


# ---------------------------------------------------------------------------
# Bucle principal (flujos completos)
# ---------------------------------------------------------------------------
def test_main_salir_directamente():
    texto = ejecutar(["0"])
    assert "MOTOR DE RECOMENDACIÓN" in texto
    assert "Hasta pronto" in texto


def test_main_recomendacion_completa():
    texto = ejecutar(["1"] + respuestas_preferencias((1,), True) + ["0"])
    assert "Misión Imposible (130 min)" in texto


def test_main_catalogo():
    assert "Catálogo M" in ejecutar(["2", "0"])


def test_main_opcion_invalida_reintenta():
    texto = ejecutar(["x", "9", "0"])
    assert texto.count("Opción no válida") == 2


def test_main_expresiones_pregunta_preferencias_si_faltan():
    texto = ejecutar(["3"] + respuestas_preferencias((1,), True) + ["0"])
    assert "Aún no has indicado tus preferencias" in texto
    assert "G1 ∧ L" in texto and "= V" in texto


def test_main_reutiliza_preferencias_guardadas():
    texto = ejecutar(["1"] + respuestas_preferencias((2,), False) + ["3", "0"])
    assert "Aún no has indicado" not in texto
    assert "(G2 ∨ G7) ∧ ¬L" in texto


def test_main_consistencia_pide_preferencias_si_faltan():
    texto = ejecutar(["5"] + respuestas_preferencias((1,), True) + ["0"])
    assert "Verificación de consistencia" in texto


def test_main_tablas_operador_y_volver():
    assert "Conjunción" in ejecutar(["4", "1", "0"])
    assert "Tabla 2" in ejecutar(["4", "6", "0"])
    assert "Hasta pronto" in ejecutar(["4", "0", "0"])


def test_main_modo_reducido():
    texto = ejecutar(["6", "s", "n", "n", "s", "0"])
    assert "Matrix" in texto


def test_main_termina_con_gracia_si_se_agota_la_entrada():
    texto = ejecutar(["1", "s"])  # entrada interrumpida a mitad de las preguntas
    assert "Entrada interrumpida" in texto
    assert "Hasta pronto" in texto


def test_main_ctrl_c():
    def entrada(_=""):
        raise KeyboardInterrupt
    salida = Salida()
    menu.menu_principal(entrada, salida)
    assert "Entrada interrumpida" in salida.texto
