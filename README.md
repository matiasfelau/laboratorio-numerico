# Laboratorio numérico

Aplicación web para ejecutar los métodos numéricos de la materia Modelado y Simulación y ver, para cada uno, la tabla de iteraciones, el error y el gráfico.

> **In English:** a web lab for the numerical methods taught in a university modelling and simulation course: root finding, interpolation, differentiation, ordinary differential equations and integration. Each run shows the iteration table, the error and an interactive plot. Flask, NumPy, SciPy and SymPy, with a plain JavaScript front end.

![Interpolación de Lagrange de ln(x): polinomio, errores y gráfico](docs/lagrange.png)

## Métodos

| Tema | Métodos |
|---|---|
| Raíces | Newton-Raphson, bisección, punto fijo y aceleración de Aitken |
| Interpolación | Lagrange, con cota teórica del error |
| Derivación | Diferencia finita progresiva, regresiva y central |
| Ecuaciones diferenciales | Euler y Runge-Kutta 4, comparados con la solución exacta |
| Integración | Trapecio, Simpson 1/3 y Simpson 3/8, simples y compuestos, con error de truncamiento |
| Montecarlo | Integrales en una o más dimensiones y área entre curvas, con intervalo de confianza |

Además incluye las fórmulas de cada método, la vista previa de la expresión en LaTeX y un asistente que propone una g(x) convergente para punto fijo.

## Cómo correrlo

Con Docker:

```bash
docker compose up --build
```

Con Python 3.12 o posterior:

```bash
python -m venv .venv
.venv\Scripts\activate          # en Linux o macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m webapp.server
```

En los dos casos queda en <http://127.0.0.1:5000>. En Windows también se puede usar `iniciar-servidor.bat` una vez instaladas las dependencias. Para que se recargue al editar el código, definir `APP_DEBUG=1`.

Las funciones se escriben con la sintaxis de SymPy: `x*exp(-x) - 0.2`, `sin(x)/x`, `x**2` o `x^2`, `pi`, `e`.

## Estructura

```mermaid
flowchart LR
    nav["Navegador<br/>webapp/static"] -->|JSON| api["API Flask<br/>webapp/server.py"]
    api --> runner["Validación y despacho<br/>app/services"]
    runner --> metodos["Métodos numéricos<br/>metodos/"]
    metodos --> utils["Configuración y errores<br/>utils/"]
    runner --> expr["Lectura de expresiones<br/>utils/expresiones.py"]
```

`app/services/method_registry.py` describe los campos de cada método y con eso la interfaz arma el formulario.

## Criterios que el código respeta

- En los métodos iterativos, el valor redondeado que se muestra en la tabla es el que se usa en la iteración siguiente, igual que al resolver a mano.
- Cada método ofrece los tipos de error que se usan en la materia, y la diferencia finita no itera.
- Los métodos no saben que se los usa desde una página web: reciben números y funciones, y escriben su tabla.

## Pruebas

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Ejecutan cada método por la API y comparan el resultado con un valor conocido.

## Alcance

- Está pensado para usarse en la propia máquina y atiende un pedido por vez. El texto de las funciones se valida antes de interpretarlo, para que solo admita matemática, pero no hay límite de tiempo de cálculo.
- Euler y Runge-Kutta 4 necesitan que SymPy pueda hallar la solución exacta de la ecuación, porque la tabla la incluye.
- Los gráficos y las fórmulas usan Plotly y MathJax desde sus CDN, así que hace falta conexión a internet.

Proyecto individual de 2026 para Ingeniería en Informática, UADE.
