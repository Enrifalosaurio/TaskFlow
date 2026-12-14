# docs/pruebas/generar_trazabilidad.py
"""Genera trazabilidad.md a partir de los docstrings y marcadores de los tests.

Se ejecuta desde la raíz del repositorio:

    python docs/pruebas/generar_trazabilidad.py

Recoge los tests con pytest sin ejecutarlos. Las filas de requisitos salen de
los docstrings; el estado y la descripción de cada defecto están en DEFECTS,
porque son una conclusión de la revisión y no se pueden deducir del código.
"""

import re
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).with_name("trazabilidad.md")
LEVELS = ("unit", "integration", "e2e")
REQUIREMENTS = [f"RF-{n:02d}" for n in range(1, 13)] + [
    f"RNF-{n:02d}" for n in range(1, 5)
]

# Defecto: (descripción, estado, tests que lo prueban).
DEFECTS = {
    1: (
        "La búsqueda no ignora mayúsculas ni tildes fuera de ASCII",
        "Confirmado",
        ["test_search_ignores_case_and_accents"],
    ),
    2: (
        "Los comodines `%` y `_` no se escapan",
        "Confirmado",
        ["test_search_treats_wildcards_as_literal_text"],
    ),
    3: (
        "Un id de más de 64 bits provoca un error 500",
        "Confirmado",
        ["test_edit_with_huge_id_returns_404", "test_huge_id_returns_404"],
    ),
    4: (
        "Un id no numérico devuelve JSON en lugar de la página de error",
        "Confirmado",
        ["test_edit_with_non_numeric_id_returns_404", "test_non_numeric_id_returns_404"],
    ),
    5: (
        "El CSV no neutraliza las fórmulas de hoja de cálculo",
        "Confirmado",
        ["test_export_neutralizes_formulas"],
    ),
    6: (
        "`?msg=` admite cualquier texto: sale escapado (no hay XSS), pero permite "
        "suplantar un mensaje de la app",
        "Documentado",
        ["test_msg_parameter_is_escaped"],
    ),
    7: (
        "Una descripción de solo espacios se guarda tal cual",
        "Documentado",
        ["test_blank_description_is_kept_as_is", "test_create_keeps_blank_description"],
    ),
    8: (
        "Se aceptan fechas límite pasadas (los requisitos no lo prohíben)",
        "Documentado",
        ["test_past_due_date_is_accepted"],
    ),
}


class Collector:
    """Plugin de pytest que guarda los datos de cada caso recogido."""

    def __init__(self):
        self.cases = []

    def pytest_collection_modifyitems(self, items):
        for item in items:
            levels = [name for name in LEVELS if item.get_closest_marker(name)]
            xfail = item.get_closest_marker("xfail")
            path, _, _ = item.location
            self.cases.append(
                {
                    "file": Path(path).as_posix(),
                    "name": item.originalname,
                    "levels": levels,
                    "xfail": xfail is not None,
                    "strict": bool(xfail and xfail.kwargs.get("strict")),
                    "requirements": set(
                        re.findall(r"\bRN?F-\d{2}\b", item.function.__doc__ or "")
                    ),
                }
            )


def collect() -> list[dict]:
    """Recoge la suite y comprueba que cada test tenga nivel y requisito."""
    collector = Collector()
    code = pytest.main(
        ["--collect-only", "-qq", "-p", "no:cacheprovider", "--rootdir", str(ROOT), str(ROOT / "tests")],
        plugins=[collector],
    )
    if code != 0:
        sys.exit(f"La recogida de tests ha fallado (código {code}).")

    for case in collector.cases:
        where = f"{case['file']}::{case['name']}"
        if len(case["levels"]) != 1:
            sys.exit(f"{where}: debe tener un único nivel y tiene {case['levels']}")
        if not case["requirements"]:
            sys.exit(f"{where}: el docstring no cita ningún requisito")
    return collector.cases


def functions(cases: list[dict]) -> int:
    """Cuenta las funciones de test distintas."""
    return len({(case["file"], case["name"]) for case in cases})


def requirement_row(requirement: str, cases: list[dict]) -> str:
    """Construye la fila de un requisito."""
    matching = [case for case in cases if requirement in case["requirements"]]
    if not matching:
        return f"| {requirement} | — (revisión manual) | 0 | 0 | — |"

    files = Counter(case["file"] for case in matching)
    links = "<br>".join(
        f"[`{file.removeprefix('tests/')}`](../../{file}) ({count})"
        for file, count in sorted(files.items())
    )
    levels = Counter(case["levels"][0] for case in matching)
    summary = ", ".join(f"{name} {levels[name]}" for name in LEVELS if levels[name])
    return (
        f"| {requirement} | {links} | {len(matching)} | {functions(matching)} "
        f"| {summary} |"
    )


def defect_row(number: int, cases: list[dict]) -> str:
    """Construye la fila de un defecto y comprueba que sus marcas cuadren."""
    description, status, names = DEFECTS[number]
    tests = []
    marks = []
    for name in names:
        matching = [case for case in cases if case["name"] == name]
        if not matching:
            sys.exit(f"Defecto {number}: no existe el test {name}")
        file = matching[0]["file"]
        tests.append(f"[`{name}`](../../{file}) ({len(matching)})")
        marks.extend(matching)

    expected_xfail = status == "Confirmado"
    if any(case["xfail"] != expected_xfail for case in marks):
        sys.exit(f"Defecto {number}: las marcas xfail no cuadran con «{status}»")

    if expected_xfail:
        strict = all(case["strict"] for case in marks)
        mark = f"`xfail`{' estricto' if strict else ''} ({len(marks)} casos)"
    else:
        mark = "No: el test fija el comportamiento actual"
    return (
        f"| {number} | {description} | {status} | {'<br>'.join(tests)} | {mark} |"
    )


def main() -> None:
    """Escribe trazabilidad.md."""
    cases = collect()
    levels = Counter(case["levels"][0] for case in cases)
    xfails = sum(case["xfail"] for case in cases)

    lines = [
        "# Trazabilidad de requisitos y defectos",
        "",
        "> Generado por [`generar_trazabilidad.py`](generar_trazabilidad.py). "
        "No editar a mano: `python docs/pruebas/generar_trazabilidad.py`.",
        "",
        f"La suite tiene **{len(cases)} casos** ({functions(cases)} funciones): "
        + ", ".join(f"{levels[name]} `{name}`" for name in LEVELS)
        + f". De ellos, {xfails} son `xfail`.",
        "",
        "## Requisitos",
        "",
        "Los requisitos están en [`docs/requisitos.md`](../requisitos.md). Un "
        "«caso» es cada combinación de parámetros que recoge pytest; una "
        "«función», cada `def test_…`. Un test que cita varios requisitos cuenta "
        "en todos, así que las columnas no suman el total.",
        "",
        "| Requisito | Ficheros de test (casos) | Casos | Funciones | Nivel (casos) |",
        "|---|---|---|---|---|",
        *(requirement_row(requirement, cases) for requirement in REQUIREMENTS),
        "",
        "RNF-04 (código organizado y comentado) se revisa a mano, como indica el "
        "[plan de pruebas](plan-pruebas.md#4-alcance).",
        "",
        "## Defectos conocidos",
        "",
        "Posibles defectos de la [sección 6 del plan](plan-pruebas.md#6-casos-límite-y-posibles-defectos). "
        "**Confirmado:** el test pide el comportamiento correcto y falla, por eso "
        "es `xfail`. **Documentado:** el comportamiento existe, se ha aceptado "
        "como limitación y el test lo fija. Ningún defecto se ha descartado, y "
        "ninguno se ha corregido en la app.",
        "",
        "| Defecto | Descripción | Estado | Tests (casos) | Marca `xfail` |",
        "|---|---|---|---|---|",
        *(defect_row(number, cases) for number in DEFECTS),
        "",
    ]
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Escrito {OUTPUT.relative_to(ROOT)}: {len(cases)} casos.")


if __name__ == "__main__":
    main()
