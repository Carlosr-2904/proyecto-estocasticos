# resultados — Salidas experimentales regeneradas

One job: almacenar las salidas reproducibles de los escenarios (`main.py`) y experimentos multi-semilla (`experimentos.py`).

## Inputs
- Reference: `../main.py`
- Reference: `../experimentos.py`

Do NOT load: tablas antiguas previas a las correcciones como evidencia del código actual.

## Process
1. Ejecutar `python -s main.py` para regenerar `escenario4_loglik.csv` y `main_escenarios.txt`.
2. Ejecutar `python -s experimentos.py A F`, `B C`, `D`, `E` para regenerar `exp_AF.txt`, `exp_BC.txt`, `exp_D.txt`, `exp_E.txt`.

## Outputs
- `escenario4_loglik.csv`, `main_escenarios.txt`, `exp_AF.txt`, `exp_BC.txt`, `exp_D.txt`, `exp_E.txt` -> `resultados/`.

## Check
Cada archivo debe corresponder a una ejecución posterior a la última edición de los módulos Python.
