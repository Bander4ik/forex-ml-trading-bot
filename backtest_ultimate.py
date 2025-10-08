"""
Бектестинг для найпотужнішої системи прогнозування
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.time_predictor import TimePricePredictor
from src.advanced_indicators import AdvancedIndicators
from src.news_sentiment import NewsSentimentAnalyzer
from src.fundamental_data import FundamentalDataLoader
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# API ключі
NEWS_API_KEY = 'bd1cccf524cc416a8cce3ace69705d66'
FRED_API_KEY = 'ad1b239587020b611037dbe2c1cc6c56'


class UltimateBacktester:
    """Бектестинг для системи прогнозування на час"""
    
    def __init__(self, symbol='EURUSD=X', initial_capital=10000):
        self.symbol = symbol
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.trades = []
        self.equity_curve = []
        
    def run_backtest(self, interval='5m', prediction_minutes=15, period='1mo'):
        """Запуск бектестингу"""
        
        print("\n" + "="*70)
        print(" "*15 + "📊 БЕКТЕСТИНГ СИСТЕМИ")
        print("="*70)
        print(f"\n📊 Параметри:")
        print(f"   • Валютна пара: {self.symbol}")
        print(f"   • Таймфрейм: {interval}")
        print(f"   • Прогноз на: {prediction_minutes} хвилин")
        print(f"   • Період: {period}")
        print(f"   • Початковий капітал: ${self.initial_capital:,.2f}")
        
        # Завантаження даних
        print("\n📥 Завантаження даних...")
        loader = ForexDataLoader()
        data = loader.load_data(self.symbol, period=period, interval=interval)
        print(f"✓ Завантажено {len(data)} барів")
        
        # Створення ознак
        print("\n🔧 Створення ознак...")
        engineer = FeatureEngineer()
        features = engineer.create_features(data)
        
        # Додавання розширених індикаторів
        print("📈 Додавання розширених індикаторів...")
        ai = AdvancedIndicators()
        
        ichimoku = ai.calculate_ichimoku(data['High'], data['Low'], data['Close'])
        for col in ichimoku.columns:
            features[f'adv_{col}'] = ichimoku[col]
        
        fib = ai.calculate_fibonacci_levels(data['High'], data['Low'], lookback=50)
        for col in fib.columns:
            features[f'adv_{col}'] = fib[col]
        
        pivot = ai.calculate_pivot_points(data['High'], data['Low'], data['Close'])
        for col in pivot.columns:
            features[f'adv_{col}'] = pivot[col]
        
        features = features.fillna(method='ffill').fillna(method='bfill')
        
        print(f"✓ Всього ознак: {len(features.columns)}")
        
        # Розділення на train/test (80/20)
        split_idx = int(len(features) * 0.8)
        train_features = features.iloc[:split_idx]
        test_features = features.iloc[split_idx:]
        test_data = data.iloc[split_idx:]
        
        print(f"\n📊 Розділення даних:")
        print(f"   Навчальна вибірка: {len(train_features)} барів")
        print(f"   Тестова вибірка: {len(test_features)} барів")
        
        # Навчання моделі
        print("\n🧠 Навчання моделі...")
        interval_minutes = {'1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60}
        minutes_per_period = interval_minutes.get(interval, 5)
        prediction_periods = prediction_minutes // minutes_per_period
        
        predictor = TimePricePredictor(prediction_periods=prediction_periods)
        predictor.train(train_features, test_size=0.2)
        
        # Симуляція торгівлі на тестових даних
        print("\n💹 Симуляція торгівлі...")
        
        position = None  # None, 'long', 'short'
        entry_price = 0
        entry_time = None
        
        for i in range(len(test_features) - prediction_periods):
            current_features = test_features.iloc[:i+1]
            current_price = test_data['Close'].iloc[i]
            current_time = test_data.index[i]
            
            # Отримання прогнозу
            try:
                prediction = predictor.predict_future_price(current_features)
                signal = prediction['signal']
                predicted_change = prediction['price_change_pct']
            except:
                continue
            
            # Логіка торгівлі
            if position is None:
                # Відкриття позиції
                if signal == 'BUY' and predicted_change > 0.05:
                    position = 'long'
                    entry_price = current_price
                    entry_time = current_time
                    
                elif signal == 'SELL' and predicted_change < -0.05:
                    position = 'short'
                    entry_price = current_price
                    entry_time = current_time
            
            else:
                # Перевірка виходу (через prediction_periods або стоп-лосс)
                bars_in_trade = (current_time - entry_time).total_seconds() / 60 / minutes_per_period
                
                if bars_in_trade >= prediction_periods or abs((current_price - entry_price) / entry_price) > 0.01:
                    # Закриття позиції
                    if position == 'long':
                        profit_pct = (current_price - entry_price) / entry_price * 100
                    else:  # short
                        profit_pct = (entry_price - current_price) / entry_price * 100
                    
                    profit = self.capital * (profit_pct / 100)
                    self.capital += profit
                    
                    self.trades.append({
                        'entry_time': entry_time,
                        'exit_time': current_time,
                        'position': position,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'profit_pct': profit_pct,
                        'profit': profit,
                        'capital': self.capital
                    })
                    
                    position = None
            
            # Збереження equity curve
            self.equity_curve.append({
                'time': current_time,
                'capital': self.capital
            })
        
        # Результати
        self.print_results()
        self.plot_results()
    
    def print_results(self):
        """Виведення результатів"""
        
        if not self.trades:
            print("\n⚠️  Не було жодної угоди!")
            return
        
        trades_df = pd.DataFrame(self.trades)
        
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['profit_pct'] > 0])
        losing_trades = len(trades_df[trades_df['profit_pct'] < 0])
        win_rate = winning_trades / total_trades * 100 if total_trades > 0 else 0
        
        total_profit = self.capital - self.initial_capital
        total_return = (self.capital / self.initial_capital - 1) * 100
        
        avg_profit = trades_df['profit_pct'].mean()
        max_profit = trades_df['profit_pct'].max()
        max_loss = trades_df['profit_pct'].min()
        
        # Drawdown
        equity_df = pd.DataFrame(self.equity_curve)
        equity_df['peak'] = equity_df['capital'].cummax()
        equity_df['drawdown'] = (equity_df['capital'] - equity_df['peak']) / equity_df['peak'] * 100
        max_drawdown = equity_df['drawdown'].min()
        
        print("\n" + "="*70)
        print(" "*20 + "📊 РЕЗУЛЬТАТИ БЕКТЕСТИНГУ")
        print("="*70)
        
        print(f"\n💰 ФІНАНСОВІ РЕЗУЛЬТАТИ:")
        print(f"   Початковий капітал: ${self.initial_capital:,.2f}")
        print(f"   Кінцевий капітал: ${self.capital:,.2f}")
        print(f"   Прибуток/Збиток: ${total_profit:,.2f} ({total_return:+.2f}%)")
        
        print(f"\n📈 СТАТИСТИКА УГОД:")
        print(f"   Всього угод: {total_trades}")
        print(f"   Прибуткових: {winning_trades} ({win_rate:.1f}%)")
        print(f"   Збиткових: {losing_trades} ({100-win_rate:.1f}%)")
        
        print(f"\n📊 ПОКАЗНИКИ:")
        print(f"   Середній прибуток: {avg_profit:+.2f}%")
        print(f"   Максимальний прибуток: {max_profit:+.2f}%")
        print(f"   Максимальний збиток: {max_loss:+.2f}%")
        print(f"   Максимальна просадка: {max_drawdown:.2f}%")
        
        print("\n" + "="*70)
    
    def plot_results(self):
        """Побудова графіків"""
        
        if not self.trades:
            return
        
        equity_df = pd.DataFrame(self.equity_curve)
        trades_df = pd.DataFrame(self.trades)
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # Графік капіталу
        ax1.plot(equity_df['time'], equity_df['capital'], label='Капітал', linewidth=2)
        ax1.axhline(y=self.initial_capital, color='gray', linestyle='--', label='Початковий капітал')
        ax1.set_title(f'Зміна капіталу - {self.symbol}', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Час')
        ax1.set_ylabel('Капітал ($)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Графік прибутків/збитків
        colors = ['green' if x > 0 else 'red' for x in trades_df['profit_pct']]
        ax2.bar(range(len(trades_df)), trades_df['profit_pct'], color=colors, alpha=0.6)
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax2.set_title('Прибуток/Збиток по угодах', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Номер угоди')
        ax2.set_ylabel('Прибуток (%)')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        filename = f'backtest_{self.symbol}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        print(f"\n✓ Графік збережено: {filename}")
        
        plt.show()


def main():
    """Головна функція"""
    
    print("="*70)
    print("🚀 НАЛАШТУВАННЯ БЕКТЕСТИНГУ")
    print("="*70)
    
    # Введення параметрів
    print("\nВведіть валютну пару (наприклад: EURUSD=X, GBPUSD=X):")
    SYMBOL = input("Пара: ").strip().upper() or 'EURUSD=X'
    
    print("\nВведіть таймфрейм (5m, 15m, 30m, 1h):")
    INTERVAL = input("Таймфрейм: ").strip().lower() or '5m'
    
    print("\nНа скільки хвилин прогнозувати? (5-60):")
    PREDICTION_MINUTES = int(input("Хвилини: ").strip() or 15)
    
    print("\nПеріод для бектестингу (1mo, 3mo, 6mo, 1y):")
    PERIOD = input("Період: ").strip().lower() or '1mo'
    
    print("\nПочатковий капітал ($):")
    CAPITAL = float(input("Капітал: ").strip() or 10000)
    
    # Запуск бектестингу
    backtester = UltimateBacktester(symbol=SYMBOL, initial_capital=CAPITAL)
    backtester.run_backtest(
        interval=INTERVAL,
        prediction_minutes=PREDICTION_MINUTES,
        period=PERIOD
    )
    
    input("\nНатисніть Enter...")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
        import traceback
        traceback.print_exc()
        input("\nНатисніть Enter...")
