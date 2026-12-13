# Plan de pruebas de TaskFlow

Este documento analiza la aplicación TaskFlow (commit `92ca9d1`) antes de escribir sus pruebas automatizadas. Recoge qué código implementa cada requisito, qué puede fallar, cómo se priorizan las pruebas, qué queda fuera y con qué estrategia técnica se aborda.

Todas las referencias al código siguen el formato `fichero › función`. Los requisitos son los de [`docs/requisitos.md`](../requisitos.md).

## 1. Mapa de la aplicación

La aplicación tiene cuatro módulos en la raíz:

- `database.py` define el motor SQLite y la dependencia `get_db`.
- `models.py` define el modelo `Task` y los enums `Priority` y `Category`.
- `schemas.py` contiene la validación de formularios con Pydantic.
- `main.py` contiene todas las rutas y la lógica de consulta.

Las vistas son plantillas Jinja2 en `templates/`.

| Requisito | Ruta HTTP | Función y fichero | Plantilla |
|---|---|---|---|
| RF-01 Crear tarea | `GET /tasks/new`, `POST /tasks/new` | `main.py › new_task`, `main.py › create_task`, `schemas.py › TaskCreate` | `form.html` |
| RF-02 Listar por fecha límite | `GET /` | `main.py › list_tasks`, `main.py › get_filtered_tasks` (ordena por `due_date IS NULL`, `due_date` e `id`) | `index.html` |
| RF-03 Editar | `GET /tasks/{task_id}/edit`, `POST /tasks/{task_id}/edit` | `main.py › edit_task`, `main.py › update_task`, `schemas.py › TaskUpdate` | `form.html` |
| RF-04 Eliminar con confirmación | `POST /tasks/{task_id}/delete` | `main.py › delete_task`. La confirmación es el modal `deleteTaskModal-{id}`, que funciona con el JavaScript de Bootstrap | `index.html` |
| RF-05 Completar o reabrir | `POST /tasks/{task_id}/toggle` | `main.py › toggle_task` | `index.html` |
| RF-06 Filtrar por estado, prioridad y categoría | `GET /?status=&priority=&category=` | `main.py › filter_validation_message`, `main.py › get_filtered_tasks` | `index.html` |
| RF-07 Resaltar vencidas o próximas | `GET /` | Bucle `due_status` de `main.py › list_tasks` (vencida si la fecha es anterior a hoy; pronto si es hasta hoy + 2 días) | `index.html` (`table-danger`, `table-warning`, insignias «Vencida» y «Vence pronto») |
| RF-08 Persistencia en SQLite | Todas | `database.py` (`DATABASE_URL = "sqlite:///./taskflow.db"`, `engine`, `get_db`) y `main.py › lifespan` (`create_all`) | — |
| RF-09 Búsqueda por texto | `GET /?q=` | `main.py › get_filtered_tasks` (`ilike` sobre `title` y `description`) | `index.html` |
| RF-10 Categorías | `GET /?category=`, formularios | `models.py › Category`, `schemas.py › validate_category`, `main.py › filter_validation_message` | `form.html` (opciones fijas), `index.html` |
| RF-11 Estadísticas | `GET /stats` | `main.py › task_stats` | `stats.html` (Chart.js por CDN) |
| RF-12 Exportar a CSV | `GET /export.csv` | `main.py › export_tasks` (reutiliza `get_filtered_tasks`) | Enlace «Exportar CSV» de `index.html` |
| RNF-01 Arranque local | — | `requirements.txt`; `main.py` monta `static/` y `templates/` con rutas relativas | — |
| RNF-02 Validación con mensajes claros | Todos los POST y filtros | `schemas.py › _TaskFormBase` (validadores), `main.py › task_not_found` (404), `main.py › invalid_filter_response` (422) | `form.html`, `error.html` |
| RNF-03 Interfaz responsive | Todas | Rejilla y barra de navegación de Bootstrap 5 | `base.html` y el resto |
| RNF-04 Código organizado y comentado | — | Separación en `database.py`, `models.py`, `schemas.py` y `main.py`, con docstrings en español | — |

## 2. Funcionalidades críticas y riesgos

| Requisito | Qué puede fallar |
|---|---|
| RF-01 | Que una tarea inválida llegue a la base de datos o que el error no se muestre en el campo correcto. `main.py › create_task` asigna cada error a su campo a partir de `error["loc"]`. Los errores lanzados por `schemas.py › require_title` no llevan campo y se asignan al título por defecto. |
| RF-02 | Que las tareas sin fecha no queden al final o que el orden cambie entre ejecuciones con fechas iguales. El orden depende de la expresión `Task.due_date.is_(None)` y del desempate por `id`. |
| RF-03 | Que se modifique otra tarea, que se pierdan campos o que se valide antes de comprobar si la tarea existe. `main.py › update_task` busca la tarea antes de validar, así que un id inexistente debe dar 404 aunque los datos sean inválidos. El tratamiento de errores está duplicado respecto a `create_task`. |
| RF-04 | Borrar sin confirmación o borrar otra tarea. El servidor no pide confirmación: solo el modal del navegador la pide. Un POST directo borra sin preguntar, así que la confirmación solo se puede comprobar con pruebas de interfaz. |
| RF-05 | Que el estado no se alterne o no se guarde, o que el mensaje no corresponda al nuevo estado (`main.py › toggle_task` elige «Tarea completada» o «Tarea reabierta»). |
| RF-06 | Filtros combinados que se anulan entre sí, o valores manipulados en la URL que lleguen a `Priority(priority)` o `Category(category)` y produzcan un error 500. `main.py › filter_validation_message` debe interceptarlos antes con un 422. |
| RF-07 | Errores de frontera: hoy, hoy + 2 y hoy + 3 días. También que se resalten tareas completadas o sin fecha. La regla depende de `date.today()`, y la misma regla de «vencida» está escrita otra vez en `main.py › task_stats`. |
| RF-08 | Pérdida de datos al reiniciar, o que la base de datos se cree en otra carpeta. `DATABASE_URL` es relativa al directorio desde el que se lanza Uvicorn (`database.py`). |
| RF-09 | Búsquedas que no encuentran coincidencias con tildes o mayúsculas no ASCII, y comodines `%` y `_` que no se escapan (`main.py › get_filtered_tasks`). |
| RF-10 | Que se desincronicen las tres listas de categorías: el enum de `models.py › Category`, los mensajes de `schemas.py` y `main.py › filter_validation_message`, y las `<option>` fijas de `form.html`. |
| RF-11 | División por cero sin tareas (`main.py › task_stats` usa `if total_tasks else 0`), recuentos erróneos o datos de los gráficos desalineados con las etiquetas. |
| RF-12 | Que el CSV no respete los filtros, que el separador o la codificación (`;`, UTF-8 con BOM) se rompan con comillas, `;` o saltos de línea, o que el nombre del fichero lleve una fecha incorrecta. |
| RNF-02 | Que algún caso produzca un 500 o una respuesta JSON de FastAPI en lugar de una página con un mensaje en español. |

## 3. Matriz de priorización

La prioridad combina el impacto de un fallo con la probabilidad de que ocurra:

| Impacto \ Probabilidad | Alta | Media | Baja |
|---|---|---|---|
| **Alto** | Crítica | Crítica | Alta |
| **Medio** | Alta | Alta | Media |
| **Bajo** | Media | Media | Baja |

Hay un ajuste: las operaciones que modifican o pueden perder datos suben un nivel, aunque su probabilidad de fallo sea baja. Esto afecta a RF-05 y RF-08.

| Requisito | Impacto | Probabilidad | Prioridad | Nivel de prueba | Justificación |
|---|---|---|---|---|---|
| RF-01 Crear | Alto | Media | **Crítica** | Unitaria + integración + interfaz | Es la entrada de todos los datos, y la validación propia de `schemas.py` tiene muchas ramas. |
| RNF-02 Validación | Alto | Media | **Crítica** | Unitaria + integración | FastAPI convierte los campos vacíos en `None` antes de validar (ver sección 5), así que el mensaje real depende de cómo llega el dato. |
| RF-03 Editar | Alto | Media | **Crítica** | Integración | Modifica datos existentes y duplica la lógica de errores de `create_task`. |
| RF-04 Eliminar | Alto | Media | **Crítica** | Integración + interfaz | Es irreversible, y la confirmación solo existe en el navegador. |
| RF-05 Completar | Alto | Baja | **Crítica** (ajuste) | Integración + interfaz | El código es simple, pero cambia el estado que usan el resaltado y las estadísticas. |
| RF-08 Persistencia | Alto | Baja | **Crítica** (ajuste) | Integración | Un fallo supone perder todos los datos del usuario. |
| RF-02 Orden | Medio | Media | **Alta** | Integración | El orden con fechas nulas usa una expresión SQL específica de este código. |
| RF-06 Filtros | Medio | Media | **Alta** | Unitaria + integración | La validación de la URL está separada de los enums y hay que mantenerla a mano. |
| RF-07 Vencidas / 48 h | Medio | Alta | **Alta** | Integración | Depende de `date.today()` y tiene tres fronteras. |
| RF-09 Búsqueda | Medio | Alta | **Alta** | Integración | `ilike` en SQLite no trata bien las tildes (comprobado, ver sección 6). |
| RF-10 Categorías | Medio | Media | **Alta** | Unitaria + integración | Los valores se repiten en tres sitios que pueden desincronizarse. |
| RF-11 Estadísticas | Bajo | Media | **Media** | Integración | Es informativa y no modifica datos, pero tiene el caso límite de cero tareas. |
| RF-12 CSV | Bajo | Media | **Media** | Integración | No afecta a los datos de la app, pero el formato tiene varios detalles (BOM, `;`, comillas). |
| RNF-01 Arranque | Bajo | Baja | **Baja** | Integración (humo) | Cualquier test que importe `main` ya lo comprueba de forma implícita. |
| RNF-03 Responsive | Bajo | Baja | **Baja** | Interfaz (viewport móvil) | Lo resuelve la rejilla de Bootstrap; basta un test con viewport móvil. |
| RNF-04 Organización | Bajo | Baja | **Baja** | Revisión manual | No se puede automatizar con sentido. |

## 4. Alcance

### Qué se prueba

- **Validación** (`schemas.py`): todos los validadores de `_TaskFormBase`, con sus mensajes exactos.
- **Funciones auxiliares de `main.py`:** `filter_validation_message` y `get_filtered_tasks`.
- **Todas las rutas de `main.py`:** códigos de estado, redirecciones 303 con su `Location`, contenido HTML relevante y estado de la base de datos después de cada operación.
- **Persistencia** con una base de datos en fichero.
- **Exportación CSV:** cabeceras HTTP, BOM, separador, filas y filtros.
- **Estadísticas:** recuentos, porcentaje y datos que se pasan a los gráficos.
- **Interfaz con Playwright:** crear una tarea, ver un error de validación, cancelar y confirmar el modal de borrado, completar y reabrir, filtrar, y ver el listado en un móvil.

### Qué queda fuera

| Elemento | Motivo |
|---|---|
| Que Chart.js y Bootstrap se dibujen correctamente | Son librerías de terceros cargadas por CDN. Solo se comprueban los datos que les pasa la app (`*_chart_data` en `task_stats`) y que el modal funciona. |
| Rendimiento y carga | No hay requisitos de rendimiento, y la app es para un solo usuario con SQLite. |
| CSRF, autenticación y autorización | La app no tiene usuarios ni sesiones, y ningún requisito lo pide. Los riesgos de seguridad visibles en el código sí se anotan en la sección 6. |
| RNF-04 | Es una cualidad del código, no un comportamiento; se revisa a mano. |
| `schemas.py › TaskOut` | Ninguna ruta lo usa. Su definición queda cubierta al importar el módulo. |
| Instalación con `pip install -r requirements.txt` | Depende del entorno; se valida al preparar el entorno de pruebas, no con un test. |

## 5. Estrategia técnica

### Herramientas

| Herramienta | Uso |
|---|---|
| pytest | Ejecutor. Los marcadores `unit`, `integration` y `e2e` permiten lanzar cada nivel por separado. |
| `fastapi.testclient.TestClient` (requiere httpx) | Pruebas de integración contra la app sin levantar un servidor. |
| pytest-cov | Cobertura de líneas y de ramas, con un informe `term-missing` y otro en HTML. |
| Playwright (`pytest-playwright`, Chromium) | Pruebas de interfaz: el modal de borrado, la navegación y el viewport móvil. |
| pytest-html | Informe HTML de cada ejecución, como evidencia. |

### Aislar la base de datos sin modificar la app

`database.py` fija `DATABASE_URL` y crea `engine` al importarse, y `main.py` importa ese `engine` directamente. Sin precauciones, las pruebas escribirían en el `taskflow.db` real. El aislamiento se hace así, sin tocar la app:

1. Se crea un engine de prueba SQLite en memoria con `poolclass=StaticPool` y `connect_args={"check_same_thread": False}`. `StaticPool` hace que todas las conexiones compartan la misma base de datos. `check_same_thread=False` es necesario porque `TestClient` ejecuta las rutas síncronas en otro hilo.
2. Se crean las tablas con `Base.metadata.create_all(test_engine)` y se sustituye la dependencia con `app.dependency_overrides[get_db]` por una sesión de ese engine.
3. Se parchea `main.engine` con `monkeypatch.setattr(main, "engine", test_engine)`. Hace falta porque `main.py › lifespan` ejecuta `create_all(bind=engine)` sobre el engine real cuando se usa `with TestClient(app)`, y sin el parche crearía un `taskflow.db` vacío en la raíz. Crear el engine real no conecta, así que importar `main` no crea el fichero.
4. Cada test empieza con la base de datos vacía (tablas recreadas o transacción descartada) para que los tests sean independientes.
5. RF-08 se prueba con un fichero en `tmp_path` en lugar de memoria: se crea una tarea, se cierra la sesión, se descarta el engine (`dispose`) y se abre otro sobre el mismo fichero para comprobar que la tarea sigue ahí.

### Rutas relativas

`main.py` monta `StaticFiles(directory="static")`, que comprueba que la carpeta exista en el momento de importar el módulo, y `Jinja2Templates(directory="templates")` también usa una ruta relativa. Por eso pytest debe ejecutarse desde la raíz del repositorio, con `pythonpath = .` y `testpaths = tests` en su configuración.

### Fechas que dependen de `date.today()`

`main.py` importa `from datetime import date` y llama a `date.today()` en `list_tasks`, `export_tasks` y `task_stats`.

- **Regla general:** los datos de prueba se crean con fechas relativas a hoy (`today - 1 día`, `today`, `today + 2`, `today + 3`). Así las pruebas no caducan y no hace falta ninguna dependencia extra.
- **Fecha exacta:** cuando haga falta (el nombre `taskflow_tareas_AAAA-MM-DD.csv`, o evitar que un test falle si cruza la medianoche), se sustituye `main.date` por una subclase de `date` cuyo `today()` devuelve una fecha fija: `monkeypatch.setattr(main, "date", FakeDate)`. Como es una subclase, sus valores se comparan sin problemas con las fechas reales que devuelve SQLAlchemy. No se usa freezegun.

### Redirecciones

Los POST correctos devuelven 303 hacia `/?msg=...`. Las pruebas usan `follow_redirects=False` para comprobar el código y la cabecera `Location`, y después consultan la base de datos o el listado.

### Pruebas de interfaz

Playwright necesita un servidor real. Un `uvicorn` lanzado en un subproceso usaría el `taskflow.db` real, porque los `dependency_overrides` no cruzan procesos. Por eso el servidor se arranca con `uvicorn.Server` en un hilo del mismo proceso, en un puerto libre, con los mismos overrides y el mismo parche de `main.engine`, y una base de datos en un fichero temporal. El modal de borrado y Chart.js se cargan por CDN, así que estas pruebas necesitan conexión a internet.

### Dificultades del código que afectan a las pruebas

1. **Los campos de formulario vacíos llegan como `None`.** En FastAPI 0.168.0, un campo de formulario con valor `""` se trata como ausente y toma su valor por defecto (`fastapi/dependencies/utils.py › _get_multidict_value`). Las rutas declaran todos los campos con `= None`. Esto tiene dos consecuencias:
   - Un título vacío enviado por HTTP muestra «El título es obligatorio.» (lo lanza `schemas.py › require_title`) y no «El título no puede estar vacío.». Este segundo mensaje solo aparece si el título tiene solo espacios, o en las pruebas unitarias del schema.
   - Si falta la prioridad o la categoría, el valor `None` se pasa explícitamente al schema y `validate_priority` o `validate_category` lo rechazan con un 422. Los valores por defecto del schema (`media`, `Personal`) nunca se aplican desde las rutas.
2. **La regla de «vencida» está duplicada** en `main.py › list_tasks` y `main.py › task_stats`. Hay que probarla en las dos rutas.
3. **`get_db` no se ejecuta en las pruebas** porque se sustituye. Su cuerpo (`database.py › get_db`) se cubre con un test unitario que recorre el generador y comprueba que cierra la sesión. Crear una `SessionLocal` sin hacer consultas no conecta, así que no crea `taskflow.db`.
4. **La confirmación de borrado es solo de cliente.** A nivel de integración, `POST /tasks/{id}/delete` borra directamente. La confirmación de RF-04 solo puede verificarse con Playwright.
5. **El servidor solo valida, el navegador también.** `form.html` tiene `required` y `maxlength="200"`, que `TestClient` no aplica. En las pruebas de integración es fácil enviar datos que el navegador bloquearía.

## 6. Casos límite y posibles defectos

### Casos límite que hay que cubrir

- **Título.** Ausente, `None`, solo espacios, con espacios alrededor (se recorta), y de 200 y 201 caracteres después de recortar. El límite se cuenta en caracteres, no en bytes.
- **Fecha límite.** `2026-12-31` es válida. `""` se convierte en `None`. Hay que rechazar `2026-02-30`, `31/12/2026`, `2026-1-5` y `20261231`. Las dos últimas las acepta `date.fromisoformat` en Python 3.11 o posterior, pero las rechaza la comprobación `parsed_date.isoformat() == value` de `schemas.py › parse_due_date`.
- **Prioridad y categoría.** Cada valor válido, un valor manipulado, y mayúsculas distintas (`Alta`, `personal`), tanto en el formulario como en los filtros de la URL.
- **Errores combinados.** Si faltan el título y la fecha es inválida, solo se muestra el error del título: `require_title` (`mode="before"` a nivel de modelo) corta la validación antes de que se ejecuten los validadores de campo.
- **Filtros de URL.** `status=""` equivale a `all`; `status=ALL` da 422. Un `q` con solo espacios no filtra. Varios filtros inválidos a la vez dan un único mensaje con todos los errores. Con un filtro inválido, `/export.csv` devuelve la página de error y no un CSV.
- **Ids.** Un id inexistente da 404 en `GET` y `POST /edit`, en `/delete` y en `/toggle`. En `POST /edit` con datos inválidos sobre un id inexistente, gana el 404.
- **Orden.** Tareas sin fecha al final, y empate de fechas resuelto por `id`.
- **Fronteras de RF-07.** Ayer da vencida, hoy y hoy + 2 dan «pronto», hoy + 3 no se resalta, y una tarea completada o sin fecha nunca se resalta. «48 h» se aplica como dos días naturales: una tarea que vence en hoy + 2 puede estar a casi 72 horas.
- **Estadísticas.** Con cero tareas, el porcentaje es 0, se muestra el estado vacío y no se incluye el script de Chart.js. Con 1 de 3 completadas, se muestra 33.3 %.
- **CSV.** Descripciones con `;`, comillas y saltos de línea (deben ir entre comillas). La primera línea empieza por el BOM `﻿`. «Sí» y «No» en la columna Completada. `created_at` incluye microsegundos, así que no se debe comparar como texto exacto.
- **Métodos.** `GET /tasks/{id}/delete` devuelve 405.

### Posibles defectos que hay que buscar

Los defectos 1 a 3 se han reproducido directamente en SQLite con Python, fuera de la app. Los demás se deducen del código. Todos deben confirmarse con un test contra la app antes de darlos por buenos.

| # | Posible defecto | Origen | Cómo detectarlo |
|---|---|---|---|
| 1 | **La búsqueda no ignora mayúsculas con tildes.** SQLite solo compara sin distinguir mayúsculas en ASCII: `'título' LIKE '%TÍTULO%'` devuelve 0. Además, buscar `TITULO` sin tilde tampoco encuentra «título». | `main.py › get_filtered_tasks` (`ilike`) | Crear «Entrega del título» y buscar `TÍTULO`. |
| 2 | **Los comodines no se escapan.** El texto se incrusta en `f"%{search_text}%"`, así que buscar `%` devuelve todas las tareas y `_` encaja con cualquier carácter. | `main.py › get_filtered_tasks` | Buscar `%` con tareas que no contienen ese carácter. |
| 3 | **Error 500 con ids enormes.** FastAPI acepta enteros de cualquier tamaño en `task_id`, pero el controlador de SQLite lanza `OverflowError` con enteros de más de 64 bits (comprobado con `sqlite3`). | `main.py › edit_task`, `update_task`, `delete_task`, `toggle_task` (`db.get`) | `GET /tasks/99999999999999999999/edit` debería dar 404, no 500. |
| 4 | **Id no numérico devuelve JSON.** `/tasks/abc/edit` devuelve el 422 en JSON de FastAPI en lugar de `error.html`, incoherente con RNF-02. | Validación de tipos de FastAPI; no hay manejador de excepciones propio | Comprobar el `Content-Type` de la respuesta. |
| 5 | **Inyección de fórmulas en el CSV.** Un título que empieza por `=`, `+`, `-` o `@` se exporta tal cual, y una hoja de cálculo lo ejecutaría como fórmula. | `main.py › export_tasks` | Exportar una tarea titulada `=1+1`. |
| 6 | **El parámetro `msg` admite cualquier texto.** Jinja2 lo escapa, así que no hay XSS, pero `/?msg=...` permite mostrar un mensaje falso dentro de la app. | `main.py › list_tasks`, `base.html` | Comprobar que `?msg=<script>` sale escapado y documentar la suplantación. |
| 7 | **La descripción no se recorta ni tiene límite.** Una descripción con solo espacios se guarda tal cual, a diferencia del título. | `schemas.py › validate_description` | Crear una tarea con descripción `"   "`. |
| 8 | **Se aceptan fechas límite pasadas.** Los requisitos no lo prohíben; hay que decidir si es un defecto o el comportamiento esperado. | `schemas.py › parse_due_date` | Crear una tarea con fecha de ayer. |

Si un test confirma un defecto, se informa y no se corrige la app sin una petición explícita, como indica `CLAUDE.md`.

## 7. Objetivos medibles

| Nivel | Tests aproximados | Contenido |
|---|---|---|
| Unitario | ~30 | Validadores de `schemas.py`, `filter_validation_message`, enums y valores por defecto de `models.py`, y `get_db` |
| Integración | ~40 | Todas las rutas con la base de datos en memoria, `get_filtered_tasks`, RF-07 con fechas relativas, CSV, estadísticas y persistencia en fichero |
| Interfaz (e2e) | 6–8 | Crear una tarea, error de validación, modal (cancelar y confirmar), completar y reabrir, filtro, viewport móvil |
| **Total** | **~75** | |

Criterios de éxito:

- **Cobertura de líneas:** al menos el 90 % en `main.py`, `schemas.py`, `models.py` y `database.py`, y el 100 % en `schemas.py`. La cobertura de ramas se mide y se informa aparte.
- **Trazabilidad:** cada requisito de RF-01 a RF-12, y RNF-02, cubierto por al menos un test. Lo identifica el docstring de cada test.
- **Defectos:** cada posible defecto de la sección 6 tiene un test que lo confirma o lo descarta.
- **Tiempo:** la suite sin e2e (`pytest -m "not e2e"`) tarda menos de 30 segundos.
- **Independencia:** ningún test depende del orden de ejecución ni deja datos en `taskflow.db`.
