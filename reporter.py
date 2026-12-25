# ==============================================================================
# REPORTER MODULE
# ==============================================================================
"""
Generates comprehensive reports with actionable recommendations.
"""

import json
import os
import time
from datetime import datetime

import pandas as pd

from config import CRITICAL_DROPOUT_THRESHOLD, DEFAULT_EXPORT_DIR


class FunnelReporter:
    """Generates reports and recommendations based on funnel analysis."""

    def __init__(self, metrics_df: pd.DataFrame, insights: dict,
                 critical_dropout: pd.Series = None):
        self.metrics = metrics_df
        self.insights = insights
        self.critical_dropout = critical_dropout

    def generate_console_report(self):
        """Display a formatted report in the console."""
        print("\n" + "=" * 100)
        print(" " * 25 + "E-COMMERCE FUNNEL DROPOUT ANALYSIS: FINAL REPORT")
        print("=" * 100)

        # Summary statistics
        print(f"\n EXECUTIVE SUMMARY")
        print("-" * 100)
        print(f"  Total Sessions Analyzed:           {self.insights.get('total_sessions', 0):>12,}")
        print(f"  Successful Conversions:            {self.insights.get('total_conversions', 0):>12,}")
        print(f"  Total Dropoffs:                    {self.insights.get('total_dropoffs', 0):>12,}")
        print(f"  Overall Conversion Rate:           {self.insights.get('final_conversion_rate', 0):>12.2f}%")
        print(f"  Funnel Efficiency Score:           {self.insights.get('funnel_efficiency', 0):>12.2f}%")
        print("-" * 100)

        # Critical dropout alert
        if self.critical_dropout is not None:
            print(f"\n CRITICAL ALERT: HIGHEST ABANDONMENT POINT")
            print("-" * 100)
            print(f"  Stage with Maximum Dropout:        {self.critical_dropout['Stage']}")
            print(f"  Dropout Rate:                      {self.critical_dropout['Dropout_Rate_%']:.2f}%")
            print(
                f"  Sessions Lost at This Stage:       {int(self.critical_dropout['Sessions_Entered'] - self.critical_dropout['Sessions_Reached']):,}")

            if self.critical_dropout['Dropout_Rate_%'] > CRITICAL_DROPOUT_THRESHOLD:
                print(f"    WARNING: Dropout exceeds critical threshold ({CRITICAL_DROPOUT_THRESHOLD}%)")
            print("-" * 100)

        # Detailed funnel breakdown
        print(f"\n DETAILED FUNNEL STAGE BREAKDOWN")
        print("-" * 100)

        display_df = self.metrics.copy()
        display_df['Sessions_Reached'] = display_df['Sessions_Reached'].apply(lambda x: f"{x:,}")
        display_df['Sessions_Entered'] = display_df['Sessions_Entered'].apply(lambda x: f"{x:,}")

        # Rename columns for display
        display_df = display_df.rename(columns={
            'Stage': 'Funnel Stage',
            'Sessions_Reached': 'Reached',
            'Sessions_Entered': 'Entered',
            'Step_Conversion_%': 'Step Conv %',
            'Dropout_Rate_%': 'Dropout %',
            'Overall_Conversion_%': 'Overall %'
        })

        print(display_df[['Funnel Stage', 'Reached', 'Entered', 'Step Conv %',
                          'Dropout %', 'Overall %']].to_string(index=False))
        print("-" * 100)

        # Best and worst stages
        if 'best_performing_stage' in self.insights:
            print(f"\n Best Performing Transition:     {self.insights['best_performing_stage']}")
        if 'worst_performing_stage' in self.insights:
            print(f" Worst Performing Transition:    {self.insights['worst_performing_stage']}")

        # Recommendations
        self._generate_recommendations()

        print("\n" + "=" * 100)
        print(" " * 35 + "END OF REPORT")
        print("=" * 100 + "\n")

    def _generate_recommendations(self):
        """Generate data-driven recommendations based on analysis."""
        print(f"\n DATA-DRIVEN RECOMMENDATIONS")
        print("-" * 100)

        if self.critical_dropout is None:
            print("  No critical issues identified. Continue monitoring funnel performance.")
            print("-" * 100)
            return

        critical_stage = self.critical_dropout['Stage']
        dropout_rate = self.critical_dropout['Dropout_Rate_%']

        # Stage-specific recommendations
        recommendations = {
            "Landing Page View": [
                " Improve landing page load speed (target <2 seconds)",
                " Optimize mobile responsiveness and first-screen content",
                " Review SEO/ad targeting to ensure traffic quality",
                " Add compelling above-the-fold value proposition"
            ],
            "Product Details View": [
                " Enhance product images with zoom and multiple angles",
                " Improve product descriptions with benefits, not just features",
                " Add customer reviews and ratings prominently",
                " Implement 'Recently Viewed' and related product suggestions",
                " Ensure pricing is clear and competitive"
            ],
            "Add to Cart": [
                " Simplify the 'Add to Cart' button (make it more prominent)",
                " Show real-time inventory availability",
                " Display shipping costs and delivery estimates early",
                " Offer incentives (free shipping threshold, bundles)",
                " Check for technical issues with cart functionality"
            ],
            "Checkout Initiation": [
                " Reduce form fields (ask only essential information)",
                " Offer guest checkout option prominently",
                " Display trust badges and security certificates",
                " Support multiple payment methods",
                " Optimize checkout for mobile devices",
                "⏱ Show progress indicator for multi-step checkout"
            ],
            "Purchase Confirmation": [
                " Review payment gateway reliability and error rates",
                " Optimize payment processing speed",
                " Ensure PCI compliance messaging is clear",
                " Set up cart abandonment email campaigns",
                " A/B test final CTA button text and placement"
            ]
        }

        # General recommendations based on dropout severity
        print(f"\n  Priority: {'  CRITICAL' if dropout_rate > 40 else '  HIGH' if dropout_rate > 25 else '  MEDIUM'}")
        print(f"  Focus Area: {critical_stage}\n")

        if critical_stage in recommendations:
            for i, rec in enumerate(recommendations[critical_stage], 1):
                print(f"  {i}. {rec}")

        # Additional general recommendations
        print(f"\n     GENERAL OPTIMIZATION STRATEGIES:")
        print(f"     • Conduct heatmap analysis on the {critical_stage} page")
        print(f"     • Run user session recordings to identify friction points")
        print(f"     • Implement A/B testing for critical elements")
        print(f"     • Analyze exit surveys or feedback from users who abandoned")
        print(f"     • Compare performance across devices and user segments")

        # ROI impact estimation
        potential_recovery = self.critical_dropout['Sessions_Entered'] - self.critical_dropout['Sessions_Reached']
        improvement_target = dropout_rate * 0.3  # Target 30% reduction in dropout
        recoverable_sessions = int(potential_recovery * (improvement_target / 100))

        print(f"\n    POTENTIAL IMPACT:")
        print(f"     • Sessions lost at this stage: {int(potential_recovery):,}")
        print(f"     • If dropout reduced by 30%: ~{recoverable_sessions:,} additional sessions progress")
        print(
            f"     • Estimated conversion uplift: {recoverable_sessions * self.insights.get('final_conversion_rate', 0) / 100:.0f} additional purchases")

        print("-" * 100)

    def export_to_csv(self, filename: str = None) -> str:
        """
        Export metrics to CSV file.
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"funnel_analysis_{timestamp}.csv"

        # Ensure directory exists
        os.makedirs(DEFAULT_EXPORT_DIR, exist_ok=True)
        filepath = os.path.join(DEFAULT_EXPORT_DIR, filename)

        self.metrics.to_csv(filepath, index=False)
        print(f"[{time.strftime('%H:%M:%S')}] ✓ Report exported to: {filepath}")
        return filepath

    def export_to_json(self, filename: str = None) -> str:
        """
        Export full analysis to JSON file.
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"funnel_analysis_{timestamp}.json"

        os.makedirs(DEFAULT_EXPORT_DIR, exist_ok=True)
        filepath = os.path.join(DEFAULT_EXPORT_DIR, filename)

        export_data = {
            'analysis_timestamp': datetime.now().isoformat(),
            'insights': self.insights,
            'metrics': self.metrics.to_dict(orient='records'),
            'critical_dropout': self.critical_dropout.to_dict() if self.critical_dropout is not None else None
        }

        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)

        print(f"[{time.strftime('%H:%M:%S')}] ✓ Report exported to: {filepath}")
        return filepath

    def export_to_html(self, filename: str = None) -> str:
        """
        Export formatted HTML report.
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"funnel_analysis_{timestamp}.html"

        os.makedirs(DEFAULT_EXPORT_DIR, exist_ok=True)
        filepath = os.path.join(DEFAULT_EXPORT_DIR, filename)

        # Create HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Funnel Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                .container {{ background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                h1 {{ color: #2E86AB; border-bottom: 3px solid #2E86AB; padding-bottom: 10px; }}
                h2 {{ color: #333; margin-top: 30px; }}
                .metric {{ display: inline-block; margin: 15px 20px; padding: 15px; background-color: #f8f9fa; border-left: 4px solid #2E86AB; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #2E86AB; }}
                .metric-label {{ font-size: 14px; color: #666; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #2E86AB; color: white; }}
                tr:hover {{ background-color: #f5f5f5; }}
                .alert {{ background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; }}
                .critical {{ background-color: #f8d7da; border-left: 4px solid #dc3545; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>E-Commerce Funnel Analysis Report</h1>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

                <h2>Executive Summary</h2>
                <div class="metric">
                    <div class="metric-value">{self.insights.get('total_sessions', 0):,}</div>
                    <div class="metric-label">Total Sessions</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{self.insights.get('final_conversion_rate', 0):.2f}%</div>
                    <div class="metric-label">Conversion Rate</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{self.insights.get('total_dropoffs', 0):,}</div>
                    <div class="metric-label">Total Dropoffs</div>
                </div>

                {'<div class="alert critical"><h3> Critical Dropout Point</h3><p><strong>Stage:</strong> ' + self.critical_dropout["Stage"] + '<br><strong>Dropout Rate:</strong> ' + f'{self.critical_dropout["Dropout_Rate_%"]:.2f}%</p></div>' if self.critical_dropout is not None else ''}

                <h2>Funnel Stage Breakdown</h2>
                {self.metrics.to_html(index=False, classes='table')}

                <h2>Recommendations</h2>
                <div class="alert">
                    <p>Focus optimization efforts on the identified critical stages. Implement A/B testing and monitor improvements.</p>
                </div>
            </div>
        </body>
        </html>
        """

        with open(filepath, 'w') as f:
            f.write(html_content)

        print(f"[{time.strftime('%H:%M:%S')}] ✓ HTML report exported to: {filepath}")
        return filepath