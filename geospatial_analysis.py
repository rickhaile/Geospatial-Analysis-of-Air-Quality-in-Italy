import argparse
import os

import numpy as np
import pandas as pd
from scipy.spatial import KDTree


class AirQualityAnalyzer:
    def __init__(self, muni_path, pollution_path):
        """
        Initialize the analyzer with file paths.
        """
        self.muni_path = muni_path
        self.pollution_path = pollution_path
        self.comuni_df = None
        self.pollution_df = None
        self.daily_avg_df = None
        self.final_df = None

    def load_data(self):
        """
        Load the raw Municipality and Pollution datasets.
        """
        if not os.path.exists(self.muni_path):
            raise FileNotFoundError(f"Municipality file not found: {self.muni_path}")
        if not os.path.exists(self.pollution_path):
            raise FileNotFoundError(f"Pollution file not found: {self.pollution_path}")

        # Handle Italian CSV formatting (semicolon delimiter, comma decimal)
        self.comuni_df = pd.read_csv(self.muni_path, delimiter=';', decimal=',')

        print("Loading pollution data... (this might take a moment)")
        self.pollution_df = pd.read_csv(self.pollution_path)
        print(f"Data loaded. Municipalities: {len(self.comuni_df)}")

    def calculate_daily_averages(self):
        """
        Aggregate hourly pollution data into daily averages per grid point.
        Grouping is done on the full calendar date so that data spanning
        multiple months or years is aggregated correctly.
        """
        print("Calculating daily average pollution levels...")

        self.pollution_df['time'] = pd.to_datetime(self.pollution_df['time'])
        self.pollution_df['date'] = self.pollution_df['time'].dt.date

        pollution_cols = ['ozone', 'pm10', 'pm25']

        self.daily_avg_df = (
            self.pollution_df
            .groupby(['latitude', 'longitude', 'date'])[pollution_cols]
            .mean()
            .reset_index()
        )

        print(f"Aggregation complete. Condensed to {len(self.daily_avg_df)} rows.")

    def match_spatial_data(self):
        """
        The core logic: use a KDTree to map each municipality to its nearest
        pollution grid point in O(N log N) instead of O(N^2).
        """
        print("Performing nearest-neighbor matching (KDTree)...")

        # Extract unique grid coordinates
        unique_grid_points = self.daily_avg_df[['latitude', 'longitude']].drop_duplicates()

        muni_coords = np.array(self.comuni_df[['lat', 'lon']])
        grid_coords = np.array(unique_grid_points[['latitude', 'longitude']])

        # Build tree and query nearest grid point for every municipality
        tree = KDTree(grid_coords)
        distances, indices = tree.query(muni_coords)

        nearest_coords = unique_grid_points.iloc[indices]
        self.comuni_df['nearest_poll_lat'] = nearest_coords['latitude'].values
        self.comuni_df['nearest_poll_lon'] = nearest_coords['longitude'].values

        print("Spatial matching complete.")

    def merge_and_export(self, output_path):
        """
        Merge the matched dataframes and save the analysis-ready dataset.
        """
        print("Merging datasets...")

        self.final_df = pd.merge(
            self.comuni_df,
            self.daily_avg_df,
            left_on=['nearest_poll_lat', 'nearest_poll_lon'],
            right_on=['latitude', 'longitude']
        )

        # Keep the identifying and measurement columns when present
        keep_cols = ['denominazione_ita', 'codice_istat', 'date',
                     'ozone', 'pm10', 'pm25']
        available = [c for c in keep_cols if c in self.final_df.columns]
        self.final_df = self.final_df[available].rename(columns={
            'denominazione_ita': 'municipality_name',
            'codice_istat': 'istat_code',
        })

        self.final_df.to_csv(output_path, sep=';', index=False)
        print(f"Success! Final dataset saved to: {output_path}")
        print(self.final_df.head(5))


def main():
    parser = argparse.ArgumentParser(
        description="Match Italian municipalities to their nearest CAMS pollution "
        "grid point and export a daily analysis-ready dataset."
    )
    parser.add_argument("--municipalities", default="raw_data/gi_comuni.csv",
                        help="ISTAT municipalities CSV (semicolon-delimited)")
    parser.add_argument("--pollution", default="raw_data/pollution_sample.csv",
                        help="Pollution CSV produced by download_manager.py")
    parser.add_argument("--output", default="final_dataset.csv",
                        help="Path for the merged output CSV")
    args = parser.parse_args()

    analyzer = AirQualityAnalyzer(args.municipalities, args.pollution)
    analyzer.load_data()
    analyzer.calculate_daily_averages()
    analyzer.match_spatial_data()
    analyzer.merge_and_export(args.output)


if __name__ == "__main__":
    main()
