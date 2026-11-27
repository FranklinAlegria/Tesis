@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" "%USERPROFILE%\anaconda3"
call conda activate cartpole_v14
echo Comparacion estandarizada DDPG vs TD3: 16 entrenamientos + evaluacion (aprox. 30-40 min).
echo Si se corta, vuelva a ejecutarlo: continua donde quedo.
python comparar_ddpg_td3.py --workers 8
if errorlevel 1 (
  echo ERROR. Revise resultados\avance.log
  pause
  exit /b 1
)
echo.
echo Terminado. Resultados en la carpeta resultados (RESUMEN.txt).
pause
