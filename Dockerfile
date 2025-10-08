# Використовуємо офіційний Python образ
FROM python:3.11-slim

# Встановлюємо робочу директорію
WORKDIR /app

# Копіюємо файли залежностей
COPY requirements.txt .

# Встановлюємо залежності
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь проект
COPY . .

# Створюємо необхідні директорії
RUN mkdir -p memory models data

# Змінна оточення для токена бота (буде встановлена в Koyeb)
ENV TELEGRAM_BOT_TOKEN=""

# Запуск бота
CMD ["python", "telegram_bot.py"]
