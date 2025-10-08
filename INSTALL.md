# 🚀 Інструкція з встановлення Forex ML Trading System

## Системні вимоги

- **Python:** 3.8 або вище
- **ОС:** Windows, macOS, Linux
- **RAM:** Мінімум 4 GB (рекомендовано 8 GB)
- **Диск:** 500 MB вільного місця
- **Інтернет:** Для завантаження історичних даних

---

## Крок 1: Встановлення Python

### Windows

1. Завантажте Python з [python.org](https://www.python.org/downloads/)
2. Під час встановлення **обов'язково** відмітьте "Add Python to PATH"
3. Перевірте встановлення:
```bash
python --version
```

### macOS

```bash
# Використовуючи Homebrew
brew install python3
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3 python3-pip
```

---

## Крок 2: Клонування/Завантаження проекту

Якщо ви вже знаходитесь в директорії проекту, пропустіть цей крок.

```bash
cd C:\Users\cupak\CascadeProjects\forex-ml-trading
```

---

## Крок 3: Створення віртуального середовища (рекомендовано)

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

Після активації ви побачите `(venv)` перед командним рядком.

---

## Крок 4: Встановлення залежностей

```bash
pip install -r requirements.txt
```

Це встановить всі необхідні бібліотеки:
- numpy
- pandas
- scikit-learn
- yfinance
- ta
- matplotlib
- seaborn
- joblib

### Можливі проблеми

**Помилка: "pip not found"**
```bash
python -m pip install --upgrade pip
```

**Помилка встановлення пакетів на Windows**
```bash
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```

**Повільне встановлення**
```bash
pip install -r requirements.txt --no-cache-dir
```

---

## Крок 5: Перевірка встановлення

Запустіть тестовий скрипт:

```bash
python -c "import pandas; import sklearn; import yfinance; print('✓ Всі бібліотеки встановлені успішно!')"
```

---

## Крок 6: Перший запуск

### Варіант 1: Швидкий старт (рекомендовано для початківців)

```bash
python quick_start.py
```

Цей скрипт автоматично:
- Завантажить дані
- Навчить модель
- Проведе бектестинг
- Згенерує сигнал

**Час виконання:** 5-10 хвилин (залежить від швидкості інтернету та потужності ПК)

### Варіант 2: Інтерактивний режим

```bash
python main.py
```

Оберіть потрібну опцію з меню.

### Варіант 3: Приклади використання

```bash
python example_usage.py
```

---

## Крок 7: Робота з Jupyter Notebook (опціонально)

Якщо ви хочете використовувати інтерактивні notebooks:

```bash
pip install jupyter
jupyter notebook
```

Відкрийте `notebooks/analysis_example.ipynb` в браузері.

---

## Структура проекту після встановлення

```
forex-ml-trading/
├── src/                        # Вихідний код
│   ├── data_loader.py         # Завантаження даних
│   ├── technical_indicators.py # Технічні індикатори
│   ├── feature_engineering.py  # Створення ознак
│   ├── model.py               # ML модель
│   ├── signal_generator.py    # Генерація сигналів
│   └── backtester.py          # Бектестинг
├── models/                    # Збережені моделі (створюється автоматично)
├── data/                      # Кеш даних (створюється автоматично)
├── notebooks/                 # Jupyter notebooks
├── main.py                    # Головний скрипт
├── quick_start.py             # Швидкий старт
├── example_usage.py           # Приклади
├── config.py                  # Конфігурація
├── requirements.txt           # Залежності
├── README.md                  # Опис проекту
├── USAGE_GUIDE.md            # Посібник користувача
└── INSTALL.md                # Ця інструкція
```

---

## Часті проблеми та рішення

### 1. Помилка: "ModuleNotFoundError: No module named 'src'"

**Рішення:**
```bash
# Переконайтесь, що ви в правильній директорії
cd C:\Users\cupak\CascadeProjects\forex-ml-trading

# Або додайте src до PYTHONPATH
set PYTHONPATH=%PYTHONPATH%;%CD%\src  # Windows
export PYTHONPATH=$PYTHONPATH:$(pwd)/src  # macOS/Linux
```

### 2. Помилка: "Cannot connect to Yahoo Finance"

**Рішення:**
- Перевірте інтернет-з'єднання
- Спробуйте пізніше (можливо, тимчасові проблеми з API)
- Використайте VPN, якщо Yahoo Finance заблоковано в вашій країні

### 3. Помилка: "Memory Error" під час навчання

**Рішення:**
- Зменшіть період даних: `period='6mo'` замість `period='2y'`
- Використайте більший інтервал: `interval='1d'` замість `interval='1h'`
- Закрийте інші програми для звільнення RAM

### 4. Повільна робота

**Рішення:**
- Зменшіть кількість дерев у Random Forest: `n_estimators=100`
- Використайте менше даних для навчання
- Відключіть крос-валідацію в `config.py`

### 5. Графіки не відображаються

**Рішення для Windows:**
```bash
pip install --upgrade matplotlib
```

**Рішення для macOS:**
```bash
pip install pyobjc-framework-Cocoa
```

---

## Оновлення системи

Для оновлення залежностей до останніх версій:

```bash
pip install --upgrade -r requirements.txt
```

---

## Видалення

### Видалення віртуального середовища

```bash
# Деактивуйте середовище
deactivate

# Видаліть папку venv
rm -rf venv  # macOS/Linux
rmdir /s venv  # Windows
```

### Повне видалення проекту

```bash
cd ..
rm -rf forex-ml-trading  # macOS/Linux
rmdir /s forex-ml-trading  # Windows
```

---

## Наступні кроки

Після успішного встановлення:

1. ✅ Прочитайте **README.md** для загального огляду
2. ✅ Перегляньте **USAGE_GUIDE.md** для детальних інструкцій
3. ✅ Запустіть **quick_start.py** для першого знайомства
4. ✅ Експериментуйте з **example_usage.py**
5. ✅ Налаштуйте параметри в **config.py**

---

## Підтримка

Якщо у вас виникли проблеми:

1. Перевірте цю інструкцію ще раз
2. Перегляньте розділ "Часті проблеми"
3. Перевірте версію Python: `python --version` (має бути 3.8+)
4. Перевірте встановлені пакети: `pip list`

---

## Додаткові ресурси

- **Документація scikit-learn:** https://scikit-learn.org/
- **Документація pandas:** https://pandas.pydata.org/
- **Yahoo Finance API:** https://pypi.org/project/yfinance/
- **Технічний аналіз:** https://technical-analysis-library-in-python.readthedocs.io/

---

**Успішного встановлення! 🎉**

Якщо все встановлено правильно, ви готові до торгівлі з ML! 🚀📈
