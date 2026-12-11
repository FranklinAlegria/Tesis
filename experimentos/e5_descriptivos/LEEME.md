# Descriptivos de la prueba reservada E5 (10/12/2026)

**Solo lee resultados ya guardados: no simula, no entrena y no modifica la carpeta congelada de E5.**

- Fuente: registros por episodio de E5 (`D_episodios.csv`, Euler, y su réplica RK4), generados el 08/12/2026 con el código congelado v14f.
- Calcula: resultados por arquitectura e integrador, por configuración, por política, latencias de hasta 40 ms frente a 60–80 ms, tipos de recuperación tras el pulso, referencias energéticas con Euler y RK4, y composición de la referencia nominal.
- Genera la figura `fig_E5_generalizacion.png`.

Uso: doble clic en `CORRER_DESCRIPTIVOS_E5.bat` (entorno `cartpole_v14`). Tarda unos segundos. Las salidas quedan en `resultados\`.

Los registros por episodio y el paquete de simulación no se publican en este repositorio. Las tablas y la interpretación están en [`entregas/semana-13-ultimo-sprint/Ultimo_sprint_semana13.md`](../../entregas/semana-13-ultimo-sprint/Ultimo_sprint_semana13.md).
