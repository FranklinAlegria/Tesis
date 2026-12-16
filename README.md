# Tesis — Control del péndulo invertido Cart-Pole con DDPG e híbridos DDPG–LQR y DDPG–ISMC

**Universidad Nacional de Ingeniería (UNI) — Facultad de Ingeniería Industrial y de Sistemas**
**Maestría en Inteligencia Artificial — Trabajo de Investigación II (2026-2)**

**Título:** Evaluación comparativa de la robustez y generalización de DDPG autónomo, DDPG–LQR y DDPG–ISMC en el péndulo invertido Cart-Pole bajo incertidumbres dinámicas y perturbaciones externas

**Autores:** Franklin Enrique Alegría Barboza y José Luis Espinoza Chamaya

## Entregas del curso (una carpeta y una rama por semana)

| Semana | Entrega | Carpeta | Rama | Nota |
|---|---|---|---|---|
| 2 | Diseño reproducible del flujo experimental | [`entregas/semana-02-pipeline`](entregas/semana-02-pipeline) | `semana-02-pipeline` | 18 |
| 3 | Repositorio con README y carpetas | — | — | No entregada |
| 4 | Análisis exploratorio de datos (EDA) | [`entregas/semana-04-eda`](entregas/semana-04-eda) | `semana-04-eda` | 14 |
| 5 | Avance de feature engineering | — | — | No entregada (su contenido se incluyó en la semana 6) |
| 6 | EDA, feature engineering, baseline y variantes | [`entregas/semana-06-feature-engineering`](entregas/semana-06-feature-engineering) | `semana-06-feature-engineering` | 17 |
| 7 | Importancia de variables y matriz de consistencia | [`entregas/semana-07-importancia-matriz`](entregas/semana-07-importancia-matriz) | `semana-07-importancia-matriz` | 18 |
| 8 | Optimización de hiperparámetros (tasa de aprendizaje) | [`entregas/semana-08-optimizacion-ddpg`](entregas/semana-08-optimizacion-ddpg) | `semana-08-optimizacion-ddpg` | 18 |
| 9 | Informe parcial | [`entregas/semana-09-informe-parcial`](entregas/semana-09-informe-parcial) | `semana-09-informe-parcial` | 16 |
| 10 | — | — | — | Sin entregable |
| 11 | Mejora del modelo: otro algoritmo, otra arquitectura y protección de riel | [`entregas/semana-11-mejora-modelo`](entregas/semana-11-mejora-modelo) | `semana-11-mejora-modelo` | 19 |
| 12 | Último sprint y matriz de consistencia revisada | [`entregas/semana-12-ultimo-sprint`](entregas/semana-12-ultimo-sprint) | `semana-12-ultimo-sprint` | 18 |
| 13 | Mejoras al último sprint: prueba reservada E5 y análisis de errores | [`entregas/semana-13-ultimo-sprint`](entregas/semana-13-ultimo-sprint) | `semana-13-ultimo-sprint` | 20 |
| 14 | Últimas mejoras: selección entre 32 puntos de control de DDPG | [`entregas/semana-14-ultimas-mejoras`](entregas/semana-14-ultimas-mejoras) | `semana-14-ultimas-mejoras` | Pendiente |

Cada carpeta tiene un README con lo que se pidió, la calificación y los archivos entregados. Cada rama conserva el repositorio tal como quedó en esa entrega; `main` contiene la versión más reciente. Las ramas de las semanas 6 a 12 se crearon con la organización anterior (carpeta `notebooks/`) y no se modificaron, para que los enlaces entregados sigan funcionando. La rama `avance-semana-11` es una versión preliminar de la semana 11.

## Organización

| Carpeta | Contenido |
|---|---|
| `entregas/` | Una carpeta por entrega semanal |
| `experimentos/` | Notebooks de Google Colab de las campañas (`campanas_colab/`) y programas de los experimentos exploratorios y de E5 |
| `docs/` | Plan de tesis presentado el 26/11/2026 (PDF) |
| `historico/` | Archivos iniciales del repositorio (octubre de 2026) |

## Avance más reciente (semana 14)

[`entregas/semana-14-ultimas-mejoras/Avance_semana14_ultimas_mejoras.ipynb`](entregas/semana-14-ultimas-mejoras/Avance_semana14_ultimas_mejoras.ipynb) (notebook ejecutado)

1. **Mejora de la línea base DDPG por selección:** con las mismas doce ejecuciones de entrenamiento, elegir entre 32 puntos de control (cada 5 000 pasos) en lugar de 4 eleva las ejecuciones competentes de 2 a 9 de 12 (prueba exacta de McNemar, p = 0,016) y la estabilidad estricta media de 19,3 a 80,6 s.
2. **La habilidad se adquiere y se pierde:** las doce ejecuciones estabilizan el péndulo en algún punto, pero a los 160 000 pasos ninguna cumple el criterio estricto.
3. **Alcance:** diagnóstico exploratorio; mejora la selección del modelo, no el aprendizaje, y no reemplaza las políticas congeladas de la tesis.

## Semana 13

[`entregas/semana-13-ultimo-sprint/Avance_semana13_ultimo_sprint.ipynb`](entregas/semana-13-ultimo-sprint/Avance_semana13_ultimo_sprint.ipynb) (notebook ejecutado) e informe en [`Ultimo_sprint_semana13.md`](entregas/semana-13-ultimo-sprint/Ultimo_sprint_semana13.md)

1. **Prueba reservada E5** (generalización y robustez), ejecutada una sola vez el 08/12/2026 con las políticas y el código congelados y una semilla entregada por la asesora después de firmar el acta de congelación: 1 824 episodios en 12 configuraciones no usadas para el desarrollo.
2. **H5 respaldada:** ventaja de +38,6 s (DDPG–LQR) y +25,0 s (DDPG–ISMC) sobre DDPG autónomo, p (Holm) = 0,0010; se mantiene con RK4 y sin la condición de posición del carro.
3. **Análisis de errores:** el error se concentra en las latencias de 60–80 ms. Ahí solo DDPG–LQR se estabiliza (64 de 96 episodios); DDPG–ISMC y DDPG autónomo, en ninguno.
4. **Mejoras propuestas** (no ejecutadas, por indicación de la asesora): compensación del retardo en DDPG–ISMC, entrenamiento con latencia aleatorizada, ablación de la recompensa y memoria de repetición priorizada.

## Resultados de la tesis hasta la fecha (experimentos E1–E5)

| Hipótesis | Resultado | Decisión |
|---|---|---|
| H1 — variabilidad de DDPG | 3 de 12 políticas competentes (25 %) | Respaldada en el umbral |
| H2 — híbridos frente a DDPG | +53,6 s (DDPG–LQR) y +54,9 s (DDPG–ISMC) | Respaldada |
| H3 — incertidumbres individuales | Sin efecto significativo | No respaldada |
| H4 — interacciones | Menores de 1 s | No respaldada |
| H5 — generalización (E5) | +38,6 s (DDPG–LQR) y +25,0 s (DDPG–ISMC), p = 0,0010 | Respaldada |

## Entorno

Entrenamiento original en Google Colab (Python 3.13, PyTorch 2.14.1). Evaluación en un entorno estandarizado: Python 3.15.2, PyTorch 2.15.0, Stable-Baselines3 2.9.2, Gymnasium 1.4.0, NumPy 2.5.5.

## Alcances

Todo el estudio es en simulación; no incluye un prototipo físico ni una certificación formal de estabilidad global. El paquete de simulación de la evaluación, las políticas entrenadas y los archivos de episodios no se publican aquí mientras la tesis esté en desarrollo.

Lima, Perú — 2026
