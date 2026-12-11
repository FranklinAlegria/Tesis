# Tesis — Control del péndulo invertido Cart-Pole con DDPG e híbridos DDPG–LQR y DDPG–ISMC

**Universidad Nacional de Ingeniería (UNI) — Facultad de Ingeniería Industrial y de Sistemas**
**Maestría en Inteligencia Artificial — Trabajo de Investigación II (2026-2)**

**Título:** Evaluación comparativa de la robustez y generalización de DDPG autónomo, DDPG–LQR y DDPG–ISMC en el péndulo invertido Cart-Pole bajo incertidumbres dinámicas y perturbaciones externas

**Autores:** Franklin Enrique Alegría Barboza y José Luis Espinoza Chamaya

## Qué hay en este repositorio

| Carpeta | Contenido |
|---|---|
| `notebooks/avances/` | Notebooks de avance por entrega, ya ejecutados (se leen directamente en GitHub) |
| `notebooks/entregas_anteriores/` | Entregas de las semanas 6, 7 y 8 (EDA y feature engineering, importancia de variables y matriz de consistencia, sensibilidad del learning rate) |
| `notebooks/campanas_colab/` | Notebooks de Google Colab de las campañas de entrenamiento y evaluación (hiperparámetros, ablaciones, TD3 inicial, híbridos H1.2 y H3) |
| `experimentos/guarda_riel/` | Exploratorio: protección de riel en los híbridos |
| `experimentos/ddpg_vs_td3/` | Exploratorio: comparación estandarizada DDPG vs TD3 con 8 semillas |
| `experimentos/e5_descriptivos/` | Descriptivos y figura de la prueba reservada E5 (solo lee los registros guardados) |
| `docs/` | Plan de tesis (presentado el 26/11/2026), informe parcial y matriz de consistencia, en PDF; informe del último sprint (`docs/semana13/`) |
| `historico/` | Archivos iniciales del repositorio (octubre de 2026) |

## Ramas: una por entrega semanal

| Rama | Entrega |
|---|---|
| `semana-06-feature-engineering` | EDA, feature engineering, baseline y variantes |
| `semana-07-importancia-matriz` | Importancia de variables y matriz de consistencia |
| `semana-08-optimizacion-ddpg` | Sensibilidad del learning rate en DDPG |
| `semana-09-informe-parcial` | Informe parcial y notebooks de las campañas |
| `semana-11-mejora-modelo` | Mejora del modelo: otro algoritmo, otra arquitectura y protección de riel |
| `semana-12-ultimo-sprint` | Último sprint: 12 políticas, ablación del frenado de riel, diagnóstico de sobreajuste; matriz de consistencia y operacionalización revisadas |
| `semana-13-ultimo-sprint` | Mejoras al último sprint: prueba reservada E5 (generalización), análisis de errores por segmentos y mejoras propuestas |

Cada rama contiene el repositorio tal como quedó en esa entrega; `main` contiene la versión más reciente.

## Avance más reciente (semana 13)

[`docs/semana13/Ultimo_sprint_semana13.md`](docs/semana13/Ultimo_sprint_semana13.md)

1. **Prueba reservada E5** (generalización y robustez), ejecutada una sola vez el 08/12/2026 con las políticas y el código congelados y una semilla entregada por la asesora después de firmar el acta de congelación: 1 824 episodios en 12 configuraciones no usadas para el desarrollo.
2. **H5 respaldada:** ventaja de +38,6 s (DDPG–LQR) y +25,0 s (DDPG–ISMC) sobre DDPG autónomo, p (Holm) = 0,0010; se mantiene con RK4 y sin la condición de posición del carro.
3. **Análisis de errores:** el error se concentra en las latencias de 60–80 ms. Ahí solo DDPG–LQR se estabiliza (64 de 96 episodios); DDPG–ISMC y DDPG autónomo, en ninguno.
4. **Mejoras propuestas** (no ejecutadas, por indicación de la asesora): compensación del retardo en DDPG–ISMC, entrenamiento con latencia aleatorizada, ablación de la recompensa y memoria de repetición priorizada.

Entrega anterior (semana 12): [`notebooks/avances/Avance_semana12_ultimo_sprint.ipynb`](notebooks/avances/Avance_semana12_ultimo_sprint.ipynb) y [`docs/Matriz_Consistencia_Operacionalizacion_semana12.pdf`](docs/Matriz_Consistencia_Operacionalizacion_semana12.pdf)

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
