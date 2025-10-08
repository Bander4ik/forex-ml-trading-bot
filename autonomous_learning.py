"""
АВТОНОМНЕ САМОНАВЧАННЯ - Режим 2
Модель сама вибирає пари, таймфрейми, періоди та навчається
Оцінює якість своїх сигналів та покращується
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from intelligent_learning_system import IntelligentMemorySystem
from datetime import datetime, timedelta
import time
import random
import json


class AutonomousLearningSystem:
    """Автономна система самонавчання"""
    
    def __init__(self):
        # Доступні параметри для експериментів
        self.currency_pairs = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'AUDUSD=X', 'USDCAD=X']
        self.timeframes = ['1m']  # Тільки 1-хвилинний таймфрейм
        self.prediction_min = 30  # Мінімум 30 хвилин
        self.prediction_max = 60  # Максимум 60 хвилин
        
        # Статистика навчання
        self.total_experiments = 0
        self.successful_experiments = 0
        self.failed_experiments = 0
        self.quality_scores = []
        
        # База знань - які комбінації працюють краще
        self.knowledge_base = {}
        self.load_knowledge()
    
    def load_knowledge(self):
        """Завантаження бази знань"""
        try:
            if os.path.exists('memory/autonomous_knowledge.json'):
                with open('memory/autonomous_knowledge.json', 'r') as f:
                    data = json.load(f)
                    self.knowledge_base = data.get('knowledge', {})
                    self.total_experiments = data.get('total_experiments', 0)
                    self.successful_experiments = data.get('successful', 0)
                    print(f"✓ Завантажено базу знань: {self.total_experiments} експериментів")
        except Exception as e:
            print(f"⚠️  Нова база знань буде створена")
    
    def save_knowledge(self):
        """Збереження бази знань"""
        os.makedirs('memory', exist_ok=True)
        with open('memory/autonomous_knowledge.json', 'w') as f:
            json.dump({
                'knowledge': self.knowledge_base,
                'total_experiments': self.total_experiments,
                'successful': self.successful_experiments,
                'failed': self.failed_experiments,
                'last_update': datetime.now().isoformat()
            }, f, indent=2)
    
    def select_best_parameters(self):
        """Вибір найкращих параметрів на основі досвіду"""
        
        # Якщо є досвід - вибираємо з урахуванням якості
        if self.knowledge_base:
            # 40% часу використовуємо ТОП-5 найкращих комбінацій
            if random.random() < 0.4:
                # Сортуємо за якістю
                sorted_combos = sorted(
                    self.knowledge_base.items(),
                    key=lambda x: x[1].get('avg_quality', 0),
                    reverse=True
                )
                if sorted_combos:
                    # Вибираємо випадково з ТОП-5 (а не тільки #1)
                    top_combos = sorted_combos[:min(5, len(sorted_combos))]
                    selected_combo = random.choice(top_combos)[0]
                    parts = selected_combo.split('_')
                    return parts[0], parts[1], int(parts[2])
        
        # 60% часу експериментуємо з різними комбінаціями
        pair = random.choice(self.currency_pairs)
        timeframe = random.choice(self.timeframes)
        # Випадковий період від 30 до 60 хвилин (будь-яке число)
        prediction = random.randint(self.prediction_min, self.prediction_max)
        
        return pair, timeframe, prediction
    
    def evaluate_signal_quality(self, prediction, actual_result):
        """Оцінка якості сигналу"""
        
        predicted_direction = prediction['signal']
        predicted_price = prediction['predicted_price']
        current_price = prediction['current_price']
        
        # Перевірка напрямку
        predicted_up = predicted_price > current_price
        actual_up = actual_result['actual_price'] > current_price
        
        direction_correct = predicted_up == actual_up
        
        # Розрахунок точності прогнозу ціни
        price_error = abs(predicted_price - actual_result['actual_price'])
        price_error_pct = (price_error / current_price) * 100
        
        # Оцінка якості (0-100)
        quality_score = 0
        
        # 50 балів за правильний напрямок
        if direction_correct:
            quality_score += 50
        
        # 50 балів за точність ціни (чим менша помилка, тим більше балів)
        if price_error_pct < 0.1:
            quality_score += 50
        elif price_error_pct < 0.5:
            quality_score += 30
        elif price_error_pct < 1.0:
            quality_score += 10
        
        return {
            'quality_score': quality_score,
            'direction_correct': direction_correct,
            'price_error_pct': price_error_pct,
            'reward': quality_score / 100  # Нагорода для навчання
        }
    
    def verify_pending_predictions(self):
        """Перевірка минулих прогнозів що очікують"""
        
        if not os.path.exists('memory/pending_predictions.json'):
            return
        
        try:
            with open('memory/pending_predictions.json', 'r') as f:
                pending = json.load(f)
            
            verified_count = 0
            remaining = []
            
            for pred_data in pending:
                pred_time = datetime.fromisoformat(pred_data['timestamp'])
                wait_minutes = pred_data['prediction_minutes']
                
                if (datetime.now() - pred_time).total_seconds() >= wait_minutes * 60:
                    print(f"\n🔍 Перевірка прогнозу від {pred_time.strftime('%H:%M')}...")
                    print(f"   Пара: {pred_data['pair']}, Таймфрейм: {pred_data['timeframe']}")
                    
                    try:
                        # Завантажуємо свіжі дані для перевірки
                        from src.data_loader import ForexDataLoader
                        loader = ForexDataLoader()
                        
                        period_map = {'1m': '5d', '5m': '1mo', '15m': '1mo', '30m': '1mo', '1h': '3mo'}
                        period = period_map.get(pred_data['timeframe'], '1mo')
                        
                        data = loader.load_data(pred_data['pair'], period=period, interval=pred_data['timeframe'])
                        
                        # Знаходимо реальну ціну в момент прогнозу
                        import pytz
                        if pred_time.tzinfo is None:
                            pred_time = pred_time.replace(tzinfo=pytz.UTC)
                        target_time = pred_time + timedelta(minutes=wait_minutes)
                        
                        if hasattr(data.index, 'tz') and data.index.tz is not None:
                            target_time = target_time.astimezone(data.index.tz)
                        else:
                            target_time = target_time.replace(tzinfo=None)
                        
                        actual_price_idx = data.index.get_indexer([target_time], method='nearest')[0]
                        
                        actual_price = data['Close'].iloc[actual_price_idx]
                        
                        # Дані прогнозу
                        predicted_price = pred_data['prediction']['predicted_price']
                        current_price = pred_data['prediction']['current_price']
                        predicted_signal = pred_data['prediction']['signal']
                        
                        # Перевірка напрямку
                        predicted_direction = 'UP' if predicted_price > current_price else 'DOWN'
                        actual_direction = 'UP' if actual_price > current_price else 'DOWN'
                        direction_correct = predicted_direction == actual_direction
                        
                        # Розрахунок помилки
                        price_error = abs(predicted_price - actual_price)
                        price_error_pct = (price_error / current_price) * 100
                        actual_change_pct = ((actual_price - current_price) / current_price) * 100
                        
                        # Оцінка якості
                        quality_score = 0
                        if direction_correct:
                            quality_score += 50
                        if price_error_pct < 0.1:
                            quality_score += 50
                        elif price_error_pct < 0.5:
                            quality_score += 30
                        elif price_error_pct < 1.0:
                            quality_score += 10
                        
                        # Виведення результатів
                        print(f"\n   📊 РЕЗУЛЬТАТ ПРОГНОЗУ:")
                        print(f"   Початкова ціна: {current_price:.5f}")
                        print(f"   Прогноз: {predicted_price:.5f} ({predicted_signal})")
                        print(f"   Реальність: {actual_price:.5f}")
                        print(f"   Зміна: {actual_change_pct:+.3f}%")
                        print(f"   Помилка: {price_error_pct:.3f}%")
                        
                        if direction_correct:
                            print(f"   ✅ Напрямок ПРАВИЛЬНИЙ ({predicted_direction})")
                        else:
                            print(f"   ❌ Напрямок НЕПРАВИЛЬНИЙ (прогноз: {predicted_direction}, реальність: {actual_direction})")
                        
                        print(f"   🎯 Оцінка якості: {quality_score}/100")
                        
                        # Навчання системи
                        system = IntelligentMemorySystem(
                            symbol=pred_data['pair'],
                            interval=pred_data['timeframe'],
                            prediction_minutes=pred_data['prediction_minutes']
                        )
                        system.verify_and_learn()
                        
                        # Оновлення статистики в базі знань
                        combo_key = f"{pred_data['pair']}_{pred_data['timeframe']}_{pred_data['prediction_minutes']}"
                        if combo_key in self.knowledge_base:
                            self.knowledge_base[combo_key]['total_quality'] += quality_score
                            verified = self.knowledge_base[combo_key].get('verified', 0) + 1
                            self.knowledge_base[combo_key]['verified'] = verified
                            self.knowledge_base[combo_key]['avg_quality'] = self.knowledge_base[combo_key]['total_quality'] / verified
                            
                            if direction_correct:
                                self.successful_experiments += 1
                        
                        verified_count += 1
                        
                    except Exception as e:
                        print(f"  ⚠️  Помилка: {e}")
                        remaining.append(pred_data)
                else:
                    remaining.append(pred_data)
            
            with open('memory/pending_predictions.json', 'w') as f:
                json.dump(remaining, f, indent=2)
            
            if verified_count > 0:
                print(f"\n📊 Перевірено {verified_count} прогнозів!")
                
        except Exception as e:
            print(f"⚠️  Помилка перевірки: {e}")
    
    def run_experiment(self, pair, timeframe, prediction_minutes):
        """Запуск одного експерименту навчання"""
        
        print(f"\n{'='*70}")
        print(f"🧪 ЕКСПЕРИМЕНТ #{self.total_experiments + 1}")
        print(f"{'='*70}")
        print(f"📊 Пара: {pair}")
        print(f"⏱️  Таймфрейм: {timeframe}")
        print(f"🔮 Прогноз на: {prediction_minutes} хвилин")
        
        try:
            # Створення системи для цієї комбінації
            system = IntelligentMemorySystem(
                symbol=pair,
                interval=timeframe,
                prediction_minutes=prediction_minutes
            )
            
            # Перевірка минулих прогнозів що вже можна оцінити
            print("\n📚 Перевірка минулих прогнозів...")
            self.verify_pending_predictions()
            system.verify_and_learn()
            
            # Новий прогноз
            print("\n🔮 Створення прогнозу...")
            prediction = system.make_prediction()
            
            # Збереження прогнозу для майбутньої перевірки
            prediction_data = {
                'pair': pair,
                'timeframe': timeframe,
                'prediction_minutes': prediction_minutes,
                'prediction': {
                    'predicted_price': float(prediction['predicted_price']),
                    'current_price': float(prediction['current_price']),
                    'signal': prediction['signal']
                },
                'timestamp': datetime.now().isoformat()
            }
            
            # Зберігаємо в файл для перевірки пізніше
            os.makedirs('memory', exist_ok=True)
            pending_file = 'memory/pending_predictions.json'
            
            if os.path.exists(pending_file):
                with open(pending_file, 'r') as f:
                    pending = json.load(f)
            else:
                pending = []
            
            pending.append(prediction_data)
            
            with open(pending_file, 'w') as f:
                json.dump(pending, f, indent=2)
            
            # Збереження досвіду
            system.save_experience()
            
            print(f"\n⏳ Прогноз створено! Чекаємо {prediction_minutes} хвилин для перевірки...")
            print(f"   Прогноз буде перевірено в наступному циклі")
            
            # Оновлення бази знань
            combo_key = f"{pair}_{timeframe}_{prediction_minutes}"
            if combo_key not in self.knowledge_base:
                self.knowledge_base[combo_key] = {
                    'experiments': 0,
                    'pending_verifications': 0,
                    'total_quality': 0,
                    'avg_quality': 0
                }
            
            self.knowledge_base[combo_key]['experiments'] += 1
            self.knowledge_base[combo_key]['pending_verifications'] += 1
            
            self.total_experiments += 1
            
            print(f"\n📊 Прогноз збережено для перевірки")
            print(f"📊 Всього експериментів: {self.total_experiments}")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Експеримент невдалий: {e}")
            self.failed_experiments += 1
            return False
    
    def run_autonomous(self, max_experiments=None, sleep_seconds=300):
        """Запуск автономного навчання"""
        
        print("\n" + "="*70)
        print(" "*15 + "🤖 АВТОНОМНЕ САМОНАВЧАННЯ")
        print("="*70)
        print(f"\n⚙️  Налаштування:")
        print(f"   • Пари: {', '.join(self.currency_pairs)}")
        print(f"   • Таймфрейми: {', '.join(self.timeframes)}")
        print(f"   • Періоди прогнозу: {self.prediction_min}-{self.prediction_max} хвилин (випадково)")
        
        if max_experiments:
            print(f"   • Максимум експериментів: {max_experiments}")
        print(f"   • Пауза між експериментами: {sleep_seconds} секунд")
        
        print("\n🚀 Система запущена! Натисніть Ctrl+C для зупинки.\n")
        
        try:
            experiment_count = 0
            
            while True:
                # Перевірка ліміту
                if max_experiments and experiment_count >= max_experiments:
                    print(f"\n✓ Досягнуто ліміт експериментів: {max_experiments}")
                    break
                
                # Вибір параметрів
                pair, timeframe, prediction_minutes = self.select_best_parameters()
                
                # Запуск експерименту
                success = self.run_experiment(pair, timeframe, prediction_minutes)
                
                # Збереження знань
                self.save_knowledge()
                
                experiment_count += 1
                
                # Статистика
                if self.total_experiments > 0:
                    success_rate = (self.successful_experiments / self.total_experiments) * 100
                    print(f"\n📊 Загальна статистика:")
                    print(f"   Успішність: {success_rate:.1f}%")
                
                # Пауза перед наступним експериментом
                if max_experiments is None or experiment_count < max_experiments:
                    print(f"\n⏳ Пауза {sleep_seconds} секунд перед наступним експериментом...")
                    time.sleep(sleep_seconds)
        
        except KeyboardInterrupt:
            print("\n\n🛑 Зупинка автономного навчання...")
            self.save_knowledge()
            
            print(f"\n📊 ФІНАЛЬНА СТАТИСТИКА:")
            print(f"   Всього експериментів: {self.total_experiments}")
            print(f"   Успішних: {self.successful_experiments}")
            print(f"   Невдалих: {self.failed_experiments}")
            
            if self.total_experiments > 0:
                success_rate = (self.successful_experiments / self.total_experiments) * 100
                print(f"   Успішність: {success_rate:.1f}%")
            
            print("\n💾 База знань збережена!")
            print("✓ Весь досвід буде використано в швидкому режимі!")


def main():
    """Головна функція"""
    
    print("="*70)
    print("🚀 НАЛАШТУВАННЯ АВТОНОМНОГО НАВЧАННЯ")
    print("="*70)
    
    print("\nРежими:")
    print("1. Безперервне навчання (до зупинки)")
    print("2. Обмежена кількість експериментів")
    
    mode = input("\nОберіть режим (1-2): ").strip() or "1"
    
    max_experiments = None
    if mode == "2":
        max_experiments = int(input("Скільки експериментів провести?: ").strip() or 10)
    
    sleep_seconds = int(input("\nПауза між експериментами (секунд, 60-600): ").strip() or 300)
    
    # Запуск системи
    system = AutonomousLearningSystem()
    system.run_autonomous(max_experiments=max_experiments, sleep_seconds=sleep_seconds)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\nНатисніть Enter...")
