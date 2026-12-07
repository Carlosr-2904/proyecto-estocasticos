"""
canal.py  --  MÓDULO DE SOPORTE (no cuenta como técnica del capítulo 21)

Simula el enlace dron-estación terrestre como un canal Gilbert-Elliott:
  * Estado oculto S_t en {0 = Bueno, 1 = Malo}, cadena de Markov.
  * Cada paquete se pierde con probabilidad perd_b (Bueno) o perd_m (Malo).
  * Si el paquete llega (ACK), se mide una latencia generada a partir de
    Normal(mu, sd) mediante la transformada manual de Box-Muller y limitada
    con max(1.0, x).
    Nota estadística: max(1.0, x) corresponde a una normal CENSURADA/RECTIFICADA
    en 1.0 ms (acumula una masa puntual en 1.0 para todo x < 1.0), NO a una
    distribución normal truncada (que renormalizaría la densidad en [1.0, +inf)
    descartando y remuestreando valores menores que 1.0).
Solo se usan los módulos estándar `math` y `random` (uniforme en [0, 1)).
"""
import math
import random


def _validar_prob(valor, nombre):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ValueError(f"{nombre} debe ser un número finito")
    if not (0.0 <= valor <= 1.0):
        raise ValueError(f"{nombre} debe estar en [0, 1], recibido {valor}")


def _box_muller(rng, mu, sd):
    """Normal(mu, sd) con la transformada de Box-Muller y solo uniformes de rng."""
    u1 = rng.random()
    while u1 <= 0.0:
        u1 = rng.random()
    u2 = rng.random()
    z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return mu + sd * z


class CanalGilbertElliott:
    def __init__(self, p_bm, p_mb, perd_b, perd_m, mu_b, sd_b, mu_m, sd_m, seed=None):
        _validar_prob(p_bm, "p_bm")
        _validar_prob(p_mb, "p_mb")
        if p_bm + p_mb <= 0.0:
            raise ValueError("p_bm + p_mb debe ser > 0 para que exista distribución estacionaria")
        _validar_prob(perd_b, "perd_b")
        _validar_prob(perd_m, "perd_m")
        for nombre, val in (("mu_b", mu_b), ("mu_m", mu_m)):
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
                raise ValueError(f"{nombre} debe ser un número finito")
        for nombre, val in (("sd_b", sd_b), ("sd_m", sd_m)):
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0.0:
                raise ValueError(f"{nombre} debe ser un número finito positivo")

        self.p_bm = float(p_bm)      # P(Bueno -> Malo)
        self.p_mb = float(p_mb)      # P(Malo -> Bueno)
        self.perd = (float(perd_b), float(perd_m))
        self.mu = (float(mu_b), float(mu_m))
        self.sd = (float(sd_b), float(sd_m))
        self.rng = random.Random(seed)

    def _normal_box_muller(self, mu, sd):
        """Genera Normal(mu, sd) usando exclusivamente random() y Box-Muller."""
        return _box_muller(self.rng, mu, sd)

    # ---- cantidades teóricas (para comparar con lo aprendido) ----
    def distribucion_estacionaria(self):
        pi_m = self.p_bm / (self.p_bm + self.p_mb)
        return [1.0 - pi_m, pi_m]

    def tasa_perdida_real(self):
        pi = self.distribucion_estacionaria()
        return pi[0] * self.perd[0] + pi[1] * self.perd[1]

    def matriz_transicion(self):
        return [[1 - self.p_bm, self.p_bm], [self.p_mb, 1 - self.p_mb]]

    # ---- simulación ----
    def simular(self, n):
        """Devuelve (estados, perdidas, latencias).
        perdidas[t] = 1 si se perdió; latencias[t] = None si se perdió.
        Cuando hay ACK, la latencia se limita con max(1.0, x) (normal rectificada)."""
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ValueError("n debe ser un entero >= 0")
        pi = self.distribucion_estacionaria()
        s = 0 if self.rng.random() < pi[0] else 1
        estados, perdidas, latencias = [], [], []
        for _ in range(n):
            estados.append(s)
            if self.rng.random() < self.perd[s]:
                perdidas.append(1)
                latencias.append(None)
            else:
                perdidas.append(0)
                x = self._normal_box_muller(self.mu[s], self.sd[s])
                latencias.append(max(1.0, x))      # normal rectificada/censurada en 1.0 ms (no truncada)
            # transición de estado
            if s == 0:
                s = 1 if self.rng.random() < self.p_bm else 0
            else:
                s = 0 if self.rng.random() < self.p_mb else 1
        return estados, perdidas, latencias


def a_observaciones(perdidas, latencias):
    """Empaqueta (perdida, latencia) por instante; latencia = 0.0 si hubo pérdida."""
    return [(p, 0.0 if l is None else l) for p, l in zip(perdidas, latencias)]


class CanalTresEstados:
    """Canal de tres estados para probar desajuste estructural.

    El aprendiz del proyecto sigue siendo un HMM de dos estados. Este generador
    solo produce la verdad de un enlace con un estado intermedio que ese HMM
    no puede representar. Estados: 0 = Bueno, 1 = Regular, 2 = Malo.
    La latencia usa la misma normal censurada en 1.0 ms que el canal de dos estados.
    """

    def __init__(self, A, perd, mu, sd, seed=None):
        if len(A) != 3 or any(len(fila) != 3 for fila in A):
            raise ValueError("A debe ser una matriz 3x3")
        for i, fila in enumerate(A):
            for x in fila:
                _validar_prob(x, "A[%d]" % i)
            if abs(sum(fila) - 1.0) > 1e-8:
                raise ValueError("Cada fila de A debe sumar 1")
        if len(perd) != 3 or len(mu) != 3 or len(sd) != 3:
            raise ValueError("perd, mu y sd deben tener longitud 3")
        for i, p in enumerate(perd):
            _validar_prob(p, "perd[%d]" % i)
        for i, m in enumerate(mu):
            if isinstance(m, bool) or not isinstance(m, (int, float)) or not math.isfinite(m):
                raise ValueError("mu[%d] debe ser finita" % i)
        for i, s in enumerate(sd):
            if isinstance(s, bool) or not isinstance(s, (int, float)) or not math.isfinite(s) or s <= 0.0:
                raise ValueError("sd[%d] debe ser positiva" % i)
        self.A = [[float(x) for x in fila] for fila in A]
        self.perd = tuple(float(x) for x in perd)
        self.mu = tuple(float(x) for x in mu)
        self.sd = tuple(float(x) for x in sd)
        self.rng = random.Random(seed)

    def distribucion_estacionaria(self, iters=10000):
        """pi tal que pi = pi A, por iteración de potencias."""
        pi = [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]
        for _ in range(iters):
            nuevo = [sum(pi[i] * self.A[i][j] for i in range(3)) for j in range(3)]
            if sum(abs(nuevo[j] - pi[j]) for j in range(3)) < 1e-15:
                pi = nuevo
                break
            pi = nuevo
        z = sum(pi)
        return [x / z for x in pi]

    def tasa_perdida_real(self):
        pi = self.distribucion_estacionaria()
        return sum(pi[s] * self.perd[s] for s in range(3))

    def simular(self, n):
        """Devuelve (estados, perdidas, latencias). estados[t] está en {0, 1, 2}."""
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ValueError("n debe ser un entero >= 0")
        pi = self.distribucion_estacionaria()
        u = self.rng.random()
        s = 0 if u < pi[0] else (1 if u < pi[0] + pi[1] else 2)
        estados, perdidas, latencias = [], [], []
        for _ in range(n):
            estados.append(s)
            if self.rng.random() < self.perd[s]:
                perdidas.append(1)
                latencias.append(None)
            else:
                perdidas.append(0)
                x = _box_muller(self.rng, self.mu[s], self.sd[s])
                latencias.append(max(1.0, x))
            u = self.rng.random()
            acum = 0.0
            nuevo = 2
            for j in range(3):
                acum += self.A[s][j]
                if u < acum:
                    nuevo = j
                    break
            s = nuevo
        return estados, perdidas, latencias


def canal_tres_base(seed=None):
    """Enlace con estado intermedio, distinto del Gilbert-Elliott de dos estados.

    Bueno ~ N(20, 3²) con pérdida 0.01; Regular ~ N(50, 10²) con pérdida 0.20;
    Malo ~ N(90, 18²) con pérdida 0.55. Las ráfagas son pegajosas.
    """
    A = [
        [0.97, 0.03, 0.00],
        [0.10, 0.80, 0.10],
        [0.00, 0.15, 0.85],
    ]
    return CanalTresEstados(A, (0.01, 0.20, 0.55), (20.0, 50.0, 90.0), (3.0, 10.0, 18.0), seed=seed)
