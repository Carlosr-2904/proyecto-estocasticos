"""Arma el informe .docx a partir del código y de las figuras."""
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mplcache"))

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from figuras import generar

ROOT = Path(__file__).resolve().parent.parent
FIG = Path(__file__).resolve().parent / "figuras"
SALIDA = ROOT / "Documentacion_Final_Canal_Dron_Estacion.docx"
AZUL = RGBColor(0x1F, 0x4E, 0x79)
TINTA = RGBColor(0x1A, 0x1A, 0x1A)


def _rfonts(run, nombre):
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), nombre)
    rfonts.set(qn("w:hAnsi"), nombre)
    rfonts.set(qn("w:cs"), nombre)


def fuente(run, nombre, tam, bold=False, italic=False, color=None):
    run.bold = bold
    run.italic = italic
    run.font.name = nombre
    run.font.size = Pt(tam)
    if color is not None:
        run.font.color.rgb = color
    _rfonts(run, nombre)


def sombra(cell, hex_color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    tcpr.append(shd)


def estilo(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = TINTA
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.line_spacing = 1.08
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(atributo), "Calibri")
    for nivel, tam in ((1, 16), (2, 13), (3, 12)):
        st = doc.styles["Heading %d" % nivel]
        st.font.name = "Calibri"
        st.font.size = Pt(tam)
        st.font.bold = True
        st.font.color.rgb = AZUL
        st.paragraph_format.space_before = Pt(14)
        st.paragraph_format.space_after = Pt(6)


def p(doc, texto, bold=False, italic=False, centro=False, despues=8, tam=11):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(despues)
    par.paragraph_format.space_before = Pt(0)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = par.add_run(texto)
    fuente(run, "Calibri", tam, bold=bold, italic=italic, color=TINTA)
    return par


def vineta(doc, texto):
    par = doc.add_paragraph(style="List Bullet")
    par.clear()
    par.paragraph_format.space_after = Pt(3)
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = par.add_run(texto)
    fuente(run, "Calibri", 11, color=TINTA)
    return par


def titulo(doc, texto, nivel=1):
    h = doc.add_heading(texto, level=nivel)
    for run in h.runs:
        fuente(run, "Calibri", {1: 16, 2: 13, 3: 12}[nivel], bold=True, color=AZUL)
    return h


def tabla(doc, headers, filas):
    t = doc.add_table(rows=1 + len(filas), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.paragraphs[0].clear()
        run = cell.paragraphs[0].add_run(h)
        fuente(run, "Calibri", 9, bold=True, color=RGBColor(255, 255, 255))
        sombra(cell, "1F4E79")
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            cell = t.rows[i + 1].cells[j]
            cell.paragraphs[0].clear()
            run = cell.paragraphs[0].add_run(val)
            fuente(run, "Calibri", 9, color=TINTA)
            if i % 2 == 1:
                sombra(cell, "F4F7FB")
    trpr = t.rows[0]._tr.get_or_add_trPr()
    marca = OxmlElement("w:tblHeader")
    trpr.append(marca)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def figura(doc, nombre, pie):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(8)
    par.paragraph_format.space_after = Pt(2)
    run = par.add_run()
    run.add_picture(str(FIG / nombre), width=Cm(16.2))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    r = cap.add_run(pie)
    fuente(r, "Calibri", 10, italic=True, color=RGBColor(0x44, 0x55, 0x60))


def codigo(doc, relativo, explicacion):
    titulo(doc, relativo, 3)
    p(doc, explicacion)
    ruta = ROOT / relativo
    estilo_codigo = doc.styles["No Spacing"]
    for linea in ruta.read_text(encoding="utf-8").replace("\t", "    ").splitlines():
        par = doc.add_paragraph(style=estilo_codigo)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        run = par.add_run(linea if linea else " ")
        fuente(run, "Consolas", 8, color=TINTA)


def pie_de_pagina(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    par = footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = par.add_run("Aprendizaje probabilístico del canal dron–estación  ·  página ")
    fuente(r1, "Calibri", 9, color=RGBColor(0x55, 0x55, 0x55))
    run = par.add_run()
    fuente(run, "Calibri", 9, color=RGBColor(0x55, 0x55, 0x55))
    ini = OxmlElement("w:fldChar")
    ini.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    run._r.append(ini)
    run._r.append(instr)
    run._r.append(fin)


def portada(doc):
    p(doc, "Universidad Nacional de Colombia", bold=True, centro=True, tam=14, despues=2)
    p(doc, "Modelos Estocásticos y Simulación en Computación y Comunicaciones", centro=True, despues=2)
    p(doc, "Docente: Jorge Eduardo Ortiz Triviño", centro=True, despues=14)
    p(doc, "Aprendizaje probabilístico de un canal inalámbrico dron–estación con pérdidas en ráfagas", bold=True, centro=True, tam=18, despues=8)
    p(doc, "Estimación bayesiana, modelos ocultos de Markov (Baum–Welch) y mezclas de gaussianas, implementados desde cero", centro=True, italic=True, despues=12)
    p(doc, "Capítulo 21, Artificial Intelligence: A Modern Approach, 4.ª edición", centro=True, despues=14)
    p(doc, "Entorno: Python 3.8 o superior, únicamente con math, random, os y sys", centro=True, despues=2)
    p(doc, "Repositorio: https://github.com/Carlosr-2904/proyecto-estocasticos", centro=True, despues=2)
    p(doc, "Bogotá, D. C., diciembre de 2026", centro=True, despues=16)
    p(doc, "Este archivo está preparado para Google Docs. En Drive: Nuevo → Subir archivo, y abrirlo con Documentos de Google. Los títulos permiten insertar después un sumario con Insertar → Sumario.")
    titulo(doc, "Resumen", 1)
    p(doc, "Se diseña, se implementa desde cero y se evalúa un sistema de aprendizaje probabilístico para un enlace entre un dron y una estación terrestre. El transmisor solo observa, paquete a paquete, si llegó el ACK o si venció el temporizador, y la latencia de ida y vuelta cuando el paquete llegó. Con esa evidencia aprende la tasa de pérdida y su incertidumbre, los parámetros ocultos del canal, el estado en cada instante y las latencias que no encajan con lo aprendido.")
    p(doc, "El núcleo sigue el capítulo 21 de Russell y Norvig. Con pocos paquetes se compara la máxima verosimilitud con un posterior Beta–Bernoulli. El canal se representa como un modelo oculto de Markov de dos estados, entrenado con Baum–Welch y leído con el suavizado Forward–Backward. Las latencias confirmadas se modelan con una mezcla de gaussianas, el número de componentes se elige con MDL y las anomalías se marcan por log-densidad baja. Todo el cálculo usa la biblioteca estándar de Python.")
    p(doc, "La exactitud global del estado supera 0,99 cuando las latencias de los dos estados están separadas, pero esa cifra se lee junto con el clasificador que siempre predice el estado más frecuente y con el F1 del estado Malo. En el canal casi bueno, acertar siempre Bueno ya llega a 0,978; el F1 del estado Malo queda en 0,922 ± 0,038. Cuando las gaussianas se solapan, la exactitud suavizada baja a 0,951 y el F1 del estado Malo a 0,868. Un canal verdadero de tres estados, aprendido con el modelo de dos, recupera el estado Bueno y fusiona Regular con Malo en una sola gaussiana ancha. El detector que mira la latencia dentro del estado inferido descubre anomalías que la mezcla marginal deja pasar, siempre que esa latencia no se use otra vez para cambiar el estado.")


def problema(doc):
    titulo(doc, "1. Descripción y justificación del problema", 1)
    titulo(doc, "1.1. Contexto", 2)
    p(doc, "Un dron envía telemetría y video a una estación terrestre. Por cada paquete el transmisor registra un ACK o un timeout, y mide la latencia solo si el paquete llegó. La calidad del enlace cambia por obstáculos, interferencia, orientación de la antena y distancia. Esos factores no se miden. El canal permanece un rato en un régimen favorable y luego pasa a uno degradado, de modo que las pérdidas llegan en ráfagas.")
    p(doc, "El control querría bajar la resolución, subir la redundancia FEC o cambiar de canal. No conoce los parámetros del enlace ni el estado en el que está. Solo tiene una secuencia ruidosa, a veces muy corta.")
    titulo(doc, "1.2. Qué debe hacer el sistema", 2)
    p(doc, "A partir únicamente de ACK, pérdida y latencia, el sistema tiene que:")
    for item in (
        "Estimar la tasa de pérdida y decir cuánta incertidumbre queda cuando hay pocos datos.",
        "Aprender la matriz de transición, las probabilidades de pérdida y la media y la desviación de la latencia en cada estado.",
        "Inferir el estado del canal en cada instante, usando toda la secuencia y no solo el pasado.",
        "Modelar la latencia y marcar mediciones anómalas respecto de lo aprendido.",
        "Mostrar qué pasa con distintas inicializaciones, con etiquetas intercambiadas, con un número incorrecto de componentes y con un canal de tres estados visto por un modelo de dos.",
    ):
        vineta(doc, item)
    titulo(doc, "1.3. Modelo generador", 2)
    p(doc, "La verdad de referencia es un canal de Gilbert–Elliott. El estado oculto St pertenece a {Bueno, Malo} y evoluciona con una cadena de Markov homogénea. Dado el estado, cada paquete se pierde con probabilidad pB o pM, con pM mayor que pB. Si llega, la latencia se extrae de una normal del estado y se censura en 1 ms: todo valor por debajo de 1 ms se acumula en ese punto. Eso es una normal censurada, con una masa puntual en 1 ms. Una normal truncada habría descartado esos valores y habría renormalizado la densidad; el simulador no hace eso.")
    p(doc, "La observación es Ot = (pérdida, latencia). La latencia solo existe cuando no hubo pérdida. En el escenario base, P(Bueno→Malo) = 0,05, P(Malo→Bueno) = 0,20, pB = 0,01, pM = 0,50, la latencia en Bueno es N(20, 3²) ms y en Malo es N(80, 20²) ms. La normal se genera con la transformada de Box–Muller a partir de uniformes, sin usar el generador gaussiano de la biblioteca.")
    p(doc, "Para el desajuste de estructura se usa, aparte, un generador de tres estados: Bueno N(20, 3²) con pérdida 0,01, Regular N(50, 10²) con pérdida 0,20 y Malo N(90, 18²) con pérdida 0,55. El aprendiz no se entera de ese tercer estado: sigue siendo un HMM de dos.")
    titulo(doc, "1.4. Objetivos y técnicas del capítulo 21", 2)
    tabla(doc,
          ["#", "Objetivo", "Técnica"],
          [
              ["1", "Tasa de pérdida con pocos datos", "Máxima verosimilitud, prior Beta(a, b), conteos virtuales, suavizado de Laplace"],
              ["2", "Aprender A, pB, pM, μ y σ", "EM para HMM (Baum–Welch) y conteos esperados"],
              ["3", "Estado en cada instante", "Forward–Backward con suavizado, comparado con el filtrado"],
              ["4", "Latencia y anomalías", "Mezcla de gaussianas con EM, MDL y log-densidad. También la gaussiana del estado inferido"],
              ["5", "Robustez", "Varias inicializaciones, label switching, k incorrecto, canal de 3 estados aprendido con K = 2"],
          ])
    titulo(doc, "1.5. Requisito del 50 % y alcance", 2)
    p(doc, "El cálculo del capítulo está en estimacion_perdida.py, hmm.py y mezcla_gaussiana.py: máxima verosimilitud, Beta–Bernoulli, Forward–Backward, Baum–Welch, mezcla de gaussianas, MDL y los dos detectores de anomalías. canal.py solo simula. main.py y experimentos.py solo orquestan, miden y escriben. El generador de tres estados también es soporte: sirve para fabricar una verdad que el HMM de dos estados no puede representar. La parte algorítmica del capítulo es más de la mitad de la solución.")
    p(doc, "Se asume un canal de dos estados con transiciones que no cambian en el tiempo, pérdidas independientes dado el estado y latencia gaussiana observable solo en los ACK. Los datos son simulados. No hay capa MAC, ni retransmisiones, ni una traza de un enlace real. El escenario 9 relaja a propósito la primera suposición del lado del generador, para ver el error que comete el aprendiz cuando el mundo tiene un estado de más.")


def teoria(doc):
    titulo(doc, "2. Marco teórico", 1)
    titulo(doc, "2.1. Máxima verosimilitud, MAP y MDL", 2)
    p(doc, "Aprender, en el capítulo 21, es inferir una hipótesis a partir de datos inciertos. El aprendizaje bayesiano completo pondera todas las hipótesis con su posterior. Cuando ese promedio es intratable se usan dos atajos. El máximo a posteriori elige la hipótesis que maximiza la verosimilitud por el prior; en bits, eso es la longitud de descripción de los datos más la longitud de la hipótesis, que es la idea del principio de longitud mínima de descripción. La máxima verosimilitud supone un prior uniforme. Con mucha muestra se acerca al resultado bayesiano. Con poca muestra puede asignar probabilidad cero a un suceso que todavía no apareció.")
    titulo(doc, "2.2. Beta–Bernoulli", 2)
    p(doc, "Si se observan N paquetes independientes con c pérdidas, la máxima verosimilitud de la tasa es c/N. Si c = 0, concluye que la tasa es cero. El enfoque bayesiano trata la tasa como una variable con prior Beta(a, b). Beta es conjugada de Bernoulli: después de c pérdidas y N − c aciertos el posterior es Beta(a + c, b + N − c). Los hiperparámetros a y b son conteos virtuales. Beta(1, 1) es la uniforme y equivale al suavizado de Laplace. La media del posterior es a/(a+b) y la varianza tiene forma cerrada. El intervalo creíble se obtiene integrando la densidad en escala logarítmica con la regla del punto medio e interpolando dentro del subintervalo donde la masa acumulada cruza cada cola. Así no hace falta la función gamma.")
    p(doc, "Las ráfagas violan la independencia que justifica el intervalo. Por eso la cobertura empírica puede quedar por debajo del 95 % nominal aunque la integral numérica sea fiel. El experimento lo mide, en lugar de dar por buena la cobertura teórica.")
    titulo(doc, "2.3. EM, HMM y Baum–Welch", 2)
    p(doc, "Cuando el estado no se observa, no se pueden contar las transiciones directamente. EM alterna un paso E, que calcula el posterior de las variables ocultas y los conteos esperados, con un paso M, que reestima los parámetros como si esos conteos fueran datos. En máxima verosimilitud pura la log-verosimilitud no disminuye y el algoritmo llega a un máximo local, sin tasa de aprendizaje.")
    p(doc, "En este HMM la emisión es mixta. Si el paquete se perdió, bs(Ot) = ps. Si hubo ACK con latencia x, bs(Ot) = (1 − ps) · N(x; μs, σs²). El paso E es el Forward–Backward escalado: en cada instante se divide por ct = Σs αt(s), y la log-verosimilitud es la suma de ln ct. De ahí salen γt(s) = P(St = s | O1:T) y ξt(i, j) = P(St = i, St+1 = j | O1:T). El filtrado solo usa el pasado. El suavizado usa también el futuro, y es el que alimenta el aprendizaje de las transiciones. El paso M reestima π, A, p, μ y σ. Con pseudoconteos de Laplace el criterio deja de ser la verosimilitud pura de los datos, así que una bajada pequeña entre iteraciones no contradice la teoría del EM.")
    titulo(doc, "2.4. Mezcla de gaussianas, MDL y anomalías", 2)
    p(doc, "Sin mirar el tiempo, la latencia es una mezcla Σi wi N(x; μi, σi²). El paso E calcula la responsabilidad de cada componente y el paso M actualiza media, varianza y peso. Subir el número de componentes no empeora la verosimilitud de entrenamiento, así que el orden se elige minimizando MDL(k) = −2 ln L + (3k − 1) ln N. El término 3k − 1 cuenta los parámetros libres de una mezcla univariada.")
    p(doc, "Una latencia nueva es anómala si su log-densidad cae por debajo de un percentil bajo de datos normales de calibración. Hay dos maneras de calcular esa densidad. La mezcla marginal ignora el instante y el estado. La densidad condicional usa la gaussiana del estado que el suavizado ya asignó. La segunda puede marcar 100 ms durante una racha Buena, o 20 ms durante una racha Mala. La primera no, porque cada uno de esos valores es normal para el otro estado.")
    titulo(doc, "2.5. Máximos locales, etiquetas y colapso", 2)
    p(doc, "EM puede caer en un máximo local. Se lanzan varias inicializaciones y se conserva la de mayor log-verosimilitud. Como los estados no se observan, intercambiar las etiquetas 0 y 1 deja la misma ley de las observaciones: es el label switching. Al terminar se ordenan por latencia media, de menor a mayor. Si las dos medias difieren en menos de 1 ms, ordenar por latencia puede voltearlas por ruido; en ese caso desempata la tasa de pérdida y la menor queda como Bueno. Un cruce grande no se corrige, porque en este proyecto Bueno significa menor latencia.")
    p(doc, "Una gaussiana puede encogerse sobre un solo dato y llevar la verosimilitud a infinito, o dos componentes pueden fundirse cuando k es mayor que el número real de grupos. El HMM impone un piso de varianza de 0,25 ms². La mezcla usa un piso proporcional a la varianza global y reinicia una componente cuyo conteo efectivo baja de 2.")


def diseno(doc):
    titulo(doc, "3. Diseño", 1)
    titulo(doc, "3.1. Módulos", 2)
    tabla(doc,
          ["Archivo", "Papel", "Contenido"],
          [
              ["estimacion_perdida.py", "Capítulo 21", "c/N, posterior Beta, intervalo creíble numérico"],
              ["hmm.py", "Capítulo 21", "Forward–Backward, Baum–Welch, suavizado, filtrado, log-densidad por estado"],
              ["mezcla_gaussiana.py", "Capítulo 21", "EM, reinicio anti-colapso, MDL, detector marginal"],
              ["canal.py", "Soporte", "Gilbert–Elliott con Box–Muller y, aparte, el canal de tres estados"],
              ["main.py", "Soporte", "Escenarios 1 a 9, métricas y CSV"],
              ["experimentos.py", "Soporte", "Réplicas A–F, media y desviación"],
              ["tests/", "Soporte", "11 suites, 28 pruebas de los algoritmos"],
          ])
    p(doc, "La restricción de la entrega se cumple dentro de esos módulos: no importan numpy, scipy ni scikit-learn. Las figuras de este informe se dibujaron aparte, fuera del programa que se entrega, para no romper esa restricción.")
    titulo(doc, "3.2. Flujo", 2)
    p(doc, "Una semilla fija el simulador. La misma secuencia de observaciones entra a los tres aprendizajes. La evaluación compara después con la verdad. Durante el entrenamiento la verdad no entra: evaluar_hmm pasa a Baum–Welch solo las observaciones.")
    figura(doc, "01_arquitectura.png", "Figura 1. Las observaciones alimentan la tasa de pérdida, el HMM y la mezcla. La verdad simulada solo se usa al medir.")
    figura(doc, "02_baum_welch.png", "Figura 2. Cada reinicio itera Forward–Backward, conteos esperados y reestimación hasta que la log-verosimilitud se estabiliza. Luego se elige el mejor reinicio y se ordenan las etiquetas.")
    titulo(doc, "3.3. Decisiones numéricas", 2)
    for item in (
        "Escalado de α y β. Con miles de paquetes el producto de probabilidades se hace cero en doble precisión. Dividir por ct mantiene el cálculo y da ln L = Σ ln ct.",
        "log-sum-exp en la mezcla. Las responsabilidades se calculan restando el máximo exponente antes de pasar al exponencial.",
        "Pseudoconteos iguales a 1. Evitan transiciones o tasas de pérdida nulas. Con pseudo = 0 se recupera el EM puro y se comprueba que la verosimilitud no baja.",
        "Piso de varianza. 0,25 ms² en el HMM y max(10⁻³ veces la varianza global, 10⁻⁶) en la mezcla.",
        "Normal censurada en el simulador y normal ordinaria en la emisión del HMM. Con las medias del escenario base, la masa por debajo de 1 ms es despreciable. El aprendiz no modela esa masa puntual.",
        "Umbral de anomalía calibrado en una secuencia distinta de la de entrenamiento y de la de prueba.",
        "Alineación de etiquetas después de entrenar, para no sesgar el EM. El desempate por tasa de pérdida solo actúa si las medias quedan a menos de 1 ms.",
    ):
        vineta(doc, item)
    titulo(doc, "3.4. Escenarios", 2)
    tabla(doc,
          ["Escenario", "Qué se varía"],
          [
              ["1", "Canal casi bueno: P(B→M) = 0,01 y P(M→B) = 0,50"],
              ["2", "Ráfagas largas: P(B→M) = 0,03 y P(M→B) = 0,05"],
              ["3", "Pocos y muchos datos, en la tasa de pérdida y en el HMM"],
              ["4", "Diez inicializaciones, label switching y monotonía"],
              ["5", "Mezcla con k = 1, 2, 3 y 4"],
              ["6", "Anomalías extremas y casi nulas, con train, calibración y prueba separados"],
              ["7", "Latencias solapadas: N(30, 15²) y N(50, 20²)"],
              ["8", "Anomalía condicional al estado, frente a la mezcla"],
              ["9", "Tres estados verdaderos, aprendidos con K = 2"],
          ])
    p(doc, "Los experimentos A–F repiten los escenarios 1 a 6 en 20 semillas (10 en D y en E) y reportan media y desviación. La semilla base de una corrida individual es 2024.")


def resultados(doc):
    titulo(doc, "4. Resultados", 1)
    p(doc, "Las tablas de los experimentos A–F salen de resultados/exp_AF.txt, exp_BC.txt, exp_D.txt y exp_E.txt. Los escenarios individuales salen de resultados/main_escenarios.txt. Los escenarios 8 y 9 salen de resultados/escenarios_8_9.txt. Todas son corridas del código actual, con semilla reproducible.")

    titulo(doc, "4.1. Tres regímenes de canal", 2)
    p(doc, "Baum–Welch se entrena con N = 3000 y 5 reinicios, en 20 semillas, sobre el canal casi bueno, el canal base y el de ráfagas largas. La racha media del estado Malo es de 2, 5 y 20 paquetes.")
    tabla(doc,
          ["Métrica", "Casi bueno", "Base", "Ráfagas largas"],
          [
              ["Error |P(B→M)|", "0,002 ± 0,002", "0,003 ± 0,002", "0,002 ± 0,001"],
              ["Error |P(M→B)|", "0,048 ± 0,037", "0,017 ± 0,014", "0,008 ± 0,005"],
              ["Error |p Malo|", "0,065 ± 0,046", "0,017 ± 0,012", "0,013 ± 0,010"],
              ["Error |μ Malo| (ms)", "3,074 ± 2,102", "0,991 ± 0,728", "0,631 ± 0,415"],
              ["Error |σ Malo| (ms)", "2,023 ± 1,358", "0,672 ± 0,359", "0,479 ± 0,368"],
              ["Exactitud suavizada", "0,997 ± 0,002", "0,994 ± 0,002", "0,999 ± 0,001"],
              ["Exactitud filtrada", "0,994 ± 0,002", "0,991 ± 0,001", "0,993 ± 0,001"],
              ["Clase mayoritaria", "0,978 ± 0,004", "0,803 ± 0,015", "0,641 ± 0,038"],
              ["F1 del estado Malo", "0,922 ± 0,038", "0,983 ± 0,005", "0,998 ± 0,001"],
              ["log L aprendida − verdad", "+4,25 ± 1,77", "+4,73 ± 2,10", "+4,62 ± 1,88"],
          ])
    figura(doc, "10_f1_mayoritario.png", "Figura 3. En el canal casi bueno la clase mayoritaria ya acierta casi todo. El F1 del estado Malo es la lectura que distingue al suavizado. En ráfagas largas la diferencia con la clase mayoritaria es grande.")
    p(doc, "El estado Malo se estima peor cuando dura poco. En el canal casi bueno el error de μ Malo es unas tres veces el del canal base, y el de P(M→B) también es el mayor de los tres. El suavizado queda por encima del filtrado en los tres regímenes; la ventaja es de unas milésimas cuando las emisiones están separadas. La log-verosimilitud aprendida supera a la de los parámetros verdaderos en unas 4,5 unidades: el EM se ajusta a la muestra concreta, el mismo fenómeno que ilustra la figura 21.13 del libro.")
    p(doc, "En la semilla 2024 el detalle por estado confirma la lectura. En el canal casi bueno la matriz de confusión del suavizado es [[2943, 0], [6, 51]]: ningún Bueno se marca Malo, y el recall del Malo es 0,895, con F1 0,944. La clase mayoritaria acierta 0,981. En ráfagas largas la matriz es [[1990, 1], [1, 1008]], el F1 de ambos estados es 0,999 y la clase mayoritaria baja a 0,664.")

    titulo(doc, "4.2. Pocos datos y muchos datos", 2)
    p(doc, "En el escenario 3a la tasa estacionaria verdadera es 0,0364. Hay 300 repeticiones por cada N. Beta(1, 1) es Laplace. Beta(1, 19) expresa una creencia previa de cerca del 5 % de pérdida.")
    tabla(doc,
          ["N", "P(ML = 0)", "EAM ML", "EAM Beta(1, 1)", "EAM Beta(1, 19)", "Cobertura IC 95 %"],
          [
              ["5", "87,3 %", "0,0605", "0,1303", "0,0103", "87,3 %"],
              ["10", "69,0 %", "0,0595", "0,0850", "0,0164", "90,7 %"],
              ["20", "54,0 %", "0,0421", "0,0447", "0,0205", "91,7 %"],
              ["50", "25,3 %", "0,0262", "0,0241", "0,0182", "92,0 %"],
              ["200", "0,7 %", "0,0132", "0,0134", "0,0118", "88,0 %"],
          ])
    figura(doc, "03_ml_beta.png", "Figura 4. Con N = 5 el prior informativo tiene seis veces menos error absoluto que la máxima verosimilitud. Beta(1, 1) es más conservadora y, con tan pocos datos, se aleja más de la tasa real.")
    p(doc, "Con cinco paquetes la máxima verosimilitud dice que no hay pérdidas en el 87,3 % de las repeticiones. Beta(1, 19) baja el error absoluto medio de 0,0605 a 0,0103. Beta(1, 1) evita el cero, pero su media queda lejos mientras los conteos virtuales pesan más que los datos. A partir de N = 50 los tres estimadores se acercan. La cobertura del intervalo de Beta(1, 1) se queda entre 87 % y 92 %, por debajo del 95 %: las rachas hacen que los paquetes no sean independientes, así que el intervalo calculado como si lo fueran es algo estrecho.")
    p(doc, "Una sola traza de 20 paquetes, actualizada de uno en uno con Beta(1, 1), muestra el mismo contraste. En t = 1, 5 y 10 no ha habido pérdidas: ML vale 0,000 y el posterior todavía tiene media 0,333, 0,143 y 0,083, con intervalos que cubren la tasa verdadera. En t = 20 aparece una pérdida, ML sube a 0,050 y el intervalo creíble es [0,012, 0,238].")
    p(doc, "En el HMM, el experimento B (20 semillas, canal base, 5 reinicios) separa dos tareas. Inferir el estado ya es estable con N = 100. Estimar la transición y la media del estado Malo exige mucha más muestra.")
    tabla(doc,
          ["N", "Error P(B→M)", "Error P(M→B)", "Error p Malo", "Error μ Malo (ms)", "Exactitud"],
          [
              ["100", "0,024 ± 0,020", "0,109 ± 0,077", "0,102 ± 0,087", "6,00 ± 4,32", "0,992 ± 0,009"],
              ["300", "0,009 ± 0,008", "0,044 ± 0,025", "0,062 ± 0,036", "2,85 ± 2,44", "0,993 ± 0,006"],
              ["1000", "0,004 ± 0,003", "0,031 ± 0,021", "0,033 ± 0,022", "1,68 ± 1,12", "0,994 ± 0,003"],
              ["3000", "0,003 ± 0,002", "0,017 ± 0,014", "0,017 ± 0,012", "0,99 ± 0,73", "0,994 ± 0,002"],
          ])
    figura(doc, "04_error_hmm_n.png", "Figura 5. De N = 100 a N = 3000 el error de P(M→B) baja de 0,109 a 0,017 y el de μ Malo baja de 6,00 ms a 0,99 ms. La exactitud del estado ya estaba en 0,99.")

    titulo(doc, "4.3. Inicializaciones y etiquetas", 2)
    p(doc, "En el escenario 4, con N = 2000 y diez reinicios de la semilla 2024, las diez corridas terminan en la misma log-verosimilitud, −5706,35, por encima de −5709,36 de los parámetros verdaderos. Cuatro de las diez llegan con las etiquetas al revés y quedan alineadas al ordenar por latencia media. Con pseudoconteos, la mayor caída entre iteraciones es −0,0183: el criterio ya no es la verosimilitud sola de los datos. Con EM puro (pseudo = 0) la mayor caída es 0,0000.")
    figura(doc, "05_loglik.png", "Figura 6. Las diez curvas se juntan antes de la iteración 6. La línea punteada es la log-verosimilitud de los parámetros verdaderos; el óptimo aprendido queda unas tres unidades por encima y, en esta escala, se ve casi encima.")
    tabla(doc,
          ["N", "Reinicios en el óptimo", "Iteraciones", "Etiquetas invertidas", "Semillas con máximo local"],
          [
              ["200", "99,0 % ± 4,4 %", "9,9 ± 2,4", "45,5 %", "1 de 20"],
              ["1000", "95,5 % ± 19,6 %", "12,7 ± 2,2", "52,5 %", "0 de 20"],
          ])
    p(doc, "El experimento C usa 20 semillas y 10 reinicios. Cerca de la mitad de las corridas intercambian las etiquetas, así que la alineación final hace falta aunque el óptimo sea el mismo. Con N = 200 aparece un máximo local claro en 1 de 20 semillas. Con N = 1000 no aparece ninguno por encima de 0,5 unidades de log-verosimilitud, y el 95,5 % de los reinicios cae en el óptimo. La desviación de ese porcentaje es alta porque, cuando una semilla falla, falla en varios reinicios.")

    titulo(doc, "4.4. Número de componentes", 2)
    p(doc, "El escenario 5 ajusta la mezcla sobre 2677 latencias confirmadas del canal base. El k verdadero es 2.")
    tabla(doc,
          ["k", "Log-verosimilitud", "MDL", "Qué se observa"],
          [
              ["1", "−11860,3", "23736,4", "Una sola gaussiana mezcla los dos estados"],
              ["2", "−8160,1", "16359,7", "Recupera medias cercanas a 20 ms y 81 ms"],
              ["3", "−8160,0", "16383,0", "La verosimilitud sube un poco y la penalización lo descarta"],
              ["4", "−8156,8", "16400,5", "Aparecen componentes de más, con medias muy próximas"],
          ])
    figura(doc, "06_mdl.png", "Figura 7. MDL elige k = 2. Aumentar k mejora poco la verosimilitud y empeora el criterio.")
    p(doc, "En el experimento D, con 10 semillas, MDL elige k = 2 en las 10. Con k = 4 hay componentes de medias a menos de 2 ms en 9 de las 10 semillas: es la fusión que el piso de varianza no impide del todo cuando sobran componentes, y que la penalización sí rechaza.")

    titulo(doc, "4.5. Anomalías con la mezcla marginal", 2)
    p(doc, "El escenario 6 entrena con 2677 latencias, calibra el umbral en otras 1804 y prueba sobre 1821 normales más anomalías inyectadas. Entrenamiento, calibración y prueba son secuencias distintas. Al percentil 0,5 % el umbral es −8,07, la precisión es 90,9 %, el recall de los picos de 150–400 ms y de los valores de 1–4 ms es 100 %, y la tasa de falsos positivos es 0,66 % (12 de 1821), cerca del 0,5 % pedido.")
    p(doc, "El experimento E repite el esquema en 10 semillas, con 100 anomalías de cada tipo y 1780,9 ± 32,9 latencias normales reales. El umbral está en el percentil 0,5 % de la calibración.")
    tabla(doc,
          ["Tipo", "Precisión", "Recall", "Falsos positivos"],
          [
              ["Extremas, 150–400 ms", "0,92 ± 0,04", "1,00 ± 0,00", "0,49 % ± 0,25 %"],
              ["Moderadas, 110–150 ms", "0,90 ± 0,04", "0,74 ± 0,06", "0,49 % ± 0,25 %"],
              ["Leves, 95–110 ms", "0,00 ± 0,00", "0,00 ± 0,00", "0,49 % ± 0,25 %"],
              ["Casi nulas, 1–4 ms", "0,92 ± 0,04", "1,00 ± 0,00", "0,49 % ± 0,25 %"],
          ])
    figura(doc, "07_anomalia_marginal.png", "Figura 8. La mezcla recupera los extremos y los valores casi nulos. Las latencias de 95–110 ms caen dentro de la cola del estado Malo, N(80, 20²), y el recall es cero.")
    p(doc, "Los falsos positivos coinciden con el percentil de calibración. El recall nulo de las anomalías leves es un límite del detector marginal, no un fallo de umbral: 95 ms está a menos de una desviación de la media del estado Malo.")

    titulo(doc, "4.6. Latencias solapadas", 2)
    p(doc, "El escenario 7 mantiene las transiciones y las tasas de pérdida del canal base, y cambia las latencias a N(30, 15²) y N(50, 20²). Con N = 3000 y la semilla 2024, el modelo aprende P(B→M) = 0,046 frente a 0,050, P(M→B) = 0,197 frente a 0,200, pM = 0,528 frente a 0,500, μ Bueno = 30,6 ms y μ Malo = 53,2 ms. La exactitud suavizada es 0,951, la filtrada 0,931 y la de la clase mayoritaria 0,803. La matriz es [[2373, 35], [111, 481]]. El F1 de Bueno es 0,970 y el de Malo es 0,868. Aquí el suavizado se separa del filtrado en dos puntos porcentuales, y ambos se separan de la clase mayoritaria. Es el régimen en el que la latencia, por sí sola, ya no clasifica el estado.")

    titulo(doc, "4.7. Rachas frente a pérdidas independientes", 2)
    p(doc, "El experimento F, con N = 5000 y 20 semillas, compara la racha media de pérdidas consecutivas con la que habría si cada paquete se perdiera solo con la tasa media, 1/(1 − θ).")
    tabla(doc,
          ["Canal", "Tasa de pérdida", "Racha real", "Racha si fueran i.i.d.", "Racha máxima"],
          [
              ["Casi bueno", "0,020 ± 0,003", "1,15 ± 0,05", "1,02 ± 0,00", "3,2"],
              ["Base", "0,109 ± 0,005", "1,60 ± 0,04", "1,12 ± 0,01", "6,8"],
              ["Ráfagas largas", "0,189 ± 0,016", "1,84 ± 0,06", "1,23 ± 0,02", "9,7"],
          ])
    p(doc, "Las rachas reales son más largas que las de un Bernoulli con la misma tasa, y llegan a máximos de unos 10 paquetes en el canal de ráfagas largas. La diferencia de la media es moderada porque, dentro del estado Malo, la probabilidad de pérdida es 0,50: aunque el estado dure 20 paquetes, las pérdidas se alternan con ACK. El HMM sigue haciendo falta para el estado y para la latencia; la racha de pérdidas, sola, subestima cuánto dura el régimen malo.")

    titulo(doc, "4.8. Anomalía condicional al estado", 2)
    p(doc, "El escenario 8 entrena el HMM y la mezcla con el canal base. El umbral de cada detector es el percentil 0,5 % de su propia calibración, en datos limpios. En la prueba limpia, el detector condicional marca el 0,75 % de los ACK (17 de 2274) y la mezcla el 0,66 % (15 de 2274). Luego se sustituye la latencia de ACK ya clasificados, separados entre sí por al menos 40 paquetes: 40 en estado Bueno y 39 en estado Malo.")
    tabla(doc,
          ["Caso", "Recall marginal", "Condicional, estado fijo", "Condicional, re-inferido", "El estado cambia"],
          [
              ["150–400 ms, en Bueno", "100 %", "100 %", "100 %", "100 %"],
              ["95–110 ms, en Bueno", "0 %", "100 %", "0 %", "100 %"],
              ["1–4 ms, en Bueno", "100 %", "100 %", "100 %", "97,5 %"],
              ["18–24 ms, en Malo", "0 %", "100 %", "0 %", "100 %"],
          ])
    figura(doc, "08_condicional.png", "Figura 9. Con el estado tomado de la traza limpia, el detector condicional recupera los cuatro casos. Si se vuelve a suavizar con la latencia ya alterada, 95–110 ms y 18–24 ms dejan de verse: el modelo les cambia la etiqueta y pasan a ser normales para el otro estado.")
    p(doc, "95–110 ms es ordinario para el estado Malo y extraordinario para el Bueno. 18–24 ms es lo contrario. La mezcla, que no sabe el estado, tiene recall cero en los dos. El puntaje condicional los detecta todos cuando el estado se fijó antes de mirar esa latencia. En cuanto la misma latencia entra otra vez al Forward–Backward, el suavizado les cambia el estado en prácticamente todos los puntos y el puntaje condicional, ahora bajo la etiqueta nueva, ya no los marca. Los extremos de 150–400 ms y de 1–4 ms siguen siendo raros incluso para el estado al que saltan, y por eso el recall se mantiene.")
    p(doc, "La consecuencia operativa es concreta. El puntaje sirve para un paquete nuevo del que ya se tiene una estimación de estado, por ejemplo la del filtrado hasta el paquete anterior. No sirve si se deja que esa misma medición reescriba el estado y acto seguido se la juzga con la etiqueta nueva.")

    titulo(doc, "4.9. Tres estados vistos con dos", 2)
    p(doc, "El escenario 9 simula el canal de tres estados y lo aprende con el mismo HMM de dos, sin cambiar K. La ocupación estacionaria es 0,667 en Bueno, 0,200 en Regular y 0,133 en Malo. La tasa de pérdida estacionaria es 0,120. Con la semilla 2024 y N = 3000, el estado aprendido de menor latencia queda en μ = 20,1 ms, σ = 3,0 ms y p = 0,011, muy cerca del Bueno verdadero. El otro estado queda en μ = 62,2 ms, σ = 22,5 ms y p = 0,378: una sola gaussiana ancha entre Regular (50 ms, pérdida 0,20) y Malo (90 ms, pérdida 0,55).")
    tabla(doc,
          ["Estado verdadero", "Predicho Bueno", "Predicho Malo", "Paquetes"],
          [
              ["Bueno", "1888", "5", "1893"],
              ["Regular", "1", "580", "581"],
              ["Malo", "0", "526", "526"],
          ])
    figura(doc, "09_tres_estados.png", "Figura 10. El HMM de dos estados acierta el Bueno y asigna Regular y Malo al mismo estado aprendido. No hay una etiqueta para el régimen intermedio.")
    p(doc, "En cinco semillas, Regular cae en el estado aprendido de latencia alta en más del 99 % de sus paquetes. Las dos medias aprendidas se mantienen cerca de 20 ms y de 60 ms. La fusión es estable. La varianza inflada y una media a medio camino entre 50 y 90 son la firma de que falta un estado: el modelo no puede partir esa nube, y lo que reporta como «Malo» es la mezcla de dos regímenes distintos. Una exactitud contra dos etiquetas, en este caso, no tendría sentido; la tabla de contingencia es la medida que corresponde.")


def conclusiones(doc):
    titulo(doc, "5. Conclusiones y limitaciones", 1)
    titulo(doc, "5.1. Conclusiones", 2)
    for item in (
        "El sistema está escrito en Python estándar, sin librerías de aprendizaje, y el cálculo del capítulo 21 es el núcleo: Beta–Bernoulli, Baum–Welch, Forward–Backward y la mezcla de gaussianas con MDL.",
        "Con pocos paquetes, un prior Beta informativo evita el cero de la máxima verosimilitud y entrega un intervalo. Ese intervalo, calculado como si los paquetes fueran independientes, cubre la tasa verdadera menos del 95 % de las veces, porque las pérdidas vienen en ráfagas.",
        "El suavizado recupera el estado con exactitud alta cuando las latencias están separadas. Esa exactitud hay que leerla contra la clase mayoritaria y contra el F1 del estado raro. En el canal casi bueno, predecir siempre Bueno ya acierta 0,978.",
        "Cuando las gaussianas se solapan, la exactitud baja a 0,951, el F1 del estado Malo baja a 0,868 y la ventaja del suavizado sobre el filtrado se hace visible.",
        "Cerca de la mitad de los reinicios intercambian las etiquetas. Ordenar por latencia media las deja comparables. Con pseudoconteos la verosimilitud de los datos puede bajar una cantidad pequeña; sin ellos, no baja.",
        "MDL elige k = 2 en las 10 semillas. Con k = 4 las componentes de más se pegan entre sí.",
        "La mezcla detecta extremos y valores casi nulos, con una tasa de falsos positivos acorde al percentil de calibración, y no detecta una latencia que es normal para el otro estado. El puntaje condicional sí la detecta, si el estado no se reestima con ella.",
        "Un mundo de tres estados aprendido con dos no se disfraza de éxito: el modelo conserva el Bueno y funde Regular con Malo en una gaussiana de media intermedia y varianza grande.",
    ):
        vineta(doc, item)
    titulo(doc, "5.2. Limitaciones", 2)
    for item in (
        "Salvo el escenario 9, el aprendiz y el generador comparten la misma familia de dos estados. Los aciertos altos de los escenarios 1 y 2 son el caso en el que el modelo está bien especificado.",
        "El escenario 9 muestra la fusión, y no prueba un aprendiz de tres estados ni un canal cuya matriz cambie a mitad de la traza.",
        "La emisión del HMM es una gaussiana sin la masa puntual en 1 ms que introduce la censura del simulador. En los parámetros base esa masa es insignificante.",
        "El umbral de anomalías se calibra con datos limpios. Si el entrenamiento ya trajera anomalías, la mezcla y el HMM las absorberían.",
        "Reintroducir la latencia anómala en el suavizado puede cambiarle el estado y ocultarla. El detector condicional supone una estimación de estado hecha sin ese paquete.",
        "No hay enlace real, ni MAC, ni retransmisión. El programa no dibuja: exporta texto y CSV, y las figuras viven en este informe.",
    ):
        vineta(doc, item)


def anexos(doc):
    titulo(doc, "Apéndice A. Manual de usuario", 1)
    p(doc, "Hace falta Python 3.8 o superior. No hay que crear un entorno ni instalar paquetes para correr el sistema. El repositorio es https://github.com/Carlosr-2904/proyecto-estocasticos. Dentro de la carpeta del proyecto:")
    for cmd in (
        "python3 main.py                  # escenarios 1 a 9",
        "python3 main.py 3 6 8 9          # solo algunos",
        "python3 experimentos.py          # réplicas A–F",
        "python3 experimentos.py A D",
        "python3 -m unittest discover tests",
    ):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        run = par.add_run(cmd)
        fuente(run, "Consolas", 10, color=TINTA)
    p(doc, "En Windows, si python3 no existe, el mismo comando es python. main.py acepta enteros del 1 al 9. experimentos.py acepta letras de la A a la F. Hay que ejecutarlos desde la carpeta donde están los .py; si no, Python no encuentra el módulo canal.", despues=8)
    p(doc, "El escenario 4 escribe resultados/escenario4_loglik.csv. Una corrida de referencia de los escenarios 1 a 7 está en resultados/main_escenarios.txt, la de los experimentos en resultados/exp_*.txt y la de los escenarios 8 y 9 en resultados/escenarios_8_9.txt.")
    p(doc, "Comprobaciones rápidas, con la semilla 2024: en el escenario 4, el EM puro no debe bajar la log-verosimilitud; en el 5, el menor MDL debe ser k = 2; en el 8, el recall condicional con estado fijo debe ser 100 % en 95–110 ms durante Bueno, y el de la mezcla debe ser 0 %; en el 9, Regular y Malo deben caer en el mismo estado aprendido.")

    titulo(doc, "Apéndice B. Manual técnico", 1)
    tabla(doc,
          ["Elemento", "Módulo", "Responsabilidad"],
          [
              ["CanalGilbertElliott", "canal.py", "Dos estados, Box–Muller y censura en 1 ms"],
              ["CanalTresEstados", "canal.py", "Verdad de tres estados para el escenario 9"],
              ["PosteriorBeta", "estimacion_perdida.py", "Actualización conjugada e intervalo numérico"],
              ["forward_backward", "hmm.py", "α, β, factores de escala y log-verosimilitud, en O(T K²)"],
              ["baum_welch", "hmm.py", "EM con pseudoconteos y piso de varianza"],
              ["ordenado", "hmm.py", "Quita el label switching; desempata por pérdida si |Δμ| < 1 ms"],
              ["log_pdf_estado", "hmm.py", "Log-densidad de una latencia bajo el estado inferido"],
              ["em_mezcla, mdl", "mezcla_gaussiana.py", "EM univariado, MDL y detector marginal"],
          ])
    p(doc, "Cada generador usa su propio random.Random(semilla). La semilla base es 2024. Las pruebas automáticas están en tests/: dependencia exclusiva de la biblioteca estándar, Box–Muller, intervalos Beta contra fórmulas cerradas, Forward–Backward contra la suma de las 32 trayectorias de longitud 5, monotonía del EM puro, piso de varianza de la mezcla, y los escenarios de integración. Son 11 suites y 28 pruebas.")

    titulo(doc, "Apéndice C. Roles", 1)
    tabla(doc,
          ["Nombre", "Contribución"],
          [
              ["Andrés Felipe Rosada Mosquera", "Modelado y simulación del canal, y validación estocástica"],
              ["Juan Diego Mendoza Torres", "Tasa de pérdida: máxima verosimilitud, Beta–Bernoulli y pocos datos"],
              ["Carlos Julián Reyes Piraligua", "HMM: Baum–Welch, Forward–Backward y suavizado"],
              ["Juan David Rivera Buitrago", "Mezcla de gaussianas, MDL y detección marginal de anomalías"],
              ["Misael Jesús Flórez Anave", "Escenarios, suite multi-semilla y lectura de los resultados"],
          ])
    p(doc, "Los escenarios 8 y 9 extienden esa división: el puntaje condicional vive en el HMM, y el generador de tres estados vive en la simulación. La orquestación de ambos está en main.py.")

    titulo(doc, "Referencias", 1)
    for ref in (
        "Russell, S. y Norvig, P. (2021). Artificial Intelligence: A Modern Approach (4.ª edición). Capítulo 21, Learning Probabilistic Models, pp. 772–798. Pearson.",
        "Gilbert, E. N. (1960). Capacity of a Burst-Noise Channel. Bell System Technical Journal, 39(5), 1253–1265.",
        "Elliott, E. O. (1963). Estimates of Error Rates for Codes on Burst-Noise Channels. Bell System Technical Journal, 42(5), 1977–1997.",
        "Rabiner, L. R. (1989). A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition. Proceedings of the IEEE, 77(2), 257–286.",
    ):
        p(doc, ref, despues=4)

    titulo(doc, "Apéndice D. Código fuente", 1)
    p(doc, "El listado es el de los seis módulos del repositorio. Los comentarios del propio código indican qué parte pertenece al capítulo 21 y qué parte es soporte. tests/ no se reproduce aquí; se ejecuta con python3 -m unittest discover tests.")
    codigo(doc, "canal.py", "Simulador de dos estados, con Box–Muller y censura en 1 ms, y el generador de tres estados usado solo como verdad del escenario 9.")
    codigo(doc, "estimacion_perdida.py", "Máxima verosimilitud y posterior Beta–Bernoulli, con el intervalo creíble integrado numéricamente.")
    codigo(doc, "hmm.py", "Modelo de dos estados, Forward–Backward escalado, Baum–Welch, alineación de etiquetas y log-densidad condicional al estado.")
    codigo(doc, "mezcla_gaussiana.py", "Mezcla univariada, EM con reinicio de componentes, criterio MDL y detector marginal.")
    codigo(doc, "main.py", "Escenarios 1 a 9, métricas por estado, clase mayoritaria y exportación del CSV de log-verosimilitud.")
    codigo(doc, "experimentos.py", "Réplicas A–F. Reporta media y desviación. Los escenarios 8 y 9 se lanzan desde main.py.")


def main():
    generar()
    doc = Document()
    estilo(doc)
    sec = doc.sections[0]
    sec.page_width = Cm(21.59)
    sec.page_height = Cm(27.94)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    pie_de_pagina(sec)
    info = doc.core_properties
    info.title = "Aprendizaje probabilístico de un canal inalámbrico dron–estación"
    info.subject = "Capítulo 21, AIMA 4.ª edición"
    info.category = "Proyecto final"
    info.language = "es"
    portada(doc)
    problema(doc)
    teoria(doc)
    diseno(doc)
    resultados(doc)
    conclusiones(doc)
    anexos(doc)
    doc.save(SALIDA)
    print(SALIDA)


if __name__ == "__main__":
    main()
