import glob
import sys

import geopandas as gpd
import pyogrio

pasta = sys.argv[1]
PADROES = ["**/*.shp", "**/*.gpkg", "**/*.geojson", "**/*.gdb"]
arquivos = sorted({f for p in PADROES for f in glob.glob(f"{pasta}/{p}", recursive=True)})

for caminho in arquivos:
    for camada, tipo in pyogrio.list_layers(caminho):
        g = gpd.read_file(caminho, layer=camada)
        print(f"\n===== {caminho} | camada: {camada} | {tipo} | feições: {len(g)} | CRS: {g.crs}")
        colunas = list(g.columns.drop("geometry"))
        print("colunas:", colunas)
        for coluna in colunas:
            if 1 < g[coluna].nunique() <= 25:
                print(f"\n-- {coluna}")
                print(g[coluna].astype(str).str.slice(0, 60).value_counts().head(25).to_string())