from sqlalchemy import Column, Integer, String, Float, Boolean, Time, Date, Foreignkey, Byte
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Avion(Base):
    __tablename__ = 'avions'

    immat = Column(String, primary_key=True)
    marque = Column(String)
    model = Column(String)
    annee_fabr = Column(Integer)
    verif = Column(Date)

    def __init__(self, immat, marque, model, annee_fabr, verif):
        self.immat = immat
        self.marque = marque
        self.model = model
        self.annee_fabr = annee_fabr
        self.verif = verif

class Meteo(Base):
    __tablename__ = 'meteos'

    id_meteo = Column(Integer, primary_key=True, autoincrement=True)
    temp_2m = Column(Integer)
    rain = Column(Float)
    snow = Column(Float)
    cc_low = Column(Float)
    cc_med = Column(Float)
    cc_high = Column(Float)
    wind_10m = Column(Integer)
    soil_temp_7cm = Column(Float)

    def __init__(self, temp_2m, rain, snow, cc_low, cc_med, cc_high, wind_10m, soil_temp_7cm):
        self.temp_2m = temp_2m
        self.rain = rain
        self.snow = snow
        self.cc_low = cc_low
        self.cc_med = cc_med
        self.cc_high = cc_high
        self.wind_10m = wind_10m
        self.soil_temp_7cm = soil_temp_7cm

class Aeroport(Base):
    __tablename__ = 'aeroports'

    iata = Column(String, primary_key=True)
    lat = Column(Float)
    long = Column(Float)
    alt = Column(Integer)
    ville = Column(String)
    pays = Column(String)
    utc = Column(Byte)
    tz = Column(String)

    def __init__(self, iata, lat, long, alt, ville, pays, utc, tz):
        self.iata = iata
        self.lat = lat
        self.long = long
        self.alt = alt
        self.ville = ville
        self.pays = pays 
        self.utc = utc 
        self.tz = tz 


class Vol(Base): 
    __tablename__ = 'vols'
    
    id_vol = Column(Integer, primary_key=True, autoincrement=True) 
    o = Column(String, Foreignkey('aeroports.iata')) 
    d = Column(String, Foreignkey('aeroports.iata')) 
    immat = Column(String, Foreignkey('avions.immat'))
    id_meteo = Column(Integer, Foreignkey('meteos.id'))
    date_vol = Column(Date) 
    annule = Column(Boolean) 
    detourne = Column(Boolean) 
    dep_prev = Column(Time) 
    dep = Column(Time) 
    dist = Column(Integer) 
    cie_market = Column(String) 
    tps_avt_decol = Column(Time) 
    decol = Column(Time) 
    tps_avt_after = Column(Time) 
    tps_ap_after = Column(Time) 
    alter = Column(Time)

    def __init__(self, o, d, immat, id_meteo, date_vol, annule, detourne,
                 dep_prev, dep, dist, cie_market, tps_avt_decol,
                 decol, tps_avt_after, tps_ap_ater, ater):
        self.o = o
        self.d = d 
        self.immat = immat 
        self.id_meteo = id_meteo 
        self.date_vol = date_vol 
        self.annule = annule 
        self.detourne = detourne 
        self.dep_prev = dep_prev 
        self.dep = dep 
        self.dist = dist 
        self.cie_market = cie_market 
        self.tps_avt_decol = tps_avt_decol 
        self.decol = decol 
        self.tps_avt_after = tps_avt_after 
        self.tps_ap_ater = tps_ap_ater
        self.ater = ater 

