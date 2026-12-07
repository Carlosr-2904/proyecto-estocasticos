"""
canal.py  --  MÓDULO DE SOPORTE (no cuenta como técnica del capítulo 21)

Simula el enlace dron-estación terrestre como un canal Gilbert-Elliott:
  * Estado oculto S_t en {0 = Bueno, 1 = Malo}, cadena de Markov.
  * Cada paquete se pierde con probabilidad perd_b (Bueno) o perd_m (Malo).
  * Si el paquete llega (ACK), se mide una latencia ~ Normal(mu, sd) según el estado.
Solo se usa el módulo estándar `random` para generar números pseudoaleatorios.
"""
import random


class CanalGilbertElliott:
    def __init__(self, p_bm, p_mb, perd_b, perd_m, mu_b, sd_b, mu_m, sd_m, seed=None):
        self.p_bm = p_bm      # P(Bueno -> Malo)
        self.p_mb = p_mb      # P(Malo -> Bueno)
        self.perd = (perd_b, perd_m)
        self.mu = (mu_b, mu_m)
        self.sd = (sd_b, sd_m)
        self.rng = random.Random(seed)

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
        perdidas[t] = 1 si se perdió; latencias[t] = None si se perdió."""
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
                x = self.rng.gauss(self.mu[s], self.sd[s])
                latencias.append(max(1.0, x))      # la latencia no puede ser <= 0
            # transición de estado
            if s == 0:
                s = 1 if self.rng.random() < self.p_bm else 0
            else:
                s = 0 if self.rng.random() < self.p_mb else 1
        return estados, perdidas, latencias


def a_observaciones(perdidas, latencias):
    """Empaqueta (perdida, latencia) por instante; latencia = 0.0 si hubo pérdida."""
    return [(p, 0.0 if l is None else l) for p, l in zip(perdidas, latencias)]
