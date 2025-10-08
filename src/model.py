"""
Модуль для навчання та використання моделі машинного навчання
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score
import joblib
import os


class TradingModel:
    """Клас для навчання та використання моделі прогнозування"""
    
    def __init__(self, model_type='random_forest'):
        """
        Ініціалізація моделі
        
        Args:
            model_type: Тип моделі ('random_forest' або 'gradient_boosting')
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.feature_importance = None
        
        # Ініціалізація моделі
        if model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=10,
                min_samples_leaf=5,
                max_features='sqrt',
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
        elif model_type == 'gradient_boosting':
            self.model = GradientBoostingClassifier(
                n_estimators=200,
                learning_rate=0.1,
                max_depth=5,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42
            )
        else:
            raise ValueError(f"Невідомий тип моделі: {model_type}")
    
    def train(self, df, target_col='Target', test_size=0.2):
        """
        Навчання моделі
        
        Args:
            df: DataFrame з ознаками та цільовою змінною
            target_col: Назва стовпця з цільовою змінною
            test_size: Розмір тестової вибірки
        
        Returns:
            Dict з метриками якості моделі
        """
        print(f"Навчання моделі {self.model_type}...")
        
        # Підготовка даних
        exclude_cols = [target_col, 'Future_Return', 'Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 'Price_Change']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        self.feature_names = feature_cols
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        # Перевірка наявності даних
        if len(X) == 0:
            raise ValueError(f"Немає даних для навчання! Перевірте вхідний DataFrame. Розмір: {len(df)}")
        
        print(f"Кількість зразків для навчання: {len(X)}")
        print(f"Кількість ознак: {len(feature_cols)}")
        
        # Розділення на train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Нормалізація ознак
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Навчання моделі
        print(f"Розмір навчальної вибірки: {len(X_train)}")
        print(f"Розмір тестової вибірки: {len(X_test)}")
        
        self.model.fit(X_train_scaled, y_train)
        
        # Прогнозування
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Оцінка якості
        print("\n=== Результати на навчальній вибірці ===")
        print(f"Accuracy: {accuracy_score(y_train, y_pred_train):.4f}")
        
        print("\n=== Результати на тестовій вибірці ===")
        print(f"Accuracy: {accuracy_score(y_test, y_pred_test):.4f}")
        print(f"Precision: {precision_score(y_test, y_pred_test, average='weighted'):.4f}")
        print(f"Recall: {recall_score(y_test, y_pred_test, average='weighted'):.4f}")
        print(f"F1-Score: {f1_score(y_test, y_pred_test, average='weighted'):.4f}")
        
        print("\nКласифікаційний звіт:")
        print(classification_report(y_test, y_pred_test, target_names=['SELL', 'HOLD', 'BUY']))
        
        print("\nМатриця помилок:")
        print(confusion_matrix(y_test, y_pred_test))
        
        # Важливість ознак
        if hasattr(self.model, 'feature_importances_'):
            self.feature_importance = pd.DataFrame({
                'feature': feature_cols,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\nТоп-20 найважливіших ознак:")
            print(self.feature_importance.head(20))
        
        # Крос-валідація
        print("\nКрос-валідація (5-fold)...")
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5, scoring='accuracy')
        print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        metrics = {
            'train_accuracy': accuracy_score(y_train, y_pred_train),
            'test_accuracy': accuracy_score(y_test, y_pred_test),
            'test_precision': precision_score(y_test, y_pred_test, average='weighted'),
            'test_recall': recall_score(y_test, y_pred_test, average='weighted'),
            'test_f1': f1_score(y_test, y_pred_test, average='weighted'),
            'cv_accuracy_mean': cv_scores.mean(),
            'cv_accuracy_std': cv_scores.std()
        }
        
        return metrics
    
    def predict(self, X):
        """
        Прогнозування для нових даних
        
        Args:
            X: Масив або DataFrame з ознаками
        
        Returns:
            Масив з прогнозами (-1: SELL, 0: HOLD, 1: BUY)
        """
        if self.model is None:
            raise ValueError("Модель не навчена. Спочатку викличте метод train()")
        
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
            Масив з ймовірностями для кожного класу
        """
        if self.model is None:
            raise ValueError("Модель не навчена. Спочатку викличте метод train()")
        
        if isinstance(X, pd.DataFrame):
            X = X[self.feature_names].values
        
        X_scaled = self.scaler.transform(X)
        probabilities = self.model.predict_proba(X_scaled)
        
        return probabilities
    
    def save_model(self, filepath='models/forex_model.pkl'):
        """
        Збереження моделі у файл
        
        Args:
            filepath: Шлях до файлу для збереження
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance,
            'model_type': self.model_type
        }
        
        joblib.dump(model_data, filepath)
        print(f"Модель збережена: {filepath}")
    
    def load_model(self, filepath='models/forex_model.pkl'):
        """
        Завантаження моделі з файлу
        
        Args:
            filepath: Шлях до файлу моделі
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Файл моделі не знайдено: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.feature_importance = model_data.get('feature_importance')
        self.model_type = model_data.get('model_type', 'random_forest')
        
        print(f"Модель завантажена: {filepath}")
    
    def optimize_hyperparameters(self, df, target_col='Target'):
        """
        Оптимізація гіперпараметрів за допомогою GridSearchCV
        
        Args:
            df: DataFrame з ознаками та цільовою змінною
            target_col: Назва стовпця з цільовою змінною
        
        Returns:
            Dict з найкращими параметрами
        """
        print("Оптимізація гіперпараметрів...")
        
        # Підготовка даних
        exclude_cols = [target_col, 'Future_Return', 'Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 'Price_Change']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        X_scaled = self.scaler.fit_transform(X)
        
        # Параметри для пошуку
        if self.model_type == 'random_forest':
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 15, 20],
                'min_samples_split': [5, 10, 15],
                'min_samples_leaf': [2, 5, 10]
            }
        else:
            param_grid = {
                'n_estimators': [100, 200, 300],
                'learning_rate': [0.05, 0.1, 0.2],
                'max_depth': [3, 5, 7],
                'min_samples_split': [5, 10, 15]
            }
        
        grid_search = GridSearchCV(
            self.model,
            param_grid,
            cv=5,
            scoring='accuracy',
            n_jobs=-1,
            verbose=2
        )
        
        grid_search.fit(X_scaled, y)
        
        print(f"\nНайкращі параметри: {grid_search.best_params_}")
        print(f"Найкраща точність: {grid_search.best_score_:.4f}")
        
        self.model = grid_search.best_estimator_
        
        return grid_search.best_params_


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    from feature_engineering import FeatureEngineer
    
    # Завантаження та підготовка даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='1y', interval='1h')
    
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    # Навчання моделі
    model = TradingModel(model_type='random_forest')
    metrics = model.train(features_df)
    
    # Збереження моделі
    model.save_model('models/forex_model.pkl')
