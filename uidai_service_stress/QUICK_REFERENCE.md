# Quick Reference: Enhancement Modules

## What Was Added

Four new analysis modules that enhance the project without changing existing architecture:

1. **Stress Driver Analysis** - Why is stress happening?
2. **Stress Stability Analysis** - Is stress temporary or systemic?
3. **Temporal Trend Analysis** - Is stress improving or worsening?
4. **Policy Action Mapping** - What should UIDAI do?

## How to Use

### Run Everything
```bash
python src/run_pipeline.py
```
All enhancements run automatically after core pipeline.

### Output Locations

**Tables** (`outputs/tables/`):
- `stress_driver_correlations.csv`
- `stress_persistence.csv`
- `stress_trend_change.csv`
- `policy_action_mapping.csv`
- `policy_action_recommendations.csv`

**Figures** (`outputs/figures/`):
- `correlation_heatmap.png`
- `stress_persistence_bar.png`
- `stress_trend_delta.png`

## Key Metrics Explained

### Stress Persistence
- **Formula**: `high_stress_days / total_days`
- **Interpretation**: 
  - ≥0.5 = Persistent (needs long-term solution)
  - 0.2-0.5 = Intermittent (monitor closely)
  - <0.2 = Occasional (short-term fix may work)

### Stress Trend Delta
- **Formula**: `late_period_mean - early_period_mean`
- **Interpretation**:
  - Positive = Worsening (needs intervention)
  - Negative = Improving (continue current approach)
  - Near zero = Stable

### Correlation with Stress
- **Interpretation**:
  - >0.5 = Strong positive relationship
  - Component drives stress significantly
  - Focus intervention on that component

## Policy Recommendations

| Stress Category | Action | Priority | Timeline |
|----------------|--------|----------|----------|
| Low | Routine monitoring | Low | Ongoing |
| Moderate | Targeted camps | Medium | 1-2 months |
| High | Mobile units, audit | High | Immediate (2 weeks) |

## For Submission PDF

Include these sections:
1. **Stress Driver Analysis** - Explain correlations and what they mean
2. **Persistence Analysis** - Highlight persistent vs temporary stress
3. **Trend Analysis** - Show improving vs worsening districts
4. **Policy Mapping** - Present actionable recommendations

See `ENHANCEMENTS.md` for detailed documentation.


