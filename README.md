# Aprendizaje probabilístico de un enlace dron-estación (Cap. 21, AIMA 4ª ed.)

Estima la tasa de pérdida, los parámetros ocultos y el estado de un canal con pérdidas en ráfagas, usando solo ACK/pérdida y latencia. Todo el cálculo está en Python 3.8+ sin paquetes externos: solo `math`, `random`, `os` y `sys`.

## Ejecución

```bash
python3 main.py              # escenarios 1 a 9
python3 main.py 3 6 8 9      # solo algunos
python3 experimentos.py      # réplicas multi-semilla A–F
python3 experimentos.py A D
python3 -m unittest discover tests
```

En Windows, si `python3` no existe, use `python`.

## Escenarios

| # | Qué evalúa |
|---|---|
| 1 | Canal casi bueno: ráfagas raras y cortas |
| 2 | Ráfagas largas |
| 3 | Pocos datos: ML contra Beta, y el HMM según N |
| 4 | Reinicios de EM, label switching y monotonía |
| 5 | Número incorrecto de componentes en la mezcla (MDL) |
| 6 | Anomalías de latencia con la mezcla, sin mezclar calibración y entrenamiento |
| 7 | Latencias solapadas, con F1 y clasificador mayoritario |
| 8 | Anomalía según el estado inferido, frente a la mezcla marginal |
| 9 | Canal de 3 estados aprendido con el HMM de 2 |

Los experimentos A–F repiten los escenarios 1–6 en varias semillas y escriben media ± desviación. La salida de una corrida de referencia está en `resultados/`.

## Estructura

| Archivo | Contenido |
|---|---|
| `estimacion_perdida.py` | ML (c/N), prior Beta, conteos virtuales, intervalo creíble |
| `hmm.py` | Forward-backward, Baum-Welch, suavizado, filtrado, puntaje de anomalía por estado |
| `mezcla_gaussiana.py` | Mezcla de gaussianas con EM, MDL y detector marginal |
| `canal.py` | Simulador Gilbert-Elliott y, aparte, un canal de tres estados |
| `main.py` | Escenarios, métricas e impresión |
| `experimentos.py` | Experimentos A–F |
| `tests/` | Pruebas de los algoritmos y de la integración |

El estado Bueno es el de menor latencia media. Si las dos medias aprendidas difieren en menos de 1 ms, desempata la tasa de pérdida: la menor queda como Bueno.
