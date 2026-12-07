# tests — 10 suites unittest de validación

One job: verificar dependencias, propiedades matemáticas, casos borde e integración del proyecto con `unittest`.

## Inputs
- Reference: `../canal.py`
- Reference: `../estimacion_perdida.py`
- Reference: `../hmm.py`
- Reference: `../mezcla_gaussiana.py`
- Reference: `../main.py`

Do NOT load: `resultados/` ni `reports/` durante pruebas unitarias.

## Process
1. Ejecutar `python -m unittest discover -s tests -v` desde la raíz del repositorio.
2. Registrar la salida completa en `../reports/test_results.txt` y `../reports/test_results.json`.

## Outputs
- 10 suites `test_01_*.py` a `test_10_*.py` en `tests/`.

## Check
Todas las pruebas deben pasar (`OK`) sin dependencias externas ni tolerancias relajadas post-hoc.
