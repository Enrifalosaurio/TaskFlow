# TaskFlow

TaskFlow es una aplicación web para que estudiantes organicen sus tareas y entregas, consulten sus fechas límite y sigan su progreso.

## Funcionalidades

- **RF-01:** Crear tareas con título, descripción, prioridad y fecha límite.
- **RF-02:** Listar las tareas ordenadas por fecha límite.
- **RF-03:** Editar tareas existentes.
- **RF-04:** Eliminar tareas con confirmación.
- **RF-05:** Marcar tareas como completadas o pendientes.
- **RF-06:** Filtrar por estado, prioridad y categoría.
- **RF-07:** Resaltar tareas vencidas o que vencen en las próximas 48 horas.
- **RF-08:** Guardar los datos en SQLite para conservarlos al reiniciar la aplicación.
- **RF-09:** Buscar tareas por texto en el título y la descripción.
- **RF-10:** Organizar tareas en las categorías Universidad, Trabajo y Personal.
- **RF-11:** Consultar estadísticas de progreso y tareas por prioridad, con gráficos.
- **RF-12:** Exportar tareas a un archivo CSV.

## Stack tecnológico

- Python 3.11 o superior
- FastAPI y Uvicorn
- SQLAlchemy 2.x y SQLite
- Pydantic y `python-multipart`
- Jinja2 (`Jinja2Templates`)
- Bootstrap 5 por CDN
- Chart.js por CDN para los gráficos

Las dependencias de Python están fijadas en `requirements.txt`.

## Requisitos previos

- Python 3.11 o superior
- Git

## Instalación y ejecución

### Windows (PowerShell)

1. Clona el repositorio y entra en su carpeta:

   ```powershell
   git clone https://github.com/Enrifalosaurio/TaskFlow.git
   cd TaskFlow
   ```

2. Crea y activa el entorno virtual:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

4. Inicia la aplicación desde la raíz del repositorio:

   ```powershell
   uvicorn main:app --reload
   ```

### Linux y macOS

1. Clona el repositorio y entra en su carpeta:

   ```bash
   git clone https://github.com/Enrifalosaurio/TaskFlow.git
   cd TaskFlow
   ```

2. Crea y activa el entorno virtual:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Inicia la aplicación desde la raíz del repositorio:

   ```bash
   uvicorn main:app --reload
   ```

## URLs útiles

Con el servidor en ejecución:

- Aplicación: <http://127.0.0.1:8000/>
- Documentación automática de FastAPI: <http://127.0.0.1:8000/docs>
- Estadísticas: <http://127.0.0.1:8000/stats>

## Pruebas

Los comandos son para PowerShell y se ejecutan desde la raíz del repositorio, con el entorno virtual creado y activado (pasos 1 y 2 de la instalación). No hace falta arrancar la aplicación: las pruebas usan bases de datos temporales y no tocan `taskflow.db`.

### Instalación

```powershell
pip install -r requirements-dev.txt
playwright install chromium
```

### Ejecución

```powershell
python -m pytest                    # toda la suite
python -m pytest -m unit            # solo unitarias
python -m pytest -m integration     # solo integración
python -m pytest -m e2e             # solo interfaz (Playwright)
python -m pytest -m "not e2e"       # suite rápida, sin navegador
```

> **Los tests e2e necesitan conexión a internet**: Bootstrap se carga desde un CDN, y sin él no funcionan el modal de borrado, el menú móvil ni el resaltado.

Para ver las pruebas de interfaz en un navegador visible y a cámara lenta:

```powershell
python -m pytest -m e2e --headed --slowmo 500
```

### Cobertura e informes

```powershell
python -m pytest --cov --cov-report=term-missing                  # cobertura en la terminal
python -m pytest --cov --cov-report=html                          # cobertura en htmlcov/index.html
python -m pytest --html=reports/pytest.html --self-contained-html  # informe en reports/pytest.html
```

### Resultados actuales

| Medida | Resultado |
|---|---|
| Casos de prueba | 244 (111 `unit`, 125 `integration`, 8 `e2e`) |
| Pasan | 229 |
| Fallos esperados (`xfail`) | 15 |
| Cobertura (líneas y ramas) | 99 % |

Los `xfail` son defectos confirmados de la aplicación que todavía no se han corregido.

- [Trazabilidad entre requisitos y tests](docs/pruebas/trazabilidad.md)
- [Defectos conocidos](docs/pruebas/trazabilidad.md#defectos-conocidos)

## Estructura del proyecto

```text
TaskFlow/
├── README.md                         # Guía del proyecto
├── CLAUDE.md                         # Reglas y contexto para Claude Code
├── database.py                       # Configuración de SQLite y sesiones SQLAlchemy
├── main.py                           # Aplicación FastAPI y rutas
├── models.py                         # Modelos y opciones de tareas
├── requirements.txt                  # Dependencias de Python
├── requirements-dev.txt              # Dependencias de las pruebas
├── pytest.ini                        # Configuración de pytest y marcadores
├── .coveragerc                       # Configuración de la cobertura
├── schemas.py                        # Validación de datos con Pydantic
├── taskflow.db                       # Base de datos SQLite local
├── docs/
│   ├── arquitectura.md               # Arquitectura de la aplicación
│   ├── idea.md                       # Descripción e idea del proyecto
│   ├── requisitos.md                 # Requisitos funcionales y no funcionales
│   ├── prompts/
│   │   ├── prompt-01.md              # Conversación de generación 01
│   │   ├── prompt-02.md              # Conversación de generación 02
│   │   ├── prompt-03.md              # Conversación de generación 03
│   │   ├── prompt-04.md              # Conversación de generación 04
│   │   ├── prompt-05.md              # Conversación de generación 05
│   │   ├── prompt-06.md              # Conversación de generación 06
│   │   ├── prompt-07.md              # Conversación de generación 07
│   │   ├── prompt-08.md              # Conversación de generación 08
│   │   ├── prompt-09.md              # Conversación de generación 09
│   │   ├── prompt-10.md              # Conversación de generación 10
│   │   └── prompt-11.md              # Conversación de generación 11
│   └── pruebas/
│       ├── plan-pruebas.md           # Plan de pruebas
│       ├── revision-suite.md         # Revisión crítica de la suite
│       ├── trazabilidad.md           # Requisitos, tests y defectos conocidos
│       ├── generar_trazabilidad.py   # Script que genera trazabilidad.md
│       ├── prompts/
│       │   ├── prompt-00.md          # Sesión piloto: CLAUDE.md y plan de pruebas
│       │   ├── prompt-01.md          # Entorno de pruebas
│       │   ├── prompt-02.md          # Fixtures base y test de humo
│       │   ├── prompt-03.md          # Unitarias de validación
│       │   ├── prompt-04.md          # Filtros, modelos, get_db y consultas
│       │   ├── prompt-05.md          # Integración de crear, editar, eliminar y completar
│       │   ├── prompt-06.md          # Integración de listado, CSV, estadísticas y persistencia
│       │   ├── prompt-07.md          # Interfaz con Playwright
│       │   ├── prompt-08.md          # Revisión, trazabilidad y documentación
│       │   └── prompt-09.md          # Documentación final
│       └── transcripciones/
│           ├── sesion-piloto.txt     # Transcripción de la sesión piloto
│           ├── sesion-01.txt         # Transcripción de la sesión 01
│           ├── sesion-02.txt         # Transcripción de la sesión 02
│           ├── sesion-03.txt         # Transcripción de la sesión 03
│           ├── sesion-04.txt         # Transcripción de la sesión 04
│           ├── sesion-05.txt         # Transcripción de la sesión 05
│           ├── sesion-06.txt         # Transcripción de la sesión 06
│           ├── sesion-07.txt         # Transcripción de la sesión 07
│           └── sesion-08.txt         # Transcripción de la sesión 08
├── static/
│   └── css/
│       └── styles.css                # Estilos propios
├── templates/
│   ├── base.html                     # Plantilla base y navegación
│   ├── error.html                    # Página de error
│   ├── form.html                     # Formulario de tareas
│   ├── index.html                    # Listado y filtros de tareas
│   └── stats.html                    # Panel de estadísticas
└── tests/
    ├── conftest.py                   # Fixtures comunes: BD temporal, cliente y fecha fija
    ├── unit/
    │   ├── test_database.py          # Sesión de base de datos (get_db)
    │   ├── test_filters.py           # Validación de filtros
    │   ├── test_models.py            # Modelo Task y enums
    │   └── test_schemas.py           # Validación de formularios
    ├── integration/
    │   ├── conftest.py               # Fixtures de integración
    │   ├── helpers.py                # Utilidades compartidas
    │   ├── test_create_edit.py       # Crear y editar
    │   ├── test_delete_toggle.py     # Eliminar y completar
    │   ├── test_export_stats.py      # Exportación CSV y estadísticas
    │   ├── test_listing.py           # Listado, filtros y búsqueda
    │   ├── test_persistence.py       # Persistencia en SQLite
    │   ├── test_queries.py           # Consultas de filtrado y orden
    │   ├── test_smoke.py             # Prueba de humo
    │   └── test_task_defaults.py     # Valores por defecto de una tarea
    └── e2e/
        ├── conftest.py               # Servidor real para el navegador
        └── test_ui.py                # Pruebas de interfaz con Playwright
```

## Generación del código

- **Actividad 1, la aplicación:** se generó con **GitHub Copilot Chat en modo Ask**. Las conversaciones se encuentran en [`docs/prompts/`](docs/prompts/). La versión entregada es la del tag [`v1.0-act1`](https://github.com/Enrifalosaurio/TaskFlow/tree/v1.0-act1).
- **Actividad 2, la batería de pruebas:** se generó con **Claude Code**. Los prompts se encuentran en [`docs/pruebas/prompts/`](docs/pruebas/prompts/).