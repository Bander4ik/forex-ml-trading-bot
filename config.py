"""
Конфігураційний файл для налаштування системи
"""

# ===== НАЛАШТУВАННЯ ДАНИХ =====
DATA_CONFIG = {
    # Валютні пари для аналізу
    'symbols': ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X'],
    
    # Основна валютна пара за замовчуванням
    'default_symbol': 'EURUSD=X',
    
    # Період історичних даних
    'period': '2y',  # '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'
    
    # Інтервал даних
    'interval': '1h',  # '1m', '5m', '15m', '30m', '1h', '1d', '1wk', '1mo'
    
    # Кількість барів для реального часу
    'realtime_bars': 300,
}

# ===== НАЛАШТУВАННЯ МОДЕЛІ =====
MODEL_CONFIG = {
    # Тип моделі
    'model_type': 'random_forest',  # 'random_forest' або 'gradient_boosting'
    
    # Розмір тестової вибірки
    'test_size': 0.2,
    
    # Random Forest параметри
    'random_forest': {
        'n_estimators': 200,
        'max_depth': 15,
        'min_samples_split': 10,
        'min_samples_leaf': 5,
        'max_features': 'sqrt',
        'random_state': 42,
        'n_jobs': -1,
        'class_weight': 'balanced'
    },
    
    # Gradient Boosting параметри
    'gradient_boosting': {
        'n_estimators': 200,
        'learning_rate': 0.1,
        'max_depth': 5,
        'min_samples_split': 10,
        'min_samples_leaf': 5,
        'random_state': 42
    },
    
    # Шлях для збереження моделей
    'models_dir': 'models',
}

# ===== НАЛАШТУВАННЯ ТЕХНІЧНИХ ІНДИКАТОРІВ =====
INDICATORS_CONFIG = {
    # Періоди для ковзних середніх
    'sma_periods': [5, 10, 20, 50, 100, 200],
    'ema_periods': [5, 10, 20, 50, 100, 200],
    
    # RSI періоди
    'rsi_periods': [7, 14, 21],
    
    # MACD параметри
    'macd': {
        'fast': 12,
        'slow': 26,
        'signal': 9
    },
    
    # Bollinger Bands
    'bollinger_periods': [20, 50],
    'bollinger_std': 2,
    
    # ATR періоди
    'atr_periods': [14, 20],
    
    # Stochastic
    'stochastic_period': 14,
    'stochastic_smooth': 3,
    
    # ADX період
    'adx_period': 14,
    
    # CCI період
    'cci_period': 20,
}

# ===== НАЛАШТУВАННЯ ОЗНАК =====
FEATURES_CONFIG = {
    # Періоди для momentum індикаторів
    'roc_periods': [1, 5, 10, 20],
    'momentum_periods': [1, 5, 10, 20],
    
    # Періоди для волатильності
    'volatility_periods': [5, 10, 20],
    
    # Періоди для відстані до high/low
    'distance_periods': [20, 50],
    
    # Періоди для тренду
    'trend_periods': [10, 20, 50],
    
    # Параметри цільової змінної
    'future_periods': 5,  # Прогноз на N періодів вперед
    'signal_threshold': 0.001,  # 0.1% поріг для сигналу
}

# ===== НАЛАШТУВАННЯ ГЕНЕРАЦІЇ СИГНАЛІВ =====
SIGNAL_CONFIG = {
    # Поріг впевненості для генерації сигналу
    'confidence_threshold': 0.6,  # 0-1
    
    # Мінімальна впевненість для входу в угоду
    'min_confidence_entry': 0.7,
    
    # Максимальна кількість відкритих позицій
    'max_positions': 3,
    
    # Ризик на угоду (частка капіталу)
    'risk_per_trade': 0.02,  # 2%
    
    # Співвідношення ризик/прибуток
    'risk_reward_ratio': 2,
    
    # Множник ATR для стоп-лосу
    'atr_stop_multiplier': 2,
}

# ===== НАЛАШТУВАННЯ БЕКТЕСТИНГУ =====
BACKTEST_CONFIG = {
    # Початковий капітал
    'initial_capital': 10000,
    
    # Комісія брокера (частка від угоди)
    'commission': 0.0001,  # 0.01%
    
    # Проковзування (slippage)
    'slippage': 0.0001,  # 0.01%
    
    # Шлях для збереження результатів
    'results_dir': 'results',
}

# ===== НАЛАШТУВАННЯ ВІЗУАЛІЗАЦІЇ =====
VISUALIZATION_CONFIG = {
    # Розмір графіків
    'figure_size': (15, 12),
    
    # DPI для збереження
    'dpi': 300,
    
    # Стиль графіків
    'style': 'seaborn-v0_8-darkgrid',
    
    # Кольори
    'colors': {
        'buy': 'green',
        'sell': 'red',
        'hold': 'gray',
        'price': 'black',
        'equity': 'blue',
        'drawdown': 'red'
    }
}

# ===== НАЛАШТУВАННЯ ЛОГУВАННЯ =====
LOGGING_CONFIG = {
    # Рівень логування
    'level': 'INFO',  # 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
    
    # Формат логів
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    
    # Файл для логів
    'log_file': 'forex_ml_trading.log',
}

# ===== НАЛАШТУВАННЯ ОПТИМІЗАЦІЇ =====
OPTIMIZATION_CONFIG = {
    # Використовувати GridSearchCV для оптимізації
    'use_grid_search': False,
    
    # Параметри для пошуку (Random Forest)
    'rf_param_grid': {
        'n_estimators': [100, 200, 300],
        'max_depth': [10, 15, 20],
        'min_samples_split': [5, 10, 15],
        'min_samples_leaf': [2, 5, 10]
    },
    
    # Параметри для пошуку (Gradient Boosting)
    'gb_param_grid': {
        'n_estimators': [100, 200, 300],
        'learning_rate': [0.05, 0.1, 0.2],
        'max_depth': [3, 5, 7],
        'min_samples_split': [5, 10, 15]
    },
    
    # Кількість fold для крос-валідації
    'cv_folds': 5,
}

# ===== НАЛАШТУВАННЯ РЕАЛЬНОГО ЧАСУ =====
REALTIME_CONFIG = {
    # Інтервал оновлення (секунди)
    'update_interval': 3600,  # 1 година
    
    # Автоматичне оновлення
    'auto_update': False,
    
    # Відправка сповіщень
    'send_notifications': False,
    
    # Email для сповіщень
    'notification_email': None,
}

# ===== ЕКСПОРТ КОНФІГУРАЦІЇ =====
def get_config(section=None):
    """
    Отримання конфігурації
    
    Args:
        section: Назва секції конфігурації (опціонально)
    
    Returns:
        Dict з конфігурацією
    """
    config = {
        'data': DATA_CONFIG,
        'model': MODEL_CONFIG,
        'indicators': INDICATORS_CONFIG,
        'features': FEATURES_CONFIG,
        'signal': SIGNAL_CONFIG,
        'backtest': BACKTEST_CONFIG,
        'visualization': VISUALIZATION_CONFIG,
        'logging': LOGGING_CONFIG,
        'optimization': OPTIMIZATION_CONFIG,
        'realtime': REALTIME_CONFIG,
    }
    
    if section:
        return config.get(section, {})
    
    return config


def print_config():
    """Виведення поточної конфігурації"""
    config = get_config()
    
    print("\n" + "="*60)
    print("ПОТОЧНА КОНФІГУРАЦІЯ СИСТЕМИ")
    print("="*60)
    
    for section_name, section_config in config.items():
        print(f"\n[{section_name.upper()}]")
        for key, value in section_config.items():
            if isinstance(value, dict):
                print(f"  {key}:")
                for k, v in value.items():
                    print(f"    {k}: {v}")
            else:
                print(f"  {key}: {value}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    print_config()
