# Auditoría Final (`final_audit.md`)

## Veredicto

El proyecto cumple con todos los criterios de aceptación: funciona en una instalación limpia de Python (`Python 3.13.11`, solo biblioteca estándar), implementa desde cero los algoritmos del Capítulo 21 de AIMA (4ª ed.), pasa las 10 suites `unittest` (25 pruebas en 4.158 s, ver [test_results.json](test_results.json)), y cuenta con resultados experimentales regenerados y trazabilidad completa.

## Tabla de errores encontrados, correcciones y verificación

| Categoría | Error / Brecha detectada | Corrección realizada | Evidencia / Prueba |
|---|---|---|---|
| Simulador (`canal.py`) | Uso de `rng.gauss()`, ausencia de validación y ambigüedad entre normal rectificada y truncada | Box-Muller manual con `rng.random()`, validación en `__init__`/`simular`, documentación explícita de `max(1.0, x)` | `test_01_dependencias.py`, `test_02_canal.py` |
| Beta-Binomial (`estimacion_perdida.py`) | `estimacion_ml([])` devolvía `0.0`; aceptaba valores no binarios y `a,b <= 0`; intervalos sin interpolación | Validación estricta binaria y de hiperparámetros positivos; interpolación lineal y verificación analítica | `test_03_estimacion_perdida.py`, `test_04_beta_intervalos.py` |
| HMM (`hmm.py`) | `ZeroDivisionError` en `inicializar_aleatorio()` sin ACKs y en `baum_welch(..., pseudo=0.0)` con ocupación cero; `xi` sin normalización por paso | Respaldo sin ACKs, validación de `ModeloCanal`/`obs`, guardas de división por cero, `xi_en()` normalizado | `test_05_hmm_validacion.py`, `test_06_forward_backward_exacto.py`, `test_07_hmm_consistencia.py` |
| GMM (`mezcla_gaussiana.py`) | Colapso con datasets constantes (`var_glob=0`), `hist[-1]` desfasado al agotar `max_iter`, falta de validación de `k` y `percentil` | Piso `max(1e-3*var_glob, 1e-6)`, registro final de `mezcla.loglik(datos)`, validaciones completas | `test_08_gmm_em.py` |
| Evaluación (`main.py`, `experimentos.py`) | Fuga de datos train/calibración en anomalías, denominador fijo `/ 1800` en Exp E, falta de métricas por estado, baseline mayoritario y escenario solapado | Separación train/cal/test, FPR con `len(normales)` real, matriz de confusión/P/R/F1, baseline mayoritario y Escenario 7 | `test_09_metricas_anomalias.py`, `test_10_integracion.py`, `resultados/` |
| Organización (ICM) | Ausencia de estructura de contexto navegable y verificador de enlaces | Estructura ICM (`AGENTS.md`, `CONTEXT.md`, `_tools/links.py`, `contexts` por carpeta) | `python -I _tools/links.py` (`0 broken`) |
