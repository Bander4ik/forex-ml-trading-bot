"""
Модуль для бектестингу торгової стратегії
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime


class Backtester:
    """Клас для бектестингу торгової стратегії"""
    
    def __init__(self, model, initial_capital=10000, commission=0.0001, slippage=0.0001):
        """
        Ініціалізація бектестера
        
        Args:
            model: Навчена модель TradingModel
            initial_capital: Початковий капітал
            commission: Комісія брокера (частка від угоди)
            slippage: Проковзування (частка від ціни)
        """
        self.model = model
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.results = None
        self.trades = []
    
    def run(self, features_df, price_col='Close'):
        """
        Запуск бектестингу
        
        Args:
            features_df: DataFrame з ознаками та цінами
            price_col: Назва стовпця з цінами
        
        Returns:
            DataFrame з результатами бектестингу
        """
        print("Запуск бектестингу...")
        
        # Генерація сигналів
        predictions = self.model.predict(features_df)
        probabilities = self.model.predict_proba(features_df)
        
        # Створення DataFrame з результатами
        results = pd.DataFrame(index=features_df.index)
        results['Price'] = features_df[price_col] if price_col in features_df.columns else features_df.index.to_series().map(lambda x: features_df.loc[x, 'Close'] if 'Close' in features_df.columns else 0)
        results['Signal'] = predictions
        results['Confidence'] = np.max(probabilities, axis=1)
        
        # Ініціалізація змінних для симуляції
        capital = self.initial_capital
        position = 0  # 0 - немає позиції, 1 - long, -1 - short
        entry_price = 0
        
        results['Position'] = 0
        results['Capital'] = self.initial_capital
        results['Returns'] = 0.0
        results['Equity'] = self.initial_capital
        
        # Симуляція торгівлі
        for i in range(1, len(results)):
            current_price = results.iloc[i]['Price']
            signal = results.iloc[i]['Signal']
            confidence = results.iloc[i]['Confidence']
            
            # Закриття позиції
            if position != 0:
                # Перевірка на зміну сигналу або низьку впевненість
                if (position == 1 and signal == -1) or (position == -1 and signal == 1) or confidence < 0.5:
                    # Закриття позиції
                    exit_price = current_price * (1 - self.slippage * position)
                    
                    if position == 1:  # Закриття long
                        pnl = (exit_price - entry_price) / entry_price
                    else:  # Закриття short
                        pnl = (entry_price - exit_price) / entry_price
                    
                    # Врахування комісії
                    pnl -= self.commission * 2  # Комісія на вхід і вихід
                    
                    capital *= (1 + pnl)
                    
                    # Збереження угоди
                    self.trades.append({
                        'entry_time': results.index[i-1],
                        'exit_time': results.index[i],
                        'entry_price': entry_price,
                        'exit_price': exit_price,
                        'position': 'LONG' if position == 1 else 'SHORT',
                        'pnl': pnl,
                        'capital': capital
                    })
                    
                    position = 0
                    results.loc[results.index[i], 'Returns'] = pnl
            
            # Відкриття нової позиції
            if position == 0 and confidence >= 0.6:
                if signal == 1:  # BUY
                    position = 1
                    entry_price = current_price * (1 + self.slippage)
                elif signal == -1:  # SELL
                    position = -1
                    entry_price = current_price * (1 - self.slippage)
            
            results.loc[results.index[i], 'Position'] = position
            results.loc[results.index[i], 'Capital'] = capital
            results.loc[results.index[i], 'Equity'] = capital
        
        self.results = results
        
        # Розрахунок метрик
        self._calculate_metrics()
        
        return results
    
    def _calculate_metrics(self):
        """Розрахунок метрик ефективності стратегії"""
        if self.results is None:
            return
        
        returns = self.results['Returns']
        equity = self.results['Equity']
        
        # Загальні метрики
        total_return = (equity.iloc[-1] - self.initial_capital) / self.initial_capital
        
        # Кількість угод
        num_trades = len(self.trades)
        winning_trades = sum(1 for t in self.trades if t['pnl'] > 0)
        losing_trades = sum(1 for t in self.trades if t['pnl'] < 0)
        
        win_rate = winning_trades / num_trades if num_trades > 0 else 0
        
        # Середній прибуток/збиток
        avg_win = np.mean([t['pnl'] for t in self.trades if t['pnl'] > 0]) if winning_trades > 0 else 0
        avg_loss = np.mean([t['pnl'] for t in self.trades if t['pnl'] < 0]) if losing_trades > 0 else 0
        
        # Profit factor
        gross_profit = sum(t['pnl'] for t in self.trades if t['pnl'] > 0)
        gross_loss = abs(sum(t['pnl'] for t in self.trades if t['pnl'] < 0))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Sharpe Ratio (припускаємо 252 торгових дні на рік)
        returns_clean = returns[returns != 0]
        sharpe_ratio = (returns_clean.mean() / returns_clean.std()) * np.sqrt(252) if len(returns_clean) > 0 and returns_clean.std() > 0 else 0
        
        # Maximum Drawdown
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТИ БЕКТЕСТИНГУ")
        print("="*50)
        print(f"Початковий капітал: ${self.initial_capital:,.2f}")
        print(f"Кінцевий капітал: ${equity.iloc[-1]:,.2f}")
        print(f"Загальний прибуток: {total_return:.2%}")
        print(f"\nКількість угод: {num_trades}")
        print(f"Прибуткових угод: {winning_trades} ({win_rate:.2%})")
        print(f"Збиткових угод: {losing_trades}")
        print(f"\nСередній прибуток: {avg_win:.2%}")
        print(f"Середній збиток: {avg_loss:.2%}")
        print(f"Profit Factor: {profit_factor:.2f}")
        print(f"\nSharpe Ratio: {sharpe_ratio:.2f}")
        print(f"Maximum Drawdown: {max_drawdown:.2%}")
        print("="*50)
        
        self.metrics = {
            'total_return': total_return,
            'num_trades': num_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown
        }
    
    def plot_results(self, save_path=None):
        """
        Візуалізація результатів бектестингу
        
        Args:
            save_path: Шлях для збереження графіка (опціонально)
        """
        if self.results is None:
            print("Спочатку запустіть бектестинг методом run()")
            return
        
        fig, axes = plt.subplots(3, 1, figsize=(15, 12))
        
        # 1. Графік ціни та сигналів
        ax1 = axes[0]
        ax1.plot(self.results.index, self.results['Price'], label='Ціна', color='black', alpha=0.7)
        
        # Позначення BUY сигналів
        buy_signals = self.results[self.results['Signal'] == 1]
        ax1.scatter(buy_signals.index, buy_signals['Price'], color='green', marker='^', s=100, label='BUY', alpha=0.7)
        
        # Позначення SELL сигналів
        sell_signals = self.results[self.results['Signal'] == -1]
        ax1.scatter(sell_signals.index, sell_signals['Price'], color='red', marker='v', s=100, label='SELL', alpha=0.7)
        
        ax1.set_title('Ціна та торгові сигнали', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Ціна')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Графік капіталу
        ax2 = axes[1]
        ax2.plot(self.results.index, self.results['Equity'], label='Капітал', color='blue', linewidth=2)
        ax2.axhline(y=self.initial_capital, color='gray', linestyle='--', label='Початковий капітал')
        ax2.set_title('Зміна капіталу', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Капітал ($)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Графік drawdown
        ax3 = axes[2]
        returns = self.results['Returns']
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        ax3.fill_between(self.results.index, drawdown * 100, 0, color='red', alpha=0.3)
        ax3.set_title('Drawdown', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Drawdown (%)')
        ax3.set_xlabel('Час')
        ax3.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Графік збережено: {save_path}")
        
        plt.show()
    
    def get_trade_statistics(self):
        """
        Отримання детальної статистики по угодах
        
        Returns:
            DataFrame з інформацією про угоди
        """
        if not self.trades:
            return pd.DataFrame()
        
        trades_df = pd.DataFrame(self.trades)
        return trades_df
    
    def export_results(self, filepath='backtest_results.csv'):
        """
        Експорт результатів у CSV
        
        Args:
            filepath: Шлях до файлу для збереження
        """
        if self.results is None:
            print("Спочатку запустіть бектестинг методом run()")
            return
        
        self.results.to_csv(filepath)
        print(f"Результати експортовано: {filepath}")
        
        if self.trades:
            trades_df = pd.DataFrame(self.trades)
            trades_filepath = filepath.replace('.csv', '_trades.csv')
            trades_df.to_csv(trades_filepath, index=False)
            print(f"Угоди експортовано: {trades_filepath}")


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    from feature_engineering import FeatureEngineer
    from model import TradingModel
    
    # Завантаження даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='1y', interval='1h')
    
    # Створення ознак
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    # Завантаження або навчання моделі
    model = TradingModel()
    try:
        model.load_model('models/forex_model.pkl')
    except FileNotFoundError:
        print("Модель не знайдена. Навчання нової моделі...")
        # Розділення на train/test для навчання
        split_idx = int(len(features_df) * 0.8)
        train_df = features_df.iloc[:split_idx]
        model.train(train_df)
        model.save_model('models/forex_model.pkl')
    
    # Бектестинг на тестових даних
    split_idx = int(len(features_df) * 0.8)
    test_df = features_df.iloc[split_idx:]
    
    backtester = Backtester(model, initial_capital=10000)
    results = backtester.run(test_df)
    
    # Візуалізація
    backtester.plot_results()
    
    # Експорт результатів
    backtester.export_results('backtest_results.csv')
