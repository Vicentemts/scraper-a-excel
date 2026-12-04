# Scraper de libros a Excel

Script de **Python** que recorre [books.toscrape.com](https://books.toscrape.com) (un sitio creado a propósito para practicar scraping), extrae los libros y los guarda en un archivo **Excel (.xlsx)** con formato profesional.

Para cada libro obtiene: **título, categoría, precio, calificación (1–5 estrellas), disponibilidad y enlace**.

![Captura del Excel generado](ejemplos/captura_excel.png)

## Qué incluye

- Recorre todas las categorías y todas las páginas de cada una (1000 libros en total).
- Excel con encabezado con color, anchos de columna, primera fila fija, filtros automáticos, precios con formato `£` y enlaces clicables.
- Segunda hoja **Resumen** con estadísticas calculadas con fórmulas de Excel (total, promedio, mínimo, máximo…).
- Línea de comandos con `argparse`: elegir categorías, limitar páginas o libros, cambiar el archivo de salida.
- Registro de lo que hace (`logging`), pausa entre peticiones y manejo de errores de red.
- Tests con `pytest` que funcionan **sin internet** (usan HTML guardado).
- Archivo de ejemplo ya generado: [`ejemplos/libros_ejemplo.xlsx`](ejemplos/libros_ejemplo.xlsx).

## Tecnologías

Python 3.10+ · requests · BeautifulSoup4 · openpyxl · argparse · logging · pytest

## Instalación

```bash
git clone https://github.com/vicentemsduoc/scraper-a-excel.git
cd scraper-a-excel
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
# Todos los libros (~1 minuto) -> libros.xlsx
python -m scraper_libros

# Solo una categoría, con otro nombre de archivo
python -m scraper_libros -c Travel -o viajes.xlsx

# Varias categorías, máximo 2 páginas cada una
python -m scraper_libros -c Mystery -c Poetry --max-paginas 2

# Ver las categorías disponibles
python -m scraper_libros --listar-categorias

# Ayuda completa
python -m scraper_libros --help
```

| Opción | Descripción |
|--------|-------------|
| `-o, --salida` | Archivo Excel de salida (por defecto `libros.xlsx`) |
| `-c, --categoria` | Categoría a extraer; se puede repetir. Por defecto, todas |
| `--max-paginas N` | Máximo de páginas por categoría |
| `--max-libros N` | Se detiene al llegar a N libros |
| `--pausa S` | Segundos entre peticiones (por defecto 0.3) |
| `--listar-categorias` | Muestra las categorías y termina |
| `-v, --verbose` | Más detalle en el log |

Ejemplo de salida en consola:

```
14:22:47 [INFO] Extrayendo 1 categoría(s)...
14:22:47 [INFO] Categoría Travel               página 1: 11 libros
14:22:47 [INFO] Excel guardado en viajes.xlsx (11 filas)
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Estructura

```
scraper_libros/
├── scraper.py      # Descarga y parseo del HTML (requests + BeautifulSoup)
├── exportador.py   # Genera el .xlsx con openpyxl
└── cli.py          # Argumentos de línea de comandos y flujo principal
tests/              # Tests con HTML guardado en tests/fixtures
ejemplos/           # Excel de ejemplo y captura
```

## Nota sobre scraping responsable

El sitio usado es una página de práctica pensada para esto. Si adaptas el script a otro sitio, revisa sus términos de uso y `robots.txt`, identifica tu script con un `User-Agent` y no hagas peticiones demasiado seguidas (para eso existe `--pausa`).

## Licencia

[MIT](LICENSE)
