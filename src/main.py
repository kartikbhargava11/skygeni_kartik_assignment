import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from engine import RevenuePulseEngine

df = pd.read_csv('../data/skygeni_sales_data.csv')

# 1. Preprocessing
# Convert date columns to datetime objects
df['created_date'] = pd.to_datetime(df['created_date'])
df['closed_date'] = pd.to_datetime(df['closed_date'])

# Extract Quarter for trend analysis
df['closed_q'] = df['closed_date'].dt.to_period('Q').astype(str)

# Filter for terminal outcomes only (Won/Lost) to calculate Win Rate
closed_df = df[df['outcome'].isin(['Won', 'Lost'])].copy()
closed_df['is_won'] = (closed_df['outcome'] == 'Won').astype(int)

# 2. Decision Engine Configuration
target_q = '2024Q2'
historical_qs = ['2023Q1', '2023Q2', '2023Q3', '2023Q4']

def get_anomaly_scores(data, group_col, metric_col):
    """Calculates Z-score for a metric by comparing target quarter to history."""
    stats = data.groupby(['closed_q', group_col])[metric_col].mean().unstack()
    results = []
    for segment in stats.columns:
        hist = stats.loc[historical_qs, segment].dropna()
        target = stats.loc[target_q, segment]
        if len(hist) > 1:
            z = (target - hist.mean()) / hist.std() if hist.std() > 0 else 0
            results.append({'Segment': segment, 'Metric': metric_col, 'Z-Score': z})
    return pd.DataFrame(results)

# 3. Running Detection across dimensions
anoms_wr = get_anomaly_scores(closed_df, 'lead_source', 'is_won')
anoms_cycle = get_anomaly_scores(closed_df, 'lead_source', 'sales_cycle_days')
anoms_size = get_anomaly_scores(closed_df, 'product_type', 'deal_amount')

# Combine and Export Report
anomaly_report = pd.concat([anoms_wr, anoms_cycle, anoms_size])
anomaly_report.to_csv('../output/anomaly_report.csv', index=False)

# 4. Visualisation: The Executive Heatmap
# Pivot data so Metrics are columns and Segments are rows
heatmap_data = anomaly_report.pivot(index='Segment', columns='Metric', values='Z-Score')

plt.figure(figsize=(12, 7))
sns.heatmap(heatmap_data, annot=True, cmap='RdYlGn', center=0, 
            cbar_kws={'label': 'Z-Score (Deviation Level)'})

plt.title(f'Executive Decision Engine: Pipeline Anomalies ({target_q})', fontsize=16)
plt.xlabel('Health Metric', fontsize=12)
plt.ylabel('Segment', fontsize=12)
plt.tight_layout()
plt.savefig('../output/anomaly_detection_heatmap.png')

# 2. Deployment Logic
TARGET_QUARTER = '2024Q2'
HISTORY = ['2023Q1', '2023Q2', '2023Q3', '2023Q4']

engine = RevenuePulseEngine(closed_df, TARGET_QUARTER, HISTORY)
daily_alerts = engine.run_daily_pulse()

# 3. Output to Sales Leadership
print(f"--- REVENUE PULSE ALERTS: {TARGET_QUARTER} ---")
if not daily_alerts:
    print("All systems green. No significant anomalies detected.")
else:
    for alert in daily_alerts:
        print(alert)