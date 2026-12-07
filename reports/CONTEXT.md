# reports — Auditoría, trazabilidad y correcciones del informe

One job: consolidar la evidencia técnica, matriz de trazabilidad del Capítulo 21, resultados reales y texto corregido para Google Docs.

## Inputs
- Working: `../resultados/main_escenarios.txt`
- Working: `../resultados/exp_AF.txt`
- Working: `../resultados/exp_BC.txt`
- Working: `../resultados/exp_D.txt`
- Working: `../resultados/exp_E.txt`
- Reference: `../CONTEXT.md`

## Process
1. Documentar hallazgos, correcciones y cumplimiento académico con valores reales observados.
2. Verificar enlaces internos ejecutando `python -I _tools/links.py` desde la raíz.

## Outputs
- `final_audit.md`, `test_results.txt`, `test_results.json`, `dependency_audit.md`, `mathematical_validation.md`, `academic_compliance.md`, `experiment_summary.md`, `fixes_log.md`, `correcciones_documento.md` -> `reports/`.

## Check
`python -I _tools/links.py` reporta `0 broken` y ningún dato citado contradice las salidas de `resultados/` ni `reports/test_results.txt`.
