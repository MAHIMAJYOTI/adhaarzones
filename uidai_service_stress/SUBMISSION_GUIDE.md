# Submission Guide for UIDAI Data Hackathon 2026

## Overview

This guide helps you prepare the **consolidated PDF submission** required for the hackathon. The PDF must contain all sections as specified in the evaluation criteria.

## Required PDF Sections

### 1. Problem Statement and Approach

**Suggested Content:**

#### Problem Statement
"Identifying Aadhaar Service Stress Zones Using Enrolment and Update Patterns"

The problem addresses the need to identify district-level service stress zones that indicate:
- Operational friction in Aadhaar services
- Infrastructure pressure points
- Demographic churn patterns
- Areas requiring policy intervention

#### Approach
- **Analytical Approach**: Statistical analysis combined with interpretable machine learning
- **Key Metric**: Service Stress Ratio = (Demographic Updates + Biometric Updates) / (Enrolments + 1)
- **Classification Method**: Z-score based stress segmentation (Low/Moderate/High)
- **ML Model**: Random Forest Classifier for interpretable predictions
- **Granularity**: District-level analysis (aggregated from pincode level)

### 2. Datasets Used

**Dataset Details:**

1. **Aadhaar Enrolment Dataset**
   - **Source**: UIDAI provided anonymized dataset
   - **Columns**: `date`, `state`, `district`, `pincode`, `age_0_5`, `age_5_17`, `age_18_greater`
   - **Records**: ~1 million records across 3 CSV files
   - **Temporal Coverage**: Daily data from March 2025
   - **Geographic Coverage**: Multiple states and districts

2. **Aadhaar Demographic Update Dataset**
   - **Source**: UIDAI provided anonymized dataset
   - **Columns**: `date`, `state`, `district`, `pincode`, `demo_age_5_17`, `demo_age_17_`
   - **Records**: ~2 million records across 5 CSV files
   - **Note**: `demo_age_17_` represents 17+ age group (column name truncated)

3. **Aadhaar Biometric Update Dataset**
   - **Source**: UIDAI provided anonymized dataset
   - **Columns**: `date`, `state`, `district`, `pincode`, `bio_age_5_17`, `bio_age_17_`
   - **Records**: ~1.8 million records across 4 CSV files
   - **Note**: `bio_age_17_` represents 17+ age group (column name truncated)

**Data Aggregation Strategy:**
- All analysis performed at **district level** (State × District × Date)
- Pincode-level data aggregated by summing within each district
- Missing values handled as zero activity

### 3. Methodology

**Detailed Methodology Section:**

#### 3.1 Data Loading and Extraction
- ZIP files extracted to structured directories
- Multiple CSV files concatenated for each dataset type
- Total data volume: ~4.8 million records

#### 3.2 Data Preprocessing
**Steps:**
1. **Column Standardization**: Converted to lowercase with underscores
2. **Date Parsing**: DD-MM-YYYY format converted to datetime
3. **Geography Standardization**: State and district names standardized (uppercase, trimmed)
4. **Handling Truncated Columns**: Dynamic detection of age-related columns
5. **District Aggregation**: 
   - Grouped by: `date`, `state`, `district`
   - Summed age bucket columns within each district
   - Removed invalid dates/geography

#### 3.3 Feature Engineering
**Computed Features:**
1. **total_enrolments**: Sum of `age_0_5`, `age_5_17`, `age_18_greater`
2. **total_demographic_updates**: Sum of all `demo_age_*` columns
3. **total_biometric_updates**: Sum of all `bio_age_*` columns
4. **service_stress_ratio**: 
   ```
   (total_demographic_updates + total_biometric_updates) / (total_enrolments + 1)
   ```
   - The +1 prevents division by zero
   - Higher ratio indicates more updates relative to new enrolments

#### 3.4 Stress Classification
**Z-Score Based Segmentation:**
1. Compute Z-scores for `service_stress_ratio`:
   ```
   Z = (value - mean) / standard_deviation
   ```
2. Assign stress labels:
   - **Low Stress**: Z < 0 (below average)
   - **Moderate Stress**: 0 ≤ Z ≤ 1 (average to one standard deviation above)
   - **High Stress**: Z > 1 (more than one standard deviation above)

#### 3.5 Machine Learning Model
**Model Selection**: Random Forest Classifier
- **Rationale**: Interpretable, handles non-linear relationships, provides feature importance
- **Features**: `total_enrolments`, `total_demographic_updates`, `total_biometric_updates`, `service_stress_ratio`
- **Target**: Stress category (Low/Moderate/High)
- **Train/Test Split**: 80/20 with random_state=42
- **Evaluation**: Classification report, confusion matrix

#### 3.6 District-Level Statistics
- Aggregated statistics computed per district
- Includes: total volumes, average stress ratio, dominant stress category
- Sorted by stress ratio for identification of high-stress zones

### 4. Data Analysis and Visualisation

**Key Findings to Include:**

#### 4.1 Distribution Analysis
- **Stress Ratio Distribution**: Histogram showing distribution of service stress ratios
- **Insight**: Most districts have moderate stress, with a long tail of high-stress districts

#### 4.2 Top Stressed Districts
- **Visualization**: Bar chart of top 10 districts by average stress ratio
- **Insight**: Identifies specific districts requiring immediate attention

#### 4.3 Temporal Trends
- **Visualization**: Time series of daily enrolments vs updates
- **Insight**: Reveals patterns in service demand over time

#### 4.4 Model Insights
- **Feature Importance**: Shows which factors most influence stress classification
- **Model Performance**: Classification accuracy and confusion matrix

#### 4.5 District-Level Statistics Table
- Top stressed districts with state, district, stress ratio, and category

**Visualizations Generated:**
1. `stress_ratio_distribution.png` - Distribution histogram
2. `top_10_stressed_districts.png` - Bar chart of most stressed districts
3. `time_series_trend.png` - Daily trends
4. `feature_importance.png` - ML model feature importance

### 5. Code Files/Notebooks

**Include in PDF:**
- Screenshots or formatted code from:
  - `notebooks/01_load_and_clean.ipynb`
  - `notebooks/02_feature_engineering.ipynb`
  - `notebooks/03_analysis_and_model.ipynb`

**For GitHub Submission (if shortlisted):**
- All source code in `src/`
- All notebooks in `notebooks/`
- `requirements.txt`
- `README.md`

## Key Insights for Impact Section

### Administrative Benefits:
1. **Resource Allocation**: Identify districts needing additional infrastructure
2. **Policy Intervention**: Target high-stress zones for policy changes
3. **Predictive Planning**: Model can predict stress levels for new districts
4. **Operational Efficiency**: Focus improvement efforts on identified stress zones

### Social Benefits:
1. **Service Accessibility**: Improve Aadhaar services in high-stress areas
2. **Equity**: Ensure uniform service quality across districts
3. **Transparency**: Data-driven decision making for public services

## Submission Checklist

- [ ] Problem Statement clearly defined
- [ ] Approach methodology explained
- [ ] All datasets documented with column descriptions
- [ ] Complete methodology section (preprocessing, feature engineering, analysis)
- [ ] All visualizations included with captions
- [ ] Key findings and insights clearly stated
- [ ] Code snippets/notebooks included in PDF
- [ ] Impact and applicability section completed
- [ ] PDF is well-formatted and professional
- [ ] All team member student IDs attached (separate file if needed)

## Tips for PDF Creation

1. **Use a professional template** (LaTeX, Word, or Google Docs)
2. **Include page numbers** and table of contents
3. **Add captions** to all figures and tables
4. **Use consistent formatting** throughout
5. **Keep code snippets readable** (use syntax highlighting)
6. **Include executive summary** at the beginning
7. **Add conclusion** summarizing key contributions

## Evaluation Alignment

Ensure your PDF addresses all evaluation criteria:

1. **Data Analysis & Insights**: ✅ Deep analysis with meaningful findings
2. **Creativity & Originality**: ✅ Unique stress zone identification approach
3. **Technical Implementation**: ✅ Clean, reproducible code with documentation
4. **Visualisation & Presentation**: ✅ Clear, professional visualizations
5. **Impact & Applicability**: ✅ Practical insights for UIDAI decision-making

## Next Steps

1. Run the complete pipeline: `python src/run_pipeline.py`
2. Review all generated outputs in `outputs/`
3. Extract key insights from the analysis
4. Create the consolidated PDF following this guide
5. Prepare GitHub repository (if shortlisted)
6. Submit before deadline

---

**Note**: This guide is based on the hackathon requirements. Ensure you review the official guidelines for any updates.


