import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import numpy as np

def create_training_data():
    # Sample employee data
    data = {
        'experience': [1, 2, 5, 3, 4, 6, 8, 2, 5, 7],
        'age': [25, 30, 40, 28, 35, 45, 50, 27, 38, 42],
        'rating': [4.5, 4.8, 4.9, 4.6, 4.7, 4.8, 5.0, 4.4, 4.7, 4.9],
        'completed_tasks': [10, 25, 100, 30, 45, 80, 150, 20, 60, 90]
    }
    return pd.DataFrame(data)

def train_model():
    df = create_training_data()
    
    # Features and target
    X = df[['experience', 'age', 'rating', 'completed_tasks']]
    y = np.random.randint(0, 2, size=len(df))  # Binary classification
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Save model
    joblib.dump(model, 'employee_matcher.pkl')
    print(f"Model trained with accuracy: {model.score(X_test, y_test):.2f}")
    
    return model

if __name__ == '__main__':
    model = train_model()
    print("Model saved successfully!")
