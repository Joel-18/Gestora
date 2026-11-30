@echo off
title ERP Sistema - Gestión Empresarial
cd /d "%~dp0"

echo.
echo ==========================================
echo   ERP Sistema - Gestión Empresarial
echo ==========================================
echo.

echo Verificando entorno Python...
python --version
if errorlevel 1 (
    echo.
    error Python no encontrado. Por favor, instala Python 3.12+.
)

echo.
echo Instalando dependencias (solo primera vez)...
python -m pip install -r requirements.txt 2>&1 | find "Successfully" >nul
if errorlevel 0 (
    echo.Dependencias instaladas correctamente.
) else (
    echo.Advertencia: Algunos paquetes pueden no instalarse correctamente.
)

echo.
echo Iniciando servidor ERP...
echo.
echo La aplicación se abrirá en: http://127.0.0.1:5000
echo.
echo Credenciales de acceso:
echo   Admin: admin / admin123
echo   Gerente: gerente / gerente123
echo   Usuario: usuario / usuario123
echo   Consultor: consultor / consultor123
echo.

python run_dev.py

pause