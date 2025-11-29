import numpy as np
import xarray as xr
from src.config.config import VARIABLE


def load_and_preprocess(nc_path: str) -> xr.DataArray:
    """
    Încarcă NetCDF cu xarray, extrage PM2.5,
    unifică timpul, tratează NaN și convertește în µg/m³.
    Returnează un DataArray cu dimensiuni (time, latitude, longitude).
    """
    print("=== 3) Încarc și preprocesez datele...")

    ds = xr.open_dataset(nc_path)
    print("   Dimensiuni dataset:", ds.dims)
    print("   Variabile:", list(ds.data_vars))

    if "pm2p5" in ds.data_vars:
        da = ds["pm2p5"]
    elif VARIABLE in ds.data_vars:
        da = ds[VARIABLE]
    else:
        da = list(ds.data_vars.values())[0]
        print("   [WARN] Nu am găsit explicit 'pm2p5' sau", VARIABLE,
              " - folosesc prima variabilă din dataset.")

    if "valid_time" in ds.coords:
        valid_time = ds["valid_time"]
        time = valid_time.isel(forecast_period=0)
        da = da.isel(forecast_period=0)
        da = da.assign_coords(time=time)
        da = da.swap_dims({"forecast_reference_time": "time"}).drop_vars(
            ["forecast_reference_time", "forecast_period"]
        )
    else:
        da = da.isel(forecast_period=0).rename({"forecast_reference_time": "time"})
        da = da.drop_vars("forecast_period")

    da = da.where(np.isfinite(da))
    da_ug = da * 1e9
    da_ug.name = "pm25"
    da_ug = da_ug.assign_attrs(
        units="µg m-3",
        long_name="Surface PM2.5 mass concentration",
    )

    print("   Dimensiuni după preprocesare:", da_ug.dims)
    return da_ug
