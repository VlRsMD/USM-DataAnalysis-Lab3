import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import xarray as xr
from src.config.config import OUTDIR, CHISINAU_LAT, CHISINAU_LON


def compute_basic_stats(pm25: xr.DataArray) -> None:
    """
    Calculează statistici descriptive globale pentru PM2.5.
    """
    print("=== 4) Statistici descriptive globale (time + spațiu)...")

    series = pm25.stack(point=("latitude", "longitude")).to_series()
    desc = series.describe()

    print(desc)
    desc.to_csv(os.path.join(OUTDIR, "stats_global_pm25.csv"))
    print("   -> Statistici salvate în stats_global_pm25.csv")


def time_series_chisinau(pm25: xr.DataArray) -> pd.Series:
    """
    Extrage seria temporală la Chișinău și face analize + grafice.
    Returnează serie pandas cu index temporal.
    """
    print("=== 5) Serie temporală PM2.5 pentru Chișinău...")

    pm25_ch = pm25.sel(
        latitude=CHISINAU_LAT,
        longitude=CHISINAU_LON,
        method="nearest",
    )
    ts = pm25_ch.to_series()
    ts.index = pd.to_datetime(ts.index)

    stats_ch = ts.describe()
    print("   Statistici Chișinău:")
    print(stats_ch)
    stats_ch.to_csv(os.path.join(OUTDIR, "stats_chisinau_pm25.csv"))

    plt.figure(figsize=(10, 4))
    ts.plot()
    plt.title("PM2.5 (µg/m³) în Chișinău – August 2021")
    plt.xlabel("Data")
    plt.ylabel("PM2.5 (µg/m³)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "timeseries_chisinau_pm25.png"))
    plt.close()

    daily_mean = ts.resample("D").mean()
    daily_max = ts.resample("D").max()

    plt.figure(figsize=(10, 4))
    daily_mean.plot(label="Media zilnică")
    daily_max.plot(label="Maxim zilnic", alpha=0.7)
    plt.legend()
    plt.title("PM2.5 zilnic – Chișinău, August 2021")
    plt.xlabel("Data")
    plt.ylabel("PM2.5 (µg/m³)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "timeseries_daily_chisinau_pm25.png"))
    plt.close()

    ts.to_csv(os.path.join(OUTDIR, "pm25_chisinau_timeseries.csv"),
              header=["pm25_ug_m3"])
    print("   -> Grafice și CSV pentru Chișinău salvate.")
    return ts


def spatial_analysis_and_plots(pm25: xr.DataArray) -> None:
    """
    Calculează media lunară, face hartă termică (heatmap),
    histogramă și compară regiuni prin bar chart.
    """
    print("=== 6) Analiză spațială și vizualizări...")

    pm25_monthly_mean = pm25.mean(dim="time", keep_attrs=True)

    plt.figure(figsize=(8, 5))
    pm25_monthly_mean.plot(
        x="longitude",
        y="latitude",
        cmap="plasma",
        cbar_kwargs={"label": "PM2.5 (µg/m³)"},
    )
    plt.title("Media lunară PM2.5 – Europa (Aug 2021)")
    plt.xlabel("Longitudine")
    plt.ylabel("Latitudine")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "heatmap_pm25_europe_monthly_mean.png"))
    plt.close()

    plt.figure(figsize=(6, 4))
    values = pm25_monthly_mean.values.flatten()
    values = values[np.isfinite(values)]
    sns.histplot(values, bins=30, kde=True)
    plt.xlabel("PM2.5 (µg/m³)")
    plt.title("Distribuția mediei lunare PM2.5 (Europa, Aug 2021)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "histogram_pm25_europe.png"))
    plt.close()

    regions = {
        "W_Europa": {"lat_min": 40, "lat_max": 55, "lon_min": -10, "lon_max": 10},
        "C_Europa": {"lat_min": 45, "lat_max": 55, "lon_min": 10, "lon_max": 25},
        "E_Europa": {"lat_min": 45, "lat_max": 55, "lon_min": 25, "lon_max": 45},
    }

    region_means = {}

    for name, b in regions.items():
        subset = pm25_monthly_mean.where(
            (pm25_monthly_mean.latitude >= b["lat_min"])
            & (pm25_monthly_mean.latitude <= b["lat_max"])
            & (pm25_monthly_mean.longitude >= b["lon_min"])
            & (pm25_monthly_mean.longitude <= b["lon_max"]),
            drop=True,
        )
        val = float(subset.mean().values)
        region_means[name] = val

    print("   Media lunară PM2.5 pe regiuni (µg/m³):")
    for name, val in region_means.items():
        print(f"   {name}: {val:.2f}")

    plt.figure(figsize=(6, 4))
    sns.barplot(x=list(region_means.keys()), y=list(region_means.values()))
    plt.ylabel("PM2.5 (µg/m³)")
    plt.title("Media lunară PM2.5 pe regiuni – Europa, Aug 2021")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "regions_bar_pm25_europe.png"))
    plt.close()

    pm25_monthly_mean.to_netcdf(
        os.path.join(OUTDIR, "pm25_europe_aug2021_monthly_mean.nc")
    )
    print("   -> Heatmap, histogramă, bar chart și NetCDF salvate.")
