# How to Run the UIDAI Service Stress Analysis

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Datasets** available in the correct location
3. **Required Python packages** installed

## Step-by-Step Instructions

### Step 1: Install Dependencies

Open terminal/command prompt and navigate to the project directory:

```bash
cd uidai_service_stress
```

Install required packages:

```bash
pip install -r requirements.txt
```

This will install:
- pandas
- numpy
- matplotlib
- seaborn
- scikit-learn
- joblib
- jupyter
- notebook

### Step 2: Verify Dataset Location

Ensure the ZIP files are in the correct location:

```
UIDAI-data-hackathon-2026/
├── datasets/
│   ├── api_data_aadhar_enrolment.zip
│   ├── api_data_aadhar_demographic.zip
│   └── api_data_aadhar_biometric.zip
└── uidai_service_stress/
    └── ...
```

**Note**: The datasets should be in `../datasets/` relative to the `uidai_service_stress` folder.

### Step 3: Run the Complete Pipeline

#### Option A: Run Full Pipeline (Recommended)

This runs everything in one command:

```bash
python src/run_pipeline.py
```

**What this does**:
1. Extracts ZIP files (if needed)
2. Loads and preprocesses all datasets
3. Merges datasets at district level
4. Computes features and stress metrics
5. Trains ML model
6. Generates all visualizations
7. Runs all enhancement analyses
8. Saves all outputs

**Expected Output**:
- Progress messages for each step
- Summary statistics
- Confirmation of saved files

#### Option B: Run Step-by-Step Using Notebooks

If you prefer interactive exploration:

1. **Start Jupyter**:
   ```bash
   jupyter notebook
   ```

2. **Run notebooks in order**:
   - `notebooks/01_load_and_clean.ipynb` - Data loading
   - `notebooks/02_feature_engineering.ipynb` - Feature creation
   - `notebooks/03_analysis_and_model.ipynb` - Analysis and modeling

### Step 4: Verify Outputs

After running, check these directories:

#### Generated Files:

**Processed Data** (`data/processed/`):
- `analytical_dataset.csv` - Complete dataset with all features
- `merged_district_data.csv` - Merged raw data
- `feature_engineered_dataset.csv` - With computed features

**Statistics** (`outputs/tables/`):
- `district_stress_statistics.csv`
- `stress_driver_correlations.csv`
- `stress_persistence.csv`
- `stress_trend_change.csv`
- `policy_action_mapping.csv`
- `policy_action_recommendations.csv`

**Visualizations** (`outputs/figures/`):
- `stress_ratio_distribution.png`
- `top_10_stressed_districts.png`
- `time_series_trend.png`
- `feature_importance.png`
- `correlation_heatmap.png`
- `stress_persistence_bar.png`
- `stress_trend_delta.png`

**Models** (`outputs/models/`):
- `stress_classifier.joblib` - Trained model

## Troubleshooting

### Issue: "FileNotFoundError" for datasets

**Solution**: 
- Check that ZIP files are in `../datasets/` directory
- Verify file names match exactly:
  - `api_data_aadhar_enrolment.zip`
  - `api_data_aadhar_demographic.zip`
  - `api_data_aadhar_biometric.zip`

### Issue: "ModuleNotFoundError"

**Solution**:
```bash
pip install -r requirements.txt
```

### Issue: "Memory Error" during processing

**Solution**:
- The datasets are large (~4.8M records)
- Ensure you have at least 4GB RAM available
- Close other applications if needed

### Issue: Date parsing errors

**Solution**:
- Check that date format in CSV is DD-MM-YYYY
- The code handles this automatically, but verify data format

## Quick Test Run

To test if everything works, you can explore the data first:

```bash
python explore_data.py
```

This will show you:
- Dataset structure
- Column names
- Sample data
- Basic statistics

## Expected Runtime

- **Full Pipeline**: 5-15 minutes (depending on system)
- **Data Loading**: 2-5 minutes
- **Feature Engineering**: 1-2 minutes
- **Model Training**: 1-2 minutes
- **Visualizations**: 1-2 minutes
- **Enhancement Analyses**: 2-4 minutes

## Command Line Options

Currently, the pipeline runs with default settings. All outputs are saved automatically.

## Next Steps After Running

1. **Review Outputs**: Check `outputs/tables/` and `outputs/figures/`
2. **Read Statistics**: Open CSV files in Excel or any spreadsheet tool
3. **View Visualizations**: Open PNG files to see charts
4. **Prepare Submission**: Use outputs for your PDF submission

## Example Run Output

```
--- STARTING PIPELINE ---
Extracting api_data_aadhar_enrolment.zip...
Extraction complete.

--- LOADING & PREPROCESSING ---
Loading 3 CSVs for enrolment...
Enrolment Metrics: ['age_0_5', 'age_5_17', 'age_18_greater']
...

--- FEATURE ENGINEERING ---
...

--- ANALYSIS (Z-SCORES) ---
...

--- TRAINING MODEL ---
Training on 50000 samples...
Model Training Complete.
Classification Report:
...

--- GENERATING VISUALS ---
Visuals saved.

============================================================
STRESS DRIVER ANALYSIS
============================================================
...

============================================================
STRESS STABILITY & PERSISTENCE ANALYSIS
============================================================
...

============================================================
TEMPORAL STRESS TREND ANALYSIS
============================================================
...

============================================================
POLICY ACTION MAPPING
============================================================
...

--- PIPELINE COMPLETE ---

All enhancement analyses completed successfully!
Check outputs/tables/ and outputs/figures/ for new analysis results.
```

## Need Help?

- Check `README.md` for project overview
- See `ENHANCEMENTS.md` for enhancement details
- Review `QUICK_REFERENCE.md` for quick tips
- Check code comments in source files

---

**Ready to run!** Just execute: `python src/run_pipeline.py`


