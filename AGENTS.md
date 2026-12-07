# Proyecto Estocásticos — Canal Dron–Estación (Cap. 21, AIMA 4ª ed.)

Modelado probabilístico y aprendizaje estadístico de un enlace dron–estación terrestre en Python estándar puro.

## Where things live

| Ruta | Qué contiene |
|---|---|
| [CONTEXT.md](CONTEXT.md) | Arquitectura, flujo de datos y reglas del proyecto |
| `canal.py`, `estimacion_perdida.py`, `hmm.py`, `mezcla_gaussiana.py` | Simulador y algoritmos del Capítulo 21 |
| `main.py`, `experimentos.py` | Escenarios 1–7 y experimentos multi-semilla A–F |
| [tests/CONTEXT.md](tests/CONTEXT.md) | 10 suites `unittest` (validación matemática, estadística e integración) |
| [resultados/CONTEXT.md](resultados/CONTEXT.md) | Salidas regeneradas de escenarios, experimentos y CSVs |
| [reports/CONTEXT.md](reports/CONTEXT.md) | Auditoría final, trazabilidad, validación y correcciones del informe |
| `_tools/links.py` | Verificador de enlaces y rutas de contrato (`python -I _tools/links.py`) |

## Route by task

| Si necesitas | Ve a | Luego verifica con |
|---|---|---|
| Ejecutar pruebas unitarias | [tests/CONTEXT.md](tests/CONTEXT.md) | `python -m unittest discover -s tests -v` |
| Regenerar escenarios o experimentos | [resultados/CONTEXT.md](resultados/CONTEXT.md) | `python main.py` y `python experimentos.py` |
| Revisar auditoría, trazabilidad o texto del informe | [reports/CONTEXT.md](reports/CONTEXT.md) | `python -I _tools/links.py` |

## The one rule

Solo Python estándar (`math`, `random`, `os`, `sys`, `unittest`); ninguna afirmación sin ejecución verificada.
