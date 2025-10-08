# 🧪 Тестування системи

## Швидкий тест

Після встановлення запустіть:

```bash
python quick_start.py
```

Система автоматично протестує всі компоненти.

## Ручне тестування компонентів

### 1. Тест завантаження даних

```python
from src.data_loader import ForexDataLoader

loader = ForexDataLoader()
data = loader.load_data('EURUSD=X', period='1mo', interval='1h')
print(f"✓ Завантажено {len(data)} записів")
```

### 2. Тест технічних індикаторів

```python
from src.feature_engineering import FeatureEngineer

engineer = FeatureEngineer()
features = engineer.create_features(data)
print(f"✓ Створено {len(features.columns)} ознак")
```

### 3. Тест моделі

```python
from src.model import TradingModel

model = TradingModel()
metrics = model.train(features, test_size=0.2)
print(f"✓ Точність: {metrics['test_accuracy']:.2%}")
```

### 4. Тест генерації сигналів

```python
from src.signal_generator import SignalGenerator

generator = SignalGenerator(model)
signal = generator.generate_signal(features)
print(f"✓ Сигнал: {signal}")
```

Якщо всі тести пройшли успішно - система готова до роботи! ✅
