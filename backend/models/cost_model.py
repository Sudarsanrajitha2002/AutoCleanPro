import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, GRU, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import pickle
import os

class CostPredictionModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.model_path = 'models/cost_model.h5'
        self.scaler_path = 'models/cost_scaler.pkl'

    def preprocess(self, df):
        categorical_cols = ['site_type', 'floor_type']
        for col in categorical_cols:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                df[col] = self.label_encoders[col].fit_transform(df[col])
            else:
                df[col] = self.label_encoders[col].transform(df[col])
        return df

    def build_model(self, input_shape, num_classes):
        model = Sequential([
            LSTM(64, input_shape=input_shape, return_sequences=True),
            Dropout(0.2),
            GRU(64, return_sequences=False),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dense(num_classes, activation='softmax')
        ])
        model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        return model

    def train(self, data_path='data/cleaning_costs.csv'):
        df = pd.read_csv(data_path)
        df = self.preprocess(df)

        feature_cols = ['site_type', 'floor_type', 'num_rooms', 'num_bathrooms',
                        'num_tables', 'num_chairs', 'floor_area_sqm', 'window_size']
        X = df[feature_cols].values
        y = df['cost_category'].values

        X = self.scaler.fit_transform(X)
        X = X.reshape((X.shape[0], 1, X.shape[1]))

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        num_classes = len(np.unique(y))
        self.model = self.build_model((1, len(feature_cols)), num_classes)

        es = EarlyStopping(patience=10, restore_best_weights=True)
        self.model.fit(X_train, y_train, epochs=100, batch_size=32,
                       validation_data=(X_test, y_test), callbacks=[es], verbose=1)

        os.makedirs('models', exist_ok=True)
        self.model.save(self.model_path)
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)

        _, acc = self.model.evaluate(X_test, y_test, verbose=0)
        return {'accuracy': float(acc)}

    def predict(self, features: dict):
        """
        features: {
            site_type, floor_type, num_rooms, num_bathrooms,
            num_tables, num_chairs, floor_area_sqm, window_size
        }
        """
        if self.model is None:
            if os.path.exists(self.model_path):
                self.model = load_model(self.model_path)
                with open(self.scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
            else:
                return self._rule_based_estimate(features)

        df = pd.DataFrame([features])
        df = self.preprocess(df)
        feature_cols = ['site_type', 'floor_type', 'num_rooms', 'num_bathrooms',
                        'num_tables', 'num_chairs', 'floor_area_sqm', 'window_size']
        X = self.scaler.transform(df[feature_cols].values)
        X = X.reshape((1, 1, X.shape[1]))

        pred = self.model.predict(X)
        cost_category = np.argmax(pred[0])
        cost_ranges = {0: (2000, 4000), 1: (4000, 7000), 2: (7000, 12000),
                       3: (12000, 20000), 4: (20000, 35000)}
        low, high = cost_ranges.get(cost_category, (5000, 10000))
        return {
            'estimated_cost_lkr': int((low + high) / 2),
            'cost_range': f'LKR {low:,} - {high:,}',
            'confidence': float(np.max(pred[0])) * 100
        }

    def _rule_based_estimate(self, features):
        """Fallback rule-based estimation when model not trained yet"""
        base = 2000
        base += features.get('floor_area_sqm', 50) * 30
        base += features.get('num_rooms', 2) * 500
        base += features.get('num_bathrooms', 1) * 800
        base += features.get('num_tables', 0) * 200
        base += features.get('num_chairs', 0) * 100
        floor_multiplier = {'tile': 1.0, 'carpet': 1.3, 'cement': 0.9, 'wood': 1.2}
        base *= floor_multiplier.get(features.get('floor_type', 'tile'), 1.0)
        site_multiplier = {'residential': 1.0, 'office': 1.2, 'industrial': 1.5}
        base *= site_multiplier.get(features.get('site_type', 'residential'), 1.0)
        return {
            'estimated_cost_lkr': int(base),
            'cost_range': f'LKR {int(base * 0.85):,} - {int(base * 1.15):,}',
            'confidence': 75.0
        }
