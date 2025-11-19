import cdsapi
import zipfile
import pandas as pd
import xarray as xr
import os
import shutil

class CopernicusDownloader:
    def __init__(self, download_dir="raw_data", extract_dir="unzipped_data"):
        """
        Initialize the downloader with directory paths.
        """
        self.download_dir = download_dir
        self.extract_dir = extract_dir
        self.client = cdsapi.Client()
        
        # Ensure directories exist
        os.makedirs(self.download_dir, exist_ok=True)
        os.makedirs(self.extract_dir, exist_ok=True)

    def retrieve_data(self, year, month, variable, area=[47, 6, 36, 19]):
        """
        Downloads data from CAMS for a specific timeframe and variable.
        """
        filename = f"italy_{year}_{month}_{variable}.nc"
        download_path = os.path.join(self.download_dir, filename)
        
        print(f"⬇️ Requesting data: {year}-{month} | {variable}...")
        
        try:
            # The API often returns a ZIP if the request is large, or NC if small.
            # We name it .zip temporarily to be safe, then check type.
            temp_zip = os.path.join(self.download_dir, "temp_download.zip")
            
            self.client.retrieve(
                'cams-europe-air-quality-reanalyses',
                {
                    'variable': variable,
                    'model': 'ensemble',
                    'level': '0',
                    'type': 'validated_reanalysis',
                    'year': str(year),
                    'month': str(month),
                    'format': 'netcdf4',
                    'area': area,
                },
                temp_zip)
            
            return self._handle_file_extraction(temp_zip, filename)

        except Exception as e:
            print(f"❌ API Error: {e}")
            return None

    def _handle_file_extraction(self, source_file, target_filename):
        """
        Internal method to handle Zip vs NetCDF logic.
        """
        # Clear extraction folder for a clean start
        if os.path.exists(self.extract_dir):
            shutil.rmtree(self.extract_dir)
        os.makedirs(self.extract_dir, exist_ok=True)

        final_nc_path = os.path.join(self.download_dir, target_filename)

        # Logic: Check if it is actually a ZIP
        if zipfile.is_zipfile(source_file):
            print("📦 File is zipped. Extracting...")
            with zipfile.ZipFile(source_file, 'r') as zip_ref:
                zip_ref.extractall(self.extract_dir)
            
            # Find the extracted .nc file
            extracted_files = [f for f in os.listdir(self.extract_dir) if f.endswith(".nc")]
            if extracted_files:
                # Rename/Move the extracted file to our desired location
                shutil.move(os.path.join(self.extract_dir, extracted_files[0]), final_nc_path)
                os.remove(source_file) # Remove the temp zip
                return final_nc_path
        else:
            # If it's not a zip, it's likely the direct NetCDF file
            print("📄 File downloaded directly as NetCDF.")
            shutil.move(source_file, final_nc_path)
            return final_nc_path
            
        return None

    def convert_to_csv(self, nc_path):
        """
        Converts the NetCDF file to CSV for analysis.
        """
        if not nc_path or not os.path.exists(nc_path):
            print("Warning: No file to convert.")
            return

        print(f"🔄 Converting {os.path.basename(nc_path)} to CSV...")
        ds = xr.open_dataset(nc_path, engine='netcdf4')
        df = ds.to_dataframe().reset_index().dropna()
        
        csv_name = nc_path.replace(".nc", ".csv")
        df.to_csv(csv_name, index=False)
        print(f"✅ Saved: {csv_name}")

if __name__ == "__main__":
    # Initialize the tool
    downloader = CopernicusDownloader()
    
    # Define the timeline: 2013 to 2022 (10 Years)
    years = range(2013, 2023) 
    
    # Define months (01 to 12)
    months = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
    
    
    # The Loop: Iterate through every year and month
    for year in years:
        for month in months:
            # Download the file
            nc_file = downloader.retrieve_data(
                year=year, 
                month=month, 
                variable="particulate_matter_2.5um"
            )
            
            # Convert to CSV immediately (saves space)
            if nc_file:
                downloader.convert_to_csv(nc_file)
                
    print(" All downloads complete! Ready for Geospatial Analysis.")