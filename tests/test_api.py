"""Ejecuta cada método por la API y compara con un valor conocido."""

import math
import re

import pytest

from webapp.server import create_app

CONFIG = {"iteraciones": 100, "tolerancia": 1e-6, "precision": 8, "porcentaje": 0.0001}


@pytest.fixture(scope="module")
def cliente():
    return create_app().test_client()


def ejecutar(cliente, metodo, /, **parametros):
    respuesta = cliente.post(
        "/api/run", json={"method": metodo, "params": parametros, "global_config": CONFIG}
    )
    return respuesta.get_json()


def valor(salida, clave):
    """Número que acompaña a ``clave`` en las líneas ``CLAVE: valor``."""
    return float(re.search(rf"^{clave}: (\S+)", salida, re.MULTILINE)[1])


def filas(salida):
    """Filas numéricas de la tabla que imprime cada método."""
    tabla = [
        [celda.strip() for celda in linea.strip("|").split("|")]
        for linea in salida.splitlines()
        if linea.startswith("|")
    ]
    return [fila for fila in tabla if re.fullmatch(r"\d+", fila[0])]


@pytest.mark.parametrize("tipo", ["Absoluto", "Relativo"])
@pytest.mark.parametrize(
    ("metodo", "parametros", "columna", "esperado"),
    [
        ("newton_raphson", {"f_expr": "x**2 - 2", "x": "1"}, 4, math.sqrt(2)),
        ("biseccion", {"f_expr": "x**2 - 2", "a": "1", "b": "2"}, 3, math.sqrt(2)),
        ("punto_fijo", {"g_expr": "cos(x)", "x": "0.7"}, 2, 0.7390851332),
    ],
)
def test_raices(cliente, metodo, parametros, columna, esperado, tipo):
    resultado = ejecutar(cliente, metodo, tipo=tipo, **parametros)

    assert resultado["success"], resultado["error"]
    assert float(filas(resultado["output"])[-1][columna]) == pytest.approx(esperado, abs=2e-6)


def test_aitken_necesita_menos_iteraciones_que_punto_fijo(cliente):
    parametros = {"g_expr": "cos(x)", "x": "0.7", "tipo": "Absoluto"}
    aitken = filas(ejecutar(cliente, "aceleracion_aitken", **parametros)["output"])
    punto_fijo = filas(ejecutar(cliente, "punto_fijo", **parametros)["output"])

    assert 0 < len(aitken) < len(punto_fijo)


@pytest.mark.parametrize(("metodo", "tolerancia"), [("euler", 0.3), ("runge_kutta_4", 1e-5)])
def test_ecuaciones_diferenciales(cliente, metodo, tolerancia):
    # y' = x + y, y(0) = 1 tiene solución exacta y = 2e^x - x - 1.
    resultado = ejecutar(cliente, metodo, f_expr="x + y", a="0", b="1", y0="1", h="0.1")
    ultima = filas(resultado["output"])[-1]

    assert float(ultima[1]) == pytest.approx(1)
    assert float(ultima[2]) == pytest.approx(2 * math.e - 2, abs=tolerancia)


@pytest.mark.parametrize(
    ("metodo", "n", "tolerancia"),
    [("trapecio", "100", 2e-3), ("simpson_13", "10", 2e-4), ("simpson_38", "12", 2e-4)],
)
def test_integracion(cliente, metodo, n, tolerancia):
    resultado = ejecutar(cliente, metodo, f_expr="sin(x)", a="0", b="pi", variante="Compuesto", n=n)

    assert valor(resultado["output"], "INTEGRACION_RESULTADO") == pytest.approx(2, abs=tolerancia)


def test_integra_con_una_indeterminacion_removible(cliente):
    resultado = ejecutar(cliente, "simpson_13", f_expr="sin(x)/x", a="0", b="1", variante="Compuesto", n="4")

    assert valor(resultado["output"], "INTEGRACION_RESULTADO") == pytest.approx(0.946083, abs=1e-5)
    assert "INTEGRACION_WARNING" in resultado["output"]


def test_montecarlo_con_semilla_es_repetible(cliente):
    parametros = {
        "f_expr": "x**2", "lower_bounds": "0", "upper_bounds": "1",
        "n_muestras": "5000", "ic_porcentaje": "99", "semilla": "7",
    }
    primera, segunda = (ejecutar(cliente, "montecarlo", **parametros)["output"] for _ in range(2))

    assert primera == segunda
    assert valor(primera, "INTEGRACION_RESULTADO") == pytest.approx(1 / 3, abs=0.02)


def test_lagrange_y_diferencia_finita(cliente):
    lagrange = ejecutar(cliente, "lagrange", x_nodos="1, 2, 3", y_nodos="1, 4, 9", x_eval="2.5")
    derivada = ejecutar(cliente, "diferencia_finita", f_expr="sin(x)", x="1", h="0.01", metodo="Central")

    assert "LAGRANGE_EXPRESION_FINAL: 1.0*x**2" in lagrange["output"]
    assert valor(derivada["output"], "DIFERENCIA_FINITA_DERIVADA") == pytest.approx(math.cos(1), abs=1e-4)


@pytest.mark.parametrize(
    "metodo", ["newton_raphson", "biseccion", "punto_fijo", "aceleracion_aitken", "lagrange", "trapecio"]
)
def test_no_ejecuta_codigo_ingresado(cliente, metodo, tmp_path):
    archivo = tmp_path / "creado"
    codigo = f"open('{archivo}', 'w')"
    campos = ("f_expr", "g_expr", "x", "a", "b", "x_nodos", "x_eval", "y_nodos")
    resultado = ejecutar(cliente, metodo, **dict.fromkeys(campos, codigo))

    assert not resultado["success"]
    assert not archivo.exists()


@pytest.mark.parametrize("ruta", ["/", "/api/methods"])
def test_paginas(cliente, ruta):
    assert cliente.get(ruta).status_code == 200


def test_vista_previa_en_latex(cliente):
    respuesta = cliente.post("/api/latex", json={"expression": "x**2/3"})

    assert respuesta.get_json() == {"success": True, "latex": r"\frac{x^{2}}{3}"}
