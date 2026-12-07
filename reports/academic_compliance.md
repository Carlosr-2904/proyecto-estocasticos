# Cumplimiento Académico y Matriz de Trazabilidad (Cap. 21 AIMA 4ª ed.)

## Matriz de trazabilidad

| Sección AIMA Cap. 21 | Algoritmo / Concepto | Archivo | Funciones / Clases | Pruebas `unittest` | Resultados |
|---|---|---|---|---|---|
| 21.2.1 | Máxima Verosimilitud (ML) Bernoulli | `estimacion_perdida.py` | `estimacion_ml` | `test_03_estimacion_perdida.py` | Escenario 3a (`main_escenarios.txt`) |
| 21.2.5 | Aprendizaje Bayesiano con prior conjugado Beta | `estimacion_perdida.py` | `PosteriorBeta`, `actualizar`, `actualizar_lote`, `intervalo` | `test_03_estimacion_perdida.py`, `test_04_beta_intervalos.py` | Escenario 3a (`main_escenarios.txt`) |
| 21.3.1 | EM para Mezcla de Gaussianas (GMM) | `mezcla_gaussiana.py` | `Mezcla`, `em_mezcla`, `entrenar_con_reinicios` | `test_08_gmm_em.py` | Escenario 5 y 6, Exp D y E |
| 21.1 | Selección de modelo con MDL/BIC | `mezcla_gaussiana.py` | `mdl` | `test_08_gmm_em.py` | Escenario 5, Exp D |
| 21.3.1 (aplicación) | Detección de anomalías por log-densidad | `mezcla_gaussiana.py`, `main.py`, `experimentos.py` | `umbral_anomalia`, `detectar` | `test_09_metricas_anomalias.py`, `test_10_integracion.py` | Escenario 6, Exp E |
| 21.3.3 | Inferencia en HMM: Forward-Backward (suavizado/filtrado) | `hmm.py` | `forward_backward`, `gamma_en`, `xi_en`, `estados_suavizados`, `estados_filtrados` | `test_06_forward_backward_exacto.py`, `test_07_hmm_consistencia.py` | Escenarios 1, 2, 3b, 7; Exp A, B |
| 21.3.4 | Aprendizaje de parámetros HMM: Baum-Welch (EM) | `hmm.py` | `baum_welch`, `inicializar_aleatorio`, `entrenar_con_reinicios`, `ordenado` | `test_05_hmm_validacion.py`, `test_07_hmm_consistencia.py`, `test_10_integracion.py` | Escenarios 1–4, 7; Exp A–C |
| Soporte (simulación) | Canal Gilbert-Elliott (no cuenta como técnica Cap. 21) | `canal.py` | `CanalGilbertElliott`, `_normal_box_muller`, `simular` | `test_01_dependencias.py`, `test_02_canal.py` | Todos los escenarios |

## Justificación del requisito del 50 % y cumplimiento de restricciones

1. **Implementación propia**: Los 4 módulos algorítmicos centrales (`estimacion_perdida.py`, `hmm.py`, `mezcla_gaussiana.py`, y el soporte `canal.py`) implementan manualmente ML, Beta-Binomial conjugado, Forward-Backward escalado, Baum-Welch, EM para GMM, MDL/BIC y Box-Muller sin librerías de ML ni estadísticas externas.
2. **Separación de parámetros verdaderos**: En `evaluar_hmm()`, `entrenar_con_reinicios(obs, ...)` recibe exclusivamente `obs`; `modelo_verdadero(canal)` solo se usa *después* del entrenamiento para calcular `ll_verdad` y métricas de evaluación.
3. **Escenarios representativos**: Se ejecutan 7 escenarios individuales (incluyendo el nuevo Escenario 7 de gaussianas solapadas) y 6 experimentos multi-semilla (A–F).
