# ==============================================================================
# DATA PROCESSOR MODULE
# ==============================================================================
"""
Handles data loading, preprocessing, and structuring for funnel analysis.
"""

import pandas as pd
import time
import random
from datetime import datetime, timedelta
from config import (
    FUNNEL_STAGES,
    ADVANCE_PROBABILITIES,
    USER_SEGMENTS,
    DEVICE_TYPES,
    ACTION_MAPPING
)


class DataProcessor:
    """Handles all data loading and preprocessing operations."""

    def __init__(self):
        self.raw_data = None
        self.processed_data = None

    def load_from_csv(self, filepath: str) -> pd.DataFrame:
        """
        Load clickstream data from a CSV file.

        :param filepath: Path to the CSV file
        :return: Raw DataFrame
        """
        try:
            print(f"[{time.strftime('%H:%M:%S')}] Loading data from {filepath}...")
            df = pd.read_csv(filepath)

            # Validate required columns
            required_cols = ['session_id', 'timestamp', 'action']
            missing_cols = [col for col in required_cols if col not in df.columns]

            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")

            self.raw_data = df
            print(
                f"[{time.strftime('%H:%M:%S')}] ✓ Loaded {len(df):,} events from {df['session_id'].nunique():,} sessions")
            return df

        except FileNotFoundError:
            print(f"[{time.strftime('%H:%M:%S')}] ✗ Error: File not found at {filepath}")
            raise
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] ✗ Error loading data: {str(e)}")
            raise

    def simulate_realistic_data(self, num_users: int = 5000) -> pd.DataFrame:
        """
        Simulates realistic clickstream data with multiple events per session.

        :param num_users: Number of user sessions to simulate
        :return: DataFrame with clickstream events
        """
        print(f"[{time.strftime('%H:%M:%S')}] Simulating {num_users:,} realistic user sessions...")

        data = []
        start_date = datetime(2024, 1, 1)

        for i in range(1, num_users + 1):
            session_id = f"SESS_{i:06d}"
            user_segment = random.choice(USER_SEGMENTS)
            device = random.choice(DEVICE_TYPES)

            # Random session start time within 30 days
            session_start = start_date + timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            current_time = session_start

            # Every session starts with landing page
            data.append({
                'session_id': session_id,
                'timestamp': current_time,
                'action': FUNNEL_STAGES[0],
                'user_segment': user_segment,
                'device': device
            })

            # Users may view landing page multiple times
            if random.random() < 0.3:
                current_time += timedelta(seconds=random.randint(2, 8))
                data.append({
                    'session_id': session_id,
                    'timestamp': current_time,
                    'action': FUNNEL_STAGES[0],
                    'user_segment': user_segment,
                    'device': device
                })

            # Progress through funnel with realistic behavior
            for j, stage in enumerate(FUNNEL_STAGES[1:]):
                prev_stage = FUNNEL_STAGES[j]

                # Adjust probability based on user segment
                base_prob = ADVANCE_PROBABILITIES.get(prev_stage, 0.5)
                if user_segment == 'premium_user':
                    base_prob = min(0.95, base_prob * 1.15)
                elif user_segment == 'new_user':
                    base_prob *= 0.85

                # Adjust for device (mobile has lower conversion)
                if device == 'mobile':
                    base_prob *= 0.90
                elif device == 'desktop':
                    base_prob *= 1.05

                if random.random() < base_prob:
                    # Time between actions (more realistic delays)
                    delay = random.randint(15, 180)
                    if stage == "Checkout Initiation":
                        delay = random.randint(30, 240)  # Longer at checkout

                    current_time += timedelta(seconds=delay)

                    data.append({
                        'session_id': session_id,
                        'timestamp': current_time,
                        'action': stage,
                        'user_segment': user_segment,
                        'device': device
                    })

                    # Users might revisit stages
                    if stage == "Product Details View" and random.random() < 0.35:
                        # View multiple products
                        num_products = random.randint(1, 4)
                        for _ in range(num_products):
                            current_time += timedelta(seconds=random.randint(10, 60))
                            data.append({
                                'session_id': session_id,
                                'timestamp': current_time,
                                'action': stage,
                                'user_segment': user_segment,
                                'device': device
                            })

                    # Cart modifications
                    elif stage == "Add to Cart" and random.random() < 0.25:
                        current_time += timedelta(seconds=random.randint(5, 30))
                        data.append({
                            'session_id': session_id,
                            'timestamp': current_time,
                            'action': stage,
                            'user_segment': user_segment,
                            'device': device
                        })
                else:
                    # User dropped off
                    break

        df = pd.DataFrame(data)
        df = df.sort_values(['session_id', 'timestamp']).reset_index(drop=True)

        self.raw_data = df
        print(f"[{time.strftime('%H:%M:%S')}] ✓ Generated {len(df):,} events across {num_users:,} sessions")
        return df

    def clean_and_structure(self, df: pd.DataFrame = None) -> pd.DataFrame:
        """
        Clean and standardize the clickstream data.

        :param df: DataFrame to clean (uses self.raw_data if None)
        :return: Cleaned DataFrame
        """
        if df is None:
            df = self.raw_data

        if df is None or df.empty:
            raise ValueError("No data to process. Load or simulate data first.")

        print(f"[{time.strftime('%H:%M:%S')}] Cleaning and structuring data...")

        df = df.copy()

        # Convert timestamp to datetime
        # noinspection PyTypeChecker
        df['timestamp'] = pd.to_datetime(df["timestamp"])

        # Map raw actions to standard funnel stages if needed
        if 'action' in df.columns:
            df['action'] = df['action'].map(
                lambda x: ACTION_MAPPING.get(x.lower(), x) if isinstance(x, str) else x
            )

        # Remove events not in funnel stages
        df = df[df['action'].isin(FUNNEL_STAGES)]

        # Remove duplicate events (same session, action, within 5 seconds)
        df = df.sort_values(['session_id', 'action', 'timestamp'])
        df['time_diff'] = df.groupby(['session_id', 'action'])['timestamp'].diff().dt.total_seconds()
        df = df[~((df['time_diff'] < 5) & (df['time_diff'].notna()))]
        df = df.drop(columns=['time_diff'])

        # Sort by session and timestamp
        df = df.sort_values(['session_id', 'timestamp']).reset_index(drop=True)

        self.processed_data = df
        print(f"[{time.strftime('%H:%M:%S')}] ✓ Data cleaned: {len(df):,} valid events remaining")

        return df

    def get_session_summary(self, df: pd.DataFrame = None) -> pd.DataFrame:
        """
        Create a session-level summary with max stage reached.

        :param df: DataFrame to summarize
        :return: Session summary DataFrame
        """
        if df is None:
            df = self.processed_data

        if df is None:
            raise ValueError("No processed data available.")

        # Create stage index mapping
        stage_index = {stage: idx for idx, stage in enumerate(FUNNEL_STAGES)}
        df['stage_index'] = df['action'].map(stage_index)

        # Get max stage reached per session
        summary = df.groupby('session_id').agg({
            'stage_index': 'max',
            'timestamp': ['min', 'max'],
            'user_segment': 'first',
            'device': 'first'
        }).reset_index()

        summary.columns = ['session_id', 'max_stage_index', 'start_time', 'end_time', 'user_segment', 'device']
        summary['max_stage'] = summary['max_stage_index'].map({idx: stage for stage, idx in stage_index.items()})
        summary['session_duration'] = (summary['end_time'] - summary['start_time']).dt.total_seconds()

        return summary