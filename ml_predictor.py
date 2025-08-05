# ml_predictor.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
from ta.momentum import RSIIndicator
from ta.trend import MACD
import warnings
warnings.filterwarnings('ignore')

class NextDayPredictor:
    def __init__(self):
        self.models = {
            'Random Forest': RandomForestClassifier(n_estimators=50, random_state=42, max_depth=5),
            'Logistic Regression': LogisticRegression(random_state=42)
        }
        self.scaler = StandardScaler()
        self.trained_models = {}
        
    def prepare_features(self, df):
        """Add technical indicators for ML"""
        df = df.copy()
        
        # Technical indicators
        close_series = df["Close"].squeeze()
        df["rsi"] = RSIIndicator(close_series).rsi()
        
        # MACD
        macd = MACD(close_series)
        df["macd"] = macd.macd()
        df["macd_signal"] = macd.macd_signal()
        
        # Additional features
        df["price_change"] = df["Close"].pct_change()
        df["volume_ratio"] = df["Volume"] / df["Volume"].rolling(window=20).mean()
        
        # Target: next day movement (1 for up, 0 for down)
        df["next_day_return"] = df["Close"].shift(-1) / df["Close"] - 1
        df["target"] = (df["next_day_return"] > 0).astype(int)
        
        # Remove NaN values
        df = df.dropna()
        return df
    
    def train_and_predict(self, df):
        """Train models and get next day predictions"""
        print("=== ML NEXT DAY PREDICTION ===")
        
        # Prepare data
        df_ml = self.prepare_features(df)
        
        # Features
        feature_cols = ['rsi', 'macd', 'macd_signal', 'price_change', 'volume_ratio']
        X = df_ml[feature_cols]
        y = df_ml['target']
        
        print(f"Dataset shape: {X.shape}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.3, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train both models and get predictions
        predictions = {}
        
        for model_name, model in self.models.items():
            print(f"\n--- {model_name} ---")
            
            # Train model
            model.fit(X_train_scaled, y_train)
            self.trained_models[model_name] = model
            
            # Test predictions
            y_pred = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            
            print(f"Accuracy: {accuracy:.4f}")
            print("Classification Report:")
            print(classification_report(y_test, y_pred, target_names=['DOWN', 'UP']))
            
            # Next day prediction (latest data point)
            latest_features = X.iloc[-1:].values
            latest_scaled = self.scaler.transform(latest_features)
            
            prediction = model.predict(latest_scaled)[0]
            probability = model.predict_proba(latest_scaled)[0]
            
            predictions[model_name] = {
                'prediction': 'UP' if prediction == 1 else 'DOWN',
                'confidence': max(probability),
                'accuracy': accuracy
            }
            
            print(f"Next Day Prediction: {predictions[model_name]['prediction']} (Confidence: {predictions[model_name]['confidence']:.3f})")
        
        return predictions