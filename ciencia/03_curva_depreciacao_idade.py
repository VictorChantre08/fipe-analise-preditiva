"""
03_curva_depreciacao_idade.py

[CIENCIA DE DADOS]

Testa se a QUEDA de preco entre fev/2023 e out/2026 e explicada por:
  (a) reversao de um premio de preco artificial ("bolha" da crise de
      semicondutores), ou
  (b) a depreciacao normal por idade simplesmente reaparecendo.

Metodo: calcula a curva de depreciacao por idade (indice de preco,
base=100 na idade mais nova de cada corte) SEPARADAMENTE em cada um dos
tres cortes temporais. Se as tres curvas tiverem o MESMO FORMATO, a
mudanca observada e so de NIVEL (bolha). Se o formato mudar, ha algo mais
estrutural acontecendo.

Entrada:  precos_carros_full.parquet (saida do script 01)
Saida:    curvas_3_cortes.csv (formato normalizado) e
          niveis_3_cortes.csv (preco bruto por idade, para referencia)
"""

import pandas as pd
from pathlib import Path

IN_DIR = Path("./dados_processados")
OUT_DIR = Path("./dados_processados")

CORTES = {
    "2020-01": pd.Timestamp("2020-01-01").date(),
    "2023-02": pd.Timestamp("2023-02-01").date(),
    "2026-10": pd.Timestamp("2026-10-01").date(),
}
IDADE_MAX = 15  # carros muito antigos tem amostra pequena (vies de sobrevivencia)


def carregar_usados() -> pd.DataFrame:
    df = pd.read_parquet(IN_DIR / "precos_carros_full.parquet")
    return df[~df.zero_km].copy()


def curva_e_nivel_por_corte(usados: pd.DataFrame, nome_corte: str, data_corte, ano_corte: int):
    snap = usados[usados.referencia == data_corte].copy()
    snap["idade"] = ano_corte - snap["ano_modelo"]
    snap = snap[(snap.idade >= 0) & (snap.idade <= IDADE_MAX)]

    nivel = snap.groupby("idade")["valor"].median()

    base = snap.loc[snap.groupby("codigo_fipe")["idade"].idxmin()][["codigo_fipe", "valor"]]
    base = base.rename(columns={"valor": "valor_base"})
    snap_idx = snap.merge(base, on="codigo_fipe")
    snap_idx["indice"] = snap_idx.valor / snap_idx.valor_base * 100
    curva = snap_idx.groupby("idade")["indice"].median()

    return curva, nivel


def main():
    usados = carregar_usados()

    curvas, niveis = {}, {}
    for nome, data in CORTES.items():
        ano_corte = int(nome[:4])
        curva, nivel = curva_e_nivel_por_corte(usados, nome, data, ano_corte)
        curvas[nome] = curva
        niveis[nome] = nivel

    df_curvas = pd.DataFrame(curvas)
    df_niveis = pd.DataFrame(niveis)

    df_curvas.to_csv(OUT_DIR / "curvas_3_cortes.csv")
    df_niveis.to_csv(OUT_DIR / "niveis_3_cortes.csv")

    print("Curvas normalizadas (formato, base=100):")
    print(df_curvas.round(1))
    print("\nLIMITACAO: esta e uma comparacao exploratoria de medianas, sem")
    print("controle de composicao de modelos nem regressao formal. Ver")
    print("docs/pipeline-de-dados.md para a ressalva completa.")


if __name__ == "__main__":
    main()
