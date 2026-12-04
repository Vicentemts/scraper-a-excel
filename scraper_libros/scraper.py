"""Descarga y parseo de books.toscrape.com (sitio hecho para practicar scraping)."""

import logging
import time
from dataclasses import dataclass
from typing import Iterator, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
USER_AGENT = "scraper-libros-portafolio/1.0 (proyecto educativo)"

# En el HTML la calificación viene como clase CSS: <p class="star-rating Three">
CALIFICACIONES = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Libro:
    titulo: str
    categoria: str
    precio: float
    calificacion: int
    disponible: bool
    url: str


def crear_sesion() -> requests.Session:
    sesion = requests.Session()
    sesion.headers["User-Agent"] = USER_AGENT
    return sesion


def descargar_html(sesion: requests.Session, url: str, pausa: float = 0.3) -> BeautifulSoup:
    """Descarga una página y la devuelve ya parseada. Espera `pausa` segundos (buena educación)."""
    logger.debug("GET %s", url)
    respuesta = sesion.get(url, timeout=15)
    respuesta.raise_for_status()
    time.sleep(pausa)
    # books.toscrape.com no declara la codificación, así que forzamos UTF-8 (si no, "£" sale mal).
    return BeautifulSoup(respuesta.content.decode("utf-8"), "html.parser")


def parsear_precio(texto: str) -> float:
    """'£51.77' -> 51.77"""
    return float(texto.replace("£", "").replace("Â", "").strip())


def parsear_libros(soup: BeautifulSoup, categoria: str, url_pagina: str) -> list[Libro]:
    """Extrae los libros de UNA página de listado."""
    libros = []
    for articulo in soup.select("article.product_pod"):
        enlace = articulo.select_one("h3 a")
        clases = articulo.select_one("p.star-rating")["class"]
        calificacion = next((CALIFICACIONES[c] for c in clases if c in CALIFICACIONES), 0)
        libros.append(
            Libro(
                titulo=enlace["title"],
                categoria=categoria,
                precio=parsear_precio(articulo.select_one("p.price_color").get_text()),
                calificacion=calificacion,
                disponible="In stock" in articulo.select_one("p.availability").get_text(),
                url=urljoin(url_pagina, enlace["href"]),
            )
        )
    return libros


def parsear_categorias(soup: BeautifulSoup, url_pagina: str) -> dict[str, str]:
    """Devuelve {nombre de categoría: url} desde el menú lateral de la portada."""
    enlaces = soup.select("div.side_categories ul ul a")
    return {a.get_text(strip=True): urljoin(url_pagina, a["href"]) for a in enlaces}


def url_pagina_siguiente(soup: BeautifulSoup, url_pagina: str) -> Optional[str]:
    siguiente = soup.select_one("li.next a")
    return urljoin(url_pagina, siguiente["href"]) if siguiente else None


def obtener_categorias(sesion: requests.Session, pausa: float = 0.3) -> dict[str, str]:
    return parsear_categorias(descargar_html(sesion, BASE_URL, pausa), BASE_URL)


def recorrer_categoria(
    sesion: requests.Session, nombre: str, url: str, max_paginas: Optional[int] = None, pausa: float = 0.3
) -> Iterator[Libro]:
    """Recorre todas las páginas de una categoría y va entregando los libros."""
    pagina = 1
    while url and (max_paginas is None or pagina <= max_paginas):
        soup = descargar_html(sesion, url, pausa)
        libros = parsear_libros(soup, nombre, url)
        logger.info("Categoría %-20s página %d: %d libros", nombre, pagina, len(libros))
        yield from libros
        url = url_pagina_siguiente(soup, url)
        pagina += 1
