# Validación Matemática

## 1. Generación normal mediante Box-Muller (`canal.py`)
- Implementado en `CanalGilbertElliott._normal_box_muller(mu, sd)` usando únicamente `self.rng.random()`, `math.log`, `math.sqrt` y `math.cos`, con guarda `while u1 <= 0.0` para evitar `log(0)`.
- Verificado estadísticamente en `test_box_muller_media_y_desv` ($N=4000$, $\mu=50.0$, $\sigma=4.0$, tolerancia $\pm 0.3$).
- Documentado que `max(1.0, x)` corresponde a una **normal rectificada/censurada** en `1.0 ms` (masa puntual en `1.0`), no a una normal truncada.

## 2. Intervalos de credibilidad Beta (`estimacion_perdida.py`)
- Integración numérica por regla del punto medio (`puntos=1000`) con interpolación lineal en el subintervalo de cruce.
- Validado en [test_04_beta_intervalos.py](../tests/test_04_beta_intervalos.py) contra soluciones analíticas exactas:
  - `Beta(1, 1)` (Uniforme): $IC_{95\%} = [0.025, 0.975]$ (error $< 10^{-4}$).
  - `Beta(2, 1)` ($F(t)=t^2$): $IC_{95\%} = [\sqrt{0.025}, \sqrt{0.975}]$ (error $< 10^{-3}$).
  - `Beta(1, 2)` ($F(t)=1-(1-t)^2$): $IC_{95\%} = [1-\sqrt{0.975}, 1-\sqrt{0.025}]$ (error $< 10^{-3}$).
  - `Beta(5, 5)`: simetría $inf + sup = 1.0$.

## 3. Forward-Backward y Baum-Welch (`hmm.py`)
- **Enumeración exhaustiva** ([test_06_forward_backward_exacto.py](../tests/test_06_forward_backward_exacto.py)): para $T=5$ ($2^5=32$ trayectorias), `forward_backward`, `gamma_en` y `xi_en` coinciden con la suma exacta sobre todas las trayectorias hasta $10^{-10}$.
- **Normalización y consistencia marginal** ([test_07_hmm_consistencia.py](../tests/test_07_hmm_consistencia.py)): $\sum_s \gamma_t(s) = 1$, $\sum_{i,j}\xi_t(i,j)=1$ y $\sum_j \xi_t(i,j) = \gamma_t(i)$ dentro de $10^{-10}$.
- **Monotonía EM**: con `pseudo=0.0`, la log-verosimilitud no decrece entre iteraciones.

## 4. Mezcla Gaussiana EM y MDL (`mezcla_gaussiana.py`)
- **Piso de varianza positivo** (`max(1e-3 * var_glob, 1e-6)`): evita colapso con datasets constantes ([test_08_gmm_em.py](../tests/test_08_gmm_em.py)).
- **Consistencia de log-verosimilitud final**: cuando `em_mezcla()` agota `max_iter` sin convergencia anticipada, agrega `mezcla.loglik(datos)` a `hist`, garantizando `hist[-1] == mezcla.loglik(datos)`.
