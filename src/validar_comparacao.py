import glob
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterio.features import rasterize

SETORES = "data/processed/setores_risco_jaboatao.gpkg"
LIMITES = "data/raw/ibge/PE_Municipios_2024.shp"
MAPAS = "outputs/comparacao/mapas"
SAIDA = "outputs/comparacao/validacao_setores.csv"
VERSOES = ["terreno", "terreno_geo", "altitude", "altitude_geo"]
FATOR = 4
ALTAS, BAIXAS = [3, 4], [0, 1]

setores = gpd.read_file(SETORES).reset_index(drop=True)
jaboatao = gpd.read_file(LIMITES)
jaboatao = jaboatao.loc[jaboatao["NM_MUN"] == "Jaboatão dos Guararapes"]
pessoas = np.nan_to_num(setores["NUM_PESS"].to_numpy(dtype=float))
n = len(setores)

arquivos = sorted(glob.glob(f"{MAPAS}/*.tif"))
with rasterio.open(arquivos[0]) as src:
    crs = src.crs
    transform = src.transform * Affine.scale(1 / FATOR)
    forma = (src.height * FATOR, src.width * FATOR)

# Os setores são pequenos (em média 0,4 ha): a comparação é feita a 5 m
ids = rasterize(((g, i + 1) for i, g in enumerate(setores.to_crs(crs).geometry)),
                out_shape=forma, transform=transform, fill=0, dtype="int32")
dentro = rasterize([(jaboatao.to_crs(crs).geometry.iloc[0], 1)], out_shape=forma,
                   transform=transform, fill=0, dtype="uint8") == 1
marcado = ids > 0
chave_setor = ids[marcado] * 7

linhas = []
for caminho in arquivos:
    with rasterio.open(caminho) as src:
        classes = src.read(1)
    fino = np.repeat(np.repeat(classes, FATOR, axis=0), FATOR, axis=1)
    contagem = np.bincount(chave_setor + fino[marcado], minlength=(n + 1) * 7).reshape(n + 1, 7)[1:, 1:]
    validos = contagem.sum(axis=1)
    fracao = np.divide(contagem, validos[:, None], out=np.zeros(contagem.shape), where=validos[:, None] > 0)
    area_setores = 100 * contagem.sum(axis=0) / contagem.sum()
    gente = pessoas[:, None] * fracao
    pessoas_setores = 100 * gente.sum(axis=0) / gente.sum()
    # Base de comparação: área não plana de Jaboatão (classes 1 a 5)
    base = np.bincount(fino[dentro & (fino > 0)], minlength=7)[1:6]
    base = 100 * base / base.sum()
    versao, algoritmo = Path(caminho).stem.split("-")
    linhas.append({
        "versão": versao,
        "algoritmo": algoritmo,
        "setores em alta e muito alta (%)": round(area_setores[ALTAS].sum(), 1),
        "Jaboatão não plano em alta e muito alta (%)": round(base[ALTAS].sum(), 1),
        "razão alta e muito alta (área)": round(area_setores[ALTAS].sum() / base[ALTAS].sum(), 2),
        "razão alta e muito alta (pessoas)": round(pessoas_setores[ALTAS].sum() / base[ALTAS].sum(), 2),
        "razão muito baixa e baixa (área)": round(area_setores[BAIXAS].sum() / base[BAIXAS].sum(), 2),
    })

tabela = pd.DataFrame(linhas)
tabela.to_csv(SAIDA, index=False)
for coluna in ["razão alta e muito alta (área)", "razão muito baixa e baixa (área)"]:
    print(f"\n{coluna}")
    print(tabela.pivot(index="versão", columns="algoritmo", values=coluna).loc[VERSOES].to_string())