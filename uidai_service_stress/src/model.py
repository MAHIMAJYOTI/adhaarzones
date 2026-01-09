import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

def train_stress_model(df):
    """
    Trains a classification model to predict stress labels.
    Inputs: totals, ratio
    Target: stress_label
    """
    features = [
        'total_enrolments', 
        'total_demographic_updates', 
        'total_biometric_updates', 
        'service_stress_ratio'
    ]
    target = 'stress_label'
    
    # Drop NaNs
    df_clean = df.dropna(subset=features + [target])
    
    X = df_clean[features]
    y = df_clean[target]
    
    print(f"Training on {len(X)} samples...")
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Using Random Forest as preferred
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    print("Model Training Complete.")
    
    return model, X_test, y_test

def evaluate_model(model, X_test, y_test):
    """
    Evaluates the model and returns report.
    """
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred)
    
    print("Classification Report:\n", report)
    
    return report, conf_matrix

def save_model(model, output_dir):
    """Saves the trained model."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    path = os.path.join(output_dir, 'stress_classifier.joblib')
    joblib.dump(model, path)
    print(f"Model saved to {path}")
