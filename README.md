#  Forex ML Trading System - Інтелектуальна Торгова Система

##  Повна система з машинним навчанням, пам'яттю та автономним самонавчанням 

**Професійна система машинного навчання для аналізу валютного ринку та генерації торгових сигналів**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3%2B-orange)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-Educational-green)](LICENSE)

---

## 📋 Зміст

- [Огляд](#-огляд)
- [Особливості](#-особливості)
- [Швидкий старт](#-швидкий-старт)
- [Встановлення](#-встановлення)
- [Використання](#-використання)
- [Технічні індикатори](#-технічні-індикатори)
- [Архітектура](#-архітектура)
- [Документація](#-документація)
- [Приклади](#-приклади)
- [FAQ](#-faq)
- [Застереження](#️-застереження)

---

## 🎯 Огляд

**Forex ML Trading System** - це повнофункціональна система для автоматизованого аналізу валютного ринку з використанням машинного навчання. Система аналізує історичні дані, розраховує технічні індикатори та генерує торгові сигнали (BUY/SELL/HOLD) з високою точністю.

### Для кого ця система?

- 📚 **Студенти** - вивчення машинного навчання в фінансах
- 💼 **Трейдери** - автоматизація технічного аналізу
- 🔬 **Дослідники** - експерименти з торговими стратегіями
- 👨‍💻 **Розробники** - база для власних торгових систем

---

## ✨ Особливості

### 🔥 Основні можливості

- **📊 Завантаження даних** - Автоматичне завантаження історичних даних з Yahoo Finance
- **📈 Технічний аналіз** - 50+ технічних індикаторів (RSI, MACD, Bollinger Bands, тощо)
- **🧠 Machine Learning** - Random Forest та Gradient Boosting моделі
- **🎯 Торгові сигнали** - Генерація сигналів BUY/SELL/HOLD з рівнем впевненості
- **🕐 Прогноз на час** - **НОВЕ!** Прогнозування ціни на конкретний час (наприклад: о 20:45 ціна буде 1.0865)
- **📉 Бектестинг** - Тестування стратегії на історичних даних
- **💰 Ризик-менеджмент** - Розрахунок розміру позиції, стоп-лосу та тейк-профіту
- **📊 Візуалізація** - Інтерактивні графіки та звіти
- **⚙️ Налаштування** - Гнучка конфігурація всіх параметрів

### 🎨 Технічні переваги

- ✅ Модульна архітектура
- ✅ Повна документація українською мовою
- ✅ Готові приклади використання
- ✅ Jupyter notebooks для аналізу
- ✅ Підтримка кількох валютних пар
- ✅ Експорт результатів у CSV
- ✅ Збереження та завантаження моделей

---

## 🚀 Швидкий старт

### Варіант 1: Класичні сигнали BUY/SELL

```bash
# 1. Встановлення залежностей
pip install -r requirements.txt

# 2. Запуск швидкого старту
python quick_start.py
```

Система автоматично:
- ✅ Завантажить дані EUR/USD за 5 років
- ✅ Створить 60+ технічних індикаторів
- ✅ Навчить модель Random Forest
- ✅ Проведе бектестинг
- ✅ Згенерує поточний торговий сигнал

### Варіант 2: Прогноз ціни на конкретний час 🕐 **НОВЕ!**

```bash
# Прогноз: зараз 19:55, яка буде ціна о 20:45?
python time_prediction.py
```

Або подвійний клік на: **`RUN_TIME_PREDICTION.bat`**

Система покаже:
- ⏰ Поточний час та ціна
- 🔮 Прогноз на конкретний час (наприклад, через 50 хвилин)
- 📈 Очікувану зміну ціни
- 🎯 Напрямок руху (ВГОРУ/ВНИЗ/БОКОВИК)

**Детальна інструкція:** [TIMEFRAME_GUIDE.md](TIMEFRAME_GUIDE.md)

---

## 📦 Встановлення

### Системні вимоги

- Python 3.8 або вище
- 4 GB RAM (рекомендовано 8 GB)
- Інтернет-з'єднання

### Крок 1: Клонування репозиторію

```bash
cd C:\Users\cupak\CascadeProjects\forex-ml-trading
```

### Крок 2: Створення віртуального середовища (рекомендовано)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Крок 3: Встановлення залежностей

```bash
pip install -r requirements.txt
```

### Крок 4: Перевірка встановлення

```bash
python -c "import pandas; import sklearn; import yfinance; print('✓ Успішно!')"
```

📖 **Детальна інструкція:** [INSTALL.md](INSTALL.md)

---

## 💻 Використання

### Варіант 1: Інтерактивний режим (найпростіший)

```bash
python main.py
```

Оберіть один з режимів:
1. **Навчання моделі** - навчити нову модель
2. **Генерація сигналу** - отримати торговий сигнал
3. **Бектестинг** - протестувати стратегію
4. **Повний цикл** - виконати всі кроки

### Варіант 2: Програмне використання

#### Базовий приклад

```python
from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.model import TradingModel
from src.signal_generator import SignalGenerator

# Завантаження даних
loader = ForexDataLoader()
data = loader.load_data('EURUSD=X', period='1y', interval='1h')

# Створення ознак
engineer = FeatureEngineer()
features_df = engineer.create_features(data)

# Навчання моделі
model = TradingModel(model_type='random_forest')
model.train(features_df)

# Генерація сигналу
generator = SignalGenerator(model, confidence_threshold=0.6)
signal = generator.generate_signal(features_df)

print(f"Сигнал: {signal}")  # BUY, SELL або HOLD
```

#### Детальний сигнал з ймовірностями

```python
detailed = generator.get_detailed_signal(features_df)

print(f"Сигнал: {detailed['signal']}")
print(f"Впевненість: {detailed['confidence']:.1%}")
print(f"Ймовірності:")
print(f"  BUY:  {detailed['probabilities']['BUY']:.1%}")
print(f"  HOLD: {detailed['probabilities']['HOLD']:.1%}")
print(f"  SELL: {detailed['probabilities']['SELL']:.1%}")
```

#### Бектестинг стратегії

```python
from src.backtester import Backtester

backtester = Backtester(
    model, 
    initial_capital=10000,
    commission=0.0001,
    slippage=0.0001
)

results = backtester.run(features_df)
backtester.plot_results(save_path='backtest.png')
```

#### Торгова стратегія з ризик-менеджментом

```python
from src.signal_generator import TradingStrategy

strategy = TradingStrategy(
    signal_generator,
    risk_per_trade=0.02,  # 2% ризику на угоду
    max_positions=3
)

# Перевірка умов входу
should_enter, signal, confidence = strategy.should_enter_trade(
    features_df, 
    min_confidence=0.7
)

if should_enter:
    # Розрахунок параметрів угоди
    position_size = strategy.calculate_position_size(
        capital=10000,
        entry_price=1.0850,
        stop_loss_pct=0.02
    )
    
    stop_loss, take_profit = strategy.calculate_stop_loss_take_profit(
        entry_price=1.0850,
        signal='BUY',
        atr=0.0015,
        risk_reward_ratio=2
    )
    
    print(f"Розмір позиції: {position_size:.2f}")
    print(f"Stop Loss: {stop_loss:.5f}")
    print(f"Take Profit: {take_profit:.5f}")
```

### Варіант 3: Приклади використання

```bash
python example_usage.py
```

Доступні приклади:
1. Базове навчання моделі
2. Генерація торгових сигналів
3. Бектестинг стратегії
4. Робота з кількома валютними парами
5. Торгова стратегія з ризик-менеджментом
6. Порівняння моделей

📖 **Повний посібник:** [USAGE_GUIDE.md](USAGE_GUIDE.md)

---

## 📊 Технічні індикатори

Система автоматично розраховує 80+ технічних індикаторів:

### Трендові індикатори
- **SMA** (Simple Moving Average) - 5, 10, 20, 50, 100, 200 періодів
- **EMA** (Exponential Moving Average) - 5, 10, 20, 50, 100, 200 періодів

### Осцилятори
- **RSI** (Relative Strength Index) - 7, 14, 21 періодів
- **Stochastic Oscillator** - %K та %D
- **CCI** (Commodity Channel Index)

### Індикатори волатильності
- **Bollinger Bands** - 20, 50 періодів
- **ATR** (Average True Range) - 14, 20 періодів

### Індикатори моментуму
- **MACD** (Moving Average Convergence Divergence)
- **ROC** (Rate of Change) - 1, 5, 10, 20 періодів
- **Momentum** - 1, 5, 10, 20 періодів

### Індикатори обсягу
- **OBV** (On-Balance Volume)
- **Volume Ratio**

### Індикатори сили тренду
- **ADX** (Average Directional Index)

### Додаткові ознаки
- Відстань до максимуму/мінімуму
- Волатильність
- Часові ознаки (година, день тижня, місяць)
- Кут нахилу тренду

---

## 🏗️ Архітектура

```
forex-ml-trading/
│
├── src/                           # Вихідний код
│   ├── __init__.py               # Ініціалізація пакету
│   ├── data_loader.py            # Завантаження історичних даних
│   ├── technical_indicators.py   # Розрахунок технічних індикаторів
│   ├── feature_engineering.py    # Створення ознак для ML
│   ├── model.py                  # ML моделі (Random Forest, Gradient Boosting)
│   ├── signal_generator.py       # Генерація торгових сигналів
│   └── backtester.py             # Бектестинг стратегії
│
├── models/                        # Збережені моделі
├── data/                          # Кеш історичних даних
├── notebooks/                     # Jupyter notebooks
│   └── analysis_example.ipynb    # Приклад аналізу
│
├── main.py                        # Головний скрипт (інтерактивний режим)
├── quick_start.py                 # Швидкий старт
├── example_usage.py               # Приклади використання
├── config.py                      # Конфігурація системи
│
├── requirements.txt               # Залежності Python
├── README.md                      # Цей файл
├── USAGE_GUIDE.md                # Детальний посібник
├── INSTALL.md                    # Інструкція з встановлення
└── TEST_SYSTEM.md                # Тестування системи
```

### Потік даних

```
Історичні дані (Yahoo Finance)
         ↓
   Data Loader
         ↓
Технічні індикатори
         ↓
  Feature Engineering
         ↓
   ML Model (Random Forest)
         ↓
  Signal Generator
         ↓
Торгові сигнали (BUY/SELL/HOLD)
```

---

## 📚 Документація

- **[INSTALL.md](INSTALL.md)** - Детальна інструкція з встановлення
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)** - Повний посібник користувача
- **[TEST_SYSTEM.md](TEST_SYSTEM.md)** - Тестування компонентів
- **[config.py](config.py)** - Налаштування параметрів

---

## 🎓 Приклади

### Приклад 1: Швидка перевірка сигналу

```python
from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.model import TradingModel
from src.signal_generator import SignalGenerator

loader = ForexDataLoader()
data = loader.get_latest_data('EURUSD=X', bars=300)

engineer = FeatureEngineer()
features_df = engineer.create_features(data)

model = TradingModel()
model.load_model('models/forex_model.pkl')

generator = SignalGenerator(model)
signal = generator.generate_signal(features_df)

print(f"Сигнал: {signal}")
```

### Приклад 2: Аналіз кількох валютних пар

```python
symbols = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']

for symbol in symbols:
    data = loader.load_data(symbol, period='6mo')
    features_df = engineer.create_features(data)
    
    model = TradingModel()
    model.train(features_df)
    
    generator = SignalGenerator(model)
    signal = generator.generate_signal(features_df)
    
    print(f"{symbol}: {signal}")
```

### Приклад 3: Jupyter Notebook

Відкрийте `notebooks/analysis_example.ipynb` для інтерактивного аналізу з візуалізацією.

---

## ❓ FAQ

### Які валютні пари підтримуються?

Всі пари, доступні на Yahoo Finance:
- `EURUSD=X` - EUR/USD
- `GBPUSD=X` - GBP/USD
- `USDJPY=X` - USD/JPY
- `AUDUSD=X` - AUD/USD
- та інші...

### Яка точність моделі?

Залежить від даних та налаштувань, зазвичай 60-75% accuracy на тестових даних.

### Чи можна використовувати для реальної торгівлі?

**НІ!** Система призначена виключно для навчальних цілей. Торгівля на валютному ринку несе високі ризики.

### Як покращити точність моделі?

1. Збільшити період навчальних даних
2. Додати більше технічних індикаторів
3. Оптимізувати гіперпараметри
4. Використати ансамблі моделей

### Чи потрібен API ключ?

Ні, система використовує безкоштовний API Yahoo Finance без необхідності реєстрації.

---

## ⚠️ Застереження

**ВАЖЛИВО:** Ця система призначена виключно для навчальних та дослідницьких цілей.

- ❌ Торгівля на валютному ринку несе високі ризики
- ❌ Минулі результати не гарантують майбутніх прибутків
- ❌ Не інвестуйте кошти, які не можете дозволити собі втратити
- ✅ Завжди проводьте власне дослідження
- ✅ Консультуйтесь з фінансовими експертами перед реальною торгівлею

**Автори не несуть відповідальності за будь-які фінансові втрати, пов'язані з використанням цієї системи.**

---

## 📄 Ліцензія

Цей проект призначений для навчальних цілей. Використовуйте на власний ризик.

---

## 🤝 Внесок

Якщо ви знайшли помилку або маєте пропозицію щодо покращення, створіть issue або pull request.

---

## 📞 Контакти

Для питань та пропозицій створіть issue в репозиторії проекту.

---

**Успішного навчання та торгівлі! 🚀📈**

*Зроблено з ❤️ для спільноти трейдерів та ML-ентузіастів*
