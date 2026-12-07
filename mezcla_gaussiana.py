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
        if not w or len(w) != len(mu) or len(w) != len(var):
            raise ValueError("w, mu y var deben tener la misma longitud >= 1")
        if any(x < 0.0 or not math.isfinite(x) for x in w) or sum(w) <= 0.0:
            raise ValueError("Los pesos w deben ser no negativos y sumar > 0")
        if any(not math.isfinite(m) for m in mu):
            raise ValueError("Las medias mu deben ser finitas")
        if any(v <= 0.0 or not math.isfinite(v) for v in var):
            raise ValueError("Las varianzas var deben ser positivas y finitas")
        self.w, self.mu, self.var = list(w), list(mu), list(var)

    @property
    def k(self):
        return len(self.w)

    def log_densidad(self, x):
        return logsumexp([math.log(max(self.w[i], 1e-300)) + log_gauss(x, self.mu[i], self.var[i])
                          for i in range(self.k)])

    def loglik(self, datos):
        if not datos:
            raise ValueError("datos no puede estar vacío")
        return sum(self.log_densidad(x) for x in datos)


def _media_var(x):
    n = len(x)
    if n == 0:
        raise ValueError("datos no puede estar vacío")
    m = sum(x) / n
    return m, sum((v - m) ** 2 for v in x) / n


def em_mezcla(datos, k, rng, max_iter=300, tol=1e-6, min_efectivo=2.0):
    """Devuelve (mezcla, historial de loglik, número de componentes reiniciadas)."""
    if not datos:
        raise ValueError("datos no puede estar vacío")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k debe ser un entero >= 1")
    N = len(datos)
    if k > N:
        raise ValueError(f"k ({k}) no puede ser mayor que el número de datos ({N})")
    if max_iter < 1:
        raise ValueError("max_iter debe ser >= 1")

    _, var_glob = _media_var(datos)
    var_min = max(1e-3 * var_glob, 1e-6)
    var_init = max(var_glob / k, var_min)
    var_rein = max(var_glob, var_min)
    mu = sorted(rng.sample(datos, k))
    mezcla = Mezcla([1.0 / k] * k, mu, [var_init] * k)
    hist, reinicios, previo = [], 0, None
    convergio = False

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
            convergio = True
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
                var.append(var_rein)
                continue
            m_i = sum(p[j][i] * datos[j] for j in range(N)) / n_i[i]
            v_i = sum(p[j][i] * (datos[j] - m_i) ** 2 for j in range(N)) / n_i[i]
            w.append(n_i[i] / N)
            mu.append(m_i)
            var.append(max(v_i, var_min))
        z = sum(w)
        mezcla = Mezcla([x / z for x in w], mu, var)

    if not convergio:
        hist.append(mezcla.loglik(datos))
    return mezcla, hist, reinicios


def mdl(mezcla, datos):
    """Longitud de descripción (BIC): -2 ln L + (nº parámetros) ln N.  Menor es mejor."""
    if not datos:
        raise ValueError("datos no puede estar vacío")
    n_par = 3 * mezcla.k - 1
    return -2 * mezcla.loglik(datos) + n_par * math.log(len(datos))


def entrenar_con_reinicios(datos, k, rng, reinicios=5):
    if reinicios < 1:
        raise ValueError("reinicios debe ser >= 1")
    mejor = None
    for _ in range(reinicios):
        mz, hist, rein = em_mezcla(datos, k, rng)
        if mejor is None or hist[-1] > mejor[1][-1]:
            mejor = (mz, hist, rein)
    return mejor


def umbral_anomalia(mezcla, datos_normales, percentil=0.01):
    """Umbral = percentil bajo de la log-densidad de los datos normales."""
    if not datos_normales:
        raise ValueError("datos_normales no puede estar vacío")
    if isinstance(percentil, bool) or not isinstance(percentil, (int, float)) or not (0.0 <= percentil < 1.0):
        raise ValueError("percentil debe estar en [0, 1)")
    ld = sorted(mezcla.log_densidad(x) for x in datos_normales)
    return ld[int(percentil * len(ld))]


def detectar(mezcla, datos, umbral):
    """True si la log-densidad del dato queda por debajo del umbral."""
    return [mezcla.log_densidad(x) < umbral for x in datos]
