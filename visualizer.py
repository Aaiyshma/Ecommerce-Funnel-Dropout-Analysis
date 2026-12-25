# ==============================================================================
# VISUALIZATION MODULE
# ==============================================================================
"""
Creates charts and visual representations of funnel data.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
import time
from config import CHART_COLORS, FUNNEL_STAGES


class FunnelVisualizer:
    """Handles all data visualization and chart generation."""

    def __init__(self, metrics_df: pd.DataFrame):
        self.metrics = metrics_df
        # Try to use seaborn style, fall back to default if not available
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except OSError:
            try:
                plt.style.use('seaborn-darkgrid')
            except OSError:
                # Use matplotlib's default style with grid
                plt.style.use('default')
                plt.rcParams['axes.grid'] = True
                plt.rcParams['grid.alpha'] = 0.3

    def create_funnel_chart(self, save_path: str = None):
        """
        Create a horizontal funnel chart showing user progression.

        :param save_path: Path to save the figure (optional)
        """
        print(f"[{time.strftime('%H:%M:%S')}] Creating funnel visualization...")

        fig, ax = plt.subplots(figsize=(12, 8))

        stages = self.metrics['Stage'].tolist()
        reached = self.metrics['Sessions_Reached'].tolist()
        max_reached = max(reached)

        # Create funnel bars with decreasing width
        colors = [CHART_COLORS['primary'], CHART_COLORS['success'],
                  CHART_COLORS['warning'], CHART_COLORS['danger'],
                  CHART_COLORS['neutral']]

        y_positions = np.arange(len(stages))

        for i, (stage, count) in enumerate(zip(stages, reached)):
            # Calculate bar width (proportional to count)
            width = (count / max_reached) * 0.8

            # Draw bar
            ax.barh(y_positions[i], count, height=0.6,
                    color=colors[i % len(colors)], alpha=0.8, edgecolor='black')

            # Add count labels
            ax.text(count + max_reached * 0.02, y_positions[i],
                    f'{count:,} ({self.metrics.iloc[i]["Overall_Conversion_%"]:.1f}%)',
                    va='center', fontsize=11, fontweight='bold')

        ax.set_yticks(y_positions)
        ax.set_yticklabels(stages, fontsize=11)
        ax.set_xlabel('Number of Sessions', fontsize=12, fontweight='bold')
        ax.set_title('E-Commerce Funnel Progression', fontsize=14, fontweight='bold', pad=20)
        ax.invert_yaxis()

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"[{time.strftime('%H:%M:%S')}] ✓ Funnel chart saved to {save_path}")

        plt.show()

    def create_dropout_chart(self, save_path: str = None):
        """
        Create a bar chart showing dropout rates at each stage.

        :param save_path: Path to save the figure (optional)
        """
        print(f"[{time.strftime('%H:%M:%S')}] Creating dropout rate chart...")

        # Filter out first stage (no dropout there)
        dropout_data = self.metrics[self.metrics['Stage_Index'] > 0].copy()

        fig, ax = plt.subplots(figsize=(12, 6))

        stages = dropout_data['Stage'].tolist()
        dropout_rates = dropout_data['Dropout_Rate_%'].tolist()

        # Color bars based on severity
        colors_mapped = []
        for rate in dropout_rates:
            if rate < 20:
                colors_mapped.append(CHART_COLORS['success'])
            elif rate < 35:
                colors_mapped.append(CHART_COLORS['warning'])
            else:
                colors_mapped.append(CHART_COLORS['danger'])

        bars = ax.bar(stages, dropout_rates, color=colors_mapped, alpha=0.8, edgecolor='black')

        # Add percentage labels on bars
        for bar, rate in zip(bars, dropout_rates):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=10)

        ax.set_ylabel('Dropout Rate (%)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Funnel Stage', fontsize=12, fontweight='bold')
        ax.set_title('User Dropout Rates by Stage', fontsize=14, fontweight='bold', pad=20)
        ax.set_ylim(0, max(dropout_rates) * 1.2)

        # Rotate x-axis labels
        plt.xticks(rotation=45, ha='right')

        # Add legend
        legend_elements = [
            mpatches.Patch(color=CHART_COLORS['success'], label='Low (<20%)'),
            mpatches.Patch(color=CHART_COLORS['warning'], label='Medium (20-35%)'),
            mpatches.Patch(color=CHART_COLORS['danger'], label='Critical (>35%)')
        ]
        ax.legend(handles=legend_elements, loc='upper right')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"[{time.strftime('%H:%M:%S')}] ✓ Dropout chart saved to {save_path}")

        plt.show()

    def create_conversion_comparison(self, segmented_df: pd.DataFrame,
                                     segment_by: str = 'user_segment',
                                     save_path: str = None):
        """
        Create a grouped bar chart comparing conversion rates across segments.

        :param segmented_df: DataFrame with segmented metrics
        :param segment_by: Segment type name for labeling
        :param save_path: Path to save the figure (optional)
        """
        print(f"[{time.strftime('%H:%M:%S')}] Creating segment comparison chart...")

        if segmented_df.empty:
            print(f"[{time.strftime('%H:%M:%S')}] ✗ No segmented data to visualize")
            return

        # Pivot data for grouped bar chart
        pivot_data = segmented_df.pivot(index='Stage', columns='Segment', values='Conversion_%')

        fig, ax = plt.subplots(figsize=(14, 7))

        pivot_data.plot(kind='bar', ax=ax, width=0.8, edgecolor='black')

        ax.set_ylabel('Step Conversion Rate (%)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Funnel Stage', fontsize=12, fontweight='bold')
        ax.set_title(f'Conversion Rates by {segment_by.replace("_", " ").title()}',
                     fontsize=14, fontweight='bold', pad=20)
        ax.legend(title=segment_by.replace('_', ' ').title(), loc='upper right')
        ax.set_ylim(0, 105)

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"[{time.strftime('%H:%M:%S')}] ✓ Comparison chart saved to {save_path}")

        plt.show()

    def create_summary_dashboard(self, insights: dict, save_path: str = None):
        """
        Create a comprehensive dashboard with multiple metrics.

        :param insights: Dictionary of calculated insights
        :param save_path: Path to save the figure (optional)
        """
        print(f"[{time.strftime('%H:%M:%S')}] Creating summary dashboard...")

        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

        # 1. Funnel progression (top, spanning 2 columns)
        ax1 = fig.add_subplot(gs[0, :2])
        stages = self.metrics['Stage'].tolist()
        reached = self.metrics['Sessions_Reached'].tolist()
        ax1.plot(stages, reached, marker='o', linewidth=3, markersize=10, color=CHART_COLORS['primary'])
        ax1.fill_between(range(len(stages)), reached, alpha=0.3, color=CHART_COLORS['primary'])
        ax1.set_title('Session Flow Through Funnel', fontweight='bold', fontsize=12)
        ax1.set_ylabel('Sessions', fontweight='bold')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        ax1.grid(True, alpha=0.3)

        # 2. Key metrics box (top right)
        ax2 = fig.add_subplot(gs[0, 2])
        ax2.axis('off')
        metrics_text = f"""
        KEY METRICS
        ───────────────────
        Total Sessions: {insights.get('total_sessions', 0):,}

        Conversions: {insights.get('total_conversions', 0):,}

        Conversion Rate: {insights.get('final_conversion_rate', 0):.2f}%

        Total Dropoffs: {insights.get('total_dropoffs', 0):,}

        Funnel Efficiency: {insights.get('funnel_efficiency', 0):.2f}%
        """
        ax2.text(0.1, 0.5, metrics_text, fontsize=11, family='monospace',
                 verticalalignment='center', bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.5))

        # 3. Dropout rates bar chart (middle left)
        ax3 = fig.add_subplot(gs[1, :2])
        dropout_data = self.metrics[self.metrics['Stage_Index'] > 0]
        bars = ax3.bar(dropout_data['Stage'], dropout_data['Dropout_Rate_%'],
                       color=CHART_COLORS['danger'], alpha=0.7, edgecolor='black')
        ax3.set_title('Dropout Rates by Stage', fontweight='bold', fontsize=12)
        ax3.set_ylabel('Dropout %', fontweight='bold')
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
        ax3.grid(True, alpha=0.3, axis='y')

        # 4. Step conversion rates (middle right)
        ax4 = fig.add_subplot(gs[1, 2])
        step_conv = self.metrics[self.metrics['Stage_Index'] > 0]['Step_Conversion_%']
        ax4.barh(range(len(step_conv)), step_conv, color=CHART_COLORS['success'], alpha=0.7)
        ax4.set_yticks(range(len(step_conv)))
        ax4.set_yticklabels(dropout_data['Stage'], fontsize=9)
        ax4.set_xlabel('Conversion %', fontweight='bold', fontsize=10)
        ax4.set_title('Step Conversions', fontweight='bold', fontsize=12)
        ax4.invert_yaxis()
        ax4.grid(True, alpha=0.3, axis='x')

        # 5. Overall conversion funnel (bottom, spanning all columns)
        ax5 = fig.add_subplot(gs[2, :])
        overall_conv = self.metrics['Overall_Conversion_%']
        colors_gradient = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(overall_conv)))
        bars = ax5.bar(stages, overall_conv, color=colors_gradient, edgecolor='black', alpha=0.8)
        ax5.set_title('Overall Conversion Rate from Start', fontweight='bold', fontsize=12)
        ax5.set_ylabel('Overall Conversion %', fontweight='bold')
        ax5.set_ylim(0, 105)
        plt.setp(ax5.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax5.text(bar.get_x() + bar.get_width() / 2., height,
                     f'{height:.1f}%', ha='center', va='bottom', fontsize=9)

        fig.suptitle('E-Commerce Funnel Analysis Dashboard',
                     fontsize=16, fontweight='bold', y=0.98)

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"[{time.strftime('%H:%M:%S')}] ✓ Dashboard saved to {save_path}")

        plt.show()

