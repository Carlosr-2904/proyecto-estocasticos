# Registro de Correcciones (`fixes_log.md`)

| # | Ítem | Archivo(s) | Corrección aplicada |
|---|---|---|---|
| 1 | Auditoría de dependencias | Todos los `.py` + `tests/test_01_dependencias.py` | Verificado por AST que solo se importan módulos estándar (`math`, `random`, `os`, `sys`) y locales. |
| 2 | Box-Muller manual | `canal.py` | Reemplazado `self.rng.gauss()` por `_normal_box_muller()` usando `self.rng.random()`. |
| 3 | Normal rectificada vs truncada | `canal.py` | Documentado en docstrings que `max(1.0, x)` censura/rectifica en `1.0` y no trunca. |
| 4 | `estimacion_ml()` vacío/no binario | `estimacion_perdida.py` | Agregado `_validar_perdidas()` y `_validar_binario()` con `ValueError` ante vacío o valores distintos de `0`/`1`. |
| 5 | Hiperparámetros positivos Beta | `estimacion_perdida.py` | Validados `a > 0`, `b > 0` y finitos en `PosteriorBeta.__init__`. |
| 6 | Intervalos Beta verificados | `estimacion_perdida.py`, `tests/test_04_beta_intervalos.py` | Agregada interpolación lineal en `intervalo()` y pruebas contra `Beta(1,1)`, `Beta(2,1)`, `Beta(1,2)` y simetría. |
| 7 | `inicializar_aleatorio()` sin ACKs | `hmm.py` | Validado `obs` no vacío y agregado respaldo cuando `lats` está vacío (100% pérdidas). |
| 8 | Validación de parámetros | `canal.py`, `hmm.py` | Validados rangos de probabilidad, `p_bm + p_mb > 0`, filas de `A`, `pi`, `sd > 0` y `obs` no vacío. |
| 9 | Cero ocupación en Baum-Welch | `hmm.py` | Guardados denominadores de `A`, `p`, `gamma_en`, `xi_en` y `c[t]` cuando `pseudo=0.0` o ocupación es 0. |
| 10 | Enumeración exhaustiva HMM | `tests/test_06_forward_backward_exacto.py` | Verificado `forward_backward`, `gamma_en` y `xi_en` contra suma exacta sobre $2^T$ trayectorias ($T=5$). |
| 11 | Normalización `gamma` y `xi` | `hmm.py` | Agregado `xi_en()` normalizado y usado en `baum_welch` garantizando $\sum_j \xi_t(i,j)=\gamma_t(i)$. |
| 12 | Piso de varianza GMM | `mezcla_gaussiana.py` | Cambiado `var_min` a `max(1e-3 * var_glob, 1e-6)` evitando colapso en datasets constantes. |
| 13 | Log-verosimilitud final `em_mezcla()` | `mezcla_gaussiana.py` | Agregado `hist.append(mezcla.loglik(datos))` cuando se alcanza `max_iter` sin convergencia anticipada. |
| 14 | Validación `k` y entradas GMM | `mezcla_gaussiana.py` | Validados `datos` no vacío, `1 <= k <= len(datos)`, `0 <= percentil < 1` y `Mezcla.__init__`. |
| 15 | Separación train/calibración/test | `main.py`, `experimentos.py` | Escenario 6 y Exp E ahora calibran el umbral en un conjunto de calibración independiente de `train`. |
| 16 | Denominador real de normales | `main.py`, `experimentos.py` | Exp E reporta `len(normales)` real y `FPR real (%) = 100 * fp / len(normales)` en lugar de `/ 1800`. |
| 17 | Matriz de confusión, P, R, F1 | `main.py`, `experimentos.py` | Agregado `metricas_clasificacion()` con matriz 2x2 y precision/recall/F1 por estado (`Bueno`, `Malo`). |
| 18 | Baseline clasificador mayoritario | `main.py`, `experimentos.py` | Reportada `acc_mayoritario` junto a `acc_suav` y `acc_filt` en escenarios y Exp A. |
| 19 | Escenario de gaussianas solapadas | `main.py` | Agregado `escenario_7` con `mu_b=30, sd_b=15, mu_m=50, sd_m=20`. |
| 20 | ICM, 10 suites y reportes | Todo el repo | Creados `AGENTS.md`, `CONTEXT.md`, `_tools/links.py`, 10 suites `unittest` y `reports/`. |
