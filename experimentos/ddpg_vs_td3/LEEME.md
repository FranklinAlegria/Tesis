# Exploratorio: comparación estandarizada DDPG vs TD3 (27/11/2026)

**No forma parte de E1–E5 ni del código congelado.** Usa el paquete `ct` v14c de `04_Simulacion_CartPole` sin modificarlo.

- DDPG y TD3 se entrenan desde cero con las mismas 8 semillas (2001–2008) y la misma configuración que las políticas de la tesis (entorno, recompensa R2, currículo N5, red 128×128, 160 000 pasos, selección por validación). Solo cambia el algoritmo.
- TD3: valores por defecto de Stable-Baselines3 (dos críticos, `policy_delay=2`, ruido objetivo 0,2 con recorte 0,5).
- Cada política se evalúa sola, con LQR y con ISMC: 9 configuraciones de planta, semillas 8700–8704.

Uso: doble clic en `CORRER_DDPG_vs_TD3.bat` (entorno `cartpole_v14`, 8 procesos). Salidas en `resultados\`: `RESUMEN.txt`, `episodios.csv`, `seleccion.csv`, `validacion.csv`, `politicas\`, `avance.log`.

## Resultado (27/11/2026, 8 semillas, condición nominal sin pulso)

| Política | DDPG | TD3 | TD3 − DDPG | p |
|---|---|---|---|---|
| Sola | 10,3 s | 41,5 s | +31,2 s | 0,19 |
| Con LQR | 101,8 s | 80,4 s | −21,5 s | 0,40 |
| Con ISMC | 101,8 s | 80,4 s | −21,5 s | 0,40 |

TD3 no mejora a DDPG de forma reproducible. El paquete `ct` y las políticas entrenadas no se publican en este repositorio; las tablas y figuras están en [`entregas/semana-11-mejora-modelo/Avance_semana11_mejora_modelo.ipynb`](../../entregas/semana-11-mejora-modelo/Avance_semana11_mejora_modelo.ipynb).
