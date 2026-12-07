"""
mezcla_gaussiana.py  --  TÉCNICAS DEL CAPÍTULO 21 (Sección 21.3.1, y MDL de 21.1)

Mezcla de k gaussianas univariadas para modelar la latencia, entrenada con EM:
  E-step: p_ij = P(C=i | x_j) por la regla de Bayes
  M-step: mu_i, var_i, w_i con datos ponderados por p_ij
Incluye reinicio de componentes que colapsan, criterio MDL/BIC para elegir k y
un detector de anomalías basado en la log-densidad bajo el modelo aprendido.
"""
import math


def log_gauss(x, mu, var):
    return -0.5 * math.log(2 * math.pi * var) - (x - mu) ** 2 / (2 * var)


def logsumexp(vals):
    m = max(vals)
    return m + math.log(sum(math.exp(v - m) for v in vals))


class Mezcla:
    def __init__(self, w, mu, var):
        self.w, self.mu, self.var = w, mu, var

    @property
    def k(self):
        return len(self.w)

    def log_densidad(self, x):
        return logsumexp([math.log(max(self.w[i], 1e-300)) + log_gauss(x, self.mu[i], self.var[i])
                          for i in range(self.k)])

    def loglik(self, datos):
        return sum(self.log_densidad(x) for x in datos)


def _media_var(x):
    n = len(x)
    m = sum(x) / n
    return m, sum((v - m) ** 2 for v in x) / n


def em_mezcla(datos, k, rng, max_iter=300, tol=1e-6, min_efectivo=2.0):
    """Devuelve (mezcla, historial de loglik, número de componentes reiniciadas)."""
    N = len(datos)
    _, var_glob = _media_var(datos)
    var_min = 1e-3 * var_glob
    mu = sorted(rng.sample(datos, k))
    mezcla = Mezcla([1.0 / k] * k, mu, [var_glob / k] * k)
    hist, reinicios, previo = [], 0, None

    for _ in range(max_iter):
        # ----- Paso E -----
        p = []
        ll = 0.0
        for x in datos:
            lg = [math.log(max(mezcla.w[i], 1e-300)) + log_gauss(x, mezcla.mu[i], mezcla.var[i])
                  for i in range(k)]
            z = logsumexp(lg)
            ll += z
            p.append([math.exp(v - z) for v in lg])
        hist.append(ll)
        if previo is not None and abs(ll - previo) < tol:
            break
        previo = ll

        # ----- Paso M -----
        n_i = [sum(p[j][i] for j in range(N)) for i in range(k)]
        w, mu, var = [], [], []
        for i in range(k):
            if n_i[i] < min_efectivo:          # componente colapsada: reiniciar con un dato al azar
                reinicios += 1
                w.append(1.0 / k)
                mu.append(rng.choice(datos))
                var.append(var_glob)
                continue
            m_i = sum(p[j][i] * datos[j] for j in range(N)) / n_i[i]
            v_i = sum(p[j][i] * (datos[j] - m_i) ** 2 for j in range(N)) / n_i[i]
            w.append(n_i[i] / N)
            mu.append(m_i)
            var.append(max(v_i, var_min))
        z = sum(w)
        mezcla = Mezcla([x / z for x in w], mu, var)
    return mezcla, hist, reinicios


def mdl(mezcla, datos):
    """Longitud de descripción (BIC): -2 ln L + (nº parámetros) ln N.  Menor es mejor."""
    n_par = 3 * mezcla.k - 1
    return -2 * mezcla.loglik(datos) + n_par * math.log(len(datos))


def entrenar_con_reinicios(datos, k, rng, reinicios=5):
    mejor = None
    for _ in range(reinicios):
        mz, hist, rein = em_mezcla(datos, k, rng)
        if mejor is None or hist[-1] > mejor[1][-1]:
            mejor = (mz, hist, rein)
    return mejor


def umbral_anomalia(mezcla, datos_normales, percentil=0.01):
    """Umbral = percentil bajo de la log-densidad de los datos normales."""
    ld = sorted(mezcla.log_densidad(x) for x in datos_normales)
    return ld[int(percentil * len(ld))]


def detectar(mezcla, datos, umbral):
    """True si la log-densidad del dato queda por debajo del umbral."""
    return [mezcla.log_densidad(x) < umbral for x in datos]
