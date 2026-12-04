from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from scraper_libros.scraper import (
    Libro,
    parsear_categorias,
    parsear_libros,
    parsear_precio,
    url_pagina_siguiente,
)

FIXTURES = Path(__file__).parent / "fixtures"
URL_TRAVEL = "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"


def cargar(nombre: str) -> BeautifulSoup:
    return BeautifulSoup((FIXTURES / nombre).read_text(encoding="utf-8"), "html.parser")


def test_parsear_precio():
    assert parsear_precio("£51.77") == 51.77
    assert parsear_precio("Â£9.99") == 9.99  # texto con la codificación mal decodificada


def test_parsear_libros_de_una_categoria():
    libros = parsear_libros(cargar("categoria_travel.html"), "Travel", URL_TRAVEL)

    assert len(libros) == 11
    primero = libros[0]
    assert isinstance(primero, Libro)
    assert primero.titulo == "It's Only the Himalayas"
    assert primero.categoria == "Travel"
    assert primero.calificacion == 2
    assert primero.disponible is True
    assert primero.precio > 0
    # La URL relativa se convierte en absoluta
    assert primero.url == "https://books.toscrape.com/catalogue/its-only-the-himalayas_981/index.html"


def test_parsear_categorias_de_la_portada():
    categorias = parsear_categorias(cargar("portada.html"), "https://books.toscrape.com/index.html")

    assert len(categorias) == 50
    assert "Travel" in categorias
    assert "Books" not in categorias  # es la categoría padre, no una real
    assert categorias["Travel"] == URL_TRAVEL


def test_ultima_pagina_no_tiene_siguiente():
    assert url_pagina_siguiente(cargar("categoria_travel.html"), URL_TRAVEL) is None


def test_portada_tiene_pagina_siguiente():
    siguiente = url_pagina_siguiente(cargar("portada.html"), "https://books.toscrape.com/index.html")
    assert siguiente == "https://books.toscrape.com/catalogue/page-2.html"


@pytest.mark.parametrize("clase, esperado", [("One", 1), ("Three", 3), ("Five", 5)])
def test_calificacion_segun_clase_css(clase, esperado):
    html = f"""
    <article class="product_pod">
      <p class="star-rating {clase}"></p>
      <h3><a href="x/index.html" title="Libro de prueba">Libro...</a></h3>
      <p class="price_color">£10.00</p>
      <p class="availability">In stock</p>
    </article>"""
    libros = parsear_libros(BeautifulSoup(html, "html.parser"), "Prueba", "https://books.toscrape.com/")
    assert libros[0].calificacion == esperado
