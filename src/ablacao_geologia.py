import os

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

BASE = "data/processed/base_modelagem_geo.csv"
SAIDA = "outputs/ablacao_geologia.csv"
BLOCO = 2000
SEED = 42
REPETICOES = 3

TERRENO = ["declividade", "norte", "leste", "curvatura", "twi", "acum_log"]
GEO = ["geo_barreiras", "geo_gnaisses", "geo_granitoides"]
RELEVO = ["rel_colinas", "rel_morros", "rel_tabuleiros"]
COLUVIO = ["coluvio"]
CONJUNTOS = {
    "terreno": TERRENO,
    "+ geologia": TERRENO + GEO,
    "+ relevo": TERRENO + RELEVO,
    "+ colúvio": TERRENO + COLUVIO,
    "+ tudo": TERRENO + GEO + RELEVO + COLUVIO,
}

base = pd.read_csv(BASE)
y = base["classe"]
blocos = (base["x"] // BLOCO).astype(int).astype(str) + "_" + (base["y"] // BLOCO).astype(int).astype(str)

# Mesmo sorteio de blocos do treino: o teste não é usado aqui
idx_train, _ = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(base, y, blocos))
treino, y_train, g_train = base.iloc[idx_train], y.iloc[idx_train], blocos.iloc[idx_train]


def pipeline(modelo):
    return Pipeline([("scaler", StandardScaler()), ("modelo", modelo)])


# Hiperparâmetros fixos e iguais em todos os conjuntos: só os fatores mudam
MODELOS = {
    "Regressão logística": pipeline(LogisticRegression(max_iter=5000)),
    "Árvore de decisão": pipeline(DecisionTreeClassifier(max_depth=5, min_samples_leaf=10, random_state=SEED)),
    "Random Forest": pipeline(RandomForestClassifier(n_estimators=200, max_depth=10, min_samples_leaf=10,
                                                      max_features="sqrt", random_state=SEED, n_jobs=-1)),
    "XGBoost": pipeline(XGBClassifier(n_estimators=300, learning_rate=0.03, max_depth=2, subsample=0.8,
                                      random_state=SEED, n_jobs=-1, eval_metric="logloss")),
}

resultados = []
for altitude in (False, True):
    for conjunto, colunas in CONJUNTOS.items():
        colunas = (["altitude"] if altitude else []) + colunas
        for algoritmo, modelo in MODELOS.items():
            auc = [cross_val_score(modelo, treino[colunas], y_train, groups=g_train, scoring="roc_auc",
                                   cv=GroupKFold(n_splits=4, shuffle=True, random_state=r)).mean()
                   for r in range(REPETICOES)]
            resultados.append({"altitude": "com" if altitude else "sem", "conjunto": conjunto,
                               "algoritmo": algoritmo, "auc": np.mean(auc), "dp": np.std(auc)})

tabela = pd.DataFrame(resultados)
os.makedirs("outputs", exist_ok=True)
tabela.to_csv(SAIDA, index=False)

for altitude, parte in tabela.groupby("altitude"):
    pivo = parte.pivot(index="conjunto", columns="algoritmo", values="auc").loc[list(CONJUNTOS)]
    print(f"\nAUC na validação cruzada espacial, {altitude} altitude")
    print(pivo.round(3).to_string())
    print("\nGanho sobre o terreno:")
    print((pivo - pivo.loc["terreno"]).round(3).to_string())
print("\nDesvio médio entre as repetições:", round(tabela["dp"].mean(), 4))