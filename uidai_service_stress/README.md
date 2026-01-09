# UIDAI Service Stress Zone Analysis

## Project Overview

This project identifies Aadhaar Service Stress Zones using enrolment and update patterns from anonymized UIDAI datasets. The analysis focuses on district-level service stress indicators that reveal operational friction, infrastructure pressure, or demographic churn.

**Key Objective**: Classify districts into Low, Moderate, and High stress zones based on the ratio of updates (demographic + biometric) to new enrolments.

## Project Structure

```
uidai_service_stress/
│
├── data/
│   ├── enrolment/          # Extracted enrolment CSV files
│   ├── demographic/        # Extracted demographic update CSV files
│   ├── biometric/          # Extracted biometric update CSV files
│   └── processed/          # Processed analytical datasets
│
├── src/
│   ├── loader.py            # ZIP extraction and CSV loading
│   ├── preprocessing.py    # Data cleaning and district aggregation
│   ├── feature_engineering.py  # Compute totals and stress ratios
│   ├── analysis.py          # Z-score computation and stress labeling
│   ├── model.py             # ML model training and evaluation
│   ├── visualization.py    # Plot generation
│   └── run_pipeline.py      # Complete end-to-end pipeline
│
├── notebooks/
│   ├── 01_load_and_clean.ipynb          # Data loading and preprocessing
│   ├── 02_feature_engineering.ipynb     # Feature creation
│   └── 03_analysis_and_model.ipynb      # Analysis and ML modeling
│
├── outputs/
│   ├── figures/             # Generated visualizations
│   ├── tables/              # District-level statistics
│   └── models/              # Saved ML models
│
├── requirements.txt         # Python dependencies
├── explore_data.py         # Data exploration script
└── README.md              # This file
```

## Dataset Structure

### Enrolment Dataset
- **Columns**: `date`, `state`, `district`, `pincode`, `age_0_5`, `age_5_17`, `age_18_greater`
- **Granularity**: Pincode level, aggregated to district level

### Demographic Update Dataset
- **Columns**: `date`, `state`, `district`, `pincode`, `demo_age_5_17`, `demo_age_17_`
- **Note**: `demo_age_17_` is truncated (represents 17+ age group)

### Biometric Update Dataset
- **Columns**: `date`, `state`, `district`, `pincode`, `bio_age_5_17`, `bio_age_17_`
- **Note**: `bio_age_17_` is truncated (represents 17+ age group)

## Core Metrics

### Service Stress Ratio
```
service_stress_ratio = (demographic_updates + biometric_updates) / (enrolments + 1)
```

### Stress Classification
Districts are classified using Z-scores:
- **Low Stress**: Z-score < 0
- **Moderate Stress**: 0 ≤ Z-score ≤ 1
- **High Stress**: Z-score > 1

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Ensure datasets are available**:
   - Place ZIP files in `../datasets/` directory:
     - `api_data_aadhar_enrolment.zip`
     - `api_data_aadhar_demographic.zip`
     - `api_data_aadhar_biometric.zip`

## Usage

### Option 1: Run Complete Pipeline (Recommended)

```bash
cd uidai_service_stress
python src/run_pipeline.py
```

This will:
1. Extract ZIP files (if needed)
2. Load and preprocess all datasets
3. Merge datasets at district level
4. Compute features and stress metrics
5. Train ML model
6. Generate visualizations
7. Save all outputs

### Option 2: Use Jupyter Notebooks

1. **Notebook 01**: Load and clean data
   - Extracts ZIP files
   - Loads and preprocesses each dataset
   - Merges into single analytical dataset

2. **Notebook 02**: Feature engineering
   - Computes totals for each category
   - Calculates service stress ratio

3. **Notebook 03**: Analysis and modeling
   - Z-score analysis
   - Stress classification
   - ML model training
   - Visualization generation

### Option 3: Explore Data First

```bash
python explore_data.py
```

This provides an overview of the dataset structure before running the full pipeline.

## Outputs

### Generated Files

1. **Processed Data**:
   - `data/processed/analytical_dataset.csv` - Complete dataset with all features
   - `data/processed/merged_district_data.csv` - Merged raw data
   - `data/processed/feature_engineered_dataset.csv` - With computed features

2. **Statistics**:
   - `outputs/tables/district_stress_statistics.csv` - District-level aggregated statistics
   - `outputs/tables/stress_driver_correlations.csv` - Correlation analysis
   - `outputs/tables/stress_persistence.csv` - Persistence statistics
   - `outputs/tables/stress_trend_change.csv` - Trend analysis
   - `outputs/tables/policy_action_mapping.csv` - Base policy mapping
   - `outputs/tables/policy_action_recommendations.csv` - District-specific recommendations

3. **Visualizations** (in `outputs/figures/`):
   - `stress_ratio_distribution.png` - Histogram of stress ratios
   - `top_10_stressed_districts.png` - Bar chart of most stressed districts
   - `time_series_trend.png` - Daily trends of enrolments vs updates
   - `feature_importance.png` - ML model feature importance
   - `correlation_heatmap.png` - Stress driver correlation analysis
   - `stress_persistence_bar.png` - Persistent stress zones
   - `stress_trend_delta.png` - Temporal trend changes

4. **Models**:
   - `outputs/models/stress_classifier.joblib` - Trained Random Forest model

## Machine Learning Model

- **Algorithm**: Random Forest Classifier
- **Features**:
  - `total_enrolments`
  - `total_demographic_updates`
  - `total_biometric_updates`
  - `service_stress_ratio`
- **Target**: Stress category (Low/Moderate/High)
- **Evaluation**: Classification report and confusion matrix

## Key Insights

The analysis provides:
1. **District-level stress identification**: Which districts show high update-to-enrolment ratios
2. **Temporal patterns**: How stress evolves over time
3. **Geographic patterns**: State and district-level stress distribution
4. **Predictive model**: Classify districts into stress categories

## Enhancement Analyses

The project includes four enhancement modules for deeper insights:

1. **Stress Driver Analysis**: Identifies which components (enrolments, demographic updates, biometric updates) drive service stress
2. **Stress Stability & Persistence Analysis**: Differentiates temporary spikes from persistent stress zones
3. **Temporal Trend Analysis**: Captures whether stress is improving or worsening over time
4. **Policy Action Mapping**: Translates analytical results into actionable UIDAI recommendations

See `ENHANCEMENTS.md` for detailed documentation.

## Technical Details

- **Analysis Level**: District (aggregated from pincode)
- **Temporal Granularity**: Daily
- **Geographic Granularity**: State × District
- **Missing Data Handling**: Filled with 0 (no activity)
- **Date Format**: DD-MM-YYYY

## Dependencies

- pandas
- numpy
- matplotlib
- seaborn
- scikit-learn
- joblib
- jupyter
- notebook

## Notes

- All analysis is done at **district level** (aggregated from pincode)
- The project focuses on **interpretable ML** (Random Forest or Logistic Regression)
- No frontend, backend, or MLOps infrastructure is included
- Outputs are designed for static reporting and policy recommendations

## Contact

For questions or issues, please refer to the hackathon guidelines.

