import os
import urllib3
import seaborn as sns

urllib3.disable_warnings()

sns.set(style="whitegrid")

URL = "https://ads.atmosphere.copernicus.eu/api"
KEY = "39537400-1103-4bd6-bbd1-d72be12e875c"

DATADIR = "./data_cams"
OUTDIR = "./output_cams"

os.makedirs(DATADIR, exist_ok=True)
os.makedirs(OUTDIR, exist_ok=True)

DATASET = "cams-global-atmospheric-composition-forecasts"
VARIABLE = "particulate_matter_2.5um"
AREA_EUROPE = [72, -25, 34, 45]
DATE_RANGE = "2021-08-01/2021-08-31"

CHISINAU_LAT = 47.0
CHISINAU_LON = 28.9
