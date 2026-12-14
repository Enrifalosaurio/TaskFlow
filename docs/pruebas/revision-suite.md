# Revisión crítica de la suite de pruebas

Revisión de `tests/` en el commit `2f73583` (230 tests recogidos: 221 pasan y 9 son `xfail`) frente a las secciones 2 y 6 del [plan de pruebas](plan-pruebas.md).

Se han buscado tests duplicados, aserciones débiles, tests frágiles, fixtures mejorables, nombres o docstrings poco claros y huecos de cobertura funcional. Los hallazgos salen de leer el código: ninguno se ha comprobado todavía rompiendo la app a propósito.

**Gravedad:** *alta*, un fallo real de la app podría pasar sin detectarse o la trazabilidad saldría falseada; *media*, hueco o fragilidad acotados; *baja*, limpieza.

## Hallazgos

| ID | Hallazgo | Fichero / test | Gravedad | Propuesta | Aplicado | Motivo o cambio |
|---|---|---|---|---|---|---|
| H01 | El borrado y el completado en la interfaz se prueban con una sola tarea: un modal o un botón que actuara sobre otro id no se detectaría. | `e2e/test_ui.py` › `test_confirm_delete_removes_task`, `test_complete_and_reopen_task` | Alta | Crear dos tareas, actuar sobre la segunda y comprobar que la otra no cambia. | Sí | Dos tareas en ambos tests. |
| H02 | Nada prueba que el enlace «Exportar CSV» del listado lleve los filtros activos (RF-12). | Hueco en `integration/test_listing.py` | Alta | Test que lea el `href` con filtros activos, lo descargue y compare las filas. | Sí | `test_export_link_keeps_active_filters`. |
| H03 | No se prueba que al editar se puedan vaciar la descripción y la fecha (RF-03: «que se pierdan campos»). | Hueco en `integration/test_create_edit.py` | Alta | Test de edición con `""` en ambos campos; en la base de datos quedan `None`. | Sí | `test_edit_can_clear_description_and_due_date`. |
| H04 | Las `<option>` fijas de `form.html` no se comparan con los enums, que es el riesgo de RF-10 en la sección 2. | Hueco en `integration/test_create_edit.py` | Alta | Comparar las opciones del formulario y de los filtros con `Priority` y `Category`. | Sí | `test_form_offers_every_priority_and_category` y `test_list_filters_offer_every_priority_and_category`. |
| H05 | Varios docstrings omiten requisitos que el test sí prueba, lo que falsearía la trazabilidad. | `test_invalid_form_shows_error_and_keeps_values` (faltan RF-01 y RF-03), `test_invalid_filter_shows_error_page` (RF-12), `test_export_respects_filters` (RF-10), `test_stats_with_known_data` (RF-07) | Alta | Completar los docstrings. | Sí | Docstrings completados. |
| H06 | El defecto 5 solo se prueba con `=`; el plan cita `=`, `+`, `-` y `@`. Una corrección parcial pasaría. | `integration/test_export_stats.py` › `test_export_neutralizes_formulas` | Media | Parametrizar los cuatro caracteres (+3 `xfail`). | Sí | Cuatro casos, `xfail` estricto. |
| H07 | El defecto 4 (id no numérico) solo se prueba en `GET /edit`. | `integration/test_create_edit.py` › `test_edit_with_non_numeric_id_returns_404` | Media | Añadir `delete` y `toggle` (+`xfail`). | Sí | `test_non_numeric_id_returns_404`, `xfail` estricto. |
| H08 | El defecto 7 solo se prueba en el schema, y la sección 6 pide confirmarlo contra la app. | `unit/test_schemas.py` › `test_blank_description_is_kept_as_is` | Media | Añadir un test por HTTP que compruebe lo guardado. | Sí | `test_create_keeps_blank_description`. |
| H09 | Por HTTP no se prueban el alta solo con campos obligatorios, el recorte del título ni los 200 caracteres. | Hueco en `integration/test_create_edit.py` | Media | Test parametrizado de altas válidas en el límite. | Sí | `test_create_accepts_minimal_and_limit_values`. |
| H10 | La aserción exige que `class="table-danger"` sea el único atributo de la fila: añadir otro atributo rompería el test sin que la app falle. | `integration/test_listing.py` › `test_pending_task_is_highlighted`, `test_past_due_date_is_accepted` | Media | Comprobar que la clase está en la lista de clases de la fila. | Sí | `highlight_classes`. |
| H11 | Las expresiones regulares dependen de clases de Bootstrap (`h6 text-secondary`, `badge text-bg-primary rounded-pill`): un cambio de estilo rompe los tests. | `integration/test_export_stats.py` › `card_values`, `list_counts` | Media | Extraer los valores por estructura con `HTMLParser`. | Sí | `_StatsParser`. |
| H12 | Solo comprueba el código 200, aunque el docstring dice «muestra el listado sin tareas»; el estado vacío sin filtros no se prueba en integración. | `integration/test_smoke.py` › `test_list_with_empty_database_returns_200` | Media | Comprobar «Todavía no tienes tareas». | Sí | Aserción añadida. |
| H13 | Es redundante: 1 de 3 completadas da el mismo 33.3 % que el test de datos conocidos (2 de 6). | `integration/test_export_stats.py` › `test_stats_percentage_is_rounded_to_one_decimal` | Media | Cambiar a 2 de 3 (66.7 %), que distingue redondear de truncar. | Sí | Ahora 2 de 3. |
| H14 | Helpers y constantes duplicados (`HUGE_ID`, `MISSING_ID`), con una copia más débil de `assert_not_found_page` que no comprueba el mensaje. | `integration/test_create_edit.py`, `integration/test_delete_toggle.py` | Media | Moverlos a `tests/integration/helpers.py`. | Sí | `tests/integration/helpers.py`. |
| H15 | Completar y reabrir no comprueban que el resto de campos siga igual. | `integration/test_delete_toggle.py` › `test_toggle_changes_state_and_redirects` | Baja | Comparar la fila completa antes y después. | Sí | Compara la fila completa. |
| H16 | Con tareas no se comprueba que se cargue Chart.js; solo su ausencia sin tareas. | `integration/test_export_stats.py` › `test_stats_with_known_data` | Baja | Añadir la aserción. | Sí | Aserción añadida. |
| H17 | El defecto 1 no prueba su segunda parte: buscar `TITULO` sin tilde. | `integration/test_queries.py` › `test_search_ignores_case_in_accented_letters` | Baja | Añadir el caso (+1 `xfail`). | Sí | `test_search_ignores_case_and_accents`, ambos casos `xfail` estricto. |
| H18 | Está marcado `unit`, pero usa la base de datos. | `unit/test_models.py` › `test_saved_task_gets_default_values` | Baja | Marcarlo `integration`. | Sí | Movido a `tests/integration/test_task_defaults.py`: un test `integration` no debe estar en `tests/unit/`. |
| H19 | Duplica lo que ya comprueban los tests del listado. | `integration/test_smoke.py` › `test_created_task_appears_in_list` | Baja | Eliminarlo. | Sí | Eliminado. |
| H20 | El orden y los filtros se repiten en la consulta, el HTML y el CSV. | `integration/test_queries.py`, `test_listing.py`, `test_export_stats.py` | Baja | No tocar: cada nivel cubre una capa distinta. | No | Decisión del autor: cada nivel prueba una capa distinta (la consulta, el HTML del listado y el CSV), y un fallo en una no lo detectan las otras. Quitar casos ahorraría muy poco: la suite sin e2e tarda unos segundos. |
| H21 | Aserciones que no aportan: `second_engine is not first_engine` siempre es cierta, y `db_session.get` repite lo que ya dice `task_states`. | `integration/test_persistence.py`, `integration/test_delete_toggle.py` | Baja | Quitarlas. | Sí | Aserciones quitadas. |

## Fragilidad por hora u orden

No se han encontrado problemas. Los tests que dependen de la fecha usan `fixed_today` o márgenes amplios (ayer, hoy + 30), y cada test parte de una base de datos vacía.

## Resultado

Se aplicaron 20 de los 21 hallazgos; H20 no se aplicó. No se modificó el código de la app.

| | Antes | Después |
|---|---|---|
| Casos recogidos | 230 | 244 |
| Pasan | 221 | 229 |
| `xfail` | 9 | 15 |
| Cobertura total (líneas y ramas) | 99 % | 99 % |

Los 6 `xfail` nuevos no son defectos nuevos: amplían los casos de los defectos 1, 4 y 5 del plan. Con `--runxfail`, los 15 fallan.

### Comprobación de los tests reforzados

Se rompió a propósito una copia temporal de la app, con un fallo cada vez. Los siete se detectaron:

| Hallazgo | Fallo introducido |
|---|---|
| H01 | El modal borra siempre la primera tarea |
| H01 | «Completar» actúa sobre la primera tarea |
| H02 | El enlace «Exportar CSV» pierde la búsqueda |
| H03 | Al editar se ignoran los campos vacíos |
| H04 | Falta una categoría en el formulario |
| H13 | El porcentaje se trunca en lugar de redondearse |
| H15 | Completar una tarea borra su descripción |
