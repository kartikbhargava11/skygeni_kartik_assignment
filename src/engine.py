class RevenuePulseEngine:
    """
    A lightweight engine that detects anomalies and efficiency leaks
    in the sales pipeline.
    """
    def __init__(self, data, target_q, historical_qs):
        self.data = data
        self.target_q = target_q
        self.historical_qs = historical_qs
        self.alerts = []
        
        # Thresholds
        self.Z_CRITICAL = 2.5
        self.Z_WARNING = 1.5
        self.MIN_DEALS = 20  # Failure case prevention: Ignore small samples

    def check_anomalies(self, group_col, metric_col, label):
        """Statistical Z-Score check for specific segments."""
        stats = self.data.groupby(['closed_q', group_col])[metric_col].agg(['mean', 'count']).unstack()
        
        for segment in stats['mean'].columns:
            # Skip if data is too thin to be reliable
            if stats['count'].loc[self.target_q, segment] < self.MIN_DEALS:
                continue
                
            hist = stats['mean'].loc[self.historical_qs, segment].dropna()
            target = stats['mean'].loc[self.target_q, segment]
            
            if len(hist) > 1:
                z = (target - hist.mean()) / hist.std() if hist.std() > 0 else 0
                
                if abs(z) > self.Z_WARNING:
                    severity = "🚨 CRITICAL" if abs(z) > self.Z_CRITICAL else "⚠️ WARNING"
                    trend = "Surge" if z > 0 else "Drop"
                    self.alerts.append(f"{severity}: {segment} {label} {trend} (Z-Score: {z:.2f})")

    def check_efficiency(self):
        """Custom Metric: Dead Weight Ratio (Lost Cycle vs Won Cycle)."""
        cycle = self.data.groupby(['closed_q', 'outcome'])['sales_cycle_days'].mean().unstack()
        dwr = cycle.loc[self.target_q, 'Lost'] / cycle.loc[self.target_q, 'Won']
        
        if dwr > 1.1:
            self.alerts.append(f"📉 EFFICIENCY: Dead Weight Ratio at {dwr:.2f}. Reps are holding dead deals too long.")

    def check_quality(self):
        """Custom Metric: Trust-Gap Multiplier (Referral vs Inbound)."""
        wr = self.data.groupby(['closed_q', 'lead_source'])['is_won'].mean().unstack()
        tgm = wr.loc[self.target_q, 'Referral'] / wr.loc[self.target_q, 'Inbound']
        
        if tgm > 1.25:
            self.alerts.append(f"🔍 QUALITY: Trust-Gap at {tgm:.2f}. Inbound lead quality is significantly trailing Referrals.")

    def run_daily_pulse(self):
        self.check_anomalies('lead_source', 'is_won', 'Win Rate')
        self.check_anomalies('lead_source', 'sales_cycle_days', 'Cycle Time')
        self.check_efficiency()
        self.check_quality()
        return self.alerts
