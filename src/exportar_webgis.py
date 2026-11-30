import json
import shutil
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from rasterio.transform import array_bounds, rowcol
from rasterio.warp import Resampling, calculate_default_transform, reproject, transform_bounds
from sklearn.model_selection import GroupShuffleSplit

LIMITES = "data/raw/ibge/PE_Municipios_2024.shp"
MUNICIPIOS = ["Recife", "Jaboatão dos Guararapes"]
COMPARACAO = Path("outputs/comparacao")
SAIDA = Path("docs/mapa/camadas")
PERCENTIL_PLANO = 5
BLOCO = 2000
SEED = 42
VERSOES = ["terreno", "terreno_geo", "altitude", "altitude_geo"]
ALGORITMOS = {"logistica": "Regressão logística",
              "rf": "Random Forest", "xgboost": "XGBoost"}
CORES = {1: (255, 255, 178), 2: (254, 204, 92), 3: (253, 141, 60), 4: (240, 59, 32),
         5: (189, 0, 38), 6: (190, 190, 190)}
ROTULOS = {1: "Muito baixa", 2: "Baixa", 3: "Média", 4: "Alta", 5: "Muito alta", 6: "Relevo plano (cinza)"}

SAIDA.mkdir(parents=True, exist_ok=True)

base = pd.read_csv("data/processed/base_modelagem.csv")
presencas = base[base["classe"] == 1]
limiar_plano = float(np.percentile(presencas["declividade"], PERCENTIL_PLANO))
pct_presencas_planas = round(100 * float((presencas["declividade"] < limiar_plano).mean()), 1)

# Mesma divisão espacial do treino: os registros de teste são os blocos nunca vistos pelo modelo
blocos = (base["x"] // BLOCO).astype(int).astype(str) + "_" + (base["y"] // BLOCO).astype(int).astype(str)
_, idx_teste = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(base, groups=blocos))
presencas_teste = base.iloc[idx_teste].query("classe == 1")


def classes_nos_pontos(ds, transform, pontos):
    linhas, colunas = rowcol(transform, pontos["x"].values, pontos["y"].values)
    linhas, colunas = np.array(linhas), np.array(colunas)
    dentro = (linhas >= 0) & (linhas < ds.shape[0]) & (colunas >= 0) & (colunas < ds.shape[1])
    valores = np.zeros(len(pontos), dtype="uint8")
    valores[dentro] = ds[linhas[dentro], colunas[dentro]]
    return valores


def percentuais(valores):
    validos = valores[valores > 0]
    return {k: round(100 * float((validos == k).mean()), 1) for k in ROTULOS}


def distribuicao(ds, transform):
    """Percentual da área e dos registros em cada classe, sem expor contagens nem posições."""
    area = percentuais(ds.ravel())
    todos = percentuais(classes_nos_pontos(ds, transform, presencas))
    teste = percentuais(classes_nos_pontos(ds, transform, presencas_teste))
    return [{"classe": ROTULOS[k], "area": area[k], "presencas_teste": teste[k], "presencas_todas": todos[k]}
            for k in ROTULOS]


def salvar_png(chave, ds, transform_src, crs_src):
    """Reprojeta as classes para EPSG:3857, salva um PNG RGBA e devolve os cantos em lat/lon."""
    altura_src, largura_src = ds.shape
    transform, largura, altura = calculate_default_transform(
        crs_src, "EPSG:3857", largura_src, altura_src, *array_bounds(altura_src, largura_src, transform_src))
    classes = np.zeros((altura, largura), dtype="uint8")
    reproject(ds, classes, src_transform=transform_src, src_crs=crs_src,
              dst_transform=transform, dst_crs="EPSG:3857", resampling=Resampling.nearest,
              src_nodata=0, dst_nodata=0)
    rgba = np.zeros((altura, largura, 4), dtype="uint8")
    for classe, cor in CORES.items():
        rgba[classes == classe] = (*cor, 255)
    Image.fromarray(rgba).save(SAIDA / f"{chave}.png", optimize=True)
    oeste, sul, leste, norte = transform_bounds("EPSG:3857", "EPSG:4326", *array_bounds(altura, largura, transform))
    return [[oeste, norte], [leste, norte], [leste, sul], [oeste, sul]]


metricas = pd.read_csv(COMPARACAO / "metricas_teste.csv").set_index(["versão", "algoritmo"])
validacao = pd.read_csv(COMPARACAO / "validacao_setores.csv").set_index(["versão", "algoritmo"])

config = {"algoritmos": ALGORITMOS, "camadas": {}}
tabelas = []
for versao in VERSOES:
    for slug, nome in ALGORITMOS.items():
        chave = f"{versao}-{slug}"
        with rasterio.open(COMPARACAO / "mapas" / f"{chave}.tif") as src:
            ds, transform_src, crs_src = src.read(1), src.transform, src.crs
        coordenadas = salvar_png(chave, ds, transform_src, crs_src)
        dist = distribuicao(ds, transform_src)
        m, v = metricas.loc[(versao, nome)], validacao.loc[(versao, slug)]
        config["camadas"][chave] = {
            "imagem": f"camadas/{chave}.png",
            "auc_teste": round(float(m["AUC-ROC"]), 3),
            "auc_jaboatao": round(float(m["AUC Jaboatão dos Guararapes"]), 3),
            "auc_recife": round(float(m["AUC Recife"]), 3),
            "razao_setores": float(v["razão alta e muito alta (área)"]),
            "pct_setores_altas": float(v["setores em alta e muito alta (%)"]),
            "pct_jaboatao_altas": float(v["Jaboatão não plano em alta e muito alta (%)"]),
            "distribuicao": dist,
        }
        tabelas.append(pd.DataFrame(dist).assign(versão=versao, algoritmo=nome))
        shutil.copy(COMPARACAO / "shap" / f"{chave}.png", SAIDA / f"shap_{chave}.png")
        print(chave, "ok")

config["comum"] = {
    "coordenadas": coordenadas,
    "limiar_plano": round(limiar_plano, 1),
    "pct_area_plana": round(100 * float((ds == 6).sum() / (ds > 0).sum()), 1),
    "pct_presencas_planas": pct_presencas_planas,
}

mun = gpd.read_file(LIMITES).to_crs("EPSG:4326")
mun = mun[mun["NM_MUN"].isin(MUNICIPIOS)][["NM_MUN", "geometry"]]
mun.to_file(SAIDA / "limites.geojson", driver="GeoJSON")
(SAIDA / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=1))
pd.concat(tabelas).to_csv(COMPARACAO / "distribuicao_classes.csv", index=False)