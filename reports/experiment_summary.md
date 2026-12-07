# Resumen de Experimentos (`experiment_summary.md`)

Todos los resultados abajo corresponden a ejecuciones posteriores a las correcciones finales del código (`Python 3.13.11`).

## 1. Escenarios individuales (`main.py`)

| Escenario | Exactitud suavizada | Exactitud filtrada | Baseline mayoritario | F1 Bueno | F1 Malo | Racha Malo (real / aprendida) |
|---|---|---|---|---|---|---|
| 1. Casi bueno (`p_bm=0.01, p_mb=0.50`) | 99.8% | 99.4% | 98.1% | 0.999 | 0.944 | 2.0 / 2.0 |
| 2. Ráfagas largas (`p_bm=0.03, p_mb=0.05`) | 99.9% | 99.3% | 66.4% | 0.999 | 0.999 | 20.0 / 20.1 |
| 7. Gaussianas solapadas (`mu_b=30, sd_b=15; mu_m=50, sd_m=20`) | 95.1% | 93.1% | 80.3% | 0.970 | 0.868 | 5.0 / 5.1 |

- **Escenario 3a (ML vs Beta, 300 reps)**: con $N=5$, `P(ML=0) = 87.3%`, `EAM ML = 0.0605`, `EAM Beta(1,1) = 0.1303`, `EAM Beta(1,19) = 0.0103`, cobertura IC95% = `87.3%`. Con $N=200$, `EAM ML = 0.0132`, `EAM Beta(1,1) = 0.0134`, `EAM Beta(1,19) = 0.0118`, cobertura = `88.0%`.
- **Escenario 4 (EM y label switching, $N=2000$, 10 reinicios)**: los 10 reinicios convergieron al mismo óptimo (`-5706.35`, verdad `-5709.36`), con 4 de 10 corridas intercambiadas antes de reordenar; en EM puro (`pseudo=0.0`) la peor caída entre iteraciones fue `0.0000` (monotonía `SÍ`). Datos en [escenario4_loglik.csv](../resultados/escenario4_loglik.csv).
- **Escenario 5 (MDL/BIC para $k$)**: `k=2` obtuvo el menor MDL (`16359.7` frente a `23736.4` en `k=1`, `16383.0` en `k=3` y `16400.5` en `k=4`).
- **Escenario 6 (Anomalías con train=2677 / cal=1804 / test=1821 normales)**: al percentil `0.5%` (`umbral=-8.07`), precisión `90.9%`, recall `100.0%`, FPR real `0.66%` (`12 de 1821`).

## 2. Experimentos multi-semilla (`experimentos.py`)

- **Exp A (3 canales, 20 semillas, $N=3000$)**: ver [exp_AF.txt](../resultados/exp_AF.txt). El HMM supera ampliamente al clasificador mayoritario en todos los canales y alcanza `F1 Malo = 0.922 ± 0.038` (casi bueno), `0.983 ± 0.005` (base) y `0.998 ± 0.001` (ráfagas largas).
- **Exp B (Tamaño de muestra $N$, 20 semillas)**: ver [exp_BC.txt](../resultados/exp_BC.txt). El error en `P(M->B)` baja de `0.109 ± 0.077` ($N=100$) a `0.017 ± 0.014` ($N=3000$), y en `mu_M` de `6.00 ± 4.32` ms a `0.99 ± 0.73` ms.
- **Exp C (Inicializaciones EM, 20 semillas)**: en $N=1000$, `95.5% ± 19.6%` de los reinicios alcanzaron el óptimo global en `12.7 ± 2.2` iteraciones, con `52.5%` de intercambio de etiquetas.
- **Exp D (Selección de $k$ por MDL, 10 semillas)**: `k=2` fue elegido en `10 de 10` semillas; con `k=4`, hubo componentes casi idénticas ($<2$ ms) en `9 de 10` semillas ([exp_D.txt](../resultados/exp_D.txt)).
- **Exp E (Detección de anomalías, 10 semillas, train/cal/test separados)**: ver [exp_E.txt](../resultados/exp_E.txt). Con `1780.9 ± 32.9` normales reales y umbral al `0.5%`, la FPR real fue `0.49 ± 0.25%`; recall `1.00 ± 0.00` en extremas (`150-400 ms`) y casi nulas (`1-4 ms`), `0.74 ± 0.06` en moderadas (`110-150 ms`) y `0.00 ± 0.00` en leves (`95-110 ms`).
- **Exp F (Ráfagas reales vs i.i.d.)**: en `ráfagas largas`, la racha media real es `1.84 ± 0.06` (máxima `9.7`) frente a `1.23 ± 0.02` si las pérdidas fueran i.i.d.

## 3. Escenarios 8 y 9 (`main.py`, corrida posterior)

Salida completa en [escenarios_8_9.txt](../resultados/escenarios_8_9.txt).

- **Escenario 8 (anomalía condicional al estado, percentil 0,5 %)**: FPR en prueba limpia `0,75 %` (condicional) y `0,66 %` (mezcla). Con el estado fijado en la traza limpia, el recall condicional es `100 %` en los cuatro casos, incluido `95–110 ms` durante Bueno y `18–24 ms` durante Malo, donde la mezcla tiene recall `0 %`. Si se vuelve a suavizar la traza ya contaminada, el estado cambia y el recall condicional de esos dos casos cae a `0 %`; los extremos (`150–400 ms` y `1–4 ms`) siguen detectándose.
- **Escenario 9 (3 estados verdaderos, HMM de 2)**: ocupación estacionaria Bueno `0,667`, Regular `0,200`, Malo `0,133`. El modelo recupera Bueno (`μ ≈ 20,1`, `σ ≈ 3,0`, `p ≈ 0,011`) y fusiona Regular con Malo en un solo estado (`μ ≈ 62`, `σ ≈ 22`, `p ≈ 0,38`). En la semilla 2024, Regular cae en el estado aprendido Malo en 580 de 581 paquetes. En 5 semillas, Regular se asigna a ese estado en más del `99 %`.
