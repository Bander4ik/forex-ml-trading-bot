"""
Telegram Bot для Forex ML Trading System
Швидкі сигнали через Telegram
"""
import os
import sys
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Додаємо src до шляху
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from intelligent_learning_system import IntelligentMemorySystem

# Налаштування логування
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен бота (буде в змінних оточення)
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    welcome_message = """
🤖 **Forex ML Trading Bot**

Вітаю! Я допомагаю отримувати торгові сигнали на основі машинного навчання.

📊 **Доступні команди:**

/signal <пара> <таймфрейм> <хвилини>
Приклад: `/signal EURUSD 1m 45`

/help - Показати допомогу

**Підтримувані пари:**
• EURUSD (EUR/USD)
• GBPUSD (GBP/USD)
• USDJPY (USD/JPY)
• AUDUSD (AUD/USD)
• USDCAD (USD/CAD)

**Таймфрейми:**
• 1m, 5m, 15m, 30m, 1h

**Період прогнозу:**
• 30-60 хвилин (рекомендовано)
"""
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    help_text = """
📚 **Як користуватись:**

**Формат команди:**
`/signal <пара> <таймфрейм> <хвилини>`

**Приклади:**
• `/signal EURUSD 1m 45` - EUR/USD, 1-хвилинний графік, прогноз на 45 хв
• `/signal GBPUSD 5m 30` - GBP/USD, 5-хвилинний графік, прогноз на 30 хв
• `/signal USDJPY 1h 60` - USD/JPY, годинний графік, прогноз на 60 хв

**Параметри:**
• **Пара** - валютна пара (EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD)
• **Таймфрейм** - інтервал свічок (1m, 5m, 15m, 30m, 1h)
• **Хвилини** - на скільки хвилин прогноз (30-60 рекомендовано)

**Що отримаєте:**
✅ Поточна ціна
✅ Прогнозована ціна
✅ Сигнал (BUY/SELL/HOLD)
✅ Очікувана зміна в %
✅ Рівень впевненості
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /signal для отримання торгового сигналу"""
    
    # Перевірка аргументів
    if len(context.args) != 3:
        await update.message.reply_text(
            "❌ Неправильний формат!\n\n"
            "Використовуйте: `/signal <пара> <таймфрейм> <хвилини>`\n"
            "Приклад: `/signal EURUSD 1m 45`",
            parse_mode='Markdown'
        )
        return
    
    try:
        # Парсинг параметрів
        pair_input = context.args[0].upper()
        timeframe = context.args[1].lower()
        minutes = int(context.args[2])
        
        # Конвертація назви пари
        pair_map = {
            'EURUSD': 'EURUSD=X',
            'GBPUSD': 'GBPUSD=X',
            'USDJPY': 'USDJPY=X',
            'AUDUSD': 'AUDUSD=X',
            'USDCAD': 'USDCAD=X'
        }
        
        if pair_input not in pair_map:
            await update.message.reply_text(
                f"❌ Невідома пара: {pair_input}\n\n"
                "Доступні: EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD"
            )
            return
        
        pair = pair_map[pair_input]
        
        # Перевірка таймфрейму
        if timeframe not in ['1m', '5m', '15m', '30m', '1h']:
            await update.message.reply_text(
                f"❌ Невідомий таймфрейм: {timeframe}\n\n"
                "Доступні: 1m, 5m, 15m, 30m, 1h"
            )
            return
        
        # Перевірка періоду
        if minutes < 5 or minutes > 120:
            await update.message.reply_text(
                "❌ Період має бути від 5 до 120 хвилин\n\n"
                "Рекомендовано: 30-60 хвилин"
            )
            return
        
        # Повідомлення про обробку
        processing_msg = await update.message.reply_text(
            f"⏳ Аналізую {pair_input} на {timeframe} графіку...\n"
            f"Прогноз на {minutes} хвилин\n\n"
            "Це може зайняти 10-30 секунд..."
        )
        
        # Створення системи та отримання прогнозу
        system = IntelligentMemorySystem(
            symbol=pair,
            interval=timeframe,
            prediction_minutes=minutes
        )
        
        prediction = system.make_prediction()
        
        # Форматування результату
        current_price = prediction['current_price']
        predicted_price = prediction['predicted_price']
        signal_type = prediction['signal']
        change_pct = prediction['expected_change_pct']
        confidence = prediction.get('confidence', 0.5)
        
        # Емодзі для сигналу
        signal_emoji = {
            'BUY': '🟢',
            'SELL': '🔴',
            'HOLD': '🟡'
        }
        
        # Визначення напрямку
        direction = "вгору ⬆️" if predicted_price > current_price else "вниз ⬇️"
        
        result_message = f"""
{signal_emoji.get(signal_type, '⚪')} **СИГНАЛ: {signal_type}**

📊 **{pair_input}** ({timeframe})

💰 **Поточна ціна:** {current_price:.5f}
🎯 **Прогноз:** {predicted_price:.5f}
📈 **Зміна:** {change_pct:+.2f}% ({direction})
⏱️ **Період:** {minutes} хвилин
🎲 **Впевненість:** {confidence*100:.1f}%

{'─' * 30}

💡 **Рекомендація:**
"""
        
        if signal_type == 'BUY':
            result_message += "Розглянути покупку (Long позицію)"
        elif signal_type == 'SELL':
            result_message += "Розглянути продаж (Short позицію)"
        else:
            result_message += "Утриматись від торгівлі"
        
        result_message += f"\n\n⚠️ *Це не фінансова порада. Торгуйте на свій ризик!*"
        
        # Видалення повідомлення про обробку
        await processing_msg.delete()
        
        # Відправка результату
        await update.message.reply_text(result_message, parse_mode='Markdown')
        
        logger.info(f"Signal generated for {pair_input} {timeframe} {minutes}m: {signal_type}")
        
    except ValueError as e:
        await update.message.reply_text(
            f"❌ Помилка в параметрах: {str(e)}\n\n"
            "Перевірте формат команди: `/signal EURUSD 1m 45`",
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Error generating signal: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Виникла помилка при створенні прогнозу.\n\n"
            "Спробуйте пізніше або з іншими параметрами."
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обробка помилок"""
    logger.error(f"Update {update} caused error {context.error}")


def main():
    """Запуск бота"""
    
    # Перевірка токена
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        logger.error("❌ TELEGRAM_BOT_TOKEN не встановлено!")
        logger.error("Встановіть змінну оточення: export TELEGRAM_BOT_TOKEN='your_token'")
        sys.exit(1)
    
    # Створення додатку
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Реєстрація обробників команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("signal", signal))
    
    # Обробник помилок
    application.add_error_handler(error_handler)
    
    # Запуск бота
    logger.info("🤖 Бот запущено!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
