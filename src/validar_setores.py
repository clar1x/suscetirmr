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
FATOR = 4
ROTULOS = ["Muito baixa", "Baixa", "Média", "Alta", "Muito alta", "Relevo plano"]
SAIDA = Path("outputs/validacao_setores.csv")

setores = gpd.read_file(SETORES).reset_index(drop=True)
jaboatao = gpd.read_file(LIMITES)
jaboatao = jaboatao.loc[jaboatao["NM_MUN"] == "Jaboatão dos Guararapes"]

tabelas = []
for caminho in sorted(glob.glob("outputs/**/classes_web_*.tif", recursive=True)):
    with rasterio.open(caminho) as src:
        classes, transform, crs = src.read(1), src.transform, src.crs
    # Classes levadas a 5 m: cada célula de 20 m vira um bloco de 4 x 4
    fino = np.repeat(np.repeat(classes, FATOR, axis=0), FATOR, axis=1)
    forma = fino.shape
    t5 = transform * Affine.scale(1 / FATOR)

    ids = rasterize(((g, i + 1) for i, g in enumerate(setores.to_crs(crs).geometry)),
                    out_shape=forma, transform=t5, fill=0, dtype="int32")
    dentro = rasterize([(jaboatao.to_crs(crs).geometry.iloc[0], 1)], out_shape=forma,
                       transform=t5, fill=0, dtype="uint8") == 1

    n = len(setores)
    marcado = ids > 0
    contagem = np.bincount((ids[marcado] * 7 + fino[marcado]).ravel(), minlength=(n + 1) * 7).reshape(n + 1, 7)[1:, 1:]
    validos = contagem.sum(axis=1)
    fracao = np.divide(contagem, validos[:, None], out=np.zeros(contagem.shape, dtype=float), where=validos[:, None] > 0)

    pessoas = setores["NUM_PESS"].to_numpy()[:, None] * fracao
    base = np.bincount(fino[dentro & (fino > 0)], minlength=7)[1:]

    def pct(v):
        return 100 * v / v.sum()

    linhas = pd.DataFrame({
        "Jaboatão (área mapeada)": pct(base),
        "Setores (área)": pct(contagem.sum(axis=0)),
        "Setores (pessoas)": pct(pessoas.sum(axis=0)),
        "Setores muito altos (área)": pct(contagem[setores["grau"] == "Muito Alto"].sum(axis=0)),
        "Setores instalados (área)": pct(contagem[setores["situacao"] == "Instalado"].sum(axis=0)),
    }, index=ROTULOS)
    linhas.insert(0, "versão", caminho.replace("outputs/", "").replace("/classes_web_xgboost.tif", "") or "com altitude")
    tabelas.append(linhas)

    alto = linhas.loc[["Alta", "Muito alta"]].drop(columns="versão").sum()
    print(f"\n=== {caminho} ===")
    print(linhas.drop(columns="versão").round(1).to_markdown())
    print("\nAlta + muito alta (%):")
    print(alto.round(1).to_string())
    print("razão setores/Jaboatão (área):", round(alto["Setores (área)"] / alto["Jaboatão (área mapeada)"], 2))
    print("razão setores/Jaboatão (pessoas):", round(alto["Setores (pessoas)"] / alto["Jaboatão (área mapeada)"], 2))

pd.concat(tabelas).round(2).to_csv(SAIDA)