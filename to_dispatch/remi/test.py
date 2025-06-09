import search_meteo as sm

df = sm.donnes_vol_depart_arrivee_geo('parquet_non_traites/Combined_Flights_2018.parquet',
                                      'parquet_traites/airports.parquet')
df.show(5)
