"""
Lucrare de laborator Nr. 3
Analiza și Vizualizarea Datelor Atmosferice folosind CAMS (PM2.5)

Pipeline:
- Descarcă date CAMS pentru PM2.5
- Preprocesează (clean + units)
- Statistici descriptive globale
- Serie temporală Chișinău
- Analiză spațială și vizualizări
- Export CSV + NetCDF
"""

from app.downloader import download_cams_pm25, extract_zip
from app.processing import load_and_preprocess
from app.analysis import (
    compute_basic_stats,
    time_series_chisinau,
    spatial_analysis_and_plots,
)
from src.config.config import OUTDIR


def main():
    zip_path = download_cams_pm25()
    nc_path = extract_zip(zip_path)
    pm25 = load_and_preprocess(nc_path)
    compute_basic_stats(pm25)
    _ts_chisinau = time_series_chisinau(pm25)
    spatial_analysis_and_plots(pm25)

    print("\n=== GATA ===")
    print(f"Verifică directorul: {OUTDIR}")
    print("Ai acolo: CSV-uri, grafice (PNG) și fișier NetCDF cu media lunară.")


if __name__ == "__main__":
    main()