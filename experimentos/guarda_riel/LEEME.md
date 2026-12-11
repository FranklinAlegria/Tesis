# Exploratorio: protección de riel en los híbridos (27/11/2026)

**No forma parte de E1–E5 ni del paquete congelado `ct` v14c.** Es una exploración posterior a ver los fallos de E2–E4.

## Hallazgo de partida
De los 75 episodios sin pulso en que DDPG–LQR no alcanza 30 s de estabilidad, 71 terminan porque la política DDPG saca el carro del riel durante el levantamiento (política 904 en ~0,9 s; 905 en ~8 s). Solo 4 (política 903, con latencia de 40 ms) llegan al final sin capturar.
La referencia Energía–LQR/ISMC ya trae un frenado de riel (energia_v05.py); los híbridos con DDPG no.

## Qué se probó
- `GUARDA-LQR / GUARDA-ISMC`: el mismo híbrido, con el frenado de riel de energia_v05.py (margen 0,38 m; frenado 6 m/s²) aplicado a la orden de DDPG solo durante el levantamiento. Sin ajustar ningún parámetro.
- `RESP-LQR / RESP-ISMC`: lo anterior más respaldo energético si pasan 20 s sin modo local.
Mismas 8 políticas, ganancias, supervisor, 17 configuraciones de E2–E4, semillas 8700–8704, con y sin pulso común: 5 440 episodios.

## Resultado (sin pulso, 680 episodios pareados por arquitectura)
| | DDPG–LQR | GUARDA–LQR | DDPG–ISMC | GUARDA–ISMC |
|---|---|---|---|---|
| Éxito (S_max ≥ 30 s) | 89,0 % | 99,4 % | 88,2 % | 99,1 % |
| S_max medio | 99,5 s | 111,0 s | 98,8 s | 110,5 s |
| Salidas de riel | 10,4 % | 0 % | 10,4 % | 0 % |
| Fallos previos recuperados | — | 72 de 75 | — | 76 de 80 |
Diferencia por política (n = 8): +11,5 s (p = 0,11) con LQR y +11,7 s (p = 0,06) con ISMC; casi toda proviene de las políticas 904 (+73 s) y 905 (+18 s).
Recuperación tras el pulso común: 87,2 % → 99,1 % (LQR) y 86,1 % → 98,8 % (ISMC).
El respaldo energético no añade nada sobre la guarda (diferencia ≈ 0 s).

## Límites
- Diseñado después de ver los datos de desarrollo y evaluado con las mismas semillas: es optimista.
- No es significativo con n = 8, porque el beneficio se concentra en dos políticas.
- Ejecutado en un entorno Linux de trabajo (PyTorch 2.15.0), no en `cartpole_v14`; las cifras oficiales exigen repetirlo en la laptop.
- No se ha probado con RK4 ni en configuraciones reservadas.

Archivos: `guarda_respaldo.py` (controlador y corrida). Requiere el paquete de simulación `ct` y los puntos de control de las políticas, que no se publican en este repositorio (variables de entorno `CT_DIR` y `MODELOS_DIR`). Los resultados se muestran en [`entregas/semana-11-mejora-modelo/Avance_semana11_mejora_modelo.ipynb`](../../entregas/semana-11-mejora-modelo/Avance_semana11_mejora_modelo.ipynb).
