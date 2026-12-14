# Trazabilidad de requisitos y defectos

> Generado por [`generar_trazabilidad.py`](generar_trazabilidad.py). No editar a mano: `python docs/pruebas/generar_trazabilidad.py`.

La suite tiene **244 casos** (84 funciones): 111 `unit`, 125 `integration`, 8 `e2e`. De ellos, 15 son `xfail`.

## Requisitos

Los requisitos están en [`docs/requisitos.md`](../requisitos.md). Un «caso» es cada combinación de parámetros que recoge pytest; una «función», cada `def test_…`. Un test que cita varios requisitos cuenta en todos, así que las columnas no suman el total.

| Requisito | Ficheros de test (casos) | Casos | Funciones | Nivel (casos) |
|---|---|---|---|---|
| RF-01 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (2)<br>[`integration/test_create_edit.py`](../../tests/integration/test_create_edit.py) (24)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (1)<br>[`unit/test_schemas.py`](../../tests/unit/test_schemas.py) (76) | 103 | 22 | unit 76, integration 25, e2e 2 |
| RF-02 | [`integration/test_listing.py`](../../tests/integration/test_listing.py) (1)<br>[`integration/test_queries.py`](../../tests/integration/test_queries.py) (3) | 4 | 3 | integration 4 |
| RF-03 | [`integration/test_create_edit.py`](../../tests/integration/test_create_edit.py) (28)<br>[`unit/test_schemas.py`](../../tests/unit/test_schemas.py) (74) | 102 | 20 | unit 74, integration 28 |
| RF-04 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (2)<br>[`integration/test_delete_toggle.py`](../../tests/integration/test_delete_toggle.py) (8) | 10 | 7 | integration 8, e2e 2 |
| RF-05 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (1)<br>[`integration/test_delete_toggle.py`](../../tests/integration/test_delete_toggle.py) (10) | 11 | 6 | integration 10, e2e 1 |
| RF-06 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (1)<br>[`integration/test_create_edit.py`](../../tests/integration/test_create_edit.py) (1)<br>[`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (6)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (20)<br>[`integration/test_queries.py`](../../tests/integration/test_queries.py) (11)<br>[`unit/test_filters.py`](../../tests/unit/test_filters.py) (12)<br>[`unit/test_models.py`](../../tests/unit/test_models.py) (1) | 52 | 16 | unit 13, integration 38, e2e 1 |
| RF-07 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (1)<br>[`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (1)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (10) | 12 | 5 | integration 11, e2e 1 |
| RF-08 | [`integration/test_persistence.py`](../../tests/integration/test_persistence.py) (1)<br>[`integration/test_task_defaults.py`](../../tests/integration/test_task_defaults.py) (1)<br>[`unit/test_database.py`](../../tests/unit/test_database.py) (1) | 3 | 3 | unit 1, integration 2 |
| RF-09 | [`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (6)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (11)<br>[`integration/test_queries.py`](../../tests/integration/test_queries.py) (9) | 26 | 8 | integration 26 |
| RF-10 | [`integration/test_create_edit.py`](../../tests/integration/test_create_edit.py) (9)<br>[`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (6)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (10)<br>[`integration/test_queries.py`](../../tests/integration/test_queries.py) (3)<br>[`integration/test_task_defaults.py`](../../tests/integration/test_task_defaults.py) (1)<br>[`unit/test_filters.py`](../../tests/unit/test_filters.py) (4)<br>[`unit/test_models.py`](../../tests/unit/test_models.py) (1)<br>[`unit/test_schemas.py`](../../tests/unit/test_schemas.py) (18) | 52 | 13 | unit 23, integration 29 |
| RF-11 | [`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (3) | 3 | 3 | integration 3 |
| RF-12 | [`integration/test_export_stats.py`](../../tests/integration/test_export_stats.py) (14)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (9) | 23 | 8 | integration 23 |
| RNF-01 | [`integration/test_smoke.py`](../../tests/integration/test_smoke.py) (2) | 2 | 2 | integration 2 |
| RNF-02 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (1)<br>[`integration/test_create_edit.py`](../../tests/integration/test_create_edit.py) (20)<br>[`integration/test_delete_toggle.py`](../../tests/integration/test_delete_toggle.py) (4)<br>[`integration/test_listing.py`](../../tests/integration/test_listing.py) (10)<br>[`unit/test_filters.py`](../../tests/unit/test_filters.py) (4)<br>[`unit/test_schemas.py`](../../tests/unit/test_schemas.py) (52) | 91 | 20 | unit 56, integration 34, e2e 1 |
| RNF-03 | [`e2e/test_ui.py`](../../tests/e2e/test_ui.py) (1) | 1 | 1 | e2e 1 |
| RNF-04 | — (revisión manual) | 0 | 0 | — |

RNF-04 (código organizado y comentado) se revisa a mano, como indica el [plan de pruebas](plan-pruebas.md#4-alcance).

## Defectos conocidos

Posibles defectos de la [sección 6 del plan](plan-pruebas.md#6-casos-límite-y-posibles-defectos). **Confirmado:** el test pide el comportamiento correcto y falla, por eso es `xfail`. **Documentado:** el comportamiento existe, se ha aceptado como limitación y el test lo fija. Ningún defecto se ha descartado, y ninguno se ha corregido en la app.

| Defecto | Descripción | Estado | Tests (casos) | Marca `xfail` |
|---|---|---|---|---|
| 1 | La búsqueda no ignora mayúsculas ni tildes fuera de ASCII | Confirmado | [`test_search_ignores_case_and_accents`](../../tests/integration/test_queries.py) (2) | `xfail` estricto (2 casos) |
| 2 | Los comodines `%` y `_` no se escapan | Confirmado | [`test_search_treats_wildcards_as_literal_text`](../../tests/integration/test_queries.py) (2) | `xfail` estricto (2 casos) |
| 3 | Un id de más de 64 bits provoca un error 500 | Confirmado | [`test_edit_with_huge_id_returns_404`](../../tests/integration/test_create_edit.py) (2)<br>[`test_huge_id_returns_404`](../../tests/integration/test_delete_toggle.py) (2) | `xfail` estricto (4 casos) |
| 4 | Un id no numérico devuelve JSON en lugar de la página de error | Confirmado | [`test_edit_with_non_numeric_id_returns_404`](../../tests/integration/test_create_edit.py) (1)<br>[`test_non_numeric_id_returns_404`](../../tests/integration/test_delete_toggle.py) (2) | `xfail` estricto (3 casos) |
| 5 | El CSV no neutraliza las fórmulas de hoja de cálculo | Confirmado | [`test_export_neutralizes_formulas`](../../tests/integration/test_export_stats.py) (4) | `xfail` estricto (4 casos) |
| 6 | `?msg=` admite cualquier texto: sale escapado (no hay XSS), pero permite suplantar un mensaje de la app | Documentado | [`test_msg_parameter_is_escaped`](../../tests/integration/test_listing.py) (1) | No: el test fija el comportamiento actual |
| 7 | Una descripción de solo espacios se guarda tal cual | Documentado | [`test_blank_description_is_kept_as_is`](../../tests/unit/test_schemas.py) (2)<br>[`test_create_keeps_blank_description`](../../tests/integration/test_create_edit.py) (1) | No: el test fija el comportamiento actual |
| 8 | Se aceptan fechas límite pasadas (los requisitos no lo prohíben) | Documentado | [`test_past_due_date_is_accepted`](../../tests/integration/test_listing.py) (1) | No: el test fija el comportamiento actual |
