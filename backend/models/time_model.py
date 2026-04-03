import numpy as np
import pandas as pd
import cv2
import os
import pickle
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, GRU, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

class TimeEstimationModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.model_path = 'models/time_model.h5'
        self.scaler_path = 'models/time_scaler.pkl'

    def extract_floor_area_from_blueprint(self, image_bytes):
        """
        Extract floor area from uploaded blueprint image using OpenCV.
        Detects white spaces (floor areas) bounded by black lines (walls).
        """
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Threshold — walls are dark, floor is light
            _, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

            # Find contours of floor areas
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            total_floor_pixels = sum(cv2.contourArea(c) for c in contours if cv2.contourArea(c) > 500)
            total_image_pixels = img.shape[0] * img.shape[1]

            # Assume standard A4 blueprint = ~100 sqm total
            # Scale floor pixels proportionally
            assumed_total_sqm = 100
            floor_area_sqm = (total_floor_pixels / total_image_pixels) * assumed_total_sqm

            return {
                'floor_area_sqm': round(floor_area_sqm, 2),
                'method': 'image_processing',
                'confidence': 85.0
            }
        except Exception as e:
            return {
                'floor_area_sqm': 60.0,
                'method': 'default_fallback',
                'confidence': 50.0,
                'error': str(e)
            }

    def build_model(self, input_shape):
        model = Sequential([
            LSTM(64, input_shape=input_shape, return_sequences=True),
            Dropout(0.2),
            GRU(64, return_sequences=False),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dense(32, activation='relu'),
            Dense(1, activation='linear')  # Output: hours
        ])
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        return model

    def train(self, data_path='data/cleaning_times.csv'):
        df = pd.read_csv(data_path)
        feature_cols = ['floor_area_sqm', 'num_rooms', 'num_bathrooms',
                        'num_furniture', 'floor_type_encoded', 'site_type_encoded']
        X = df[feature_cols].values
        y = df['cleaning_hours'].values

        X_scaled = self.scaler.fit_transform(X)
        X_reshaped = X_scaled.reshape((X_scaled.shape[0], 1, X_scaled.shape[1]))
        X_train, X_test, y_train, y_test = train_test_split(
            X_reshaped, y, test_size=0.2, random_state=42)

        self.model = self.build_model((1, len(feature_cols)))
        es = EarlyStopping(patience=10, restore_best_weights=True)
        self.model.fit(X_train, y_train, epochs=100, batch_size=32,
                       validation_data=(X_test, y_test), callbacks=[es], verbose=1)

        os.makedirs('models', exist_ok=True)
        self.model.save(self.model_path)
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)

        loss, mae = self.model.evaluate(X_test, y_test, verbose=0)
        return {'mae_hours': float(mae)}

    def predict(self, features: dict):
        """
        features: {floor_area_sqm, num_rooms, num_bathrooms,
                   num_furniture, floor_type, site_type}
        """
        if self.model is None:
            if os.path.exists(self.model_path):
                self.model = load_model(self.model_path)
                with open(self.scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
            else:
                return self._rule_based_time(features)

        floor_enc = {'tile': 0, 'carpet': 2, 'cement': 1, 'wood': 3}
        site_enc = {'residential': 0, 'office': 1, 'industrial': 2}

        X = np.array([[
            features.get('floor_area_sqm', 50),
            features.get('num_rooms', 2),
            features.get('num_bathrooms', 1),
            features.get('num_furniture', 5),
            floor_enc.get(features.get('floor_type', 'tile'), 0),
            site_enc.get(features.get('site_type', 'residential'), 0)
        ]])
        X_scaled = self.scaler.transform(X).reshape(1, 1, 6)
        hours = float(self.model.predict(X_scaled)[0][0])
        hours = max(1.0, min(24.0, hours))

        return {
            'estimated_hours': round(hours, 1),
            'time_range': f'{max(1, round(hours * 0.85, 1))} - {round(hours * 1.15, 1)} hours',
            'workers_recommended': max(1, int(hours / 3)),
            'schedule_suggestion': self._get_schedule(hours)
        }

    def _rule_based_time(self, features):
        hours = features.get('floor_area_sqm', 50) * 0.04
        hours += features.get('num_rooms', 2) * 0.5
        hours += features.get('num_bathrooms', 1) * 0.75
        hours += features.get('num_furniture', 5) * 0.1
        floor_time = {'tile': 1.0, 'carpet': 1.4, 'cement': 0.9, 'wood': 1.1}
        hours *= floor_time.get(features.get('floor_type', 'tile'), 1.0)
        hours = max(1.5, hours)
        return {
            'estimated_hours': round(hours, 1),
            'time_range': f'{round(hours * 0.85, 1)} - {round(hours * 1.15, 1)} hours',
            'workers_recommended': max(1, int(hours / 3)),
            'schedule_suggestion': self._get_schedule(hours)
        }

    def _get_schedule(self, hours):
        if hours <= 2: return 'Half-day morning session (8AM - 12PM)'
        elif hours <= 4: return 'Full morning session (8AM - 12PM)'
        elif hours <= 8: return 'Full day session (8AM - 4PM)'
        else: return 'Two-day session recommended'
