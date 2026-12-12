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



- Python 3.

- Git.

- Pytest: para ejecutar pruebas automatizadas.

- Pytest-cov: para medir la cobertura del código.



## 4. Instalación del proyecto



**Paso 1. Clonar el repositorio:**



```bash

git clone https://github.com/Mcrevoler/sistema-recomendacion-peliculas.git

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



**Paso 6. Instalar las herramientas de pruebas y cobertura:**



```bash

python -m pip install pytest pytest-cov

```



## 5. Cómo ejecutar el proyecto



El sistema contiene módulos de Python encargados de las operaciones lógicas, el catálogo de películas, la generación de tablas de verdad y las recomendaciones.



Para ejecutar el programa principal se utiliza el comando: python -m src.main



## 6. Ejecución de pruebas y cobertura



Para ejecutar las pruebas automatizadas del proyecto se utiliza:



```bash

python -m pytest

```



Para medir la cobertura del código se utiliza:



```bash

python -m pytest --cov=src --cov-report=term-missing

```



Se ejecutaron 112 pruebas automatizadas y todas fueron aprobadas. La cobertura total del código fue de 100%.



## 7. Estructura de carpetas



```text

sistema-recomendacion-peliculas/

│

├── docs/

│   └── final/

│

├── src/

│   ├── __init__.py

│   ├── algebra_booleana.py

│   ├── logica.py

│   ├── peliculas.py

│   ├── recomendador.py

│   ├── tabla_verdad.py

│   └── pruebas/

│       └── test_recomendador.py

│

├── tests/

│   ├── test_algebra_booleana.py

│   ├── test_logica.py

│   └── test_tabla_verdad.py

│

├── README.md

├── pytest.ini

└── requirements.txt

```



**Descripción de las carpetas:**



- `src/`: contiene los módulos principales del sistema.






## Aportes registrados en el repositorio
- Derek Molina: estructura inicial, operadores lógicos y sus pruebas.
- Sofía Paredes: tabla de verdad, álgebra de Boole y sus pruebas.
- Fernanda Cepeda: catálogo, modelo general, pruebas del catálogo y README.
- Bianca Yumisaca: sistema recomendador y sus pruebas.
- María José Miranda: menú por consola, sus pruebas y sección de diseño.
- Zulay Luisa: documentación final y evidencias.

Nota: el commit "test: agregar pruebas de los módulos del proyecto" incluye copias idénticas de pruebas escritas antes por Sofía y Fernanda.
