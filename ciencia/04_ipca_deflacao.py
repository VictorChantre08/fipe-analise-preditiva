"""
04_ipca_deflacao.py

[CIENCIA DE DADOS]

A base FIPE registra preco, nao causa: uma variacao nominal de preco pode
ser so inflacao, nao ganho ou perda real de valor. Este script enriquece a
analise com uma fonte EXTERNA (IPCA/IBGE, variacao mensal), ausente da base
original, para deflacionar a variacao nominal encontrada no script 02.

A tabela IPCA abaixo foi coletada de agregacoes publicas do indice oficial
do IBGE (ver docs/pipeline-de-dados.md para a ressalva sobre a fonte
secundaria usada e o proximo passo de validacao direto no SIDRA/IBGE).

Entrada:  bridge_2020_2023_2026.parquet (saida do script 02)
Saida:    bridge_deflacionado.parquet (mesmas colunas + variacao real)
"""

import pandas as pd
from pathlib import Path

IN_DIR = Path("./dados_processados")
OUT_DIR = Path("./dados_processados")

# IPCA mensal (%), jan/2020 a out/2026. Fonte: IBGE, via agregacao publica.
IPCA_MENSAL = {
    2020: [0.21, 0.25, 0.07, -0.31, -0.38, 0.26, 0.36, 0.24, 0.64, 0.86, 0.89, 1.35],
    2021: [0.25, 0.86, 0.93, 0.31, 0.83, 0.53, 0.96, 0.87, 1.16, 1.25, 0.95, 0.73],
    2022: [0.54, 1.01, 1.62, 1.06, 0.47, 0.67, -0.68, -0.36, -0.29, 0.59, 0.41, 0.62],
    2023: [0.53, 0.84, 0.71, 0.61, 0.23, -0.08, 0.12, 0.23, 0.26, 0.24, 0.28, 0.56],
    2024: [0.42, 0.83, 0.16, 0.38, 0.46, 0.21, 0.38, -0.02, 0.44, 0.56, 0.39, 0.52],
    2025: [0.16, 1.31, 0.56, 0.43, 0.26, 0.24, 0.26, -0.11, 0.48, 0.09, 0.18, 0.33],
    2026: [0.33, 0.70, 0.88, 0.67, 0.58, 0.16, 0.07, -0.32, 0.82, 0.14],  # ate outubro
}


def indice_acumulado() -> dict:
    """Numero-indice acumulado mes a mes, base=1.0 em dez/2019."""
    indice = 1.0
    indices = {(2019, 12): 1.0}
    for ano, meses in IPCA_MENSAL.items():
        for i, taxa in enumerate(meses):
            indice *= (1 + taxa / 100)
            indices[(ano, i + 1)] = indice
    return indices


def fatores_inflacao() -> dict:
    idx = indice_acumulado()
    i_2020, i_2023, i_2026 = idx[(2020, 1)], idx[(2023, 2)], idx[(2026, 10)]
    return {
        "20_23": i_2023 / i_2020,
        "23_26": i_2026 / i_2023,
    }


def deflacionar(ponte: pd.DataFrame, fatores: dict) -> pd.DataFrame:
    ponte = ponte.copy()
    ponte["real_20_23"] = ((1 + ponte.var_20_23 / 100) / fatores["20_23"] - 1) * 100
    ponte["real_23_26"] = ((1 + ponte.var_23_26 / 100) / fatores["23_26"] - 1) * 100
    return ponte


def main():
    ponte = pd.read_parquet(IN_DIR / "bridge_2020_2023_2026.parquet")
    fatores = fatores_inflacao()

    print(f"Inflacao acumulada 2020->2023: {(fatores['20_23']-1)*100:.2f}%")
    print(f"Inflacao acumulada 2023->2026: {(fatores['23_26']-1)*100:.2f}%")

    ponte_real = deflacionar(ponte, fatores)

    print(f"\nMediana REAL 2020->2023: {ponte_real.real_20_23.median():.2f}%")
    print(f"Mediana REAL 2023->2026: {ponte_real.real_23_26.median():.2f}%")
    print(f"% de carros com perda real 2023->2026: {(ponte_real.real_23_26 < 0).mean()*100:.1f}%")

    saida = OUT_DIR / "bridge_deflacionado.parquet"
    ponte_real.to_parquet(saida)
    print(f"\nSalvo: {saida}")


if __name__ == "__main__":
    main()
