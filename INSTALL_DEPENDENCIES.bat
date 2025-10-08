@echo off
chcp 65001 >nul
title Встановлення залежностей
color 0E

echo ========================================
echo    ВСТАНОВЛЕННЯ ЗАЛЕЖНОСТЕЙ
echo ========================================
echo.

REM Перевірка Python
python --version
if errorlevel 1 (
    echo.
    echo [ПОМИЛКА] Python не знайдено!
    echo Встановіть Python 3.8+ з https://www.python.org/
    echo.
    pause
    exit /b 1
)

echo.
echo Встановлення pip (якщо потрібно)...
python -m pip install --upgrade pip

echo.
echo ========================================
echo    ВСТАНОВЛЕННЯ ПАКЕТІВ...
echo ========================================
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ПОМИЛКА] Не вдалося встановити деякі пакети
    echo.
) else (
    echo.
    echo ========================================
    echo    УСПІШНО ВСТАНОВЛЕНО!
    echo ========================================
    echo.
)

echo Перевірка встановлення...
python -c "import pandas; import sklearn; import yfinance; print('[OK] Всі бібліотеки встановлені!')"

echo.
pause
