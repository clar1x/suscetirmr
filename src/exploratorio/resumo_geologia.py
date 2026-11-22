import glob

import geopandas as gpd
from shapely.validation import make_valid

SHP = glob.glob("data/raw/geologia/SIG-RMR/Unidades*/*.shp")[0]
LIMITES = "data/raw/ibge/PE_Municipios_2024.shp"
CRS = "EPSG:31985"

geo = gpd.read_file(SHP).to_crs(CRS)
geo["geometry"] = geo.geometry.map(make_valid)
mun = gpd.read_file(LIMITES).to_crs(CRS)
area = mun[mun["NM_MUN"].isin(["Recife", "Jaboatão dos Guararapes"])].dissolve()

recorte = gpd.clip(geo, area)
recorte["ha"] = recorte.geometry.area / 1e4
recorte["coluvio"] = recorte["COD_REG"].str.startswith("Co-", na=False).map({True: "com colúvio", False: "sem colúvio"})

for coluna in ["NOME_UNIDA", "COD_DOM", "RELEVO", "coluvio", "TIP_SOLO"]:
    resumo = recorte.groupby(coluna)["ha"].sum().sort_values(ascending=False)
    print(f"\n-- {coluna} (% da área de Recife + Jaboatão)")
    print((100 * resumo / resumo.sum()).round(1).to_string())