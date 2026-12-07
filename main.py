"""
main.py  --  Ejecuta los escenarios de prueba.

Uso:
    python main.py            # todos los escenarios
    python main.py 3          # solo el escenario 3
    python main.py 1 4 6      # varios
Los historiales de log-verosimilitud se guardan en la carpeta resultados/ (CSV) por si se
desea graficar (la graficación requiere permiso del profesor para usar una librería).
"""
import math
import os
import random
import sys

from canal import CanalGilbertElliott, a_observaciones, canal_tres_base
from estimacion_perdida import estimacion_ml, PosteriorBeta
import hmm
import mezcla_gaussiana as mg

SEMILLA = 2024

PARAMS_BASE = dict(p_bm=0.05, p_mb=0.20, perd_b=0.01, perd_m=0.50,
                   mu_b=20.0, sd_b=3.0, mu_m=80.0, sd_m=20.0)


def con(**cambios):
    p = dict(PARAMS_BASE)
    p.update(cambios)
    return p


def modelo_verdadero(canal):
    return hmm.ModeloCanal(canal.distribucion_estacionaria(), canal.matriz_transicion(),
                           list(canal.perd), list(canal.mu), list(canal.sd))


def titulo(texto):
    print("\n" + "=" * 78)
    print(texto)
    print("=" * 78)


def guardar_csv(nombre, columnas):
    os.makedirs("resultados", exist_ok=True)
    ruta = os.path.join("resultados", nombre)
    n = max(len(c) for c in columnas.values())
    with open(ruta, "w") as f:
        f.write("iteracion," + ",".join(columnas.keys()) + "\n")
        for i in range(n):
            fila = [str(i)] + [("%.4f" % c[i]) if i < len(c) else "" for c in columnas.values()]
            f.write(",".join(fila) + "\n")
    print("  -> guardado %s" % ruta)


def metricas_clasificacion(reales, pred):
    """Calcula matriz de confusión 2x2, precision/recall/F1 por estado y baseline mayoritario."""
    n = len(reales)
    cm = [[0, 0], [0, 0]]
    for r, p in zip(reales, pred):
        cm[r][p] += 1
    por_estado = {}
    for s in (0, 1):
        tp = cm[s][s]
        fp = cm[1 - s][s]
        fn = cm[s][1 - s]
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
        por_estado[s] = {"tp": tp, "fp": fp, "fn": fn, "precision": prec, "recall": rec, "f1": f1}
    c0 = sum(1 for r in reales if r == 0)
    c1 = n - c0
    clase_may = 0 if c0 >= c1 else 1
    acc_may = max(c0, c1) / n if n > 0 else 0.0
    acc = (cm[0][0] + cm[1][1]) / n if n > 0 else 0.0
    return {
        "cm": cm,
        "por_estado": por_estado,
        "acc": acc,
        "clase_mayoritaria": clase_may,
        "acc_mayoritario": acc_may,
    }


# ---------------------------------------------------------------------------
# Evaluación completa del HMM sobre una simulación
# ---------------------------------------------------------------------------
def evaluar_hmm(params, N, reinicios, seed, verbose=True):
    canal = CanalGilbertElliott(**params, seed=seed)
    est, per, lat = canal.simular(N)
    obs = a_observaciones(per, lat)
    rng = random.Random(seed + 1)
    corridas, mejor = hmm.entrenar_con_reinicios(obs, reinicios, rng)
    m = corridas[mejor]["modelo"]
    verdad = modelo_verdadero(canal)
    ll_verdad = hmm.forward_backward(verdad, obs)[4]
    suav = hmm.estados_suavizados(m, obs)
    filt = hmm.estados_filtrados(m, obs)
    met_s = metricas_clasificacion(est, suav)
    met_f = metricas_clasificacion(est, filt)
    acc_s = met_s["acc"]
    acc_f = met_f["acc"]
    res = dict(canal=canal, obs=obs, corridas=corridas, mejor=mejor, modelo=m,
               ll_verdad=ll_verdad, acc_suav=acc_s, acc_filt=acc_f, estados=est,
               metricas_suav=met_s, metricas_filt=met_f)
    if verbose:
        imprimir_parametros(canal, m)
        print("  Log-verosimilitud aprendida: %.1f   |   con parámetros verdaderos: %.1f"
              % (corridas[mejor]["loglik"], ll_verdad))
        print("  Exactitud del estado oculto:  suavizado = %.1f%%   filtrado = %.1f%%   mayoritario = %.1f%%"
              % (100 * acc_s, 100 * acc_f, 100 * met_s["acc_mayoritario"]))
        cm = met_s["cm"]
        print("  Matriz de confusión (suavizado, filas=real [B,M], cols=pred [B,M]): [[%d, %d], [%d, %d]]"
              % (cm[0][0], cm[0][1], cm[1][0], cm[1][1]))
        for s, nom in ((0, "Bueno"), (1, "Malo")):
            st = met_s["por_estado"][s]
            print("    Estado %-5s: precision=%.3f  recall=%.3f  F1=%.3f"
                  % (nom, st["precision"], st["recall"], st["f1"]))
        print("  Racha media en estado Malo:   real = %.1f paquetes   aprendida = %.1f paquetes"
              % (1 / canal.p_mb, m.duracion_media_mal()))
    return res


def imprimir_parametros(canal, m):
    A = canal.matriz_transicion()
    filas = [
        ("P(Bueno->Malo)", A[0][1], m.A[0][1]),
        ("P(Malo->Bueno)", A[1][0], m.A[1][0]),
        ("p_perdida Bueno", canal.perd[0], m.p[0]),
        ("p_perdida Malo", canal.perd[1], m.p[1]),
        ("mu latencia Bueno", canal.mu[0], m.mu[0]),
        ("sd latencia Bueno", canal.sd[0], m.sd[0]),
        ("mu latencia Malo", canal.mu[1], m.mu[1]),
        ("sd latencia Malo", canal.sd[1], m.sd[1]),
    ]
    print("  %-20s %10s %10s %10s" % ("Parámetro", "Verdadero", "Aprendido", "Error abs"))
    for nombre, v, a in filas:
        print("  %-20s %10.3f %10.3f %10.3f" % (nombre, v, a, abs(v - a)))


# ---------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------
def escenario_1():
    titulo("ESCENARIO 1: canal casi bueno (ráfagas raras y cortas)")
    print("  P(B->M)=0.01, P(M->B)=0.50  |  N = 3000 paquetes, 5 reinicios")
    evaluar_hmm(con(p_bm=0.01, p_mb=0.50), 3000, 5, SEMILLA)


def escenario_2():
    titulo("ESCENARIO 2: canal con ráfagas largas")
    print("  P(B->M)=0.03, P(M->B)=0.05  |  N = 3000 paquetes, 5 reinicios")
    evaluar_hmm(con(p_bm=0.03, p_mb=0.05), 3000, 5, SEMILLA)


def escenario_3():
    titulo("ESCENARIO 3a: pocos vs muchos datos -- ML contra Beta (tasa de pérdida)")
    params = con(perd_b=0.01, perd_m=0.30, p_bm=0.03, p_mb=0.30)
    canal0 = CanalGilbertElliott(**params)
    real = canal0.tasa_perdida_real()
    print("  Tasa de pérdida real (estacionaria) = %.4f" % real)
    print("  Priors: Beta(1,1) = Laplace   |   Beta(1,19) = creencia previa de ~5% de pérdida")
    reps = 300
    print("  %5s | %9s | %9s | %12s %12s | %s" % ("N", "P(ML=0)", "EAM ML", "EAM Beta1,1", "EAM Beta1,19",
                                                 "cobertura IC95% Beta(1,1)"))
    for n in (5, 10, 20, 50, 200):
        rng_seed = SEMILLA + n
        ceros = 0
        e_ml = e_b1 = e_b2 = 0.0
        cubre = 0
        for r in range(reps):
            c = CanalGilbertElliott(**params, seed=rng_seed * 1000 + r)
            _, per, _ = c.simular(n)
            ml = estimacion_ml(per)
            b1 = PosteriorBeta(1, 1)
            b1.actualizar_lote(per)
            b2 = PosteriorBeta(1, 19)
            b2.actualizar_lote(per)
            ceros += (ml == 0.0)
            e_ml += abs(ml - real)
            e_b1 += abs(b1.media() - real)
            e_b2 += abs(b2.media() - real)
            lo, hi = b1.intervalo(0.95, 600)
            cubre += (lo <= real <= hi)
        print("  %5d | %8.1f%% | %9.4f | %12.4f %12.4f | %.1f%%" % (
            n, 100 * ceros / reps, e_ml / reps, e_b1 / reps, e_b2 / reps, 100 * cubre / reps))
    print("  (EAM = error absoluto medio sobre %d repeticiones; las pérdidas en ráfaga violan la" % reps)
    print("   suposición i.i.d. de Beta-Bernoulli, por eso la cobertura puede quedar bajo 95%)")

    # actualización secuencial paquete a paquete
    print("\n  Actualización secuencial con prior Beta(1,1) (primeros paquetes de un enlace):")
    c = CanalGilbertElliott(**params, seed=SEMILLA)
    _, per, _ = c.simular(20)
    post = PosteriorBeta(1, 1)
    for t, x in enumerate(per, 1):
        post.actualizar(x)
        if t in (1, 5, 10, 20):
            lo, hi = post.intervalo(0.95, 600)
            print("    t=%2d  Beta(%2d,%2d)  media=%.3f  IC95%%=[%.3f, %.3f]   ML=%.3f"
                  % (t, post.a, post.b, post.media(), lo, hi, estimacion_ml(per[:t])))

    titulo("ESCENARIO 3b: pocos vs muchos datos -- HMM (Baum-Welch) según N")
    print("  %6s | %8s | %8s | %8s | %8s | %8s" % ("N", "err P(BM)", "err P(MB)", "err pM", "err muM", "acc suav"))
    for n in (100, 300, 1000, 3000):
        r = evaluar_hmm(PARAMS_BASE, n, 5, SEMILLA, verbose=False)
        c, m = r["canal"], r["modelo"]
        print("  %6d | %9.3f | %9.3f | %8.3f | %8.2f | %7.1f%%" % (
            n, abs(m.A[0][1] - c.p_bm), abs(m.A[1][0] - c.p_mb), abs(m.p[1] - c.perd[1]),
            abs(m.mu[1] - c.mu[1]), 100 * r["acc_suav"]))


def escenario_4():
    titulo("ESCENARIO 4: distintas inicializaciones de EM (convergencia y label switching)")
    N, R = 2000, 10
    print("  N = %d paquetes, %d inicializaciones aleatorias" % (N, R))
    r = evaluar_hmm(PARAMS_BASE, N, R, SEMILLA, verbose=False)
    print("  %4s | %12s | %6s | %s" % ("run", "loglik final", "iters", "estado 0 aprendido"))
    for i, c in enumerate(r["corridas"]):
        etiqueta = "MALO (etiquetas intercambiadas)" if c["intercambiado"] else "Bueno"
        marca = "  <-- mejor" if i == r["mejor"] else ""
        print("  %4d | %12.2f | %6d | %s%s" % (i, c["loglik"], len(c["hist"]), etiqueta, marca))
    lls = [c["loglik"] for c in r["corridas"]]
    print("  Mejor %.2f, peor %.2f (diferencia %.2f). Verdad: %.2f"
          % (max(lls), min(lls), max(lls) - min(lls), r["ll_verdad"]))
    n_sw = sum(c["intercambiado"] for c in r["corridas"])
    print("  Corridas con etiquetas intercambiadas: %d de %d" % (n_sw, R))
    print("  Tras entrenar se reordenan por latencia media. Si las medias difieren en menos de 1 ms,")
    print("  desempata la tasa de pérdida (menor pérdida = Bueno).")
    cols = {"run%d" % i: c["hist"] for i, c in enumerate(r["corridas"])}
    cols["verdad"] = [r["ll_verdad"]]
    guardar_csv("escenario4_loglik.csv", cols)
    # monotonía de la log-verosimilitud
    caida = min(min(c["hist"][i + 1] - c["hist"][i] for i in range(len(c["hist"]) - 1))
                for c in r["corridas"])
    print("  Con pseudoconteos (EM tipo MAP) la mayor caída entre iteraciones fue %.4f" % min(caida, 0.0))
    print("  Con pseudoconteos la verosimilitud de los datos solos no tiene que ser monótona.")
    rng2 = random.Random(SEMILLA + 5)
    peor = 0.0
    for _ in range(R):
        _, h = hmm.baum_welch(r["obs"], hmm.inicializar_aleatorio(rng2, r["obs"]), pseudo=0.0)
        peor = min(peor, min(h[i + 1] - h[i] for i in range(len(h) - 1)))
    print("  Con EM puro (sin pseudoconteos) la mayor caída fue %.4f -> la verosimilitud nunca baja: %s"
          % (peor, "SÍ" if peor >= -1e-9 else "NO"))


def latencias_de(canal, n):
    _, per, lat = canal.simular(n)
    return [x for x in lat if x is not None]


def escenario_5():
    titulo("ESCENARIO 5: número incorrecto de componentes en la mezcla (latencia)")
    canal = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA)
    datos = latencias_de(canal, 3000)
    print("  %d latencias observadas. Número verdadero de componentes: 2" % len(datos))
    print("  %3s | %12s | %10s | %s" % ("k", "loglik", "MDL(BIC)", "reinicios de componente / parámetros"))
    rng = random.Random(SEMILLA)
    mejor_k, mejor_mdl = None, float("inf")
    for k in (1, 2, 3, 4):
        mz, hist, rein = mg.entrenar_con_reinicios(datos, k, rng, reinicios=5)
        score = mg.mdl(mz, datos)
        if score < mejor_mdl:
            mejor_k, mejor_mdl = k, score
        pars = "; ".join("w=%.2f mu=%.1f sd=%.1f" % (mz.w[i], mz.mu[i], math.sqrt(mz.var[i])) for i in range(k))
        print("  %3d | %12.1f | %10.1f | rein=%d  %s" % (k, hist[-1], score, rein, pars))
    print("  Menor MDL -> k = %d  (el término de penalización evita elegir k más grande)" % mejor_k)


def escenario_6():
    titulo("ESCENARIO 6: inyección de anomalías en la latencia (train / calibración / test separados)")
    canal_ent = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA)
    train = latencias_de(canal_ent, 3000)
    canal_cal = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA + 50)
    cal = latencias_de(canal_cal, 2000)
    rng = random.Random(SEMILLA)
    mz, hist, rein = mg.entrenar_con_reinicios(train, 2, rng, reinicios=5)
    print("  Muestras: train=%d  calibración=%d" % (len(train), len(cal)))
    for i in range(2):
        print("  Componente %d: w=%.2f  mu=%.1f  sd=%.1f" % (i, mz.w[i], mz.mu[i], math.sqrt(mz.var[i])))
    print("  %10s | %9s | %9s | %9s | %8s | %s" % ("percentil", "umbral", "precisión", "recall", "FPR real", "falsos positivos"))
    canal_test = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA + 99)
    normales = latencias_de(canal_test, 2000)
    arng = random.Random(SEMILLA + 7)
    anomalas = [arng.uniform(150, 400) for _ in range(100)] + [arng.uniform(1, 4) for _ in range(20)]
    etiquetas = [0] * len(normales) + [1] * len(anomalas)
    datos = normales + anomalas
    for perc in (0.001, 0.005, 0.01, 0.02):
        umbral = mg.umbral_anomalia(mz, cal, perc)
        pred = mg.detectar(mz, datos, umbral)
        tp = sum(1 for p, e in zip(pred, etiquetas) if p and e)
        fp = sum(1 for p, e in zip(pred, etiquetas) if p and not e)
        fn = sum(1 for p, e in zip(pred, etiquetas) if not p and e)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        fpr = fp / len(normales) if normales else 0.0
        print("  %9.1f%% | %9.2f | %8.1f%% | %8.1f%% | %7.2f%% | %d de %d" % (
            100 * perc, umbral, 100 * prec, 100 * rec, 100 * fpr, fp, len(normales)))
    print("  Anomalías inyectadas: %d picos (150-400 ms) y %d valores casi nulos (1-4 ms)" % (100, 20))


def escenario_7():
    titulo("ESCENARIO 7: distribuciones gaussianas de latencia significativamente solapadas")
    print("  mu_b=30.0 (sd=15.0) vs mu_m=50.0 (sd=20.0)  |  N = 3000 paquetes, 5 reinicios")
    evaluar_hmm(con(mu_b=30.0, sd_b=15.0, mu_m=50.0, sd_m=20.0), 3000, 5, SEMILLA)


def _percentil_bajo(valores, percentil):
    ordenados = sorted(valores)
    return ordenados[int(percentil * len(ordenados))]


def _espaciados(indices, k, separacion):
    elegidos = []
    for i in indices:
        if all(abs(i - e) >= separacion for e in elegidos):
            elegidos.append(i)
        if len(elegidos) >= k:
            break
    return elegidos


def _recall_fijo(m, estado, indices, valores, umbral):
    if not indices:
        return 0.0
    aciertos = 0
    for t, x in zip(indices, valores):
        if hmm.log_pdf_estado(m, estado, x) < umbral:
            aciertos += 1
    return aciertos / len(indices)


def _recall_reinferido(m, obs, indices, valores, umbral, estados_limpios):
    """Mide recall y cuántas veces el suavizado cambia de estado al ver la anomalía."""
    if not indices:
        return 0.0, 0.0
    inj = list(obs)
    for t, x in zip(indices, valores):
        inj[t] = (0, x)
    nuevos = hmm.estados_suavizados(m, inj)
    aciertos = 0
    flips = 0
    for t, x in zip(indices, valores):
        if nuevos[t] != estados_limpios[t]:
            flips += 1
        if hmm.log_pdf_estado(m, nuevos[t], x) < umbral:
            aciertos += 1
    n = len(indices)
    return aciertos / n, flips / n


def escenario_8():
    titulo("ESCENARIO 8: anomalía condicional al estado inferido, frente a la mezcla marginal")
    print("  El detector marginal usa la mezcla de latencias. El condicional puntúa cada ACK")
    print("  con la gaussiana del estado que el suavizado ya asignó.")
    canal_ent = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA)
    _, per_tr, lat_tr = canal_ent.simular(3000)
    obs_tr = a_observaciones(per_tr, lat_tr)
    rng = random.Random(SEMILLA + 3)
    corridas, mejor = hmm.entrenar_con_reinicios(obs_tr, 5, rng)
    m = corridas[mejor]["modelo"]
    print("  HMM aprendido: mu=(%.1f, %.1f)  sd=(%.1f, %.1f)  p=(%.3f, %.3f)"
          % (m.mu[0], m.mu[1], m.sd[0], m.sd[1], m.p[0], m.p[1]))

    train_lat = [x for x in lat_tr if x is not None]
    cal_canal = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA + 50)
    cal_lat = latencias_de(cal_canal, 2000)
    _, per_c, lat_c = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA + 51).simular(2000)
    obs_c = a_observaciones(per_c, lat_c)
    est_c = hmm.estados_suavizados(m, obs_c)
    scores_c = [s for s in hmm.puntajes_latencia_condicional(m, obs_c, est_c) if s is not None]
    umbral_c = _percentil_bajo(scores_c, 0.005)
    mz, _, _ = mg.entrenar_con_reinicios(train_lat, 2, random.Random(SEMILLA), reinicios=5)
    umbral_m = mg.umbral_anomalia(mz, cal_lat, 0.005)

    _, per_t, lat_t = CanalGilbertElliott(**PARAMS_BASE, seed=SEMILLA + 99).simular(2500)
    obs_t = a_observaciones(per_t, lat_t)
    est_t = hmm.estados_suavizados(m, obs_t)
    scores_t = hmm.puntajes_latencia_condicional(m, obs_t, est_t)
    n_ack = sum(s is not None for s in scores_t)
    fp_c = sum(s is not None and s < umbral_c for s in scores_t)
    lats_t = [x for x in lat_t if x is not None]
    fp_m = sum(1 for x in lats_t if mz.log_densidad(x) < umbral_m)
    print("  Umbral condicional (percentil 0.5%% de calibración) = %.2f" % umbral_c)
    print("  Umbral marginal    (percentil 0.5%% de calibración) = %.2f" % umbral_m)
    print("  FPR en prueba limpia: condicional %.2f%% (%d/%d ACK) | marginal %.2f%% (%d/%d)"
          % (100 * fp_c / n_ack, fp_c, n_ack, 100 * fp_m / len(lats_t), fp_m, len(lats_t)))

    idx_b = _espaciados([t for t, (o, s) in enumerate(zip(obs_t, est_t)) if o[0] == 0 and s == 0], 40, 40)
    idx_m = _espaciados([t for t, (o, s) in enumerate(zip(obs_t, est_t)) if o[0] == 0 and s == 1], 40, 40)
    print("  Inyecciones espaciadas: %d sobre estado Bueno y %d sobre estado Malo" % (len(idx_b), len(idx_m)))
    arng = random.Random(SEMILLA + 11)
    casos = [
        ("extrema 150-400 ms, en Bueno", idx_b, 0, [arng.uniform(150, 400) for _ in idx_b]),
        ("leve 95-110 ms, en Bueno", idx_b, 0, [arng.uniform(95, 110) for _ in idx_b]),
        ("casi nula 1-4 ms, en Bueno", idx_b, 0, [arng.uniform(1, 4) for _ in idx_b]),
        ("latencia de Bueno 18-24 ms, en Malo", idx_m, 1, [arng.uniform(18, 24) for _ in idx_m]),
    ]
    print("  %-40s | %10s | %10s | %10s | %s" % (
        "caso", "marg. rec", "cond. fijo", "cond. reinf", "flip estado"))
    for nombre, indices, estado, valores in casos:
        rec_m = 0.0
        if valores:
            pred = mg.detectar(mz, valores, umbral_m)
            rec_m = sum(pred) / len(pred)
        rec_f = _recall_fijo(m, estado, indices, valores, umbral_c)
        rec_r, flip = _recall_reinferido(m, obs_t, indices, valores, umbral_c, est_t)
        print("  %-40s | %9.1f%% | %9.1f%% | %9.1f%% | %5.1f%%" % (
            nombre, 100 * rec_m, 100 * rec_f, 100 * rec_r, 100 * flip))
    print("  cond. fijo: el estado se infiere con la traza limpia y solo se puntúa la latencia nueva.")
    print("  cond. reinf: se vuelve a suavizar la traza ya con la latencia anómala.")


def escenario_9():
    titulo("ESCENARIO 9: canal de 3 estados aprendido con un HMM de 2 estados")
    print("  Verdad: Bueno N(20, 3²) p=0.01; Regular N(50, 10²) p=0.20; Malo N(90, 18²) p=0.55")
    print("  Transiciones pegajosas. El aprendiz no cambia: sigue teniendo K=2.")
    canal = canal_tres_base(seed=SEMILLA)
    pi = canal.distribucion_estacionaria()
    print("  Ocupación estacionaria: Bueno=%.3f  Regular=%.3f  Malo=%.3f  |  pérdida=%.3f"
          % (pi[0], pi[1], pi[2], canal.tasa_perdida_real()))
    est, per, lat = canal.simular(3000)
    obs = a_observaciones(per, lat)
    rng = random.Random(SEMILLA + 1)
    corridas, mejor = hmm.entrenar_con_reinicios(obs, 5, rng)
    m = corridas[mejor]["modelo"]
    ll = corridas[mejor]["loglik"]
    print("  Log-verosimilitud del HMM de 2 estados: %.1f" % ll)
    print("  Parámetros aprendidos (etiqueta por latencia media):")
    print("    Bueno: P(permanece)=%.3f  p=%.3f  mu=%.1f  sd=%.1f" % (m.A[0][0], m.p[0], m.mu[0], m.sd[0]))
    print("    Malo : P(permanece)=%.3f  p=%.3f  mu=%.1f  sd=%.1f" % (m.A[1][1], m.p[1], m.mu[1], m.sd[1]))
    print("    P(Bueno->Malo)=%.3f   P(Malo->Bueno)=%.3f" % (m.A[0][1], m.A[1][0]))
    suav = hmm.estados_suavizados(m, obs)
    print("  Tabla de contingencia (filas = estado verdadero, columnas = estado aprendido):")
    print("  %-10s | %8s | %8s | %s" % ("verdad", "pred B", "pred M", "n"))
    nombres = ("Bueno", "Regular", "Malo")
    for s in range(3):
        n0 = sum(1 for a, b in zip(est, suav) if a == s and b == 0)
        n1 = sum(1 for a, b in zip(est, suav) if a == s and b == 1)
        print("  %-10s | %8d | %8d | %d" % (nombres[s], n0, n1, n0 + n1))
    print("  Réplica en 5 semillas (N=3000, 3 reinicios): a qué estado aprendido cae Regular")
    print("  %8s | %10s | %10s | %s" % ("semilla", "Reg->B", "Reg->M", "mu aprendidas"))
    for i, sem in enumerate(SEMILLA + 17 * k for k in range(5)):
        c = canal_tres_base(seed=sem)
        e, p, l = c.simular(3000)
        o = a_observaciones(p, l)
        cor, idx = hmm.entrenar_con_reinicios(o, 3, random.Random(sem + 1))
        mod = cor[idx]["modelo"]
        pred = hmm.estados_suavizados(mod, o)
        n_reg = sum(1 for a in e if a == 1)
        a_b = sum(1 for a, b in zip(e, pred) if a == 1 and b == 0)
        print("  %8d | %9.1f%% | %9.1f%% | %.1f y %.1f" % (
            sem, 100 * a_b / n_reg if n_reg else 0.0, 100 * (n_reg - a_b) / n_reg if n_reg else 0.0,
            mod.mu[0], mod.mu[1]))


ESCENARIOS = {1: escenario_1, 2: escenario_2, 3: escenario_3,
              4: escenario_4, 5: escenario_5, 6: escenario_6, 7: escenario_7,
              8: escenario_8, 9: escenario_9}

if __name__ == "__main__":
    elegidos = [int(a) for a in sys.argv[1:]] or sorted(ESCENARIOS)
    for e in elegidos:
        ESCENARIOS[e]()
