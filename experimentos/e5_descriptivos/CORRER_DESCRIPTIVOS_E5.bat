@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" "%USERPROFILE%\anaconda3"
call conda activate cartpole_v14
echo Descriptivos y figura de E5 (solo lee los resultados ya guardados; tarda unos segundos).
if not exist resultados mkdir resultados
python descriptivos_E5.py > resultados\descriptivos_E5.log 2>&1
if errorlevel 1 (
  echo ERROR. Revise resultados\descriptivos_E5.log
  pause
  exit /b 1
)
type resultados\descriptivos_E5.log
echo.
echo Terminado. Resultados en la carpeta resultados
pause
