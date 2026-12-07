"""Figuras del informe. No forma parte del sistema del capítulo 21."""
import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mplcache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

AZUL = "#1f4e79"
NARANJA = "#c45911"
VERDE = "#2e7d32"
GRIS = "#5c6b73"
ARENA = "#f4f7fb"
OUT = Path(__file__).resolve().parent / "figuras"


def _estilo():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "grid.linestyle": "--",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    })


def _guardar(fig, nombre):
    OUT.mkdir(parents=True, exist_ok=True)
    ruta = OUT / nombre
    fig.savefig(ruta, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def _caja(ax, x, y, w, h, texto, color=AZUL):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.08",
        linewidth=1.2, edgecolor=color, facecolor="white",
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=8.5,
            color="#1a1a1a", linespacing=1.25)


def figura_arquitectura():
    fig, ax = plt.subplots(figsize=(11.2, 6.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("Flujo del sistema de aprendizaje", loc="left", color=AZUL, pad=8)
    _caja(ax, 3.3, 6.7, 5.4, 0.9, "Simulador del enlace\nGilbert–Elliott (2 estados) o canal de 3 estados", GRIS)
    _caja(ax, 3.3, 5.2, 5.4, 0.9, "Observación en cada paquete\nACK / pérdida  y  latencia solo si hubo ACK", AZUL)
    _caja(ax, 0.3, 3.15, 3.5, 1.15, "Tasa de pérdida\nML  y  Beta–Bernoulli\nintervalo creíble", NARANJA)
    _caja(ax, 4.25, 3.15, 3.5, 1.15, "Canal oculto\nBaum–Welch y\nForward–Backward", AZUL)
    _caja(ax, 8.2, 3.15, 3.5, 1.15, "Latencia\nmezcla de gaussianas\nMDL y anomalía marginal", VERDE)
    _caja(ax, 0.3, 1.35, 3.5, 1.0, "θ y su incertidumbre\ncuando hay pocos datos", NARANJA)
    _caja(ax, 4.25, 1.35, 3.5, 1.0, "A, p, μ, σ\ny estado en cada t", AZUL)
    _caja(ax, 8.2, 1.35, 3.5, 1.0, "k, densidad\ny latencias anómalas", VERDE)
    _caja(ax, 2.4, 0.15, 7.2, 0.8, "Comparación con los parámetros verdaderos de la simulación", GRIS)
    for x in (2.05, 6.0, 9.95):
        ax.annotate("", xy=(x, 4.3), xytext=(6.0, 5.2),
                    arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.1))
        ax.annotate("", xy=(x, 2.35), xytext=(x, 3.15),
                    arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.1))
    ax.annotate("", xy=(6.0, 6.12), xytext=(6.0, 6.68),
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.1))
    ax.annotate("", xy=(6.0, 0.95), xytext=(2.05, 1.35),
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.0))
    ax.annotate("", xy=(6.0, 0.95), xytext=(6.0, 1.35),
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.0))
    ax.annotate("", xy=(6.0, 0.95), xytext=(9.95, 1.35),
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.0))
    return _guardar(fig, "01_arquitectura.png")


def figura_baum_welch():
    fig, ax = plt.subplots(figsize=(8.6, 9.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12.2)
    ax.axis("off")
    ax.set_title("Baum–Welch con varios reinicios", loc="left", color=AZUL, pad=8)
    # (y, texto). Las cajas dejan un pasillo a la izquierda para volver al paso 2
    # y otro a la derecha para saltar al paso 6 cuando ya convergió.
    pasos = [
        (10.85, "1. Inicializar al azar transición, pérdida y gaussianas"),
        (9.35, "2. Forward–Backward escalado\nα, β y log-verosimilitud"),
        (7.85, "3. ¿El cambio de log-verosimilitud\nya es menor que la tolerancia?"),
        (6.05, "4. Paso E: conteos esperados γ y ξ"),
        (4.55, "5. Paso M: reestimar A, p, μ y σ\ncon pseudoconteos y piso de varianza"),
        (2.55, "6. Entre los reinicios, conservar\nla mayor log-verosimilitud"),
        (1.05, "7. Ordenar etiquetas por latencia media\n(desempate por pérdida si |Δμ| < 1 ms)"),
    ]
    x0, w, h = 1.7, 6.6, 1.05
    for y, texto in pasos:
        _caja(ax, x0, y, w, h, texto, AZUL)
    cx = x0 + w / 2
    for y_arriba, y_abajo in ((10.85, 9.35), (9.35, 7.85), (7.85, 6.05), (6.05, 4.55), (2.55, 1.05)):
        ax.annotate("", xy=(cx, y_abajo + h + 0.02), xytext=(cx, y_arriba - 0.02),
                    arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.15))
    ax.text(cx + 0.15, (7.85 + 6.05 + h) / 2, "no", color=NARANJA, fontsize=9, va="center")
    # sí: del paso 3 al paso 6, por la derecha, sin atravesar los pasos E y M
    y3 = 7.85 + h / 2
    y6 = 2.55 + h / 2
    ax.annotate("", xy=(x0 + w + 0.15, y6), xytext=(x0 + w + 0.15, y3),
                arrowprops=dict(arrowstyle="->", color=VERDE, lw=1.2,
                                connectionstyle="arc3,rad=0"))
    ax.plot([x0 + w, x0 + w + 0.15], [y3, y3], color=VERDE, lw=1.2)
    ax.plot([x0 + w + 0.15, x0 + w], [y6, y6], color=VERDE, lw=1.2)
    ax.text(x0 + w + 0.28, (y3 + y6) / 2, "sí", color=VERDE, fontsize=9, va="center")
    # volver del paso 5 al paso 2 por la izquierda
    y5 = 4.55 + h / 2
    y2 = 9.35 + h / 2
    ax.plot([x0, 0.45], [y5, y5], color=NARANJA, lw=1.2)
    ax.annotate("", xy=(x0, y2), xytext=(0.45, y2),
                arrowprops=dict(arrowstyle="->", color=NARANJA, lw=1.2))
    ax.plot([0.45, 0.45], [y5, y2], color=NARANJA, lw=1.2)
    ax.text(0.08, (y5 + y2) / 2, "repetir", color=NARANJA, fontsize=8, rotation=90, va="center")
    return _guardar(fig, "02_baum_welch.png")


def figura_ml_beta():
    n = [5, 10, 20, 50, 200]
    ml = [0.0605, 0.0595, 0.0421, 0.0262, 0.0132]
    b11 = [0.1303, 0.0850, 0.0447, 0.0241, 0.0134]
    b19 = [0.0103, 0.0164, 0.0205, 0.0182, 0.0118]
    fig, ax = plt.subplots(figsize=(7.6, 4.5))
    ax.plot(n, ml, "o-", color=NARANJA, lw=2, label="Máxima verosimilitud")
    ax.plot(n, b11, "s-", color=AZUL, lw=2, label="Beta(1, 1), Laplace")
    ax.plot(n, b19, "D-", color=VERDE, lw=2, label="Beta(1, 19), prior ~5 %")
    ax.set_xscale("log")
    ax.set_xticks(n)
    ax.set_xticklabels([str(v) for v in n])
    ax.set_xlabel("Paquetes observados, N")
    ax.set_ylabel("Error absoluto medio")
    ax.set_title("Tasa de pérdida: ML frente a dos posteriores Beta")
    ax.legend(frameon=False)
    return _guardar(fig, "03_ml_beta.png")


def figura_error_n():
    n = [100, 300, 1000, 3000]
    pmb = [0.109, 0.044, 0.031, 0.017]
    mu = [6.00, 2.85, 1.68, 0.99]
    fig, ax1 = plt.subplots(figsize=(7.6, 4.5))
    ax2 = ax1.twinx()
    ax2.grid(False)
    l1 = ax1.plot(n, pmb, "o-", color=AZUL, lw=2, label="Error de P(M→B)")
    l2 = ax2.plot(n, mu, "s-", color=NARANJA, lw=2, label="Error de μ del estado Malo (ms)")
    ax1.set_xscale("log")
    ax1.set_xticks(n)
    ax1.set_xticklabels([str(v) for v in n])
    ax1.set_xlabel("Paquetes, N")
    ax1.set_ylabel("Error absoluto de P(M→B)", color=AZUL)
    ax2.set_ylabel("Error absoluto de μ_Malo (ms)", color=NARANJA)
    ax1.set_title("El HMM necesita más datos para los parámetros que para el estado")
    lineas = l1 + l2
    ax1.legend(lineas, [ln.get_label() for ln in lineas], frameon=False, loc="upper right")
    return _guardar(fig, "04_error_hmm_n.png")


def figura_loglik():
    ruta = ROOT / "resultados" / "escenario4_loglik.csv"
    with ruta.open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    verdad = float(filas[0]["verdad"])
    for i in range(10):
        clave = "run%d" % i
        ys = [float(fila[clave]) for fila in filas if fila[clave]]
        ax.plot(range(len(ys)), ys, lw=1.3, alpha=0.9, label="Reinicio %d" % i)
    ax.axhline(verdad, color="black", ls="--", lw=1.2, label="Parámetros verdaderos")
    ax.set_xlabel("Iteración de EM")
    ax.set_ylabel("Log-verosimilitud")
    ax.set_title("Diez inicializaciones llegan al mismo óptimo")
    ax.legend(frameon=False, ncol=2, fontsize=7.5, loc="upper left")
    return _guardar(fig, "05_loglik.png")


def figura_mdl():
    k = [1, 2, 3, 4]
    mdl = [23736.4, 16359.7, 16383.0, 16400.5]
    colores = [GRIS, VERDE, AZUL, AZUL]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    barras = ax.bar([str(v) for v in k], mdl, color=colores, width=0.62)
    ax.bar_label(barras, fmt="%.0f", padding=3, fontsize=8)
    ax.set_ylim(15000, 25500)
    ax.set_xlabel("Número de componentes, k")
    ax.set_ylabel("MDL / BIC  (menor es mejor)")
    ax.set_title("La penalización elige k = 2 aunque k = 4 ajusta un poco más")
    return _guardar(fig, "06_mdl.png")


def figura_anomalia_marginal():
    etiquetas = ["Extremas\n150–400 ms", "Moderadas\n110–150 ms", "Leves\n95–110 ms", "Casi nulas\n1–4 ms"]
    recall = [1.00, 0.74, 0.00, 1.00]
    prec = [0.92, 0.90, 0.00, 0.92]
    import numpy as np
    x = np.arange(len(etiquetas))
    fig, ax = plt.subplots(figsize=(7.8, 4.5))
    ax.bar(x - 0.18, recall, 0.36, color=AZUL, label="Recall")
    ax.bar(x + 0.18, prec, 0.36, color=NARANJA, label="Precisión")
    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Proporción")
    ax.set_title("Mezcla marginal: las anomalías leves quedan dentro del estado Malo")
    ax.legend(frameon=False)
    return _guardar(fig, "07_anomalia_marginal.png")


def figura_condicional():
    import numpy as np
    etiquetas = ["150–400 ms\nen Bueno", "95–110 ms\nen Bueno", "1–4 ms\nen Bueno", "18–24 ms\nen Malo"]
    marg = [100, 0, 100, 0]
    fijo = [100, 100, 100, 100]
    reinf = [100, 0, 100, 0]
    x = np.arange(len(etiquetas))
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.bar(x - 0.26, marg, 0.26, color=GRIS, label="Mezcla marginal")
    ax.bar(x, fijo, 0.26, color=VERDE, label="Condicional, estado fijo")
    ax.bar(x + 0.26, reinf, 0.26, color=NARANJA, label="Condicional, estado re-inferido")
    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0, 125)
    ax.set_ylabel("Recall (%)")
    ax.set_title("La anomalía se ve si el estado no se vuelve a estimar con ella")
    ax.legend(frameon=False, fontsize=8)
    return _guardar(fig, "08_condicional.png")


def figura_tres_estados():
    import numpy as np
    mat = np.array([[1888, 5], [1, 580], [0, 526]], dtype=float)
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.grid(False)
    im = ax.imshow(mat, cmap="Blues")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Aprendido\nBueno", "Aprendido\nMalo"])
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["Verdadero Bueno", "Verdadero Regular", "Verdadero Malo"])
    for i in range(3):
        for j in range(2):
            ax.text(j, i, str(int(mat[i, j])), ha="center", va="center", color="black", fontsize=12)
    ax.set_title("Un HMM de dos estados fusiona Regular y Malo")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    return _guardar(fig, "09_tres_estados.png")


def figura_f1():
    import numpy as np
    etiquetas = ["Casi bueno", "Base", "Ráfagas largas"]
    suav = [0.997, 0.994, 0.999]
    filt = [0.994, 0.991, 0.993]
    may = [0.978, 0.803, 0.641]
    f1 = [0.922, 0.983, 0.998]
    x = np.arange(len(etiquetas))
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    w = 0.18
    ax.bar(x - 1.5 * w, suav, w, color=AZUL, label="Suavizado")
    ax.bar(x - 0.5 * w, filt, w, color="#5b8fb8", label="Filtrado")
    ax.bar(x + 0.5 * w, may, w, color=GRIS, label="Siempre la clase mayoritaria")
    ax.bar(x + 1.5 * w, f1, w, color=NARANJA, label="F1 del estado Malo")
    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0.55, 1.05)
    ax.set_ylabel("Proporción")
    ax.set_title("La exactitud global esconde el costo de acertar el estado raro")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    return _guardar(fig, "10_f1_mayoritario.png")


def generar():
    _estilo()
    return [
        figura_arquitectura(),
        figura_baum_welch(),
        figura_ml_beta(),
        figura_error_n(),
        figura_loglik(),
        figura_mdl(),
        figura_anomalia_marginal(),
        figura_condicional(),
        figura_tres_estados(),
        figura_f1(),
    ]


if __name__ == "__main__":
    for ruta in generar():
        print(ruta)
