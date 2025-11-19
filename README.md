# 🌍 Geospatial Analysis of Air Quality in Italy (2013-2022)

### 📊 Project Overview
This engineering project integrates **Geospatial Data** (7,900+ Italian municipalities) with **Environmental Data** (Copernicus CAMS Air Quality sensors) to analyze pollution trends over a decade.

The core challenge was efficiently mapping point-based municipality data to grid-based satellite data.

### ⚙️ Technical Methodology
1.  **Automated ETL:** Custom Python pipeline (`download_manager.py`) to batch download NetCDF data from the Copernicus API.
2.  **Spatial Optimization:** Implemented a **KDTree (k-dimensional tree)** algorithm to perform Nearest Neighbor matching between cities and pollution sensors. This reduced spatial lookup time from $O(N^2)$ to $O(N \log N)$.
3.  **Aggregation:** Processed high-frequency hourly data into daily averages using Pandas.

### 📂 File Structure
*   `download_manager.py`: Handles API authentication and NetCDF-to-CSV conversion.
*   `geospatial_analysis.py`: Performs the KDTree matching and final dataset generation.

### 🛠️ Tech Stack
*   **Python** (Pandas, NumPy, Scipy, Xarray)
*   **Algorithms:** KDTree (Spatial Indexing)
*   **Data Sources:** ISTAT (Geography), Copernicus CAMS (Pollution)
