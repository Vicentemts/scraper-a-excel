"""Interfaz de línea de comandos."""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional, Sequence

import requests

from . import __version__
from .exportador import exportar_excel
from .scraper import crear_sesion, obtener_categorias, recorrer_categoria

logger = logging.getLogger("scraper_libros")


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scraper_libros",
        description="Extrae libros de books.toscrape.com y los guarda en un archivo Excel.",
    )
    parser.add_argument("-o", "--salida", type=Path, default=Path("libros.xlsx"),
                        help="archivo Excel de salida (por defecto: libros.xlsx)")
    parser.add_argument("-c", "--categoria", action="append", metavar="NOMBRE",
                        help="categoría a extraer, p. ej. Travel (se puede repetir). Por defecto: todas")
    parser.add_argument("--max-paginas", type=int, metavar="N",
                        help="máximo de páginas por categoría (cada página tiene 20 libros)")
    parser.add_argument("--max-libros", type=int, metavar="N",
                        help="detiene el scraping al llegar a N libros")
    parser.add_argument("--pausa", type=float, default=0.3,
                        help="segundos de espera entre peticiones (por defecto: 0.3)")
    parser.add_argument("--listar-categorias", action="store_true",
                        help="muestra las categorías disponibles y termina")
    parser.add_argument("-v", "--verbose", action="store_true", help="muestra más detalle (nivel DEBUG)")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def configurar_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logging.getLogger("urllib3").setLevel(logging.WARNING)


def elegir_categorias(disponibles: dict[str, str], pedidas: Optional[Sequence[str]]) -> dict[str, str]:
    """Filtra las categorías pedidas (sin distinguir mayúsculas). Lanza ValueError si alguna no existe."""
    if not pedidas:
        return disponibles
    por_nombre = {nombre.lower(): nombre for nombre in disponibles}
    elegidas = {}
    for pedida in pedidas:
        nombre = por_nombre.get(pedida.strip().lower())
        if nombre is None:
            raise ValueError(f"Categoría desconocida: «{pedida}». Usa --listar-categorias para ver las válidas.")
        elegidas[nombre] = disponibles[nombre]
    return elegidas


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = crear_parser().parse_args(argv)
    configurar_logging(args.verbose)

    try:
        sesion = crear_sesion()
        disponibles = obtener_categorias(sesion, args.pausa)

        if args.listar_categorias:
            print("\n".join(disponibles))
            return 0

        categorias = elegir_categorias(disponibles, args.categoria)
        logger.info("Extrayendo %d categoría(s)...", len(categorias))

        libros = []
        for nombre, url in categorias.items():
            for libro in recorrer_categoria(sesion, nombre, url, args.max_paginas, args.pausa):
                libros.append(libro)
                if args.max_libros and len(libros) >= args.max_libros:
                    break
            if args.max_libros and len(libros) >= args.max_libros:
                logger.info("Se alcanzó el máximo de %d libros", args.max_libros)
                break

        if not libros:
            logger.error("No se encontró ningún libro; no se crea el Excel.")
            return 1
        exportar_excel(libros, args.salida)
        return 0
    except ValueError as error:
        logger.error("%s", error)
        return 2
    except requests.RequestException as error:
        logger.error("Error de red: %s", error)
        return 1
    except KeyboardInterrupt:
        logger.warning("Cancelado por el usuario")
        return 130


if __name__ == "__main__":
    sys.exit(main())
