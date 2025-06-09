import search_meteo as sm

fichiers = ['parquet_non_traites/Combined_Flights_2019.parquet',
           'parquet_non_traites/Combined_Flights_2020.parquet',
           'parquet_non_traites/Combined_Flights_2021.parquet',
           'parquet_non_traites/Combined_Flights_2022.parquet']
for fichier in fichiers:
    df = sm.donnes_vol_depart_arrivee_geo(
        fichier_vols=fichier,
        fichier_aeroports='parquet_traites/airports.parquet'
    )

