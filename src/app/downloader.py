from zipfile import ZipFile
import os
import cdsapi
from src.config.config import URL, KEY, DATADIR, DATASET, VARIABLE, AREA_EUROPE, DATE_RANGE

def download_cams_pm25() -> str:
    """
    Descarcă date CAMS PM2.5 din ADS folosind cdsapi.
    Returnează calea către fișierul zip descărcat.
    """
    print("=== 1) Descarc datele CAMS PM2.5 din ADS...")

    request = {
        "variable": [VARIABLE],
        "date": DATE_RANGE,
        "time": ["00:00", "12:00"],
        "leadtime_hour": ["0"],
        "type": ["forecast"],
        "data_format": "netcdf_zip",
        "area": AREA_EUROPE,
    }

    zip_path = os.path.join(DATADIR, "pm25_europe_aug2021.zip")

    client = cdsapi.Client(url=URL, key=KEY)
    client.retrieve(DATASET, request).download(zip_path)

    print(f"   -> Date descărcate în: {zip_path}")
    return zip_path


def extract_zip(zip_path: str) -> str:
    """
    Extrage conținutul arhivei zip într-un subdirector.
    Returnează calea către fișierul NetCDF.
    """
    print("=== 2) Extrage fișierul NetCDF din arhivă...")

    extract_dir = os.path.join(DATADIR, "pm25_europe_aug2021")
    os.makedirs(extract_dir, exist_ok=True)

    with ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    nc_path = os.path.join(extract_dir, "data_sfc.nc")
    if not os.path.exists(nc_path):
        for name in os.listdir(extract_dir):
            if name.endswith(".nc"):
                nc_path = os.path.join(extract_dir, name)
                break

    print(f"   -> NetCDF: {nc_path}")
    return nc_path
