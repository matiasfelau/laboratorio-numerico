"""Conversión de texto a expresiones de SymPy.

``sympify`` evalúa el texto como código Python, así que antes de llamarlo se
comprueba que solo haya números, operadores, variables y funciones matemáticas.
"""

import re

import sympy as sp
from sympy.core.function import FunctionClass

CONSTANTES = {"pi": sp.pi, "e": sp.E, "E": sp.E, "euler": sp.E}

_VARIABLE = r"(?:x\d*|[yzwt])"
_FUNCIONES_EXTRA = {"sqrt", "cbrt", "root", "abs"}
_TOKEN = re.compile(
    r"\s+"
    r"|(?P<numero>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
    r"|(?P<nombre>[A-Za-z_]\w*)"
    r"|[-+*/^(),!]"
)


def _es_nombre_valido(nombre: str) -> bool:
    return (
        nombre in CONSTANTES
        or nombre in _FUNCIONES_EXTRA
        or re.fullmatch(_VARIABLE, nombre) is not None
        or isinstance(getattr(sp, nombre, None), FunctionClass)
    )


def a_sympy(texto: str, locals: dict[str, object] | None = None) -> sp.Expr:
    """Interpreta ``texto`` como expresión matemática o lanza ``ValueError``."""
    posicion = 0
    while posicion < len(texto):
        token = _TOKEN.match(texto, posicion)
        if token is None:
            raise ValueError(f"Carácter no permitido en la expresión: {texto[posicion]}")
        nombre = token["nombre"]
        if nombre is not None and not _es_nombre_valido(nombre):
            raise ValueError(f"Nombre no permitido en la expresión: {nombre}")
        posicion = token.end()

    return sp.sympify(texto, locals={**CONSTANTES, **(locals or {})})
