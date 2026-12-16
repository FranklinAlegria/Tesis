# Último sprint (semanas 13–14): prueba reservada de generalización E5, análisis de errores y mejoras propuestas

**Trabajo de Investigación II — Maestría en Inteligencia Artificial, FIIS-UNI (2026-2)**

**Autores:** Franklin Enrique Alegría Barboza y José Luis Espinoza Chamaya

**Fecha:** 11/12/2026

## 1. Experimento del sprint y punto de comparación

| Elemento | Detalle |
|---|---|
| Familia del catálogo | Generalización (escenarios nuevos) y robustez (dinámica perturbada) — sección 9, RL |
| Pregunta | ¿Se mantiene la ventaja de los híbridos DDPG–LQR y DDPG–ISMC sobre DDPG autónomo en condiciones de planta que nunca se usaron para entrenar ni para seleccionar? (hipótesis H5) |
| Mejor configuración estable del sprint anterior | Las 12 políticas DDPG (recompensa R2, currículo N5, red 128×128, 160 000 pasos) y sus dos híbridos, con el código congelado v14f con el que se ejecutaron E1–E4 (semana 12) |
| Referencia de comparación | DDPG autónomo (misma política, sin supervisor clásico) |
| Qué se congeló antes de ejecutar | Políticas, código (huella SHA-256 `c55439e8…aeb420`, manifiesto de 58 comprobaciones), regla de decisión y análisis estadístico. El acta de congelación se firmó antes de recibir la semilla |
| Semilla reservada | 187894141, entregada por la asesora el 08/12/2026, después de la firma; no se usó en ningún sprint anterior |
| Ejecución | 08/12/2026: 912 episodios con Euler y los mismos 912 con RK4 (1 824 en total), semillas de evaluación 9054 y 9856 |
| Escenarios | 12 configuraciones: 6 de interpolación (I1–I6, dentro de los rangos de entrenamiento) y 6 de extrapolación (X1–X2 en masa; X3–X6 con latencias de 60 y 80 ms) |
| Métrica principal | Estabilidad estricta máxima S (s), con éxito si S ≥ 30 s |
| Métricas secundarias | Esfuerzo de control (N²·s), saturación del actuador (%), salidas del riel, recuperación tras un pulso de fuerza |

No hubo entrenamientos nuevos ni cambios en las políticas: la asesora no lo autoriza, y una prueba reservada solo es válida si se ejecuta una vez con todo congelado.

## 2. Resultado principal (H5)

Diferencia media por política (12 políticas emparejadas, integrador Euler):

| Contraste | Diferencia media | IC 95 % | p (Holm) | Políticas a favor / en contra |
|---|---|---|---|---|
| DDPG–LQR − DDPG | +38,6 s | 27,8 a 49,1 s | 0,0010 | 12 / 0 |
| DDPG–ISMC − DDPG | +25,0 s | 15,0 a 34,4 s | 0,0010 | 12 / 0 |

- **Con RK4** se mantiene la conclusión, aunque cambian los valores: +34,1 s y +22,9 s.
- **Sin la condición de posición del carro** la ventaja persiste: +31,3 s y +17,7 s. En E2 esa condición sí cambiaba la conclusión.
- La asesora recalculó los contrastes a partir de los episodios individuales y obtuvo los mismos valores (10/12/2026).

**Decisión:** H5 queda respaldada estadística y prácticamente.

![Estabilidad estricta máxima media por configuración reservada y por política](fig_E5_generalizacion.png)

## 3. Comparación con el sprint anterior

Las mismas políticas pasan de la condición nominal (referencia usada en E1–E4) a las condiciones reservadas de E5.

| Arquitectura | S nominal (referencia) | S en E5 | Episodios con éxito en E5 |
|---|---|---|---|
| DDPG autónomo | 22,0 s | 11,2 s | 49 de 288 (17 %) |
| DDPG–LQR | 73,3 s | 49,8 s | 224 de 288 (78 %) |
| DDPG–ISMC | 74,5 s | 36,2 s | 161 de 288 (56 %) |

La referencia nominal tiene 10 episodios por política y arquitectura: tarea completa en la condición nominal de E3, semillas 8700 a 8704, con y sin el pulso común, integrador Euler.

Las tres arquitecturas pierden desempeño fuera de la condición nominal, pero los híbridos conservan una ventaja amplia. DDPG–ISMC pierde más que DDPG–LQR. La sección 4 muestra que esa pérdida se concentra en las latencias altas.

## 4. Análisis de errores y por segmentos (slicing)

### 4.1 Por tipo de escenario

Estabilidad estricta máxima media (s), Euler:

| Segmento | DDPG | DDPG–LQR | DDPG–ISMC |
|---|---|---|---|
| Interpolación I1–I6 (latencia ≤ 40 ms) | 17,1 | 53,5 | 54,9 |
| Extrapolación en masa X1–X2 (sin latencia) | 16,0 | 52,3 | 52,6 |
| Extrapolación en latencia X3–X6 (60–80 ms) | 0,0 | 42,9 | 0,0 |
| Las 12 configuraciones | 11,2 | 49,8 | 36,2 |

- **Interpolación y extrapolación en masa:** casi no hay diferencia. Las políticas generalizan bien a masas del 65 % al 137 % de la nominal.
- **Latencias de 60–80 ms:** el error se concentra ahí.

### 4.2 Latencia elevada (X3–X6)

| Arquitectura | Éxito Euler | Éxito RK4 | Esfuerzo (N²·s) | Saturación |
|---|---|---|---|---|
| DDPG autónomo | 0 de 96 | 0 de 96 | 8 151 | 41,4 % |
| DDPG–LQR | 64 de 96 | 55 de 96 | 3 039 | 27,8 % |
| DDPG–ISMC | 0 de 96 | 0 de 96 | 6 960 | 43,8 % |

Esfuerzo y saturación corresponden a Euler. Con latencia de hasta 40 ms, el esfuerzo es de 3 341, 900 y 889 N²·s, y la saturación de 13,6 %, 10,7 % y 10,6 %, en el mismo orden.

- **DDPG–LQR** es la única arquitectura que alcanza el umbral con latencia alta, y solo en parte de los episodios. Por configuración (Euler) alcanza el éxito en 18, 18, 11 y 17 de 24 episodios en X3, X4, X5 y X6.
- **DDPG–LQR, X5** es su peor caso, porque combina el 65 % de la masa, el 90 % de la gravedad y 80 ms de latencia.
- **DDPG–ISMC** pierde toda su ventaja con el retardo: el esfuerzo y la saturación se acercan a los de DDPG autónomo. Esto es coherente con la sensibilidad conocida del control por modos deslizantes al retardo (el *chattering* se amplifica). En E5 no se aisló la causa: X3 y X4 extrapolan solo la latencia, pero no aíslan causalmente su efecto.

### 4.3 Por política

- **Origen del error en el actor DDPG:** la política 904 falla con las tres arquitecturas (S ≤ 2,7 s). Es compatible con que el fallo esté en el levantamiento, que depende de la política DDPG compartida; no se demostró episodio por episodio.
- **Éxitos de DDPG autónomo:** se concentran en 3 políticas (803, 901 y 902); las otras 9 tienen S menor de 5 s. Coincide con la proporción de políticas competentes de H1 (3 de 12): es la variabilidad entre semillas de entrenamiento.
- **Ventaja por cohorte:** es mayor en las 4 políticas añadidas en la semana 12 (+48,3 s con LQR y +34,0 s con ISMC) que en las 8 originales (+33,7 s y +20,5 s). Con solo 4 políticas, la diferencia en el subgrupo añadido no es significativa (p = 0,25).

### 4.4 Modos de falla

| Modo de falla (Euler) | DDPG | DDPG–LQR | DDPG–ISMC |
|---|---|---|---|
| Salidas del riel (de 288 episodios) | 40 | 37 | 41 |
| Episodios estables antes del pulso | 56 | 219 | 156 |
| Se recuperan del pulso en 15 s o menos | 56 | 211 | 156 |
| Se recuperan más tarde | 0 | 4 | 0 |
| No se recuperan | 0 | 4 | 0 |

- **Salidas del riel:** son similares en las tres arquitecturas (13–14 %). Es compatible con que ocurran durante el levantamiento, que es la fase que comparten; no se revisó la traza de cada episodio, así que no se demuestra esa causa.
- **Recuperación:** entre los episodios estables antes del pulso, casi todos se recuperan (100 %, 96 % y 100 % en 15 s o menos). La diferencia entre arquitecturas está sobre todo en cuántos episodios llegan a ser estables antes del pulso.

### 4.5 Sensibilidad al integrador

- **Controladores basados en energía (descriptivos):** su resultado cambia entre Euler y RK4 en 8 de las 12 configuraciones. Por eso se reportan solo como descriptivos.
- **Arquitecturas con DDPG:** la conclusión de H5 no cambia con el integrador.

## 5. Conclusiones actualizadas

1. **Hipótesis H5:** respaldada. Los híbridos mantienen su ventaja sobre DDPG autónomo en condiciones no usadas para el desarrollo, con los dos integradores.
2. **Hipótesis general:** respaldo parcial. DDPG–LQR es la arquitectura más robusta. DDPG–ISMC iguala a DDPG–LQR hasta 40 ms de latencia, pero no tolera 60–80 ms.
3. **Límite de operación identificado:** una latencia de 60 ms o más es la condición que separa a las arquitecturas. Las variaciones de masa y gravedad dentro del rango probado no lo hacen.
4. **H3 y H4:** se mantienen como no respaldadas, sin cambios respecto al sprint anterior.

## 6. Mejoras propuestas para el siguiente ciclo (no ejecutadas)

Ninguna se ejecutó en este sprint: la asesora dio por concluida la fase experimental y no autorizó nuevos entrenamientos ni cambios de las políticas. Quedan como trabajo futuro, en orden de prioridad según el análisis de errores:

| Mejora | Familia | Por qué, según la evidencia | Cómo se evaluaría |
|---|---|---|---|
| Compensación del retardo en DDPG–ISMC (predictor de estado o capa límite más ancha) | Robustez | Toda la pérdida de DDPG–ISMC está en X3–X6 | Mismas 12 políticas, solo X3–X6, comparando contra DDPG–ISMC actual |
| Entrenamiento con latencia aleatorizada | Generalización | DDPG autónomo nunca se estabiliza con 60–80 ms | Nuevas semillas de entrenamiento y una nueva prueba reservada |
| Ablación de los términos de la recompensa R2 (sugerencia del catálogo para RL) | Ablación | Saber qué término produce la variabilidad entre semillas (H1) | Presupuesto de entrenamiento igual y evaluación con las mismas métricas externas (S, esfuerzo, salidas del riel), no con la recompensa |
| Memoria de repetición estratificada, adaptativa y priorizada | Ablación de un mecanismo auxiliar | Reducir la pérdida de habilidades entre puntos de control observada en la semana 12 | Con y sin el mecanismo, con las mismas semillas |
| Ruido en las observaciones | Robustez | Los sensores reales no son ideales; E5 no lo cubrió | Políticas congeladas, varios niveles de ruido |

## 7. Evidencia y reproducibilidad

| Evidencia | Ubicación |
|---|---|
| Notebook ejecutado con las tablas y figuras de este informe | [`Avance_semana13_ultimo_sprint.ipynb`](Avance_semana13_ultimo_sprint.ipynb), que lee las tablas agregadas de [`datos_semana13/`](datos_semana13/) |
| Programa de descriptivos y figura | [`experimentos/e5_descriptivos/descriptivos_E5.py`](../../experimentos/e5_descriptivos/descriptivos_E5.py) y [`CORRER_DESCRIPTIVOS_E5.bat`](../../experimentos/e5_descriptivos/CORRER_DESCRIPTIVOS_E5.bat) |
| Figura | [`fig_E5_generalizacion.png`](fig_E5_generalizacion.png) |
| Registros por episodio | `D_episodios.csv` (Euler) y su réplica RK4. Huella SHA-256 del archivo Euler: `d44698f9…84c86d698f7` |
| Acta de congelación y manifiesto | Firmados el 08/12/2026 por los tesistas y la asesora; anexos de la tesis |

Como en las entregas anteriores, el paquete de simulación, las políticas entrenadas y los archivos de episodios no se publican mientras la tesis esté en desarrollo.
