from pathlib import Path

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterio.features import geometry_mask

from utilitarios import ler, media_focal

BASE = "data/processed/base_modelagem.csv"
LIMITES = "data/raw/ibge/PE_Municipios_2024.shp"
MUNICIPIOS = ["Recife", "Jaboatão dos Guararapes"]
SAIDA = Path("outputs/comparacao/mapas")
VERSOES = ["terreno", "terreno_geo", "altitude", "altitude_geo"]
ALGORITMOS = {"Regressão logística": "logistica", "Árvore de decisão": "arvore",
              "Random Forest": "rf", "XGBoost": "xgboost"}
FATORES = ["altitude", "declividade", "norte", "leste", "curvatura", "twi", "acum_log",
           "geo_barreiras", "geo_gnaisses", "geo_granitoides"]
JANELA = 9
PASSO = 4
PERCENTIL_PLANO = 5

SAIDA.mkdir(parents=True, exist_ok=True)

base = pd.read_csv(BASE)
limiar_plano = float(np.percentile(base.loc[base["classe"] == 1, "declividade"], PERCENTIL_PLANO))

with rasterio.open("data/processed/fatores/declividade.tif") as r:
    crs, transform = r.crs, r.transform

# Mesma média focal do treino, reamostrada 1:PASSO para o mapa ficar leve
pilha = {nome: media_focal(ler(nome), JANELA)[::PASSO, ::PASSO] for nome in FATORES}
transform_ds = transform * Affine.scale(PASSO)
forma = pilha["declividade"].shape
plano = pilha["declividade"] < limiar_plano

mun = gpd.read_file(LIMITES).to_crs(crs)
mun = mun[mun["NM_MUN"].isin(MUNICIPIOS)]
alvo = geometry_mask(mun.geometry, out_shape=forma, transform=transform_ds, invert=True)
for camada in pilha.values():
    alvo &= ~np.isnan(camada)

for versao in VERSOES:
    arquivo = joblib.load(f"modelos/{versao}.joblib")
    X = pd.DataFrame({nome: pilha[nome][alvo] for nome in arquivo["fatores"]})
    for nome, slug in ALGORITMOS.items():
        indice = np.full(forma, np.nan, dtype="float32")
        indice[alvo] = arquivo["modelos"][nome].predict_proba(X)[:, 1]
        util = ~np.isnan(indice)
        # Quintis do índice na área de relevo não plano; classe 6 = relevo plano
        cortes = np.quantile(indice[util & ~plano], [0.2, 0.4, 0.6, 0.8])
        classes = np.where(util, np.digitize(indice, cortes) + 1, 0).astype("uint8")
        classes[util & plano] = 6
        with rasterio.open(SAIDA / f"{versao}-{slug}.tif", "w", driver="GTiff", height=forma[0],
                           width=forma[1], count=1, dtype="uint8", crs=crs, transform=transform_ds,
                           nodata=0, compress="deflate") as dst:
            dst.write(classes, 1)
        areas = [round(100 * float((classes == k).sum() / (classes > 0).sum()), 1) for k in range(1, 7)]
        print(f"{versao}-{slug}: área por classe (1 a 6) = {areas}")