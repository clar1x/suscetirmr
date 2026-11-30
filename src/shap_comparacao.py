from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import shap
from sklearn.linear_model import LogisticRegression

BASE = "data/processed/base_modelagem_geo.csv"
SAIDA = Path("outputs/comparacao/shap")
VERSOES = {"terreno": "terreno", "terreno_geo": "terreno + geologia",
           "altitude": "terreno + altitude", "altitude_geo": "terreno + altitude + geologia"}
ALGORITMOS = {"Regressão logística": "logistica", "Árvore de decisão": "arvore",
              "Random Forest": "rf", "XGBoost": "xgboost"}
ROTULOS = {"altitude": "Altitude", "declividade": "Declividade", "norte": "Orientação (norte)",
           "leste": "Orientação (leste)", "curvatura": "Curvatura", "twi": "TWI",
           "acum_log": "Fluxo acumulado (log)", "geo_barreiras": "Geologia: Barreiras",
           "geo_gnaisses": "Geologia: gnaisses", "geo_granitoides": "Geologia: granitoides"}

SAIDA.mkdir(parents=True, exist_ok=True)
base = pd.read_csv(BASE)
municipios = base["municipio"]


def valores_shap(pipe, X):
    """SHAP no espaço padronizado em que o modelo foi treinado; a cor do gráfico usa os valores originais."""
    Z = pipe["scaler"].transform(X)
    modelo = pipe["modelo"]
    if isinstance(modelo, LogisticRegression):
        valores = shap.LinearExplainer(modelo, shap.maskers.Independent(Z, max_samples=len(Z)))(Z).values
    else:
        valores = shap.TreeExplainer(modelo)(Z, check_additivity=False).values
    return valores[:, :, 1] if valores.ndim == 3 else valores


importancias = []
for versao, descricao in VERSOES.items():
    arquivo = joblib.load(f"modelos/{versao}.joblib")
    fatores = arquivo["fatores"]
    X = base[fatores]
    for algoritmo, slug in ALGORITMOS.items():
        valores = valores_shap(arquivo["modelos"][algoritmo], X)
        shap.summary_plot(valores, X, feature_names=[ROTULOS[f] for f in fatores], show=False, plot_size=(7, 4.2))
        plt.title(f"{algoritmo}: {descricao}", fontsize=10)
        plt.xlabel("Valor SHAP (efeito no índice)")
        plt.tight_layout()
        plt.savefig(SAIDA / f"{versao}-{slug}.png", dpi=150)
        plt.close()

        absolutos = pd.DataFrame(abs(valores), columns=fatores)
        resumo = pd.DataFrame({"todos": absolutos.mean()})
        for municipio in municipios.unique():
            resumo[municipio] = absolutos[(municipios == municipio).to_numpy()].mean()
        importancias.append(resumo.rename_axis("fator").reset_index().assign(versão=versao, algoritmo=algoritmo))
        print(versao, algoritmo, "ok")

pd.concat(importancias).round(3).to_csv(SAIDA.parent / "shap_importancia.csv", index=False)