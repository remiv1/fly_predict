# Ceci permet de récupérer les données météo pour un point, une date et une heure donnée.
** Il faut fournir les paramètres suivants : **
- lat : *latitude du point*
- lon : *longitude du point*
- date : *date au format YYYY-MM-DD type str*
- hour : *heure au format HH:MM type str*

# Données récupérées par l'appel :
**├─** date et heure: date et heure de la mesure au format YYYY-MM-DD HH:MM:SS+00:00
**├─** temperature_2m : température en °C à deux mètre du sol
**├─** rain : précipitations en mm
**├─** snowfall : neige en mm
**├─** cloud_cover_low : couverture nuageuse basse en %
**├─** cloud_cover_mid : couverture nuageuse moyenne en %
**├─** cloud_cover_high : couverture nuageuse haute en %
**├─** wind_speed_10m : vitesse du vent à 10 m en km/h
**└─** soil_temperature_0_to_7cm : température du sol entre 0 et 7 cm en °C