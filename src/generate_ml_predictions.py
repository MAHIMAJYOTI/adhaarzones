"""
Generate ML predictions CSV from the trained Random Forest model.
This script loads the saved model and generates predictions for all districts.
"""

import os
import pandas as pd
import joblib
import numpy as np

def generate_ml_predictions():
    """Generate ML predictions for all districts and save to CSV."""
    
    # Paths
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    model_path = os.path.join(repo_root, 'outputs', 'models', 'stress_classifier.joblib')
    district_stats_path = os.path.join(repo_root, 'outputs', 'tables', 'district_stress_statistics.csv')
    output_path = os.path.join(repo_root, 'outputs', 'tables', 'ml_predictions.csv')
    
    # Check if model exists
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}")
        print("Please run the pipeline first to train the model.")
        return
    
    # Load model
    print("Loading Random Forest model...")
    model = joblib.load(model_path)
    print("Model loaded successfully!")
    
    # Load district statistics
    print("Loading district data...")
    district_df = pd.read_csv(district_stats_path)
    print(f"Loaded {len(district_df)} districts")
    
    # Prepare features for prediction
    features = ['total_enrolments', 'total_demographic_updates', 'total_biometric_updates', 'service_stress_ratio']
    
    # Check if all features exist
    missing_features = [f for f in features if f not in district_df.columns]
    if missing_features:
        print(f"Error: Missing features: {missing_features}")
        return
    
    # Extract features
    X = district_df[features].fillna(0)
    
    # Make predictions
    print("Generating ML predictions...")
    predictions = model.predict(X)
    prediction_proba = model.predict_proba(X)
    
    # Map predictions to labels
    label_map = {0: 'Low Stress', 1: 'Moderate Stress', 2: 'High Stress'}
    predicted_labels = [label_map[pred] for pred in predictions]
    
    # Get feature importances
    feature_importances = model.feature_importances_
    importance_dict = dict(zip(features, feature_importances))
    
    # Create results DataFrame
    results_df = district_df[['state', 'district']].copy()
    results_df['ml_predicted_category'] = predicted_labels
    results_df['ml_prediction_confidence'] = [max(proba) for proba in prediction_proba]
    results_df['ml_predicted_low_prob'] = [proba[0] for proba in prediction_proba]
    results_df['ml_predicted_moderate_prob'] = [proba[1] for proba in prediction_proba]
    results_df['ml_predicted_high_prob'] = [proba[2] for proba in prediction_proba]
    
    # Add actual Z-score based category for comparison
    results_df['z_score_category'] = district_df['stress_category']
    
    # Add feature values
    for feature in features:
        results_df[f'feature_{feature}'] = district_df[feature]
    
    # Save to CSV
    results_df.to_csv(output_path, index=False)
    print(f"\nML predictions saved to: {output_path}")
    print(f"Total predictions: {len(results_df)}")
    
    # Print summary
    print("\n=== ML PREDICTION SUMMARY ===")
    print(f"High Stress (ML): {len(results_df[results_df['ml_predicted_category'] == 'High Stress'])}")
    print(f"Moderate Stress (ML): {len(results_df[results_df['ml_predicted_category'] == 'Moderate Stress'])}")
    print(f"Low Stress (ML): {len(results_df[results_df['ml_predicted_category'] == 'Low Stress'])}")
    
    print("\n=== FEATURE IMPORTANCE ===")
    for feature, importance in sorted(importance_dict.items(), key=lambda x: x[1], reverse=True):
        print(f"{feature}: {importance:.4f}")
    
    # Save feature importance to a separate file
    importance_df = pd.DataFrame([
        {'feature': feat, 'importance': imp} 
        for feat, imp in sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
    ])
    importance_path = os.path.join(repo_root, 'outputs', 'tables', 'ml_feature_importance.csv')
    importance_df.to_csv(importance_path, index=False)
    print(f"\nFeature importance saved to: {importance_path}")
    
    return results_df

if __name__ == "__main__":
    generate_ml_predictions()

