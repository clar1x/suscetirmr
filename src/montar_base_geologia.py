import glob

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import rowcol
from shapely.validation import make_valid

from utilitarios import ler, media_focal

BASE = "data/processed/base_modelagem.csv"
SAIDA = "data/processed/base_modelagem_geo.csv"
REFERENCIA = "data/processed/fatores/declividade.tif"
SHP = glob.glob("data/raw/geologia/SIG-RMR/Unidades*/*.shp")[0]
NOVOS = ["geo_barreiras", "geo_gnaisses", "geo_granitoides", "rel_colinas", "rel_morros", "rel_tabuleiros", "coluvio"]
JANELA = 9

base = pd.read_csv(BASE)

with rasterio.open(REFERENCIA) as r:
    transform, crs = r.transform, r.crs

linhas, colunas = rowcol(transform, base["x"].values, base["y"].values)
linhas, colunas = np.array(linhas), np.array(colunas)
for nome in NOVOS:
    base[nome] = media_focal(ler(nome), JANELA)[linhas, colunas]

# Distância ao contato geológico mais próximo, só para o teste de escala (não entra no modelo)
geo = gpd.read_file(SHP).to_crs(crs)
geo["geometry"] = geo.geometry.map(make_valid)
contatos = geo.dissolve(by=["COD_DOM", "RELEVO"]).boundary.union_all()
pontos = gpd.GeoSeries(gpd.points_from_xy(base["x"], base["y"]), crs=crs)
base["dist_contato_m"] = pontos.distance(contatos).round(1)

base.to_csv(SAIDA, index=False)

print("pontos com algum valor ausente:", int(base[NOVOS].isna().any(axis=1).sum()))
print("\nFração média na janela de 45 m (0 = ausência, 1 = presença):")
print(base.groupby("classe")[NOVOS].mean().round(3).T.to_string())
print("\nPontos a menos de 50 m de um contato geológico:")
print((base["dist_contato_m"] < 50).groupby(base["classe"]).mean().round(3).to_string())