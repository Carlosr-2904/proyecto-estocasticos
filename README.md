# Aprendizaje probabilístico de un enlace dron-estación (Cap. 21, AIMA 4ª ed.)

## Ejecución

```
python main.py          # todos los escenarios (~20 s)
python main.py 3 6      # solo algunos
```

Requiere Python 3.8+ **sin instalar nada**: solo se importan `math`, `random`, `os` y `sys`.

## Estructura

| Archivo                 | Contenido                                                                                    |
| ----------------------- | -------------------------------------------------------------------------------------------- |
| `estimacion_perdida.py` | ML (c/N), prior Beta, conteos virtuales, posterior conjugado, intervalo creíble              |
| `hmm.py`                | Forward-backward con suavizado, Baum-Welch (E/M), reinicios, label switching                 |
| `mezcla_gaussiana.py`   | Mezcla de gaussianas con EM, reinicio de componentes colapsadas, MDL, detección de anomalías |
| `canal.py`              | Simulador Gilbert-Elliott                                                                    |
| `main.py`               | Escenarios, métricas e impresión                                                             |
