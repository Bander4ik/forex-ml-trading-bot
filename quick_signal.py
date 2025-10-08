"""
ШВИДКИЙ ПРОГНОЗ - Режим 1
Просто видає сигнал, використовуючи весь накопичений досвід
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from intelligent_learning_system import IntelligentMemorySystem
from datetime import datetime


def quick_signal():
    """Швидкий прогноз з використанням досвіду"""
    
    print("\n" + "="*70)
    print(" "*20 + "⚡ ШВИДКИЙ ПРОГНОЗ")
    print("="*70)
    
    # Введення параметрів
    print("\nВведіть валютну пару (EURUSD=X, GBPUSD=X, USDJPY=X, AUDUSD=X, USDCAD=X):")
    SYMBOL = input("Пара: ").strip().upper() or 'EURUSD=X'
    
    print("\nВведіть таймфрейм (1m, 5m, 15m, 1h):")
    INTERVAL = input("Таймфрейм: ").strip().lower() or '5m'
    
    print("\nНа скільки хвилин прогнозувати?:")
    PREDICTION_MINUTES = int(input("Хвилини: ").strip() or 15)
    
    # Створення системи
    print("\n⏳ Завантаження моделі з пам'яттю...")
    system = IntelligentMemorySystem(
        symbol=SYMBOL,
        interval=INTERVAL,
        prediction_minutes=PREDICTION_MINUTES
    )
    
    # Прогноз
    system.run_interactive()


if __name__ == "__main__":
    try:
        quick_signal()
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\nНатисніть Enter...")
