# Auditoría de Dependencias

## Resumen

Todo el proyecto se ejecuta exclusivamente con la biblioteca estándar de Python (`Python 3.13.11` verificado), sin `numpy`, `scipy`, `pandas`, `scikit-learn`, `statistics` ni `pytest`.

## Inventario de importaciones por archivo

| Archivo | Módulos importados | Sustituye algoritmo académico | Estado |
|---|---|---|---|
| `canal.py` | `math`, `random` (solo `random()`) | No (`rng.gauss()` reemplazado por Box-Muller manual) | Aprobado |
| `estimacion_perdida.py` | `math` | No | Aprobado |
| `hmm.py` | `math` | No | Aprobado |
| `mezcla_gaussiana.py` | `math` | No | Aprobado |
| `main.py` | `math`, `os`, `random`, `sys`, módulos locales | No | Aprobado |
| `experimentos.py` | `math`, `random`, `sys`, módulos locales | No | Aprobado |
| `_tools/links.py` | `json`, `os`, `re`, `sys`, `urllib.parse`, `pathlib` | No (herramienta ICM de enlaces) | Aprobado |
| `tests/test_*.py` | `unittest` y stdlib | No | Aprobado |

## Verificación automatizada

La suite [test_01_dependencias.py](../tests/test_01_dependencias.py) analiza el AST de todos los archivos `.py` de la raíz y verifica que:
1. No existan importaciones prohibidas (`numpy`, `scipy`, `pandas`, `sklearn`, `statistics`, `pytest`, etc.).
2. `canal.py` no invoque `.gauss(` ni `.normalvariate(`.
