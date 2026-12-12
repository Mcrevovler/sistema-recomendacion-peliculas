# Sistema de recomendación de películas

## 1. Nombre del proyecto y descripción

**Sistema de recomendación de películas**

Este proyecto consiste en desarrollar un sistema de recomendación de películas utilizando Python, mediante la aplicación de reglas de lógica proposicional, álgebra booleana y tablas de verdad.

El sistema evalúa diferentes condiciones y preferencias del usuario para determinar qué películas cumplen con las reglas establecidas en el catálogo.

## 2. Integrantes del grupo y responsabilidades

| Integrante | Rol |
|---|---|
| Sofía Paredes | Líder / Product Owner |
| Fernanda Cepeda | Matemático / Modelador Formal |
| Derek Molina | Desarrollador de Algoritmos |
| María José Miranda | Desarrollador Full Stack / UI |
| Bianca Yumisaca | QA Engineer / Verificador |
| Zulay Luisa | Documentador / DevOps |

## 3. Requisitos

Para utilizar el proyecto se necesitan los siguientes programas y herramientas:

- Python 3.10 o superior.
- Git.
- Pytest: para ejecutar pruebas automatizadas.
- Pytest-cov: para medir la cobertura del código.
- Flask: para ejecutar la aplicación web.

## 4. Instalación del proyecto

**Paso 1. Clonar el repositorio:**

```bash
git clone https://github.com/Mcrevovler/sistema-recomendacion-peliculas.git
```

**Paso 2. Ingresar a la carpeta del proyecto:**

```bash
cd sistema-recomendacion-peliculas
```

**Paso 3. Crear un entorno virtual:**

```bash
python -m venv .venv
```

**Paso 4. Activar el entorno virtual en Windows utilizando Git Bash:**

```bash
source .venv/Scripts/activate
```

**Paso 5. Instalar las dependencias:**

```bash
python -m pip install -r requirements.txt
```

## 5. Cómo ejecutar el proyecto

El sistema contiene módulos de Python encargados de las operaciones lógicas, el catálogo de películas, la generación de tablas de verdad y las recomendaciones.

**Programa por consola:**

```bash
python -m src.main
```

**Aplicación web:**

```bash
python app.py
```

Después, abrir en el navegador: http://127.0.0.1:5000

Versión publicada: https://sistema-recomendacion-peliculas-h6km.onrender.com/

## 6. Aplicación web

La aplicación web permite interactuar con el sistema de recomendación de películas mediante una interfaz gráfica.

Incluye las siguientes secciones:

- **Recomendador:** permite seleccionar preferencias y obtener recomendaciones de películas.
- **Catálogo y reglas:** presenta las películas disponibles y las condiciones utilizadas para recomendarlas.
- **Referencia matemática:** muestra las tablas de verdad, identidades y propiedades del álgebra de Boole.
- **Detalle de películas:** presenta la lógica proposicional, el desarrollo del álgebra de Boole y las tablas de verdad correspondientes a cada película.

### Integración del álgebra de Boole

- Cada regla de `src/peliculas.py` tiene su fórmula en `src/reglas_texto.py`.
- `src/algebra_reglas.py` transforma las fórmulas al anillo booleano utilizando identidades algebraicas verificadas mediante pruebas.
- La interfaz muestra la regla lógica, su evaluación paso a paso, su representación algebraica y su tabla de verdad.
- La sección de referencia matemática presenta las tablas de verdad, las identidades y las propiedades verificadas.

## 7. Ejecución de pruebas y cobertura

Para ejecutar las pruebas automatizadas del proyecto:

```bash
python -m pytest
```

Para medir la cobertura del código:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

Se ejecutaron 162 pruebas automatizadas y todas fueron aprobadas. La cobertura total del código fue de 100%.

## 8. Estructura de carpetas

```text
sistema-recomendacion-peliculas/
│
├── docs/
│   └── final/
│
├── src/
│   ├── __init__.py
│   ├── algebra_booleana.py
│   ├── algebra_reglas.py
│   ├── api.py
│   ├── logica.py
│   ├── main.py
│   ├── modelo_general.py
│   ├── peliculas.py
│   ├── propiedades_algebra.py
│   ├── recomendador.py
│   ├── reglas_texto.py
│   └── tabla_verdad.py
│
├── tests/
│   ├── test_algebra_booleana.py
│   ├── test_algebra_reglas.py
│   ├── test_api.py
│   ├── test_logica.py
│   ├── test_main.py
│   ├── test_modelo_general.py
│   ├── test_peliculas.py
│   ├── test_propiedades_algebra.py
│   ├── test_recomendador.py
│   ├── test_recomendador_catalogo.py
│   ├── test_reglas_texto.py
│   └── test_tabla_verdad.py
│
├── web/
│   ├── index.html
│   ├── estilos.css
│   └── app.js
│
├── app.py
├── experimentos_seccion6.py
├── verificacion_catalogo_reducido.py
├── verificacion_codigo_vs_modelo.py
├── .coveragerc
├── .gitignore
├── README.md
├── pytest.ini
└── requirements.txt
```

**Descripción de las carpetas:**

- `src/`: contiene los módulos principales del sistema y la lógica matemática.
- `tests/`: contiene las pruebas automatizadas de los diferentes módulos.
- `web/`: contiene la estructura, los estilos y las funciones de la interfaz web.
- `docs/`: almacena los documentos de apoyo del proyecto.
- `docs/final/`: contiene el informe final y las evidencias de las pruebas y cobertura.
- `app.py`: inicia el servidor Flask de la aplicación web.

## 9. Aportes registrados en el repositorio

- Derek Molina: estructura inicial, operadores lógicos y sus pruebas.
- Sofía Paredes: tabla de verdad, álgebra de Boole, interfaz web y sus pruebas.
- Fernanda Cepeda: catálogo, modelo general, pruebas del catálogo y README.
- Bianca Yumisaca: sistema recomendador y sus pruebas.
- María José Miranda: menú por consola, sus pruebas y sección de diseño.
- Zulay Luisa: documentación final y evidencias.
