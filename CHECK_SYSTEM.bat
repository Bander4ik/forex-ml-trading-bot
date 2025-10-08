@echo off
chcp 65001 >nul
title Перевірка системи
color 0D

echo ╔═══════════════════════════════════════════════════════════════╗
echo ║         ПЕРЕВІРКА СИСТЕМИ - FOREX ML TRADING                  ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

echo [1/5] Перевірка Python...
python --version 2>nul
if errorlevel 1 (
    echo ❌ Python НЕ ЗНАЙДЕНО
    echo    Встановіть Python 3.8+ з https://www.python.org/
    echo.
    goto :error
) else (
    echo ✅ Python встановлено
)
echo.

echo [2/5] Перевірка pip...
python -m pip --version 2>nul
if errorlevel 1 (
    echo ❌ pip НЕ ЗНАЙДЕНО
    echo.
    goto :error
) else (
    echo ✅ pip встановлено
)
echo.

echo [3/5] Перевірка основних бібліотек...
python -c "import sys; print(f'Python версія: {sys.version}')" 2>nul
echo.

echo Перевірка numpy...
python -c "import numpy; print(f'✅ numpy {numpy.__version__}')" 2>nul || echo ❌ numpy не встановлено

echo Перевірка pandas...
python -c "import pandas; print(f'✅ pandas {pandas.__version__}')" 2>nul || echo ❌ pandas не встановлено

echo Перевірка scikit-learn...
python -c "import sklearn; print(f'✅ scikit-learn {sklearn.__version__}')" 2>nul || echo ❌ scikit-learn не встановлено

echo Перевірка yfinance...
python -c "import yfinance; print(f'✅ yfinance {yfinance.__version__}')" 2>nul || echo ❌ yfinance не встановлено

echo Перевірка matplotlib...
python -c "import matplotlib; print(f'✅ matplotlib {matplotlib.__version__}')" 2>nul || echo ❌ matplotlib не встановлено

echo Перевірка seaborn...
python -c "import seaborn; print(f'✅ seaborn {seaborn.__version__}')" 2>nul || echo ❌ seaborn не встановлено
echo.

echo [4/5] Перевірка структури проекту...
if exist "src\data_loader.py" (
    echo ✅ src\data_loader.py
) else (
    echo ❌ src\data_loader.py НЕ ЗНАЙДЕНО
)

if exist "src\model.py" (
    echo ✅ src\model.py
) else (
    echo ❌ src\model.py НЕ ЗНАЙДЕНО
)

if exist "requirements.txt" (
    echo ✅ requirements.txt
) else (
    echo ❌ requirements.txt НЕ ЗНАЙДЕНО
)
echo.

echo [5/5] Тестування імпорту модулів...
python -c "import sys; sys.path.insert(0, 'src'); from data_loader import ForexDataLoader; print('✅ Модулі імпортуються успішно')" 2>nul
if errorlevel 1 (
    echo ❌ Помилка імпорту модулів
    echo    Можливо, не встановлені залежності
    echo.
    echo Запустіть: INSTALL_DEPENDENCIES.bat
) else (
    echo ✅ Всі модулі працюють
)
echo.

echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                    ПЕРЕВІРКА ЗАВЕРШЕНА                        ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo Якщо всі пункти позначені ✅ - система готова до роботи!
echo.
goto :end

:error
echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                  ВИЯВЛЕНО ПРОБЛЕМИ                            ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo Рекомендації:
echo 1. Встановіть Python 3.8+ з https://www.python.org/
echo 2. Запустіть INSTALL_DEPENDENCIES.bat
echo 3. Перегляньте INSTALL.md для детальних інструкцій
echo.

:end
pause
