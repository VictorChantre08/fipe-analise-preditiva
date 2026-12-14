"""
05_agregacao_dashboard.py

[ANALISE DE DADOS]

Traduz as saidas da engenharia e da ciencia (scripts 01-04) em um pacote de
metricas agregadas, leve o suficiente para embutir num dashboard (~15 KB) e
pronto para ser consumido direto por front-end (sem reprocessar os dados
brutos).

Entrada:  dados_processados/*.parquet (saidas dos scripts anteriores)
Saida:    dashboard_data.json
"""

import json
import pandas as pd
from pathlib import Path

IN_DIR = Path("./dados_processados")
OUT_DIR = Path("./dados_processados")


def montar_kpis(ponte_real: pd.DataFrame, inflacao: dict) -> dict:
    return {
        "variacao_nominal_20_23": round(ponte_real.var_20_23.median(), 1),
        "variacao_nominal_23_26": round(ponte_real.var_23_26.median(), 1),
        "variacao_real_20_23": round(ponte_real.real_20_23.median(), 1),
        "variacao_real_23_26": round(ponte_real.real_23_26.median(), 1),
        "pct_queda_real_23_26": round((ponte_real.real_23_26 < 0).mean() * 100, 0),
        "inflacao_20_23": inflacao["20_23"],
        "inflacao_23_26": inflacao["23_26"],
    }


def montar_rankings(ponte_real: pd.DataFrame, min_n: int = 30) -> dict:
    by_marca = (
        ponte_real.groupby("marca")
        .agg(var_pct=("var_20_23", "mean"), n=("var_20_23", "size"))
        .query("n >= @min_n")
        .sort_values("var_pct", ascending=False)
        .reset_index()
    )
    return {
        "top10_valorizacao": by_marca.head(10).to_dict("records"),
        "bottom10_valorizacao": by_marca.tail(10).to_dict("records"),
    }


def main():
    ponte_real = pd.read_parquet(IN_DIR / "bridge_deflacionado.parquet")
    curvas = pd.read_csv(IN_DIR / "curvas_3_cortes.csv")

    inflacao = {"20_23": 23.1, "23_26": 17.4}  # do script 04

    data = {
        "kpis": montar_kpis(ponte_real, inflacao),
        "curva_idade": curvas.to_dict("records"),
        **montar_rankings(ponte_real),
    }

    saida = OUT_DIR / "dashboard_data.json"
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, default=str)
    print(f"Salvo: {saida}")


if __name__ == "__main__":
    main()
