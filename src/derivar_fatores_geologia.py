import glob

import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from shapely.validation import make_valid

SHP = glob.glob("data/raw/geologia/SIG-RMR/Unidades*/*.shp")[0]
REFERENCIA = "data/processed/fatores/declividade.tif"
SAIDA = "data/processed/fatores"

GRUPOS = {
    "geo_barreiras": ("COD_DOM", ["DCT"]),
    "geo_gnaisses": ("COD_DOM", ["DCGMGL"]),
    "geo_granitoides": ("COD_DOM", ["DCGR2"]),
    "rel_colinas": ("RELEVO", ["Colinas"]),
    "rel_morros": ("RELEVO", ["Morros Baixos", "Morros Altos"]),
    "rel_tabuleiros": ("RELEVO", ["Tabuleiros", "Tabuleiros Dissecados"]),
}

with rasterio.open(REFERENCIA) as r:
    transform, crs, forma = r.transform, r.crs, r.shape

geo = gpd.read_file(SHP).to_crs(crs)
geo["geometry"] = geo.geometry.map(make_valid)
geo["coluvio"] = geo["COD_REG"].str.startswith("Co-", na=False)

perfil = dict(driver="GTiff", height=forma[0], width=forma[1], count=1, dtype="uint8",
              crs=crs, transform=transform, compress="deflate", tiled=True)


def salvar(mascara, nome):
    camada = rasterize(((g, 1) for g in geo.loc[mascara, "geometry"]), out_shape=forma,
                       transform=transform, fill=0, dtype="uint8")
    with rasterio.open(f"{SAIDA}/{nome}.tif", "w", **perfil) as destino:
        destino.write(camada, 1)
    print(f"{nome}: {100 * camada.mean():.1f}% da grade")


for nome, (coluna, valores) in GRUPOS.items():
    salvar(geo[coluna].isin(valores), nome)
salvar(geo["coluvio"], "coluvio")