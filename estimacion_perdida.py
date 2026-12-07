"""
estimacion_perdida.py  --  TÉCNICAS DEL CAPÍTULO 21 (Secciones 21.2.1 y 21.2.5)

Estima la tasa de pérdida theta de un enlace con pocos datos:
  * Máxima verosimilitud:  theta_ML = c / N          (c = paquetes perdidos)
  * Bayesiano con prior Beta(a, b):  posterior Beta(a + c, b + N - c)
      - "conteos virtuales": a-1 pérdidas y b-1 aciertos imaginarios previos
      - Beta(1,1) = uniforme = suavizado de Laplace
Todo implementado desde cero (la normalización de la Beta se hace numéricamente).
"""
import math


def estimacion_ml(perdidas):
    """theta = c / N. Con N = 0 no hay datos: devuelve 0.0."""
    n = len(perdidas)
    return sum(perdidas) / n if n else 0.0


class PosteriorBeta:
    """Distribución Beta(a, b) sobre theta, cerrada bajo actualización (prior conjugado)."""

    def __init__(self, a=1.0, b=1.0):
        self.a = a
        self.b = b

    def actualizar(self, perdida):
        """Un paquete perdido incrementa a; uno recibido incrementa b."""
        if perdida:
            self.a += 1
        else:
            self.b += 1

    def actualizar_lote(self, perdidas):
        c = sum(perdidas)
        self.a += c
        self.b += len(perdidas) - c

    def media(self):
        return self.a / (self.a + self.b)

    def varianza(self):
        s = self.a + self.b
        return (self.a * self.b) / (s * s * (s + 1))

    def intervalo(self, nivel=0.95, puntos=1000):
        """Intervalo creíble central, integrando la densidad numéricamente (regla del punto medio)."""
        a, b = self.a, self.b
        h = 1.0 / puntos
        logs = []
        for i in range(puntos):
            t = (i + 0.5) * h
            logs.append((a - 1) * math.log(t) + (b - 1) * math.log(1 - t))
        m = max(logs)
        dens = [math.exp(v - m) for v in logs]
        total = sum(dens)
        cola = (1 - nivel) / 2
        acum, inf, sup = 0.0, 0.0, 1.0
        hallado_inf = False
        for i, d in enumerate(dens):
            acum += d / total
            if not hallado_inf and acum >= cola:
                inf, hallado_inf = (i + 1) * h, True
            if acum >= 1 - cola:
                sup = (i + 1) * h
                break
        return inf, sup
