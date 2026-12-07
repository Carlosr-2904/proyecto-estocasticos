"""
hmm.py  --  TÉCNICAS DEL CAPÍTULO 21 (Secciones 21.3.3 y 21.3.4)

HMM de 2 estados ocultos (Bueno/Malo) con emisión conjunta:
    pérdida   ~ Bernoulli(p_s)
    latencia  ~ Normal(mu_s, sd_s)   (solo si el paquete llegó)
    b_s(o) = p_s                               si se perdió
           = (1 - p_s) * N(x; mu_s, sd_s)      si hubo ACK con latencia x

Contiene:
  * forward_backward : probabilidades por SUAVIZADO (usa toda la evidencia), con escalado
  * baum_welch       : EM para HMM (E = conteos esperados, M = reestimar parámetros)
  * filtrado / suavizado de estados para comparar
  * reinicios aleatorios + alineación de etiquetas (label switching)
"""
import math

UMBRAL = 1e-300      # evita ceros exactos en las emisiones
VAR_MIN = 0.25       # piso de varianza (ms^2): evita el colapso de una gaussiana
K = 2                # número de estados


def pdf_gauss(x, mu, sd):
    sd = max(sd, 1e-6)
    z = (x - mu) / sd
    return math.exp(-0.5 * z * z) / (sd * math.sqrt(2 * math.pi))


class ModeloCanal:
    def __init__(self, pi, A, p, mu, sd):
        self.pi, self.A, self.p, self.mu, self.sd = pi, A, p, mu, sd

    def ordenado(self):
        """Reetiqueta los estados: 0 = menor latencia media (Bueno), 1 = Malo."""
        idx = sorted(range(K), key=lambda s: self.mu[s])
        return ModeloCanal(
            [self.pi[i] for i in idx],
            [[self.A[i][j] for j in idx] for i in idx],
            [self.p[i] for i in idx],
            [self.mu[i] for i in idx],
            [self.sd[i] for i in idx],
        )

    def duracion_media_mal(self):
        """Duración esperada de una racha en el estado Malo: 1 / (1 - A_MM)."""
        return 1.0 / max(1e-12, 1.0 - self.A[1][1])


def emision(m, s, o):
    perdida, lat = o
    b = m.p[s] if perdida else (1 - m.p[s]) * pdf_gauss(lat, m.mu[s], m.sd[s])
    return max(b, UMBRAL)


# ---------------------------------------------------------------------------
# Forward-backward con escalado
# ---------------------------------------------------------------------------
def forward_backward(m, obs):
    """Devuelve alpha, beta (normalizados), c (factores de escala), B y log-verosimilitud."""
    T = len(obs)
    B = [[emision(m, s, obs[t]) for s in range(K)] for t in range(T)]
    alpha = [[0.0] * K for _ in range(T)]
    c = [0.0] * T

    for s in range(K):
        alpha[0][s] = m.pi[s] * B[0][s]
    c[0] = sum(alpha[0])
    alpha[0] = [a / c[0] for a in alpha[0]]
    for t in range(1, T):
        for j in range(K):
            alpha[t][j] = B[t][j] * sum(alpha[t - 1][i] * m.A[i][j] for i in range(K))
        c[t] = sum(alpha[t])
        alpha[t] = [a / c[t] for a in alpha[t]]

    beta = [[1.0] * K for _ in range(T)]
    for t in range(T - 2, -1, -1):
        for i in range(K):
            beta[t][i] = sum(m.A[i][j] * B[t + 1][j] * beta[t + 1][j] for j in range(K)) / c[t + 1]

    loglik = sum(math.log(x) for x in c)
    return alpha, beta, c, B, loglik


def gamma_en(alpha, beta, t):
    g = [alpha[t][s] * beta[t][s] for s in range(K)]
    z = sum(g)
    return [x / z for x in g]


def estados_suavizados(m, obs):
    """Estado más probable en cada t usando TODA la evidencia (suavizado)."""
    alpha, beta, _, _, _ = forward_backward(m, obs)
    return [max(range(K), key=lambda s: gamma_en(alpha, beta, t)[s]) for t in range(len(obs))]


def estados_filtrados(m, obs):
    """Estado más probable en cada t usando solo evidencia pasada (filtrado)."""
    alpha, _, _, _, _ = forward_backward(m, obs)
    return [max(range(K), key=lambda s: alpha[t][s]) for t in range(len(obs))]


# ---------------------------------------------------------------------------
# Baum-Welch (EM para HMM)
# ---------------------------------------------------------------------------
def baum_welch(obs, m, max_iter=150, tol=1e-3, pseudo=1.0):
    """Ajusta el modelo por EM. `pseudo` = pseudoconteo (suavizado de Laplace) para evitar ceros.
    Devuelve (modelo, historial de log-verosimilitud)."""
    T = len(obs)
    hist = []
    previo = None
    convergio = False
    for _ in range(max_iter):
        alpha, beta, c, B, ll = forward_backward(m, obs)
        hist.append(ll)
        if previo is not None and abs(ll - previo) < tol:
            convergio = True
            break
        previo = ll

        # ----- Paso E: conteos esperados -----
        gamma0 = gamma_en(alpha, beta, 0)
        sg = [0.0] * K          # sum_t gamma_t(s)
        sg_tr = [0.0] * K       # sum_{t<T-1} gamma_t(s)
        xi = [[0.0] * K for _ in range(K)]
        w_per = [0.0] * K       # peso esperado de paquetes perdidos
        w_ack = [0.0] * K       # peso esperado de paquetes con ACK
        sx = [0.0] * K
        sx2 = [0.0] * K
        for t in range(T):
            g = gamma_en(alpha, beta, t)
            perdida, lat = obs[t]
            for s in range(K):
                sg[s] += g[s]
                if perdida:
                    w_per[s] += g[s]
                else:
                    w_ack[s] += g[s]
                    sx[s] += g[s] * lat
                    sx2[s] += g[s] * lat * lat
            if t < T - 1:
                for i in range(K):
                    sg_tr[i] += g[i]
                    for j in range(K):
                        xi[i][j] += alpha[t][i] * m.A[i][j] * B[t + 1][j] * beta[t + 1][j] / c[t + 1]

        # ----- Paso M: nuevos parámetros a partir de los conteos esperados -----
        pi = gamma0
        A = [[(xi[i][j] + pseudo) / (sg_tr[i] + K * pseudo) for j in range(K)] for i in range(K)]
        p = [(w_per[s] + pseudo) / (sg[s] + 2 * pseudo) for s in range(K)]
        mu, sd = list(m.mu), list(m.sd)
        for s in range(K):
            if w_ack[s] > 1e-9:
                mu[s] = sx[s] / w_ack[s]
                var = sx2[s] / w_ack[s] - mu[s] ** 2
                sd[s] = math.sqrt(max(var, VAR_MIN))
        m = ModeloCanal(pi, A, p, mu, sd)

    if not convergio:
        hist.append(forward_backward(m, obs)[4])
    return m, hist


# ---------------------------------------------------------------------------
# Inicialización y reinicios
# ---------------------------------------------------------------------------
def inicializar_aleatorio(rng, obs):
    """Parámetros arbitrarios (sin ordenar a propósito, para observar el label switching)."""
    lats = [o[1] for o in obs if not o[0]]
    n = len(lats)
    media = sum(lats) / n
    sd_glob = math.sqrt(sum((x - media) ** 2 for x in lats) / n)
    d0, d1 = rng.uniform(0.7, 0.97), rng.uniform(0.7, 0.97)
    return ModeloCanal(
        pi=[0.5, 0.5],
        A=[[d0, 1 - d0], [1 - d1, d1]],
        p=[rng.uniform(0.0, 0.7), rng.uniform(0.0, 0.7)],
        mu=[rng.choice(lats), rng.choice(lats)],
        sd=[max(sd_glob, 1.0), max(sd_glob, 1.0)],
    )


def entrenar_con_reinicios(obs, reinicios, rng, max_iter=150, tol=1e-3):
    """Ejecuta Baum-Welch varias veces; devuelve lista de dicts y el mejor índice."""
    corridas = []
    for _ in range(reinicios):
        m0 = inicializar_aleatorio(rng, obs)
        m, hist = baum_welch(obs, m0, max_iter=max_iter, tol=tol)
        corridas.append({
            "loglik": hist[-1],
            "hist": hist,
            "intercambiado": m.mu[0] > m.mu[1],   # el estado 0 aprendido terminó siendo "Malo"
            "modelo": m.ordenado(),
        })
    mejor = max(range(len(corridas)), key=lambda i: corridas[i]["loglik"])
    return corridas, mejor
