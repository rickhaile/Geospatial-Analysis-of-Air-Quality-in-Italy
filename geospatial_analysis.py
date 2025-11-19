import pandas as pd
import numpy as np
from scipy.spatial import KDTree
import os

class AirQualityAnalyzer:
    def __init__(self, muni_path, pollution_path):
        """
        Initialize the analyzer with file paths.
        """
        self.muni_path = muni_path
        self.pollution_path = pollution_path
        self.comuni_df = None
        self.pollution_df = None
        self.final_df = None

    def load_data(self):
        """
        Load the raw Municipality and Pollution datasets.
        """
        
        if not os.path.exists(self.muni_path):
            raise FileNotFoundError(f"Municipality file not found: {self.muni_path}")
            
        # Handle Italian CSV formatting (semicolon delimiter, comma decimal)
        self.comuni_df = pd.read_csv(self.muni_path, delimiter=';', decimal=',')
        
        print("Loading pollution data... (This might take a moment)")
        self.pollution_df = pd.read_csv(self.pollution_path)
        print(f"✅ Data Loaded. Municipalities: {len(self.comuni_df)}")

    def calculate_daily_averages(self):
        """
        Aggregate hourly pollution data into daily averages per grid point.
        """
        print("📊 Calculating daily average pollution levels...")

        # Convert time column
        self.pollution_df['time'] = pd.to_datetime(self.pollution_df['time'])
        self.pollution_df['day'] = self.pollution_df['time'].dt.day
        
        pollution_cols = ['ozone', 'pm10', 'pm25']
        
        # Group by Latitude, Longitude, and Day -> Calculate Mean
        self.daily_avg_df = self.pollution_df.groupby(['latitude', 'longitude', 'day'])[pollution_cols].mean().reset_index()

        print(f"✅ Aggregation complete. Condensed to {len(self.daily_avg_df)} rows.")

    def match_spatial_data(self):
        """
        The Core Logic: Use KDTree to map Municipalities to nearest Pollution Grid Points.
        """
        print("📍 Performing Nearest Neighbor matching (KDTree)...")
        
        # Extract unique grid coordinates
        unique_grid_points = self.daily_avg_df[['latitude', 'longitude']].drop_duplicates()
        
        # Prepare arrays for KDTree
        muni_coords = np.array(self.comuni_df[['lat', 'lon']])
        grid_coords = np.array(unique_grid_points[['latitude', 'longitude']])

        # Build Tree and Query
        tree = KDTree(grid_coords)
        distances, indices = tree.query(muni_coords)

        # Retrieve the nearest coordinates
        nearest_coords = unique_grid_points.iloc[indices]
        
        # Assign back to Municipality DataFrame
        self.comuni_df['nearest_poll_lat'] = nearest_coords['latitude'].values
        self.comuni_df['nearest_poll_lon'] = nearest_coords['longitude'].values
        
        print("✅ Spatial matching complete.")

    def merge_and_export(self, output_path):
        """
        Merge the matched dataframes and save the final report.
        """
        print("🔗 Merging datasets...")
        
        self.final_df = pd.merge(
            self.comuni_df,
            self.daily_avg_df,
            left_on=['nearest_poll_lat', 'nearest_poll_lon'],
            right_on=['latitude', 'longitude']
        )

        # Clean up columns for final report
        final_columns = {
            'denominazione_ita': 'municipality_name',
            'codice_istat': 'istat_code',
            'day': 'day_of_month',
            'ozone': 'avg_ozone',
            'pm10': 'avg_pm10',
            'pm25': 'avg_pm25'
        }
        
        # Select only relevant columns if they exist
        available_cols = [col for col in final_columns.keys() if col in self.final_df.columns]
        self.final_df = self.final_df[available_cols + ['ozone', 'pm10', 'pm25']] # Keep raw data too just in case
        
        self.final_df.to_csv(output_path, sep=';', index=False)
        print(f"💾 Success! Final dataset saved to: {output_path}")
        print(self.final_df.head(5))

if __name__ == "__main__":
    # USAGE:
    # Using relative paths so it works on ANY computer
    analyzer = AirQualityAnalyzer(
        muni_path="raw_data/gi_comuni.csv",
        pollution_path="raw_data/pollution_sample.csv"
    )
    
    # Note: These files need to exist for the script to run locally.
    # analyzer.load_data()
    # analyzer.calculate_daily_averages()
    # analyzer.match_spatial_data()
    # analyzer.merge_and_export("final_dataset.csv")