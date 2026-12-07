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


def _validar_binario(x):
    if isinstance(x, bool) or x not in (0, 1):
        raise ValueError(f"Se esperaba observación binaria 0 o 1, recibido {x!r}")


def _validar_perdidas(perdidas, permitir_vacio=False):
    if not permitir_vacio and len(perdidas) == 0:
        raise ValueError("La secuencia de pérdidas no puede estar vacía")
    for x in perdidas:
        _validar_binario(x)


def estimacion_ml(perdidas):
    """theta = c / N. Lanza ValueError si perdidas está vacío o contiene valores no binarios."""
    _validar_perdidas(perdidas, permitir_vacio=False)
    return sum(perdidas) / len(perdidas)


class PosteriorBeta:
    """Distribución Beta(a, b) sobre theta, cerrada bajo actualización (prior conjugado)."""

    def __init__(self, a=1.0, b=1.0):
        for nombre, val in (("a", a), ("b", b)):
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0.0:
                raise ValueError(f"El hiperparámetro {nombre} debe ser > 0 y finito, recibido {val!r}")
        self.a = float(a)
        self.b = float(b)

    def actualizar(self, perdida):
        """Un paquete perdido (1) incrementa a; uno recibido (0) incrementa b."""
        _validar_binario(perdida)
        if perdida == 1:
            self.a += 1.0
        else:
            self.b += 1.0

    def actualizar_lote(self, perdidas):
        _validar_perdidas(perdidas, permitir_vacio=True)
        if not perdidas:
            return
        c = sum(perdidas)
        self.a += c
        self.b += len(perdidas) - c

    def media(self):
        return self.a / (self.a + self.b)

    def varianza(self):
        s = self.a + self.b
        return (self.a * self.b) / (s * s * (s + 1))

    def intervalo(self, nivel=0.95, puntos=1000):
        """Intervalo creíble central, integrando la densidad numéricamente (punto medio + interpolación)."""
        if isinstance(nivel, bool) or not isinstance(nivel, (int, float)) or not (0.0 < nivel < 1.0):
            raise ValueError("nivel debe estar en (0, 1)")
        if isinstance(puntos, bool) or not isinstance(puntos, int) or puntos < 10:
            raise ValueError("puntos debe ser un entero >= 10")
        a, b = self.a, self.b
        h = 1.0 / puntos
        logs = []
        for i in range(puntos):
            t = (i + 0.5) * h
            logs.append((a - 1.0) * math.log(t) + (b - 1.0) * math.log(1.0 - t))
        m = max(logs)
        dens = [math.exp(v - m) for v in logs]
        total = sum(dens)
        cola = (1.0 - nivel) / 2.0
        acum, inf, sup = 0.0, 0.0, 1.0
        hallado_inf = False
        for i, d in enumerate(dens):
            p_i = d / total
            prev = acum
            acum += p_i
            if not hallado_inf and acum >= cola:
                frac = (cola - prev) / p_i if p_i > 0.0 else 0.0
                inf = (i + frac) * h
                hallado_inf = True
            if acum >= 1.0 - cola:
                frac = (1.0 - cola - prev) / p_i if p_i > 0.0 else 1.0
                sup = (i + frac) * h
                break
        return inf, sup
