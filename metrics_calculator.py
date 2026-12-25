# ==============================================================================
# METRICS CALCULATOR MODULE
# ==============================================================================
"""
Calculates comprehensive funnel metrics including conversion rates, dropout analysis,
and segmented performance.
"""

import pandas as pd
import numpy as np
import time
from config import FUNNEL_STAGES, CRITICAL_DROPOUT_THRESHOLD


class MetricsCalculator:
    """Calculates all funnel metrics and performance indicators."""

    def __init__(self, clickstream_df: pd.DataFrame, session_summary: pd.DataFrame):
        self.clickstream = clickstream_df
        self.session_summary = session_summary
        self.metrics = None
        self.critical_dropout = None

    def calculate_overall_funnel_metrics(self) -> pd.DataFrame:
        """
        Calculate primary funnel metrics: reach, conversion, and dropout rates.

        :return: DataFrame with funnel metrics
        """
        print(f"[{time.strftime('%H:%M:%S')}] Calculating overall funnel metrics...")

        # Create stage index mapping
        stage_index = {stage: idx for idx, stage in enumerate(FUNNEL_STAGES)}

        metrics_data = []

        for idx, stage in enumerate(FUNNEL_STAGES):
            # Count sessions that reached AT LEAST this stage
            sessions_reached = (self.session_summary['max_stage_index'] >= idx).sum()

            # Sessions that entered (reached previous stage)
            if idx == 0:
                sessions_entered = len(self.session_summary)
            else:
                sessions_entered = (self.session_summary['max_stage_index'] >= idx - 1).sum()

            # Calculate rates
            step_conversion = (sessions_reached / sessions_entered * 100) if sessions_entered > 0 else 0
            dropout_rate = 100 - step_conversion

            # Overall conversion from start
            initial_sessions = len(self.session_summary)
            overall_conversion = (sessions_reached / initial_sessions * 100) if initial_sessions > 0 else 0

            metrics_data.append({
                'Stage': stage,
                'Stage_Index': idx,
                'Sessions_Reached': sessions_reached,
                'Sessions_Entered': sessions_entered,
                'Step_Conversion_%': round(step_conversion, 2),
                'Dropout_Rate_%': round(dropout_rate, 2),
                'Overall_Conversion_%': round(overall_conversion, 2)
            })

        self.metrics = pd.DataFrame(metrics_data)

        # Identify critical dropout stage (excluding first stage)
        if len(self.metrics) > 1:
            dropout_metrics = self.metrics[self.metrics['Stage_Index'] > 0].copy()
            if not dropout_metrics.empty:
                critical_idx = dropout_metrics['Dropout_Rate_%'].idxmax()
                self.critical_dropout = self.metrics.loc[critical_idx]

        print(f"[{time.strftime('%H:%M:%S')}] ✓ Overall metrics calculated")
        return self.metrics

    def calculate_segmented_metrics(self, segment_by: str = 'user_segment') -> pd.DataFrame:
        """
        Calculate funnel metrics broken down by segments (user type, device, etc.).

        :param segment_by: Column name to segment by ('user_segment', 'device')
        :return: DataFrame with segmented metrics
        """
        print(f"[{time.strftime('%H:%M:%S')}] Calculating metrics by {segment_by}...")

        if segment_by not in self.session_summary.columns:
            print(f"[{time.strftime('%H:%M:%S')}] ✗ Warning: '{segment_by}' column not found")
            return pd.DataFrame()

        segments = self.session_summary[segment_by].unique()
        segmented_results = []

        for segment in segments:
            segment_sessions = self.session_summary[
                self.session_summary[segment_by] == segment
                ]

            for idx, stage in enumerate(FUNNEL_STAGES):
                sessions_reached = (segment_sessions['max_stage_index'] >= idx).sum()

                if idx == 0:
                    sessions_entered = len(segment_sessions)
                else:
                    sessions_entered = (segment_sessions['max_stage_index'] >= idx - 1).sum()

                conversion = (sessions_reached / sessions_entered * 100) if sessions_entered > 0 else 0

                segmented_results.append({
                    'Segment': segment,
                    'Stage': stage,
                    'Sessions_Reached': sessions_reached,
                    'Conversion_%': round(conversion, 2)
                })

        segmented_df = pd.DataFrame(segmented_results)
        print(f"[{time.strftime('%H:%M:%S')}] ✓ Segmented metrics calculated")
        return segmented_df

    def calculate_time_metrics(self) -> dict:
        """
        Calculate time-based metrics (avg time per stage, session duration impact).

        :return: Dictionary of time-based insights
        """
        print(f"[{time.strftime('%H:%M:%S')}] Calculating time-based metrics...")

        # Average session duration by completion status
        completed = self.session_summary[
            self.session_summary['max_stage'] == FUNNEL_STAGES[-1]
            ]['session_duration'].mean()

        dropped = self.session_summary[
            self.session_summary['max_stage'] != FUNNEL_STAGES[-1]
            ]['session_duration'].mean()

        time_metrics = {
            'avg_completed_session_duration': round(completed, 2) if not np.isnan(completed) else 0,
            'avg_dropped_session_duration': round(dropped, 2) if not np.isnan(dropped) else 0,
            'duration_difference': round(completed - dropped, 2) if not np.isnan(completed - dropped) else 0
        }

        print(f"[{time.strftime('%H:%M:%S')}] ✓ Time metrics calculated")
        return time_metrics

    def get_advanced_insights(self) -> dict:
        """
        Generate advanced analytical insights.

        :return: Dictionary of insights
        """
        print(f"[{time.strftime('%H:%M:%S')}] Generating advanced insights...")

        insights = {}

        if self.metrics is None:
            return insights

        # Overall conversion rate
        final_conversion = self.metrics.iloc[-1]['Overall_Conversion_%']
        insights['final_conversion_rate'] = final_conversion

        # Identify stages with critical dropout
        critical_stages = self.metrics[
            self.metrics['Dropout_Rate_%'] > CRITICAL_DROPOUT_THRESHOLD
            ]['Stage'].tolist()
        insights['critical_dropout_stages'] = critical_stages

        # Calculate funnel efficiency (geometric mean of step conversions)
        step_conversions = self.metrics[self.metrics['Stage_Index'] > 0]['Step_Conversion_%'].values
        if len(step_conversions) > 0:
            # Convert to decimal, calculate geometric mean, convert back to percentage
            geometric_mean = np.exp(np.mean(np.log(step_conversions / 100))) * 100
            insights['funnel_efficiency'] = round(geometric_mean, 2)
        else:
            insights['funnel_efficiency'] = 0

        # Best and worst performing stages
        if len(self.metrics) > 1:
            stage_metrics = self.metrics[self.metrics['Stage_Index'] > 0]
            if not stage_metrics.empty:
                best_stage = stage_metrics.loc[stage_metrics['Step_Conversion_%'].idxmax(), 'Stage']
                worst_stage = stage_metrics.loc[stage_metrics['Dropout_Rate_%'].idxmax(), 'Stage']
                insights['best_performing_stage'] = best_stage
                insights['worst_performing_stage'] = worst_stage

        # Total dropoffs
        initial = self.metrics.iloc[0]['Sessions_Reached']
        final = self.metrics.iloc[-1]['Sessions_Reached']
        insights['total_sessions'] = int(initial)
        insights['total_conversions'] = int(final)
        insights['total_dropoffs'] = int(initial - final)

        print(f"[{time.strftime('%H:%M:%S')}] ✓ Advanced insights generated")
        return insights

    def get_statistical_significance(self) -> pd.DataFrame:
        """
        Calculate confidence intervals for conversion rates.

        :return: DataFrame with statistical measures
        """
        if self.metrics is None:
            return pd.DataFrame()

        print(f"[{time.strftime('%H:%M:%S')}] Calculating statistical significance...")

        stats_data = []

        for _, row in self.metrics.iterrows():
            if row['Sessions_Entered'] > 0:
                p = row['Step_Conversion_%'] / 100
                n = row['Sessions_Entered']

                # Standard error
                se = np.sqrt((p * (1 - p)) / n) if n > 0 else 0

                # 95% confidence interval
                margin = 1.96 * se
                ci_lower = max(0, (p - margin) * 100)
                ci_upper = min(100, (p + margin) * 100)

                stats_data.append({
                    'Stage': row['Stage'],
                    'Conversion_%': row['Step_Conversion_%'],
                    'CI_Lower_%': round(ci_lower, 2),
                    'CI_Upper_%': round(ci_upper, 2),
                    'Sample_Size': int(row['Sessions_Entered'])
                })

        print(f"[{time.strftime('%H:%M:%S')}] ✓ Statistical analysis complete")
        return pd.DataFrame(stats_data)