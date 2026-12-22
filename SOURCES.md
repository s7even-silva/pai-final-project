# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

| Data | Where it came from | License |
| --- | --- | --- |
| app/flips.json | Made up for the example. Delete it when you replace the example. | none |
| rain/tingo_maria.csv | Open-Meteo Historical Weather API, ERA5 model only (`models=era5`), daily data for lat −9.295, lon −75.998 (Tingo María): rain, mean humidity, mean pressure, maximum and minimum temperature. Asked for 1980-01-01 to 2026-12-19 and downloaded on 2026-12-21; ERA5 arrives about 5 days late, so the last day with data is 2026-12-15. It is the Copernicus ERA5 reanalysis, a weather model corrected with observations, not a rain gauge. Query: https://archive-api.open-meteo.com/v1/archive?latitude=-9.295&longitude=-75.998&start_date=1980-01-01&end_date=2026-12-19&daily=precipitation_sum,relative_humidity_2m_mean,pressure_msl_mean,temperature_2m_max,temperature_2m_min&timezone=America%2FLima&format=csv&models=era5. ERA5: Hersbach et al. (2020), "The ERA5 global reanalysis", Q. J. R. Meteorol. Soc. 146:1999–2049, doi:10.1002/qj.3803. | CC BY 4.0 (https://open-meteo.com/en/licence); ERA5 under the Copernicus products license |
| rain/oni.txt | Oceanic Niño Index (ONI) from NOAA's Climate Prediction Center: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt | Public domain (a work of the U.S. government) |
