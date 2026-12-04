"""Genera el archivo Excel (.xlsx) con openpyxl."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .scraper import Libro

logger = logging.getLogger(__name__)

ENCABEZADOS = ["Título", "Categoría", "Precio (£)", "Calificación", "Disponible", "Enlace"]
ANCHOS = [50, 20, 12, 13, 12, 60]

COLOR_ENCABEZADO = PatternFill("solid", fgColor="1F4E78")
FUENTE_ENCABEZADO = Font(bold=True, color="FFFFFF")
BORDE = Border(bottom=Side(style="thin", color="D9D9D9"))


def exportar_excel(libros: Sequence[Libro], ruta: Path) -> Path:
    """Crea un Excel con la hoja «Libros» (datos) y la hoja «Resumen» (fórmulas)."""
    libro_excel = Workbook()
    _hoja_libros(libro_excel.active, libros)
    _hoja_resumen(libro_excel.create_sheet("Resumen"), len(libros))

    ruta.parent.mkdir(parents=True, exist_ok=True)
    libro_excel.save(ruta)
    logger.info("Excel guardado en %s (%d filas)", ruta, len(libros))
    return ruta


def _hoja_libros(hoja, libros: Sequence[Libro]) -> None:
    hoja.title = "Libros"
    hoja.append(ENCABEZADOS)
    for celda in hoja[1]:
        celda.font = FUENTE_ENCABEZADO
        celda.fill = COLOR_ENCABEZADO
        celda.alignment = Alignment(horizontal="center", vertical="center")

    for fila, libro in enumerate(libros, start=2):
        hoja.append([
            libro.titulo,
            libro.categoria,
            libro.precio,
            libro.calificacion,
            "Sí" if libro.disponible else "No",
            libro.url,
        ])
        hoja.cell(fila, 3).number_format = '"£"#,##0.00'
        hoja.cell(fila, 4).alignment = Alignment(horizontal="center")
        hoja.cell(fila, 5).alignment = Alignment(horizontal="center")
        enlace = hoja.cell(fila, 6)
        enlace.hyperlink = libro.url
        enlace.font = Font(color="0563C1", underline="single")
        for celda in hoja[fila]:
            celda.border = BORDE

    for indice, ancho in enumerate(ANCHOS, start=1):
        hoja.column_dimensions[get_column_letter(indice)].width = ancho
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = hoja.dimensions


def _hoja_resumen(hoja, total: int) -> None:
    """Estadísticas calculadas con fórmulas de Excel (se actualizan si editas la hoja Libros)."""
    ultima = max(total + 1, 2)
    filas = [
        ("Total de libros", "=COUNTA(Libros!A2:A{})".format(ultima)),
        ("Precio promedio (£)", "=ROUND(AVERAGE(Libros!C2:C{}),2)".format(ultima)),
        ("Precio mínimo (£)", "=MIN(Libros!C2:C{})".format(ultima)),
        ("Precio máximo (£)", "=MAX(Libros!C2:C{})".format(ultima)),
        ("Calificación promedio", "=ROUND(AVERAGE(Libros!D2:D{}),2)".format(ultima)),
        ("Libros con 5 estrellas", "=COUNTIF(Libros!D2:D{},5)".format(ultima)),
        ("Generado el", datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]
    hoja.append(["Indicador", "Valor"])
    for celda in hoja[1]:
        celda.font = FUENTE_ENCABEZADO
        celda.fill = COLOR_ENCABEZADO
    for fila in filas:
        hoja.append(list(fila))
    for fila in range(2, 8):
        hoja.cell(fila, 1).font = Font(bold=True)
        hoja.cell(fila, 2).alignment = Alignment(horizontal="right")
    hoja.column_dimensions["A"].width = 26
    hoja.column_dimensions["B"].width = 20
