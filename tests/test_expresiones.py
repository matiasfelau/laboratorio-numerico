import pytest
import sympy as sp

from utils.expresiones import a_sympy

X = sp.Symbol("x")


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("x**2 + 2*x - 1", X**2 + 2 * X - 1),
        ("x^2", X**2),
        ("exp(-x)*sin(pi*x)", sp.exp(-X) * sp.sin(sp.pi * X)),
        ("ln(x) + sqrt(x)", sp.log(X) + sp.sqrt(X)),
        ("abs(x)", sp.Abs(X)),
        ("e**x", sp.exp(X)),
        ("1.5e-3", sp.Float("0.0015")),
        ("1/3", sp.Rational(1, 3)),
    ],
)
def test_interpreta_expresiones_matematicas(texto, esperado):
    assert sp.simplify(a_sympy(texto) - esperado) == 0


@pytest.mark.parametrize(
    "texto",
    [
        "__import__('os').system('id')",
        "open('/etc/passwd').read()",
        "x.__class__",
        "exec(x)",
        "lambda x: x",
        "[x for x in (1, 2)]",
        "x if x else 1",
        "globals()",
        "sympify(x)",
    ],
)
def test_rechaza_codigo(texto):
    with pytest.raises(ValueError, match="no permitido"):
        a_sympy(texto)
