"""
02_pareamento_temporal.py

[ENGENHARIA DE DADOS]

Constroi a "ponte" entre os tres cortes temporais da base (jan/2020,
fev/2023, out/2026), pareando o MESMO carro (codigo_fipe + ano_modelo) nos
tres pontos no tempo.

Por que parear assim, e nao comparar marca/modelo solto: comparar "a marca X
em 2020" com "a marca X em 2023" misturaria carros diferentes (modelos
descontinuados, lancados, linhas trocadas). Parear pela combinacao exata
garante que estamos acompanhando o mesmo carro especifico envelhecendo.

Entrada:  precos_carros_full.parquet (saida do script 01)
Saida:    bridge_2020_2023_2026.parquet
"""

import pandas as pd
from pathlib import Path

IN_DIR = Path("./dados_processados")
OUT_DIR = Path("./dados_processados")

CORTES = {
    "2020": pd.Timestamp("2020-01-01").date(),
    "2023": pd.Timestamp("2023-02-01").date(),
    "2026": pd.Timestamp("2026-10-01").date(),
}


def carregar_usados() -> pd.DataFrame:
    df = pd.read_parquet(IN_DIR / "precos_carros_full.parquet")
    return df[~df.zero_km].copy()


def construir_ponte(usados: pd.DataFrame) -> pd.DataFrame:
    cortes_df = {}
    for nome, data in CORTES.items():
        snap = usados[usados.referencia == data][["codigo_fipe", "ano_modelo", "valor"]]
        cortes_df[nome] = snap.rename(columns={"valor": f"v{nome}"})

    ponte = cortes_df["2020"].merge(
        cortes_df["2023"], on=["codigo_fipe", "ano_modelo"]
    ).merge(
        cortes_df["2026"], on=["codigo_fipe", "ano_modelo"]
    )

    ponte["var_20_23"] = (ponte.v2023 / ponte.v2020 - 1) * 100
    ponte["var_23_26"] = (ponte.v2026 / ponte.v2023 - 1) * 100
    ponte["var_20_26"] = (ponte.v2026 / ponte.v2020 - 1) * 100

    # anexa marca/modelo/combustivel para permitir quebras por marca depois
    meta = usados.drop_duplicates("codigo_fipe")[
        ["codigo_fipe", "codigo_modelo", "marca", "modelo", "modelo_curto", "combustivel"]
    ]
    ponte = ponte.merge(meta, on="codigo_fipe", how="left")
    return ponte


def main():
    usados = carregar_usados()
    ponte = construir_ponte(usados)

    saida = OUT_DIR / "bridge_2020_2023_2026.parquet"
    ponte.to_parquet(saida)
    print(f"Salvo: {saida} | pares encontrados: {len(ponte)}")
    print(f"Mediana var 2020->2023: {ponte.var_20_23.median():.1f}%")
    print(f"Mediana var 2023->2026: {ponte.var_23_26.median():.1f}%")


if __name__ == "__main__":
    main()
