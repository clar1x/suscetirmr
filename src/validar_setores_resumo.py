import pandas as pd

CLASSES = ["Muito baixa", "Baixa", "Média", "Alta", "Muito alta"]
ALTAS, BAIXAS = ["Alta", "Muito alta"], ["Muito baixa", "Baixa"]
tabela = pd.read_csv("outputs/validacao_setores.csv", index_col=0)

for versao, t in tabela.groupby("versão"):
    t = t.drop(columns="versão").loc[CLASSES]
    base = 100 * t["Jaboatão (área mapeada)"] / t["Jaboatão (área mapeada)"].sum()
    area, pessoas = t["Setores (área)"], t["Setores (pessoas)"]
    resultado = pd.DataFrame({"Jaboatão não plano (%)": base, "Setores, área (%)": area,
                              "Setores, pessoas (%)": pessoas, "Razão (área)": area / base})
    print(f"\n=== {versao} ===")
    print(resultado.round(2).to_markdown())
    print("Alta + muito alta, razão (área):", round(area[ALTAS].sum() / base[ALTAS].sum(), 2),
          "| razão (pessoas):", round(pessoas[ALTAS].sum() / base[ALTAS].sum(), 2))
    print("Muito baixa + baixa, razão (área):", round(area[BAIXAS].sum() / base[BAIXAS].sum(), 2))