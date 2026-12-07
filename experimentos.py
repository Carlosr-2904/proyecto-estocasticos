"""
experimentos.py  --  PUNTO 4: pruebas y análisis de resultados

Repite cada escenario con varias semillas y reporta media +- desviación estándar.
Uso:  python experimentos.py        (todos)     |     python experimentos.py A C   (algunos)

  A: tres tipos de canal (casi bueno / base / ráfagas largas)
  B: efecto del tamaño de la muestra N en el HMM
  C: inicializaciones de EM (máximos locales y label switching)
  D: selección del número de componentes con MDL
  E: detección de anomalías según la intensidad de la anomalía
  F: ráfagas reales frente a la suposición de pérdidas independientes

Los escenarios 8 (anomalía condicional al estado) y 9 (canal de 3 estados
aprendido con K=2) se ejecutan desde main.py.
"""
import math
import random
import sys

from canal import CanalGilbertElliott
from main import evaluar_hmm, PARAMS_BASE, con, latencias_de, SEMILLA
import mezcla_gaussiana as mg

SEMILLAS = [SEMILLA + 17 * i for i in range(20)]


def media(x):
    return sum(x) / len(x)


def desv(x):
    m = media(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / len(x))


def ms(x, dec=3):
    return "%.*f ± %.*f" % (dec, media(x), dec, desv(x))


def titulo(t):
    print("\n" + "=" * 86 + "\n" + t + "\n" + "=" * 86)


# ---------------------------------------------------------------------------
def exp_A():
    titulo("A. Tres tipos de canal (N=3000, 5 reinicios, 20 semillas): error absoluto medio ± desv.")
    canales = {
        "casi bueno": con(p_bm=0.01, p_mb=0.50),
        "base": PARAMS_BASE,
        "ráfagas largas": con(p_bm=0.03, p_mb=0.05),
    }
    filas = ["err P(B->M)", "err P(M->B)", "err p_pérdida B", "err p_pérdida M", "err mu B (ms)",
             "err mu M (ms)", "err sd M (ms)", "error rel. racha M", "exactitud suavizado", "exactitud filtrado",
             "exactitud mayoritario", "F1 Malo (suavizado)", "loglik aprendida - verdad"]
    tabla = {}
    for nombre, params in canales.items():
        acc = {f: [] for f in filas}
        for s in SEMILLAS:
            r = evaluar_hmm(params, 3000, 5, s, verbose=False)
            c, m = r["canal"], r["modelo"]
            acc["err P(B->M)"].append(abs(m.A[0][1] - c.p_bm))
            acc["err P(M->B)"].append(abs(m.A[1][0] - c.p_mb))
            acc["err p_pérdida B"].append(abs(m.p[0] - c.perd[0]))
            acc["err p_pérdida M"].append(abs(m.p[1] - c.perd[1]))
            acc["err mu B (ms)"].append(abs(m.mu[0] - c.mu[0]))
            acc["err mu M (ms)"].append(abs(m.mu[1] - c.mu[1]))
            acc["err sd M (ms)"].append(abs(m.sd[1] - c.sd[1]))
            acc["error rel. racha M"].append(abs(m.duracion_media_mal() - 1 / c.p_mb) / (1 / c.p_mb))
            acc["exactitud suavizado"].append(r["acc_suav"])
            acc["exactitud filtrado"].append(r["acc_filt"])
            acc["exactitud mayoritario"].append(r["metricas_suav"]["acc_mayoritario"])
            acc["F1 Malo (suavizado)"].append(r["metricas_suav"]["por_estado"][1]["f1"])
            acc["loglik aprendida - verdad"].append(r["corridas"][r["mejor"]]["loglik"] - r["ll_verdad"])
        tabla[nombre] = acc
    print("  %-28s" % "métrica" + "".join("%-22s" % n for n in canales))
    for f in filas:
        print("  %-28s" % f + "".join("%-22s" % ms(tabla[n][f], 3) for n in canales))


def exp_B():
    titulo("B. Efecto del tamaño de muestra N en el HMM (canal base, 5 reinicios, 20 semillas)")
    print("  %6s | %-15s %-15s %-15s %-15s %-14s" % ("N", "err P(B->M)", "err P(M->B)", "err p_pér M", "err mu M", "exactitud"))
    for n in (100, 300, 1000, 3000):
        a, b, p, mu, ac = [], [], [], [], []
        for s in SEMILLAS:
            r = evaluar_hmm(PARAMS_BASE, n, 5, s, verbose=False)
            c, m = r["canal"], r["modelo"]
            a.append(abs(m.A[0][1] - c.p_bm))
            b.append(abs(m.A[1][0] - c.p_mb))
            p.append(abs(m.p[1] - c.perd[1]))
            mu.append(abs(m.mu[1] - c.mu[1]))
            ac.append(r["acc_suav"])
        print("  %6d | %-15s %-15s %-15s %-15s %-14s" % (n, ms(a), ms(b), ms(p), ms(mu, 2), ms(ac)))


def exp_C():
    titulo("C. Inicializaciones de EM (10 reinicios por semilla, 20 semillas)")
    print("  %6s | %-22s | %-18s | %-16s | %s" % ("N", "reinicios en el óptimo", "iteraciones", "etiq. intercamb.", "semillas con máx. local"))
    for n in (200, 1000):
        frac_opt, iters, swaps, con_local = [], [], [], 0
        for s in SEMILLAS:
            r = evaluar_hmm(PARAMS_BASE, n, 10, s, verbose=False)
            lls = [c["loglik"] for c in r["corridas"]]
            mejor = max(lls)
            frac_opt.append(sum(1 for v in lls if v >= mejor - 0.01) / len(lls))
            iters.extend(len(c["hist"]) for c in r["corridas"])
            swaps.append(sum(c["intercambiado"] for c in r["corridas"]) / len(lls))
            con_local += (min(lls) < mejor - 0.5)
        print("  %6d | %-22s | %-18s | %-16s | %d de %d" % (
            n, "%.1f%% ± %.1f%%" % (100 * media(frac_opt), 100 * desv(frac_opt)),
            "%.1f ± %.1f" % (media(iters), desv(iters)),
            "%.1f%%" % (100 * media(swaps)), con_local, len(SEMILLAS)))


def exp_D():
    titulo("D. Selección de k en la mezcla de latencia con MDL (10 semillas, 3 reinicios; k verdadero = 2)")
    conteo = {1: 0, 2: 0, 3: 0, 4: 0}
    duplicadas = 0
    for s in SEMILLAS[:10]:
        canal = CanalGilbertElliott(**PARAMS_BASE, seed=s)
        datos = latencias_de(canal, 1500)
        rng = random.Random(s)
        scores = {}
        for k in (1, 2, 3, 4):
            mz, hist, rein = mg.entrenar_con_reinicios(datos, k, rng, reinicios=3)
            scores[k] = mg.mdl(mz, datos)
            if k == 4:
                ms_ = sorted(mz.mu)
                duplicadas += any(ms_[i + 1] - ms_[i] < 2.0 for i in range(3))
        conteo[min(scores, key=scores.get)] += 1
    for k, v in conteo.items():
        print("  k=%d elegido en %2d de 10 semillas" % (k, v))
    print("  Con k=4, hubo componentes casi idénticas (medias a <2 ms) en %d de 10 semillas" % duplicadas)


def exp_E():
    titulo("E. Detección de anomalías (train/cal/test separados, umbral = percentil 0.5%, 10 semillas)")
    print("  %-34s | %-16s | %-16s | %-16s | %s" % (
        "tipo de anomalía (100 por prueba)", "precisión", "recall", "FPR real (%)", "normales reales"))
    tipos = {
        "extremas: 150-400 ms": (150, 400),
        "moderadas: 110-150 ms": (110, 150),
        "leves: 95-110 ms": (95, 110),
        "casi nulas: 1-4 ms": (1, 4),
    }
    res = {t: ([], [], [], []) for t in tipos}
    for s in SEMILLAS[:10]:
        train = latencias_de(CanalGilbertElliott(**PARAMS_BASE, seed=s), 3000)
        cal = latencias_de(CanalGilbertElliott(**PARAMS_BASE, seed=s + 2500), 2000)
        mz, _, _ = mg.entrenar_con_reinicios(train, 2, random.Random(s), reinicios=3)
        umbral = mg.umbral_anomalia(mz, cal, 0.005)
        normales = latencias_de(CanalGilbertElliott(**PARAMS_BASE, seed=s + 5000), 2000)
        n_norm = len(normales)
        rng = random.Random(s + 1)
        for t, (lo, hi) in tipos.items():
            anom = [rng.uniform(lo, hi) for _ in range(100)]
            datos = normales + anom
            et = [0] * n_norm + [1] * 100
            pred = mg.detectar(mz, datos, umbral)
            tp = sum(1 for p, e in zip(pred, et) if p and e)
            fp = sum(1 for p, e in zip(pred, et) if p and not e)
            res[t][0].append(tp / (tp + fp) if tp + fp else 0.0)
            res[t][1].append(tp / 100)
            res[t][2].append(100.0 * fp / n_norm if n_norm else 0.0)
            res[t][3].append(n_norm)
    for t, (pr, rc, fpr, nn) in res.items():
        print("  %-34s | %-16s | %-16s | %-16s | %.1f ± %.1f" % (
            t, ms(pr, 2), ms(rc, 2), ms(fpr, 2), media(nn), desv(nn)))


def rachas_perdida(per):
    largos, cur = [], 0
    for x in per:
        if x:
            cur += 1
        elif cur:
            largos.append(cur)
            cur = 0
    if cur:
        largos.append(cur)
    return largos


def exp_F():
    titulo("F. Ráfagas reales frente a pérdidas independientes (N=5000, 20 semillas)")
    print("  %-16s | %-16s | %-22s | %-22s | %s" % ("canal", "tasa de pérdida", "racha media REAL", "racha media si i.i.d.", "racha máxima real"))
    for nombre, params in (("casi bueno", con(p_bm=0.01, p_mb=0.50)), ("base", PARAMS_BASE),
                           ("ráfagas largas", con(p_bm=0.03, p_mb=0.05))):
        tasa, real, iid, mx = [], [], [], []
        for s in SEMILLAS:
            _, per, _ = CanalGilbertElliott(**params, seed=s).simular(5000)
            r = rachas_perdida(per)
            t = sum(per) / len(per)
            tasa.append(t)
            real.append(media(r) if r else 1.0)
            iid.append(1.0 / (1.0 - t))
            mx.append(max(r) if r else 0)
        print("  %-16s | %-16s | %-22s | %-22s | %.1f" % (nombre, ms(tasa, 3), ms(real, 2), ms(iid, 2), media(mx)))


TODOS = {"A": exp_A, "B": exp_B, "C": exp_C, "D": exp_D, "E": exp_E, "F": exp_F}

if __name__ == "__main__":
    for e in ([a.upper() for a in sys.argv[1:]] or sorted(TODOS)):
        TODOS[e]()
