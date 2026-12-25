# ==============================================================================
# USER INTERFACE MODULE
# ==============================================================================
"""
Interactive console-based interface for the funnel analysis system.
"""

import os

from data_processor import DataProcessor
from metrics_calculator import MetricsCalculator
from reporter import FunnelReporter
from visualizer import FunnelVisualizer


def print_menu():
    """Display the main menu."""
    print("\n" + "─" * 80)
    print("MAIN MENU")
    print("─" * 80)
    print("  1. Load Data from CSV File")
    print("  2. Generate Simulated Data")
    print("  3. Run Funnel Analysis")
    print("  4. View Detailed Report")
    print("  5. Generate Visualizations")
    print("  6. View Segmented Analysis")
    print("  7. Export Results")
    print("  8. View System Status")
    print("  9. Help & Documentation")
    print("  0. Exit")
    print("─" * 80)


class FunnelAnalysisUI:
    """Interactive user interface for funnel analysis."""

    def __init__(self):
        self.data_processor = None
        self.clickstream_data = None
        self.session_summary = None
        self.metrics_calculator = None
        self.metrics = None
        self.insights = None

    @staticmethod
    def clear_screen():
        """Clear the console screen."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(self):
        """Print the application header."""
        self.clear_screen()
        print("=" * 80)
        print(" " * 15 + "E-COMMERCE FUNNEL DROPOUT ANALYSIS SYSTEM")
        print(" " * 25 + "Group: Anushay Khan, Aaiyshma Ali, Zobia Ahmed")
        print("=" * 80)
        print()

    @staticmethod
    def get_user_choice() -> str:
        """Get and validate user menu choice."""
        while True:
            choice = input("\nEnter your choice (0-9): ").strip()
            if choice in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']:
                return choice
            print(" Invalid choice. Please enter a number between 0-9.")

    def load_csv_data(self):
        """Load data from CSV file."""
        print("\n" + "─" * 80)
        print("LOAD DATA FROM CSV")
        print("─" * 80)

        filepath = input("\nEnter the path to your CSV file: ").strip()

        try:
            self.data_processor = DataProcessor()
            self.data_processor.load_from_csv(filepath)
            self.clickstream_data = self.data_processor.clean_and_structure()
            self.session_summary = self.data_processor.get_session_summary()

            print(f"\n  Success! Data loaded and processed.")
            print(f"   - Total events: {len(self.clickstream_data):,}")
            print(f"   - Unique sessions: {len(self.session_summary):,}")

        except Exception as e:
            print(f"\n Error loading data: {str(e)}")

        input("\nPress Enter to continue...")

    def generate_simulated_data(self):
        """Generate simulated clickstream data."""
        print("\n" + "─" * 80)
        print("GENERATE SIMULATED DATA")
        print("─" * 80)

        while True:
            try:
                num_users = input("\nEnter number of sessions to simulate (default: 5000): ").strip()
                num_users = int(num_users) if num_users else 5000

                if num_users < 100:
                    print("   Warning: Minimum 100 sessions recommended for reliable analysis.")
                    if input("Continue anyway? (y/n): ").lower() != 'y':
                        continue

                if num_users > 50000:
                    print("  Warning: Large datasets may take time to process.")
                    if input("Continue anyway? (y/n): ").lower() != 'y':
                        continue

                break
            except ValueError:
                print(" Invalid input. Please enter a number.")

        self.data_processor = DataProcessor()
        self.data_processor.simulate_realistic_data(num_users)
        self.clickstream_data = self.data_processor.clean_and_structure()
        self.session_summary = self.data_processor.get_session_summary()

        print(f"\n Success! Generated and processed {num_users:,} sessions.")
        print(f"   - Total events: {len(self.clickstream_data):,}")
        print(f"   - Average events per session: {len(self.clickstream_data) / num_users:.1f}")

        input("\nPress Enter to continue...")

    def run_analysis(self):
        """Run the complete funnel analysis."""
        if self.clickstream_data is None or self.session_summary is None:
            print("\n No data loaded. Please load or generate data first (Option 1 or 2).")
            input("\nPress Enter to continue...")
            return

        print("\n" + "─" * 80)
        print("RUNNING FUNNEL ANALYSIS")
        print("─" * 80)
        print()

        try:
            # Initialize calculator
            self.metrics_calculator = MetricsCalculator(self.clickstream_data, self.session_summary)

            # Calculate metrics
            self.metrics = self.metrics_calculator.calculate_overall_funnel_metrics()
            time_metrics = self.metrics_calculator.calculate_time_metrics()
            self.insights = self.metrics_calculator.get_advanced_insights()
            self.insights.update(time_metrics)

            print(f"\n  Analysis complete!")
            print(f"   - Overall conversion rate: {self.insights['final_conversion_rate']:.2f}%")
            print(f"   - Critical stages identified: {len(self.insights.get('critical_dropout_stages', []))}")

        except Exception as e:
            print(f"\n  Error during analysis: {str(e)}")

        input("\nPress Enter to continue...")

    def view_report(self):
        """Display the detailed analysis report."""
        if self.metrics is None:
            print("\n  No analysis results available. Please run analysis first (Option 3).")
            input("\nPress Enter to continue...")
            return

        self.clear_screen()

        reporter = FunnelReporter(
            self.metrics,
            self.insights,
            self.metrics_calculator.critical_dropout
        )
        reporter.generate_console_report()

        input("\nPress Enter to return to menu...")

    def generate_visualizations(self):
        """Generate and display visualizations."""
        if self.metrics is None:
            print("\n  No analysis results available. Please run analysis first (Option 3).")
            input("\nPress Enter to continue...")
            return

        print("\n" + "─" * 80)
        print("VISUALIZATION OPTIONS")
        print("─" * 80)
        print("  1. Funnel Flow Chart")
        print("  2. Dropout Rates Chart")
        print("  3. Comprehensive Dashboard")
        print("  4. Generate All Charts")
        print("  0. Back to Main Menu")
        print("─" * 80)

        choice = input("\nSelect visualization: ").strip()

        visualizer = FunnelVisualizer(self.metrics)

        try:
            if choice == '1':
                visualizer.create_funnel_chart()
            elif choice == '2':
                visualizer.create_dropout_chart()
            elif choice == '3':
                visualizer.create_summary_dashboard(self.insights)
            elif choice == '4':
                print("\nGenerating all visualizations...")
                visualizer.create_funnel_chart()
                visualizer.create_dropout_chart()
                visualizer.create_summary_dashboard(self.insights)
            elif choice == '0':
                return
            else:
                print(" Invalid choice.")
        except Exception as e:
            print(f"\n Error generating visualization: {str(e)}")

        input("\nPress Enter to continue...")

    def view_segmented_analysis(self):
        """Display segmented analysis."""
        if self.metrics_calculator is None:
            print("\n No analysis results available. Please run analysis first (Option 3).")
            input("\nPress Enter to continue...")
            return

        print("\n" + "─" * 80)
        print("SEGMENTED ANALYSIS")
        print("─" * 80)
        print("  1. By User Segment (New/Returning/Premium)")
        print("  2. By Device Type (Mobile/Desktop/Tablet)")
        print("  3. Both")
        print("  0. Back to Main Menu")
        print("─" * 80)

        choice = input("\nSelect analysis type: ").strip()

        try:
            if choice in ['1', '3']:
                print("\n CONVERSION RATES BY USER SEGMENT")
                print("─" * 80)
                seg_metrics = self.metrics_calculator.calculate_segmented_metrics('user_segment')
                if not seg_metrics.empty:
                    print(seg_metrics.to_string(index=False))

                    # Create comparison chart
                    visualizer = FunnelVisualizer(self.metrics)
                    visualizer.create_conversion_comparison(seg_metrics, 'user_segment')

            if choice in ['2', '3']:
                print("\n CONVERSION RATES BY DEVICE TYPE")
                print("─" * 80)
                seg_metrics = self.metrics_calculator.calculate_segmented_metrics('device')
                if not seg_metrics.empty:
                    print(seg_metrics.to_string(index=False))

                    # Create comparison chart
                    visualizer = FunnelVisualizer(self.metrics)
                    visualizer.create_conversion_comparison(seg_metrics, 'device')

            if choice == '0':
                return
            elif choice not in ['1', '2', '3']:
                print(" Invalid choice.")

        except Exception as e:
            print(f"\n Error in segmented analysis: {str(e)}")

        input("\nPress Enter to continue...")

    def export_results(self):
        """Export analysis results."""
        if self.metrics is None:
            print("\n No analysis results available. Please run analysis first (Option 3).")
            input("\nPress Enter to continue...")
            return

        print("\n" + "─" * 80)
        print("EXPORT RESULTS")
        print("─" * 80)
        print("  1. Export to CSV")
        print("  2. Export to JSON")
        print("  3. Export to HTML Report")
        print("  4. Export All Formats")
        print("  0. Back to Main Menu")
        print("─" * 80)

        choice = input("\nSelect export format: ").strip()

        reporter = FunnelReporter(
            self.metrics,
            self.insights,
            self.metrics_calculator.critical_dropout
        )

        try:
            if choice == '1':
                reporter.export_to_csv()
            elif choice == '2':
                reporter.export_to_json()
            elif choice == '3':
                reporter.export_to_html()
            elif choice == '4':
                print("\nExporting to all formats...")
                reporter.export_to_csv()
                reporter.export_to_json()
                reporter.export_to_html()
            elif choice == '0':
                return
            else:
                print(" Invalid choice.")
        except Exception as e:
            print(f"\n Error exporting: {str(e)}")

        input("\nPress Enter to continue...")

    def view_system_status(self):
        """Display current system status."""
        print("\n" + "─" * 80)
        print("SYSTEM STATUS")
        print("─" * 80)

        status = {
            "Data Loaded": " Yes" if self.clickstream_data is not None else " No",
            "Events Count": f"{len(self.clickstream_data):,}" if self.clickstream_data is not None else "N/A",
            "Sessions Count": f"{len(self.session_summary):,}" if self.session_summary is not None else "N/A",
            "Analysis Complete": " Yes" if self.metrics is not None else " No",
            "Visualizations Ready": " Yes" if self.metrics is not None else " No"
        }

        for key, value in status.items():
            print(f"  {key:.<30} {value}")

        print("─" * 80)
        input("\nPress Enter to continue...")

    def show_help(self):
        """Display help and documentation."""
        self.clear_screen()
        print("=" * 80)
        print(" " * 30 + "HELP & DOCUMENTATION")
        print("=" * 80)

        help_text = """
        WORKFLOW:
        ─────────
        1. Start by loading data (Option 1) or generating simulated data (Option 2)
        2. Run the analysis (Option 3) to calculate metrics
        3. View the detailed report (Option 4) to see findings
        4. Generate visualizations (Option 5) for graphical insights
        5. Optionally view segmented analysis (Option 6) for deeper insights
        6. Export results (Option 7) for sharing or archiving

        DATA REQUIREMENTS:
        ──────────────────
        If loading from CSV, your file must contain these columns:
        - session_id: Unique identifier for each user session
        - timestamp: Date/time of the event
        - action: The action taken (e.g., 'Landing Page View')

        Optional columns:
        - user_segment: User type (new_user, returning_user, premium_user)
        - device: Device type (mobile, desktop, tablet)

        FUNNEL STAGES:
        ──────────────
        The analysis tracks 5 standard e-commerce stages:
        1. Landing Page View
        2. Product Details View
        3. Add to Cart
        4. Checkout Initiation
        5. Purchase Confirmation

        METRICS EXPLAINED:
        ──────────────────
        - Step Conversion %: Percentage of users who moved from one stage to the next
        - Dropout Rate %: Percentage of users who left after a stage
        - Overall Conversion %: Percentage of initial users who reached this stage
        - Funnel Efficiency: Geometric mean of all step conversions

        RECOMMENDATIONS:
        ────────────────
        The system provides actionable recommendations based on:
        - Identified dropout hotspots
        - Stage-specific best practices
        - Industry benchmarks
        - Statistical significance of findings

        """

        print(help_text)
        input("\nPress Enter to return to menu...")

    def run(self):
        """Main application loop."""
        while True:
            self.print_header()
            print_menu()

            choice = self.get_user_choice()

            if choice == '0':
                print("\n" + "=" * 80)
                print(" " * 25 + "Thank you for using the system!")
                print(" " * 30 + "Goodbye!")
                print("=" * 80)
                break
            elif choice == '1':
                self.load_csv_data()
            elif choice == '2':
                self.generate_simulated_data()
            elif choice == '3':
                self.run_analysis()
            elif choice == '4':
                self.view_report()
            elif choice == '5':
                self.generate_visualizations()
            elif choice == '6':
                self.view_segmented_analysis()
            elif choice == '7':
                self.export_results()
            elif choice == '8':
                self.view_system_status()
            elif choice == '9':
                self.show_help()


def main():
    """Entry point for the application."""
    ui = FunnelAnalysisUI()
    ui.run()


if __name__ == "__main__":
    main()