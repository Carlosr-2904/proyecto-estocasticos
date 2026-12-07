# Correcciones para el Documento del Informe (`correcciones_documento.md`)

Texto actualizado y listo para incorporar en Google Docs, con los valores experimentales reales regenerados tras las correcciones.

---

## 1. Simulador del Canal Gilbert-Elliott (Sección de Metodología)

> El simulador de soporte (`canal.py`) modela el enlace dron–estación mediante una cadena de Markov oculta de dos estados (`Bueno = 0`, `Malo = 1`). Para garantizar independencia total de generadores gaussianos de alto nivel, las latencias normales se generan manualmente a partir de variables uniformes $U_1, U_2 \sim \text{Uniforme}(0, 1)$ mediante la transformada de Box-Muller:
> $$Z = \sqrt{-2 \ln U_1} \cos(2\pi U_2), \qquad X = \mu_s + \sigma_s Z.$$
> Para asegurar latencias estrictamente positivas en la simulación física del enlace, se aplica $L = \max(1.0, X)$. Estadísticamente, esta operación define una **distribución normal rectificada (censurada) en $1.0\text{ ms}$** —toda la masa de probabilidad por debajo de $1.0\text{ ms}$ se acumula en un punto de masa en $1.0\text{ ms}$— y **no** una distribución normal truncada (que descartaría valores $< 1.0\text{ ms}$ y renormalizaría la densidad).

---

## 2. Evaluación del HMM frente a Clasificador Mayoritario y Métricas por Estado

> Además de la exactitud global, se reportan la matriz de confusión, precisión, *recall* y F1 por estado oculto, comparando el suavizado Forward-Backward contra un clasificador mayoritario (que predice siempre el estado más frecuente):
>
> - **Canal casi bueno** ($P_{BM}=0.01, P_{MB}=0.50$, Escenario 1, $N=3000$): exactitud suavizada **99.8%** (filtrada 99.4%) frente a **98.1%** del clasificador mayoritario; en el estado minoritario `Malo`, precisión **1.000**, *recall* **0.895** y **F1 = 0.944**. En 20 semillas (Exp A): exactitud suavizada `0.997 ± 0.002`, mayoritario `0.978 ± 0.004`, F1 Malo `0.922 ± 0.038`.
> - **Canal base** (Exp A, 20 semillas): exactitud suavizada `0.994 ± 0.002` frente a `0.803 ± 0.015` del clasificador mayoritario, con **F1 Malo = `0.983 ± 0.005`**.
> - **Canal con ráfagas largas** (Escenario 2 / Exp A): exactitud suavizada `0.999 ± 0.001` frente a `0.641 ± 0.038` del clasificador mayoritario, con **F1 Malo = `0.998 ± 0.001`**.

---

## 3. Escenario Adicional: Distribuciones Gaussianas Solapadas (Escenario 7)

> Para evaluar la capacidad del modelo conjunto Bernoulli + Gaussiana cuando la latencia por sí sola no separa limpiamente los estados, se añadió el **Escenario 7** con $\mu_B = 30.0\text{ ms}$ ($\sigma_B = 15.0\text{ ms}$) y $\mu_M = 50.0\text{ ms}$ ($\sigma_M = 20.0\text{ ms}$), manteniendo $P_{BM}=0.05$, $P_{MB}=0.20$, $p_B=0.01$ y $p_M=0.50$. Incluso con alto solapamiento en latencia, el HMM aprende $P_{BM}=0.046$, $P_{MB}=0.197$, $p_M=0.528$, $\mu_B=30.600\text{ ms}$ y $\mu_M=53.151\text{ ms}$, logrando una exactitud suavizada del **95.1%** (frente al **80.3%** del clasificador mayoritario), con **F1(Bueno) = 0.970** y **F1(Malo) = 0.868**.

---

## 4. Detección de Anomalías sin Fuga de Datos (Escenario 6 y Experimento E)

> Para evitar fuga de información entre el ajuste de la mezcla gaussiana y la calibración del umbral, los datos normales se dividieron en tres conjuntos independientes: **entrenamiento** ($N_{\text{sim}}=3000$), **calibración** ($N_{\text{sim}}=2000$) y **prueba** ($N_{\text{sim}}=2000$). Asimismo, dado que la simulación descarta paquetes perdidos (tasa estacionaria de pérdida $\approx 10.9\%$ en el canal base), el número real de latencias normales recibidas en prueba es en promedio **`1780.9 ± 32.9`** (en lugar de un denominador fijo de `1800`).
>
> Con umbral calibrado en el percentil $0.5\%$ del conjunto de calibración (Exp E, 10 semillas), la tasa real de falsos positivos fue **`0.49 ± 0.25%`** (consistente con el $0.50\%$ teórico), con:
> - **Anomalías extremas (150–400 ms)**: precisión `0.92 ± 0.04`, *recall* `1.00 ± 0.00`.
> - **Anomalías moderadas (110–150 ms)**: precisión `0.90 ± 0.04`, *recall* `0.74 ± 0.06`.
> - **Anomalías leves (95–110 ms)**: precisión `0.00 ± 0.00`, *recall* `0.00 ± 0.00` (solapadas con la cola normal del estado Malo).
> - **Anomalías casi nulas (1–4 ms)**: precisión `0.92 ± 0.04`, *recall* `1.00 ± 0.00`.

---

## 5. Datos disponibles para gráficas pendientes

- **Convergencia de log-verosimilitud EM y *label switching* (Escenario 4)**: usar `resultados/escenario4_loglik.csv` (10 corridas + línea base `verdad = -5709.36`, óptimo alcanzado `-5706.35`).
- **Curva de aprendizaje HMM según $N$ (Experimento B)**: usar `resultados/exp_BC.txt` ($N \in \{100, 300, 1000, 3000\}$).
- **Curva de precisión/recall/FPR en detección de anomalías (Escenario 6 y Exp E)**: usar `resultados/main_escenarios.txt` y `resultados/exp_E.txt`.
