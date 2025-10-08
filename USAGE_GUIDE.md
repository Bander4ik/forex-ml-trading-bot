# 📘 Посібник з використання Forex ML Trading System

## 🚀 Швидкий старт

### 1. Встановлення залежностей

```bash
pip install -r requirements.txt
```

### 2. Найпростіший спосіб - Швидкий старт

```bash
python quick_start.py
```

Цей скрипт автоматично:
- Завантажить історичні дані EUR/USD
- Створить технічні індикатори
- Навчить модель машинного навчання
- Проведе бектестинг
- Згенерує поточний торговий сигнал

### 3. Інтерактивний режим

```bash
python main.py
```

Оберіть один з режимів:
1. **Навчання моделі** - навчити нову модель на історичних даних
2. **Генерація сигналу** - отримати торговий сигнал для поточного моменту
3. **Бектестинг** - протестувати стратегію на історії
4. **Повний цикл** - виконати всі кроки послідовно

---

## 📚 Детальна документація

### Завантаження даних

```python
from src.data_loader import ForexDataLoader

loader = ForexDataLoader()

# Завантаження EUR/USD за останній рік з інтервалом 1 година
data = loader.load_data('EURUSD=X', period='1y', interval='1h')

# Інші валютні пари
data_gbp = loader.load_data('GBPUSD=X', period='6mo', interval='1h')
data_jpy = loader.load_data('USDJPY=X', period='2y', interval='1d')

# Отримання останніх даних для реального часу
latest = loader.get_latest_data('EURUSD=X', bars=100)
```

**Доступні інтервали:** `1m`, `5m`, `15m`, `30m`, `1h`, `1d`, `1wk`, `1mo`

**Доступні періоди:** `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `max`

### Створення технічних індикаторів

```python
from src.feature_engineering import FeatureEngineer

engineer = FeatureEngineer()
features_df = engineer.create_features(data)
```

Автоматично створюються:
- **Ковзні середні:** SMA, EMA (5, 10, 20, 50, 100, 200 періодів)
- **RSI:** Relative Strength Index (7, 14, 21 періодів)
- **MACD:** Moving Average Convergence Divergence
- **Bollinger Bands:** Смуги Боллінджера (20, 50 періодів)
- **ATR:** Average True Range
- **Stochastic:** Стохастичний осцилятор
- **OBV:** On-Balance Volume
- **ADX:** Average Directional Index
- **CCI:** Commodity Channel Index
- **Momentum індикатори:** ROC, Momentum
- **Волатильність**
- **Часові ознаки:** година, день тижня, місяць

### Навчання моделі

```python
from src.model import TradingModel

# Random Forest (рекомендовано)
model = TradingModel(model_type='random_forest')
metrics = model.train(features_df, test_size=0.2)

# Або Gradient Boosting
model = TradingModel(model_type='gradient_boosting')
metrics = model.train(features_df)

# Збереження моделі
model.save_model('models/my_model.pkl')

# Завантаження моделі
model.load_model('models/my_model.pkl')
```

### Генерація торгових сигналів

```python
from src.signal_generator import SignalGenerator

generator = SignalGenerator(model, confidence_threshold=0.6)

# Простий сигнал
signal = generator.generate_signal(features_df)
print(signal)  # 'BUY', 'SELL' або 'HOLD'

# Сигнал з впевненістю
signal, confidence = generator.generate_signal(features_df, return_confidence=True)
print(f"{signal} ({confidence:.1%})")

# Детальна інформація
detailed = generator.get_detailed_signal(features_df)
print(detailed)
```

### Бектестинг

```python
from src.backtester import Backtester

backtester = Backtester(
    model, 
    initial_capital=10000,
    commission=0.0001,  # 0.01% комісія
    slippage=0.0001     # 0.01% проковзування
)

# Запуск бектестингу
results = backtester.run(features_df)

# Візуалізація результатів
backtester.plot_results(save_path='backtest.png')

# Експорт результатів
backtester.export_results('results.csv')

# Статистика угод
trades_df = backtester.get_trade_statistics()
```

### Торгова стратегія з ризик-менеджментом

```python
from src.signal_generator import TradingStrategy

strategy = TradingStrategy(
    signal_generator,
    risk_per_trade=0.02,  # 2% ризику на угоду
    max_positions=3       # Максимум 3 відкритих позиції
)

# Перевірка умов входу
should_enter, signal, confidence = strategy.should_enter_trade(
    features_df, 
    min_confidence=0.7
)

if should_enter:
    # Розрахунок розміру позиції
    position_size = strategy.calculate_position_size(
        capital=10000,
        entry_price=1.0850,
        stop_loss_pct=0.02
    )
    
    # Розрахунок стоп-лосу та тейк-профіту
    stop_loss, take_profit = strategy.calculate_stop_loss_take_profit(
        entry_price=1.0850,
        signal='BUY',
        atr=0.0015,
        risk_reward_ratio=2
    )
```

---

## 🎯 Приклади використання

### Приклад 1: Швидка перевірка сигналу

```python
from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.model import TradingModel
from src.signal_generator import SignalGenerator

# Завантаження даних
loader = ForexDataLoader()
data = loader.get_latest_data('EURUSD=X', bars=300)

# Створення ознак
engineer = FeatureEngineer()
features_df = engineer.create_features(data)

# Завантаження моделі
model = TradingModel()
model.load_model('models/forex_model.pkl')

# Генерація сигналу
generator = SignalGenerator(model)
signal = generator.generate_signal(features_df)

print(f"Сигнал: {signal}")
```

### Приклад 2: Робота з кількома парами

```python
symbols = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']

for symbol in symbols:
    data = loader.load_data(symbol, period='6mo')
    features_df = engineer.create_features(data)
    
    model = TradingModel()
    model.train(features_df)
    model.save_model(f'models/{symbol}.pkl')
    
    generator = SignalGenerator(model)
    signal = generator.generate_signal(features_df)
    
    print(f"{symbol}: {signal}")
```

### Приклад 3: Оптимізація гіперпараметрів

```python
model = TradingModel(model_type='random_forest')
best_params = model.optimize_hyperparameters(features_df)
print(f"Найкращі параметри: {best_params}")
```

---

## 📊 Інтерпретація результатів

### Торгові сигнали

- **BUY** - Рекомендація купувати (очікується зростання ціни)
- **SELL** - Рекомендація продавати (очікується падіння ціни)
- **HOLD** - Утримувати позицію або не входити в ринок

### Впевненість (Confidence)

- **> 70%** - Високий рівень впевненості, сильний сигнал
- **60-70%** - Середній рівень впевненості
- **< 60%** - Низький рівень впевненості (за замовчуванням → HOLD)

### Метрики бектестингу

- **Total Return** - Загальна прибутковість стратегії
- **Win Rate** - Відсоток прибуткових угод
- **Profit Factor** - Співвідношення прибутку до збитку (> 1.5 добре)
- **Sharpe Ratio** - Співвідношення прибутку до ризику (> 1 добре)
- **Max Drawdown** - Максимальне падіння капіталу

### Метрики моделі

- **Accuracy** - Загальна точність класифікації
- **Precision** - Точність позитивних прогнозів
- **Recall** - Повнота виявлення позитивних класів
- **F1-Score** - Гармонійне середнє Precision та Recall

---

## ⚙️ Налаштування

### Зміна порогу впевненості

```python
# Більш консервативний підхід (менше сигналів, але надійніші)
generator = SignalGenerator(model, confidence_threshold=0.75)

# Більш агресивний підхід (більше сигналів)
generator = SignalGenerator(model, confidence_threshold=0.55)
```

### Налаштування параметрів моделі

Відредагуйте `src/model.py`:

```python
self.model = RandomForestClassifier(
    n_estimators=300,      # Збільшити для кращої точності
    max_depth=20,          # Глибина дерев
    min_samples_split=5,   # Мінімум зразків для розділення
    class_weight='balanced' # Балансування класів
)
```

### Зміна технічних індикаторів

Відредагуйте `src/feature_engineering.py` для додавання власних індикаторів.

---

## 🔧 Troubleshooting

### Помилка: "Модель не знайдена"

Спочатку навчіть модель:
```bash
python main.py
# Оберіть опцію 1 (Навчання моделі)
```

### Помилка завантаження даних

Перевірте інтернет-з'єднання та символ валютної пари. Використовуйте формат:
- `EURUSD=X` для EUR/USD
- `GBPUSD=X` для GBP/USD
- `USDJPY=X` для USD/JPY

### Низька точність моделі

1. Збільште період навчальних даних (`period='2y'`)
2. Використайте менший інтервал (`interval='30m'`)
3. Оптимізуйте гіперпараметри
4. Додайте більше технічних індикаторів

---

## ⚠️ Застереження

**ВАЖЛИВО:** Ця система призначена виключно для навчальних та дослідницьких цілей.

- Торгівля на валютному ринку несе високі ризики
- Минулі результати не гарантують майбутніх прибутків
- Завжди проводьте власне дослідження
- Не інвестуйте кошти, які не можете дозволити собі втратити
- Консультуйтесь з фінансовими експертами перед реальною торгівлею

---

## 📞 Підтримка

Для питань та пропозицій створіть issue в репозиторії проекту.

**Успішної торгівлі! 🚀📈**
