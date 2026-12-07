# CONTEXT — Pipeline del Proyecto Canal Dron–Estación

One job: simular un canal Gilbert-Elliott y aprender sus parámetros con técnicas del Capítulo 21 de AIMA (4ª ed.) usando exclusivamente la biblioteca estándar de Python.

## Arquitectura de módulos

1. `canal.py` — Simulador Gilbert-Elliott (Box-Muller manual, latencia rectificada `max(1.0, x)`).
2. `estimacion_perdida.py` — Estimación ML (`c/N`) y Bayesiana conjugada `PosteriorBeta(a, b)` con intervalos creíbles numéricos.
3. `hmm.py` — Modelo oculto de Markov (2 estados, emisión conjunta Bernoulli + Normal): `forward_backward`, `gamma_en`, `xi_en`, `baum_welch`, `estados_suavizados`, `estados_filtrados`.
4. `mezcla_gaussiana.py` — GMM univariada con EM, reinicio de componentes colapsadas, criterio MDL/BIC y detector de anomalías.
5. `main.py` — Escenarios individuales 1–7, métricas por estado oculto y baseline mayoritario.
6. `experimentos.py` — Experimentos multi-semilla A–F (media ± desviación estándar).

## Secuencia de verificación

1. Pruebas automatizadas: ver [tests/CONTEXT.md](tests/CONTEXT.md).
2. Ejecución experimental: ver [resultados/CONTEXT.md](resultados/CONTEXT.md).
3. Auditoría y documentación: ver [reports/CONTEXT.md](reports/CONTEXT.md).
