# ==============================================================================
# MAIN EXECUTION FILE
# ==============================================================================
"""
Main entry point for the E-Commerce Funnel Dropout Analysis System.

This file provides two modes:
1. Interactive mode (default): Runs the full UI for user interaction
2. Automated mode: Quick analysis with default settings
"""

import time
import sys
from user_interface import FunnelAnalysisUI
from data_processor import DataProcessor
from metrics_calculator import MetricsCalculator
from visualizer import FunnelVisualizer
from reporter import FunnelReporter


def run_automated_analysis(num_sessions: int = 5000):
    """
    Run a complete automated analysis with default settings.

    :param num_sessions: Number of sessions to simulate
    """
    print("=" * 100)
    print(" " * 30 + "AUTOMATED FUNNEL ANALYSIS MODE")
    print("=" * 100)
    print(f"\n[{time.strftime('%H:%M:%S')}] Starting automated analysis with {num_sessions:,} sessions...\n")

    try:
        # Step 1: Load and prepare data
        print("STEP 1: DATA PREPARATION")
        print("-" * 100)
        data_processor = DataProcessor()
        data_processor.simulate_realistic_data(num_sessions)
        clickstream_data = data_processor.clean_and_structure()
        session_summary = data_processor.get_session_summary()
        print()

        # Step 2: Calculate metrics
        print("STEP 2: METRICS CALCULATION")
        print("-" * 100)
        metrics_calculator = MetricsCalculator(clickstream_data, session_summary)
        metrics = metrics_calculator.calculate_overall_funnel_metrics()
        time_metrics = metrics_calculator.calculate_time_metrics()
        insights = metrics_calculator.get_advanced_insights()
        insights.update(time_metrics)
        print()

        # Step 3: Generate report
        print("STEP 3: REPORT GENERATION")
        print("-" * 100)
        reporter = FunnelReporter(metrics, insights, metrics_calculator.critical_dropout)
        reporter.generate_console_report()

        # Step 4: Generate visualizations
        print("\nSTEP 4: VISUALIZATION GENERATION")
        print("-" * 100)
        visualizer = FunnelVisualizer(metrics)
        print(f"[{time.strftime('%H:%M:%S')}] Generating charts...")

        # Generate all visualizations
        visualizer.create_funnel_chart(save_path='./reports/funnel_chart.png')
        visualizer.create_dropout_chart(save_path='./reports/dropout_chart.png')
        visualizer.create_summary_dashboard(insights, save_path='./reports/dashboard.png')

        # Segmented analysis
        seg_by_user = metrics_calculator.calculate_segmented_metrics('user_segment')
        if not seg_by_user.empty:
            visualizer.create_conversion_comparison(seg_by_user, 'user_segment',
                                                    save_path='./reports/segment_comparison.png')

        print()

        # Step 5: Export results
        print("STEP 5: EXPORTING RESULTS")
        print("-" * 100)
        reporter.export_to_csv()
        reporter.export_to_json()
        reporter.export_to_html()
        print()

        print("=" * 100)
        print(" " * 35 + "ANALYSIS COMPLETE")
        print("=" * 100)
        print(f"\n All reports and visualizations saved to './reports/' directory")
        print(f" Overall Conversion Rate: {insights['final_conversion_rate']:.2f}%")
        print(f" Total Sessions Analyzed: {insights['total_sessions']:,}")
        print(f" Critical Dropout Stage: {metrics_calculator.critical_dropout['Stage']}")
        print("\n" + "=" * 100 + "\n")

    except Exception as e:
        print(f"\n ERROR: Analysis failed - {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def run_interactive_mode():
    """Run the interactive user interface."""
    ui = FunnelAnalysisUI()
    ui.run()


if __name__ == "__main__":
    """
    Main entry point with command-line argument support.

    Usage:
        python main.py              # Interactive mode (default)
        python main.py --auto       # Automated analysis with 5000 sessions
        python main.py --auto 10000 # Automated analysis with custom session count
    """

    if len(sys.argv) > 1 and sys.argv[1] == '--auto':
        # Automated mode
        num_sessions = 5000
        if len(sys.argv) > 2:
            try:
                num_sessions = int(sys.argv[2])
            except ValueError:
                print(" Invalid session count. Using default: 5000")

        run_automated_analysis(num_sessions)
    else:
        # Interactive mode (default)
        run_interactive_mode()