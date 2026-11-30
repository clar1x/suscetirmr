from pathlib import Path

import pandas as pd

COMP = Path("outputs/comparacao")
SAIDA = Path("docs")
VERSOES = {"terreno": "Terreno", "terreno_geo": "Terreno + geologia",
           "altitude": "Terreno + altitude", "altitude_geo": "Terreno + altitude + geologia"}
ALGORITMOS = ["Regressão logística", "Árvore de decisão", "Random Forest", "XGBoost"]
SLUGS = {"logistica": "Regressão logística", "arvore": "Árvore de decisão",
         "rf": "Random Forest", "xgboost": "XGBoost"}
PARAMETROS = {
    "Regressão logística": ["C"],
    "Árvore de decisão": ["max_depth", "min_samples_leaf"],
    "Random Forest": ["max_depth", "min_samples_leaf", "max_features"],
    "XGBoost": ["n_estimators", "learning_rate", "max_depth", "subsample"],
}
ROTULOS = {"altitude": "Altitude", "declividade": "Declividade", "norte": "Orientação (norte)",
           "leste": "Orientação (leste)", "curvatura": "Curvatura", "twi": "TWI",
           "acum_log": "Fluxo acumulado (log)", "geo_barreiras": "Geologia: Barreiras",
           "geo_gnaisses": "Geologia: gnaisses", "geo_granitoides": "Geologia: granitoides"}
ALTAS, BAIXAS = ["Alta", "Muito alta"], ["Muito baixa", "Baixa"]


def br(valor, casas=3):
    return f"{valor:.{casas}f}".replace(".", ",")


def formatar(valor):
    if pd.isna(valor):
        return "sem limite"
    if isinstance(valor, str):
        return valor.replace(".", ",")
    return f"{valor:g}".replace(".", ",")


def escrever(nome, tabela, alinhamento):
    (SAIDA / nome).write_text(tabela.to_markdown(index=False, colalign=alinhamento) + "\n", encoding="utf-8")
    print(f"{nome}: {len(tabela)} linhas")


def soma(d, coluna, classes):
    return d.loc[d["classe"].isin(classes), coluna].sum()


# Hiperparâmetros escolhidos e AUC de validação
hip = pd.read_csv(COMP / "hiperparametros.csv")
hip["Hiperparâmetros"] = hip.apply(
    lambda l: ", ".join(f"{p}={formatar(l['modelo__' + p])}" for p in PARAMETROS[l["algoritmo"]]), axis=1)
hip["Versão"] = hip["versão"].map(VERSOES)
hip["AUC validação"] = hip["AUC validação"].map(br)
escrever("_tab_hiperparametros.md",
         hip[["Versão", "algoritmo", "AUC validação", "Hiperparâmetros"]].rename(columns={"algoritmo": "Algoritmo"}),
         ("left", "left", "right", "left"))

# Desempenho no teste
met = pd.read_csv(COMP / "metricas_teste.csv")
met = met[met["algoritmo"] != "Baseline"].copy()
met["Versão"] = met["versão"].map(VERSOES)
colunas = {"algoritmo": "Algoritmo", "AUC-ROC": "AUC-ROC", "Precisão (macro)": "Precisão (macro)",
           "Recall (macro)": "Recall (macro)", "F1 (macro)": "F1 (macro)", "Acurácia": "Acurácia",
           "AUC Jaboatão dos Guararapes": "AUC Jaboatão", "AUC Recife": "AUC Recife"}
tabela = met[["Versão", *colunas]].rename(columns=colunas)
for c in list(colunas.values())[1:]:
    tabela[c] = tabela[c].map(br)
escrever("_tab_desempenho.md", tabela, ("left", "left") + ("right",) * 7)

# Ablação dos fatores (validação cruzada espacial, só no treino)
abl = pd.read_csv("outputs/ablacao_geologia.csv")
pivo = abl.pivot(index=["altitude", "conjunto"], columns="algoritmo", values="auc")[ALGORITMOS]
ordem = pd.MultiIndex.from_product([["sem", "com"], ["terreno", "+ geologia", "+ relevo", "+ colúvio", "+ tudo"]],
                                   names=["altitude", "conjunto"])
tabela = pivo.reindex(ordem).apply(lambda c: c.map(br)).reset_index()
tabela["altitude"] = tabela["altitude"].map({"sem": "Sem altitude", "com": "Com altitude"})
tabela["conjunto"] = tabela["conjunto"].replace({"terreno": "Terreno"})
escrever("_tab_ablacao.md", tabela.rename(columns={"altitude": "Altitude", "conjunto": "Fatores"}),
         ("left", "left") + ("right",) * 4)

# Validação externa com os setores de risco de Jaboatão (algoritmos mapeados)
val = pd.read_csv(COMP / "validacao_setores.csv")
val = val[val["algoritmo"] != "arvore"].copy()
val["o1"] = val["versão"].map(list(VERSOES).index)
val["o2"] = val["algoritmo"].map(["logistica", "arvore", "rf", "xgboost"].index)
val = val.sort_values(["o1", "o2"])
tabela = pd.DataFrame({
    "Versão": val["versão"].map(VERSOES),
    "Algoritmo": val["algoritmo"].map(SLUGS),
    "Setores em alta e muito alta (%)": val["setores em alta e muito alta (%)"].map(lambda v: br(v, 1)),
    "Jaboatão não plano em alta e muito alta (%)": val["Jaboatão não plano em alta e muito alta (%)"].map(lambda v: br(v, 1)),
    "Razão (área)": val["razão alta e muito alta (área)"].map(lambda v: br(v, 2)),
    "Razão (pessoas)": val["razão alta e muito alta (pessoas)"].map(lambda v: br(v, 2)),
    "Razão em muito baixa e baixa (área)": val["razão muito baixa e baixa (área)"].map(lambda v: br(v, 2)),
})
escrever("_tab_validacao.md", tabela, ("left", "left") + ("right",) * 5)

# SHAP médio absoluto do XGBoost, em todos os pontos
shap = pd.read_csv(COMP / "shap_importancia.csv")
x = shap[shap["algoritmo"] == "XGBoost"].pivot(index="fator", columns="versão", values="todos")[list(VERSOES)]
x = x.reindex(list(ROTULOS)).rename_axis("fator")
tabela = x.apply(lambda c: c.map(lambda v: "—" if pd.isna(v) else br(v, 3))).reset_index()
tabela["fator"] = tabela["fator"].map(ROTULOS)
tabela.columns = ["Fator", *VERSOES.values()]
escrever("_tab_shap.md", tabela, ("left",) + ("right",) * 4)

# Distribuição dos registros por classe (XGBoost), sem expor contagens nem posições
dist = pd.read_csv(COMP / "distribuicao_classes.csv")
dist = dist[dist["algoritmo"] == "XGBoost"]
blocos, resumo = [], []
for chave, nome in VERSOES.items():
    d = dist[dist["versão"] == chave]
    tabela = pd.DataFrame({"Classe": d["classe"], "Área (%)": d["area"].map(lambda v: br(v, 1)),
                           "Registros, teste (%)": d["presencas_teste"].map(lambda v: br(v, 1)),
                           "Registros, todos (%)": d["presencas_todas"].map(lambda v: br(v, 1))})
    blocos.append(f"**{nome} (XGBoost)**\n\n" + tabela.to_markdown(index=False, colalign=("left", "right", "right", "right")))
    resumo.append({"Versão": nome,
                   "Área em alta e muito alta (%)": br(soma(d, "area", ALTAS), 1),
                   "Registros de teste em alta e muito alta (%)": br(soma(d, "presencas_teste", ALTAS), 1),
                   "Razão": br(soma(d, "presencas_teste", ALTAS) / soma(d, "area", ALTAS), 2),
                   "Registros de teste em muito baixa e baixa (%)": br(soma(d, "presencas_teste", BAIXAS), 1)})
(SAIDA / "_tab_distribuicao.md").write_text("\n\n".join(blocos) + "\n", encoding="utf-8")
escrever("_tab_resumo_distribuicao.md", pd.DataFrame(resumo), ("left",) + ("right",) * 4)
print("\n" + pd.DataFrame(resumo).to_string(index=False))