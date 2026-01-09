import matplotlib.pyplot as plt
import seaborn as sns
import os

def set_style():
    sns.set(style="whitegrid")

def plot_stress_distribution(df, out_dir):
    """Histogram of Service Stress Ratio."""
    plt.figure(figsize=(10, 6))
    sns.histplot(df['service_stress_ratio'], bins=50, kde=True, color='teal')
    plt.title('Distribution of Service Stress Ratio', fontsize=14, fontweight='bold')
    plt.xlabel('Stress Ratio (Updates / Enrolments)', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'stress_ratio_distribution.png'), dpi=300, bbox_inches='tight')
    plt.close()

def plot_top_districts(df, out_dir):
    """Bar chart of top 10 stressed districts."""
    # Average stress per district (include state for clarity)
    district_stress = df.groupby(['state', 'district'])['service_stress_ratio'].mean().reset_index()
    district_stress = district_stress.sort_values('service_stress_ratio', ascending=False).head(10)
    district_stress['district_label'] = district_stress['district'] + ', ' + district_stress['state']
    
    plt.figure(figsize=(12, 8))
    sns.barplot(x=district_stress['service_stress_ratio'].values, 
                y=district_stress['district_label'].values, 
                palette='magma')
    plt.title('Top 10 Districts by Average Service Stress Ratio', fontsize=14, fontweight='bold')
    plt.xlabel('Average Service Stress Ratio', fontsize=12)
    plt.ylabel('District', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'top_10_stressed_districts.png'), dpi=300, bbox_inches='tight')
    plt.close()

def plot_time_series(df, out_dir):
    """Time series of aggregated enrolments vs updates."""
    daily_agg = df.groupby('date')[['total_enrolments', 'total_demographic_updates', 'total_biometric_updates']].sum().reset_index()
    daily_agg['total_updates'] = daily_agg['total_demographic_updates'] + daily_agg['total_biometric_updates']
    daily_agg = daily_agg.sort_values('date')
    
    plt.figure(figsize=(14, 6))
    plt.plot(daily_agg['date'], daily_agg['total_enrolments'], label='Enrolments', color='blue', linewidth=2)
    plt.plot(daily_agg['date'], daily_agg['total_updates'], label='Total Updates', color='red', linewidth=2)
    plt.title('Daily Trend: Enrolments vs Updates', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Volume', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'time_series_trend.png'), dpi=300, bbox_inches='tight')
    plt.close()

def plot_feature_importance(model, out_dir):
    """Feature importance plot provided appropriate model."""
    if hasattr(model, 'feature_importances_'):
        features = ['total_enrolments', 'total_demographic_updates', 'total_biometric_updates', 'service_stress_ratio']
        importances = model.feature_importances_
        
        plt.figure(figsize=(8, 5))
        sns.barplot(x=importances, y=features, palette='viridis')
        plt.title('Model Feature Importance', fontsize=14, fontweight='bold')
        plt.xlabel('Importance', fontsize=12)
        plt.ylabel('Feature', fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, 'feature_importance.png'), dpi=300, bbox_inches='tight')
        plt.close()
    else:
        print("Model does not have feature_importances_ attribute (e.g., Logistic Regression)")
