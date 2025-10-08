"""
Модуль для завантаження фундаментальних економічних даних
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from fredapi import Fred
import pandas_datareader as pdr
import warnings
warnings.filterwarnings('ignore')


class FundamentalDataLoader:
    """Клас для завантаження економічних даних"""
    
    def __init__(self, fred_api_key=None):
        """
        Ініціалізація
        
        Args:
            fred_api_key: API ключ для FRED (Federal Reserve Economic Data)
                         Отримати безкоштовно: https://fred.stlouisfed.org/docs/api/api_key.html
        """
        self.fred_api_key = fred_api_key
        self.fred = None
        
        if fred_api_key:
            try:
                self.fred = Fred(api_key=fred_api_key)
                print("✓ FRED API підключено")
            except Exception as e:
                print(f"⚠️  Помилка підключення FRED API: {e}")
    
    def get_interest_rates(self, start_date=None, end_date=None):
        """
        Отримання процентних ставок
        
        Returns:
            DataFrame з процентними ставками США та Єврозони
        """
        if not self.fred:
            print("⚠️  FRED API не налаштовано. Використовуйте set_fred_key()")
            return pd.DataFrame()
        
        try:
            # Процентна ставка ФРС США
            fed_rate = self.fred.get_series('DFF', start_date, end_date)
            
            # Процентна ставка ЄЦБ (наближено через EURIBOR)
            ecb_rate = self.fred.get_series('IR3TIB01EZM156N', start_date, end_date)
            
            df = pd.DataFrame({
                'US_Interest_Rate': fed_rate,
                'EU_Interest_Rate': ecb_rate
            })
            
            df['Interest_Rate_Diff'] = df['US_Interest_Rate'] - df['EU_Interest_Rate']
            
            return df.fillna(method='ffill')
            
        except Exception as e:
            print(f"Помилка завантаження процентних ставок: {e}")
            return pd.DataFrame()
    
    def get_inflation_data(self, start_date=None, end_date=None):
        """
        Отримання даних про інфляцію
        
        Returns:
            DataFrame з даними про інфляцію
        """
        if not self.fred:
            return pd.DataFrame()
        
        try:
            # CPI США
            us_cpi = self.fred.get_series('CPIAUCSL', start_date, end_date)
            
            # CPI Єврозони
            eu_cpi = self.fred.get_series('CP0000EZ19M086NEST', start_date, end_date)
            
            df = pd.DataFrame({
                'US_CPI': us_cpi,
                'EU_CPI': eu_cpi
            })
            
            # Розрахунок річної інфляції
            df['US_Inflation_YoY'] = df['US_CPI'].pct_change(12) * 100
            df['EU_Inflation_YoY'] = df['EU_CPI'].pct_change(12) * 100
            df['Inflation_Diff'] = df['US_Inflation_YoY'] - df['EU_Inflation_YoY']
            
            return df.fillna(method='ffill')
            
        except Exception as e:
            print(f"Помилка завантаження інфляції: {e}")
            return pd.DataFrame()
    
    def get_gdp_data(self, start_date=None, end_date=None):
        """
        Отримання даних про ВВП
        
        Returns:
            DataFrame з даними про ВВП
        """
        if not self.fred:
            return pd.DataFrame()
        
        try:
            # ВВП США
            us_gdp = self.fred.get_series('GDP', start_date, end_date)
            
            # ВВП Єврозони
            eu_gdp = self.fred.get_series('CLVMNACSCAB1GQEA19', start_date, end_date)
            
            df = pd.DataFrame({
                'US_GDP': us_gdp,
                'EU_GDP': eu_gdp
            })
            
            # Зростання ВВП
            df['US_GDP_Growth'] = df['US_GDP'].pct_change(4) * 100  # Річне зростання
            df['EU_GDP_Growth'] = df['EU_GDP'].pct_change(4) * 100
            df['GDP_Growth_Diff'] = df['US_GDP_Growth'] - df['EU_GDP_Growth']
            
            return df.fillna(method='ffill')
            
        except Exception as e:
            print(f"Помилка завантаження ВВП: {e}")
            return pd.DataFrame()
    
    def get_unemployment_data(self, start_date=None, end_date=None):
        """
        Отримання даних про безробіття
        
        Returns:
            DataFrame з даними про безробіття
        """
        if not self.fred:
            return pd.DataFrame()
        
        try:
            # Безробіття США
            us_unemp = self.fred.get_series('UNRATE', start_date, end_date)
            
            # Безробіття Єврозони
            eu_unemp = self.fred.get_series('LRHUTTTTEZM156S', start_date, end_date)
            
            df = pd.DataFrame({
                'US_Unemployment': us_unemp,
                'EU_Unemployment': eu_unemp
            })
            
            df['Unemployment_Diff'] = df['US_Unemployment'] - df['EU_Unemployment']
            
            return df.fillna(method='ffill')
            
        except Exception as e:
            print(f"Помилка завантаження безробіття: {e}")
            return pd.DataFrame()
    
    def get_all_fundamental_data(self, start_date=None, end_date=None):
        """
        Отримання всіх фундаментальних даних
        
        Returns:
            DataFrame з усіма економічними показниками
        """
        print("\n📊 Завантаження фундаментальних даних...")
        
        # Завантаження всіх даних
        interest_rates = self.get_interest_rates(start_date, end_date)
        inflation = self.get_inflation_data(start_date, end_date)
        gdp = self.get_gdp_data(start_date, end_date)
        unemployment = self.get_unemployment_data(start_date, end_date)
        
        # Об'єднання всіх даних
        dfs = [interest_rates, inflation, gdp, unemployment]
        dfs = [df for df in dfs if not df.empty]
        
        if not dfs:
            print("⚠️  Не вдалося завантажити фундаментальні дані")
            return pd.DataFrame()
        
        result = pd.concat(dfs, axis=1)
        result = result.fillna(method='ffill').fillna(method='bfill')
        
        print(f"✓ Завантажено {len(result.columns)} економічних показників")
        print(f"  Період: {result.index[0]} - {result.index[-1]}")
        
        return result
    
    def set_fred_key(self, api_key):
        """Встановлення FRED API ключа"""
        self.fred_api_key = api_key
        try:
            self.fred = Fred(api_key=api_key)
            print("✓ FRED API ключ встановлено")
        except Exception as e:
            print(f"❌ Помилка: {e}")


if __name__ == "__main__":
    # Приклад використання
    loader = FundamentalDataLoader()
    
    # Для роботи потрібен FRED API ключ (безкоштовний)
    # Отримати тут: https://fred.stlouisfed.org/docs/api/api_key.html
    
    print("\n⚠️  Для використання фундаментальних даних:")
    print("1. Зареєструйтесь на https://fred.stlouisfed.org/")
    print("2. Отримайте API ключ")
    print("3. Використайте: loader.set_fred_key('ваш_ключ')")
    
    # Приклад з ключем:
    # loader.set_fred_key('your_api_key_here')
    # data = loader.get_all_fundamental_data()
    # print(data.head())