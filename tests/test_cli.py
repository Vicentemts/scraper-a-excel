import pytest

from scraper_libros.cli import crear_parser, elegir_categorias

DISPONIBLES = {"Travel": "url-travel", "Mystery": "url-mystery"}


def test_valores_por_defecto():
    args = crear_parser().parse_args([])
    assert str(args.salida) == "libros.xlsx"
    assert args.categoria is None
    assert args.pausa == 0.3


def test_elegir_todas_si_no_se_pide_ninguna():
    assert elegir_categorias(DISPONIBLES, None) == DISPONIBLES


def test_elegir_categoria_sin_distinguir_mayusculas():
    assert elegir_categorias(DISPONIBLES, ["travel"]) == {"Travel": "url-travel"}


def test_categoria_desconocida_lanza_error():
    with pytest.raises(ValueError, match="desconocida"):
        elegir_categorias(DISPONIBLES, ["Cocina"])
