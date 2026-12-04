from openpyxl import load_workbook

from scraper_libros.exportador import ENCABEZADOS, exportar_excel
from scraper_libros.scraper import Libro

LIBROS = [
    Libro("Libro A", "Travel", 10.5, 4, True, "https://books.toscrape.com/a"),
    Libro("Libro B", "Mystery", 20.0, 5, False, "https://books.toscrape.com/b"),
]


def test_exporta_encabezados_y_filas(tmp_path):
    ruta = exportar_excel(LIBROS, tmp_path / "salida" / "libros.xlsx")

    hoja = load_workbook(ruta)["Libros"]
    assert [c.value for c in hoja[1]] == ENCABEZADOS
    assert [c.value for c in hoja[2]] == ["Libro A", "Travel", 10.5, 4, "Sí", "https://books.toscrape.com/a"]
    assert hoja["E3"].value == "No"
    assert hoja.max_row == 3


def test_formato_de_la_hoja(tmp_path):
    ruta = exportar_excel(LIBROS, tmp_path / "libros.xlsx")

    hoja = load_workbook(ruta)["Libros"]
    assert hoja.freeze_panes == "A2"
    assert hoja.auto_filter.ref == "A1:F3"
    assert hoja["A1"].font.bold is True
    assert "£" in hoja["C2"].number_format


def test_incluye_hoja_resumen_con_formulas(tmp_path):
    ruta = exportar_excel(LIBROS, tmp_path / "libros.xlsx")

    resumen = load_workbook(ruta)["Resumen"]
    assert resumen["A2"].value == "Total de libros"
    assert resumen["B2"].value == "=COUNTA(Libros!A2:A3)"
