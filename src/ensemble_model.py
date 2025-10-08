"""
Модуль з ансамблем ML моделей для максимальної точності
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import xgboost as xgb
import lightgbm as lgb
from catboost import CatBoostClassifier
from sklearn.ensemble import VotingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
import joblib
import os


class EnsembleModel:
    """Ансамбль моделей для максимальної точності прогнозування"""
    
    def __init__(self, model_type='voting'):
        """
        Ініціалізація ансамблю
        
        Args:
            model_type: Тип ансамблю ('voting' або 'stacking')
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        
        # Ініціалізація базових моделей
        self.xgb_model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=7,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='mlogloss'
        )
        
        self.lgb_model = lgb.LGBMClassifier(
            n_estimators=200,
            max_depth=7,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            verbose=-1
        )
        
        self.cat_model = CatBoostClassifier(
            iterations=200,
            depth=7,
            learning_rate=0.1,
            random_state=42,
            verbose=False
        )
        
        # Створення ансамблю
        if model_type == 'voting':
            # Voting Classifier - голосування моделей
            self.model = VotingClassifier(
                estimators=[
                    ('xgb', self.xgb_model),
                    ('lgb', self.lgb_model),
                    ('cat', self.cat_model)
                ],
                voting='soft'  # Використовуємо ймовірності
            )
        elif model_type == 'stacking':
            # Stacking Classifier - стекінг моделей
            self.model = StackingClassifier(
                estimators=[
                    ('xgb', self.xgb_model),
                    ('lgb', self.lgb_model),
                    ('cat', self.cat_model)
                ],
                final_estimator=LogisticRegression(max_iter=1000),
                cv=5
            )
    
    def train(self, df, target_col='Target', test_size=0.2):
        """
        Навчання ансамблю моделей
        
        Args:
            df: DataFrame з ознаками та цільовою змінною
            target_col: Назва стовпця з цільовою змінною
            test_size: Розмір тестової вибірки
        
        Returns:
            Dict з метриками якості
        """
        print(f"\n🧠 Навчання ансамблю моделей ({self.model_type})...")
        
        # Підготовка даних
        exclude_cols = [target_col, 'Future_Return', 'Open', 'High', 'Low', 'Close', 
                       'Volume', 'Returns', 'Price_Change', 'Future_Price', 'Future_Change_Pct']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        self.feature_names = feature_cols
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        # Перевірка наявності даних
        if len(X) == 0:
            raise ValueError("Немає даних для навчання!")
        
        print(f"Кількість зразків: {len(X)}")
        print(f"Кількість ознак: {len(feature_cols)}")
        
        # Розділення на train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Нормалізація ознак
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Навчання ансамблю
        print(f"Розмір навчальної вибірки: {len(X_train)}")
        print(f"Розмір тестової вибірки: {len(X_test)}")
        print("\nНавчання моделей...")
        
        self.model.fit(X_train_scaled, y_train)
        
        # Прогнозування
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Оцінка якості
        train_accuracy = accuracy_score(y_train, y_pred_train)
        test_accuracy = accuracy_score(y_test, y_pred_test)
        
        print("\n" + "="*60)
        print("РЕЗУЛЬТАТИ НАВЧАННЯ АНСАМБЛЮ")
        print("="*60)
        print(f"\nНавчальна вибірка:")
        print(f"  Accuracy: {train_accuracy:.4f}")
        
        print(f"\nТестова вибірка:")
        print(f"  Accuracy: {test_accuracy:.4f}")
        
        print("\nКласифікаційний звіт:")
        print(classification_report(y_test, y_pred_test, 
                                   target_names=['SELL', 'HOLD', 'BUY']))
        
        print("\nМатриця помилок:")
        print(confusion_matrix(y_test, y_pred_test))
        
        # Важливість ознак (для XGBoost)
        if hasattr(self.model.named_estimators_['xgb'], 'feature_importances_'):
            feature_importance = pd.DataFrame({
                'feature': feature_cols,
                'importance': self.model.named_estimators_['xgb'].feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\nТоп-15 найважливіших ознак (XGBoost):")
            print(feature_importance.head(15))
        
        print("="*60)
        
        metrics = {
            'train_accuracy': train_accuracy,
            'test_accuracy': test_accuracy,
            'model_type': self.model_type
        }
        
        return metrics
    
    def predict(self, X):
        """
        Прогнозування для нових даних
        
        Args:
            X: Масив або DataFrame з ознаками
        
        Returns:
            Масив з прогнозами
        """
        if self.model is None:
            raise ValueError("Модель не навчена!")
        
        if isinstance(X, pd.DataFrame):
            X = X[self.feature_names].values
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, X):
        """
        Прогнозування ймовірностей класів
        
        Args:
            X: Масив або DataFrame з ознаками
        
        Returns:
            Масив з ймовірностями
        """
        if self.model is None:
            raise ValueError("Модель не навчена!")
        
        if isinstance(X, pd.DataFrame):
            X = X[self.feature_names].values
        
        X_scaled = self.scaler.transform(X)
        probabilities = self.model.predict_proba(X_scaled)
        
        return probabilities
    
    def save_model(self, filepath='models/ensemble_model.pkl'):
        """Збереження моделі"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_type': self.model_type
        }
        
        joblib.dump(model_data, filepath)
        print(f"Модель збережена: {filepath}")
    
    def load_model(self, filepath='models/ensemble_model.pkl'):
        """Завантаження моделі"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Файл моделі не знайдено: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.model_type = model_data.get('model_type', 'voting')
        
        print(f"Модель завантажена: {filepath}")


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    from feature_engineering import FeatureEngineer
    
    # Завантаження даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='5y', interval='1d')
    
    # Створення ознак
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    # Навчання ансамблю (Voting)
    print("\n" + "="*60)
    print("ТЕСТ 1: Voting Classifier")
    print("="*60)
    ensemble_voting = EnsembleModel(model_type='voting')
    metrics_voting = ensemble_voting.train(features_df)
    
    # Навчання ансамблю (Stacking)
    print("\n" + "="*60)
    print("ТЕСТ 2: Stacking Classifier")
    print("="*60)
    ensemble_stacking = EnsembleModel(model_type='stacking')
    metrics_stacking = ensemble_stacking.train(features_df)
    
    # Порівняння
    print("\n" + "="*60)
    print("ПОРІВНЯННЯ МОДЕЛЕЙ")
    print("="*60)
    print(f"Voting Accuracy:   {metrics_voting['test_accuracy']:.4f}")
    print(f"Stacking Accuracy: {metrics_stacking['test_accuracy']:.4f}")
    
    # Збереження кращої моделі
    if metrics_voting['test_accuracy'] > metrics_stacking['test_accuracy']:
        ensemble_voting.save_model('models/best_ensemble.pkl')
        print("\n✓ Voting модель збережена як найкраща")
    else:
        ensemble_stacking.save_model('models/best_ensemble.pkl')
        print("\n✓ Stacking модель збережена як найкраща")