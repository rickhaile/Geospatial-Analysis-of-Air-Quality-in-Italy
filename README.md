# Geospatial Air Quality Pipeline — Italy, 2013–2022

An end-to-end **ETL pipeline** that turns 10 years of Copernicus CAMS satellite reanalysis data into a clean, municipality-level air-quality dataset for all of Italy — solving the *grid-to-point mismatch* between satellite rasters and the **7,900+ Italian municipalities**.

## Pipeline

```mermaid
flowchart LR
    A[Copernicus CAMS API<br/>2013–2022, hourly NetCDF] -->|download_manager.py| B[NetCDF → CSV<br/>xarray]
    B --> C[Daily averages<br/>per grid point]
    D[ISTAT municipality<br/>coordinates, 7,900+] --> E
    C --> E[KDTree nearest-neighbor<br/>matching]
    E -->|geospatial_analysis.py| F[(Analysis-ready dataset<br/>municipality × date × pollutant)]
```

## The Core Problem: Grid-to-Point Mismatch

Satellite data comes as a **regular lat/lon grid**; municipalities are **arbitrary points**. Assigning each municipality its nearest grid cell naively requires comparing every municipality against every grid point — **O(N²)**, millions of distance computations per day of data.

**Solution:** build a **KDTree** spatial index over the grid points once, then query each municipality's nearest neighbor in logarithmic time — reducing the matching to **O(N log N)** and making the 10-year × 7,900-municipality join tractable on a laptop.

## Components

| File | Role |
|---|---|
| `download_manager.py` | Batch-downloads CAMS reanalysis NetCDF files (handles the API's zip-or-netcdf response ambiguity), converts them to CSV via xarray |
| `geospatial_analysis.py` | Aggregates hourly readings to daily means per grid point, KDTree-matches municipalities to grid points, exports the merged dataset |

## How to Run

```bash
pip install -r requirements.txt

# 1. Configure Copernicus ADS credentials (~/.cdsapirc) — free account:
#    https://ads.atmosphere.copernicus.eu

# 2. Download the raw data (10 years, monthly files)
python download_manager.py

# 3. Build the municipality-level dataset
python geospatial_analysis.py --municipalities raw_data/gi_comuni.csv \
                              --pollution raw_data/pollution_2019_01.csv \
                              --output final_dataset.csv
```

## Data Sources

- **[Copernicus CAMS European air quality reanalyses](https://ads.atmosphere.copernicus.eu/datasets/cams-europe-air-quality-reanalyses)** — validated ensemble reanalysis; PM2.5, PM10, ozone
- **ISTAT** — official coordinates and codes of Italian municipalities

## Tech Stack

**Python** · Pandas · NumPy · SciPy (`KDTree`) · Xarray · NetCDF4 · cdsapi

---

*This pipeline was built for a longitudinal environmental-economics study (regional pollution patterns 2013–2022) during my research internship at the Department of Economics and Social Sciences, UnivPM.*
