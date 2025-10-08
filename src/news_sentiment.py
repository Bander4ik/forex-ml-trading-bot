"""
Модуль для аналізу новин та сентименту
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from newsapi import NewsApiClient
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import warnings
warnings.filterwarnings('ignore')


class NewsSentimentAnalyzer:
    """Клас для аналізу новин та визначення сентименту"""
    
    def __init__(self, news_api_key=None):
        """
        Ініціалізація
        
        Args:
            news_api_key: API ключ для NewsAPI
                         Отримати безкоштовно: [https://newsapi.org/](https://newsapi.org/)
        """
        self.news_api_key = news_api_key
        self.newsapi = None
        self.vader = SentimentIntensityAnalyzer()
        
        if news_api_key:
            try:
                self.newsapi = NewsApiClient(api_key=news_api_key)
                print("✓ NewsAPI підключено")
            except Exception as e:
                print(f"⚠️  Помилка підключення NewsAPI: {e}")
    
    def get_forex_news(self, query='EUR USD forex', days_back=7, language='en'):
        """
        Завантаження новин про валютний ринок
        
        Args:
            query: Пошуковий запит
            days_back: Скільки днів назад шукати
            language: Мова новин
        
        Returns:
            List новин
        """
        if not self.newsapi:
            print("⚠️  NewsAPI не налаштовано")
            return []
        
        try:
            from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            
            articles = self.newsapi.get_everything(
                q=query,
                from_param=from_date,
                language=language,
                sort_by='relevancy',
                page_size=100
            )
            
            return articles.get('articles', [])
            
        except Exception as e:
            print(f"Помилка завантаження новин: {e}")
            return []
    
    def analyze_sentiment_textblob(self, text):
        """
        Аналіз сентименту через TextBlob
        
        Args:
            text: Текст для аналізу
        
        Returns:
            Dict з результатами
        """
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1 до 1
            subjectivity = blob.sentiment.subjectivity  # 0 до 1
            
            # Класифікація
            if polarity > 0.1:
                sentiment = 'positive'
            elif polarity < -0.1:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            return {
                'polarity': polarity,
                'subjectivity': subjectivity,
                'sentiment': sentiment
            }
        except:
            return {'polarity': 0, 'subjectivity': 0, 'sentiment': 'neutral'}
    
    def analyze_sentiment_vader(self, text):
        """
        Аналіз сентименту через VADER (краще для фінансових новин)
        
        Args:
            text: Текст для аналізу
        
        Returns:
            Dict з результатами
        """
        try:
            scores = self.vader.polarity_scores(text)
            
            # Класифікація
            compound = scores['compound']
            if compound >= 0.05:
                sentiment = 'positive'
            elif compound <= -0.05:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            return {
                'positive': scores['pos'],
                'negative': scores['neg'],
                'neutral': scores['neu'],
                'compound': compound,
                'sentiment': sentiment
            }
        except:
            return {'positive': 0, 'negative': 0, 'neutral': 1, 'compound': 0, 'sentiment': 'neutral'}
    
    def get_news_sentiment_score(self, currency_pair='EUR/USD', days_back=7):
        """
        Отримання загального сентименту новин для валютної пари
        
        Args:
            currency_pair: Валютна пара
            days_back: Скільки днів аналізувати
        
        Returns:
            Dict з агрегованим сентиментом
        """
        print(f"\n📰 Аналіз новин для {currency_pair}...")
        
        # Формування запиту
        query = currency_pair.replace('/', ' ') + ' forex exchange rate'
        
        # Завантаження новин
        articles = self.get_forex_news(query, days_back)
        
        if not articles:
            print("⚠️  Новини не знайдено")
            return {
                'sentiment_score': 0,
                'sentiment': 'neutral',
                'news_count': 0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0
            }
        
        print(f"✓ Знайдено {len(articles)} новин")
        
        # Аналіз кожної новини
        sentiments = []
        for article in articles:
            title = article.get('title', '')
            description = article.get('description', '')
            text = f"{title}. {description}"
            
            # Використовуємо VADER (краще для фінансів)
            vader_result = self.analyze_sentiment_vader(text)
            sentiments.append(vader_result)
        
        # Агрегація результатів
        df = pd.DataFrame(sentiments)
        
        avg_compound = df['compound'].mean()
        positive_count = (df['sentiment'] == 'positive').sum()
        negative_count = (df['sentiment'] == 'negative').sum()
        neutral_count = (df['sentiment'] == 'neutral').sum()
        
        # Визначення загального сентименту
        if avg_compound >= 0.05:
            overall_sentiment = 'positive'
        elif avg_compound <= -0.05:
            overall_sentiment = 'negative'
        else:
            overall_sentiment = 'neutral'
        
        result = {
            'sentiment_score': avg_compound,
            'sentiment': overall_sentiment,
            'news_count': len(articles),
            'positive_count': int(positive_count),
            'negative_count': int(negative_count),
            'neutral_count': int(neutral_count),
            'positive_ratio': positive_count / len(articles) if articles else 0,
            'negative_ratio': negative_count / len(articles) if articles else 0
        }
        
        print(f"\n📊 Результати аналізу:")
        print(f"  Загальний сентимент: {overall_sentiment.upper()}")
        print(f"  Оцінка: {avg_compound:.3f}")
        print(f"  Позитивних: {positive_count}, Негативних: {negative_count}, Нейтральних: {neutral_count}")
        
        return result
    
    def get_sentiment_features(self, currency_pair='EUR/USD'):
        """
        Отримання ознак сентименту для ML моделі
        
        Returns:
            Dict з ознаками
        """
        sentiment_data = self.get_news_sentiment_score(currency_pair)
        
        return {
            'news_sentiment_score': sentiment_data['sentiment_score'],
            'news_positive_ratio': sentiment_data['positive_ratio'],
            'news_negative_ratio': sentiment_data['negative_ratio'],
            'news_count': sentiment_data['news_count']
        }
    
    def set_news_api_key(self, api_key):
        """Встановлення NewsAPI ключа"""
        self.news_api_key = api_key
        try:
            self.newsapi = NewsApiClient(api_key=api_key)
            print("✓ NewsAPI ключ встановлено")
        except Exception as e:
            print(f"❌ Помилка: {e}")


if __name__ == "__main__":
    # Приклад використання
    analyzer = NewsSentimentAnalyzer()
    
    print("\n⚠️  Для використання аналізу новин:")
    print("1. Зареєструйтесь на https://newsapi.org/")
    print("2. Отримайте безкоштовний API ключ")
    print("3. Використайте: analyzer.set_news_api_key('ваш_ключ')")