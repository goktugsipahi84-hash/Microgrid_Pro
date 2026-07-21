@echo off
setlocal
title Microgrid Pro Baslatiliyor...

cd /d "%~dp0"

echo.
echo ==========================================
echo        MICROGRID PRO BASLATICI
echo ==========================================
echo.

if not exist "app.py" (
    echo [HATA] app.py bulunamadi.
    echo Bu dosyayi Microgrid_Pro klasorunun icine koymalisin.
    echo.
    pause
    exit /b 1
)

set "PYTHON_CMD="

if exist "venv\Scripts\python.exe" (
    set "PYTHON_CMD=venv\Scripts\python.exe"
) else if exist ".venv\Scripts\python.exe" (
    set "PYTHON_CMD=.venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo [HATA] Python bulunamadi.
        echo Python'i kurup tekrar dene.
        echo.
        pause
        exit /b 1
    )
    set "PYTHON_CMD=python"
)

echo [BILGI] Kullanilan Python: %PYTHON_CMD%
echo [BILGI] Microgrid Pro baslatiliyor...
echo.

"%PYTHON_CMD%" -m streamlit run app.py

if errorlevel 1 (
    echo.
    echo [HATA] Uygulama baslatilamadi.
    echo Gerekli paketler eksik olabilir.
    echo Su komutu proje klasorunde calistir:
    echo.
    echo     %PYTHON_CMD% -m pip install -r requirements.txt
    echo.
    pause
)

endlocal
