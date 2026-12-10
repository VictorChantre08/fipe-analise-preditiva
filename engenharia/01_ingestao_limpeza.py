"""
01_ingestao_limpeza.py

[ENGENHARIA DE DADOS]

Le as 8 tabelas parquet brutas da base FIPE/Mobiauto (Kaggle:
fipe-ficha-tecnica-veiculos), filtra para carros, junta precos + modelos +
marcas por chave numerica e trata nulos.

Decisoes de engenharia (ver docs/pipeline-de-dados.md para a justificativa
completa de cada uma):
  - Filtra tipo_veiculo == 'carro' em modelos e precos.
  - Junta por codigo_modelo / codigo_marca (chave numerica), nunca por nome.
  - Remove linhas com ano_modelo nulo (nao imputa).
  - Mantem zero_km como coluna explicita para quem usar os dados possa
    filtrar depois (nao removida aqui).

Entrada:  8 arquivos .parquet brutos (caminho em RAW_DIR)
Saida:    precos_carros_full.parquet
"""

import pandas as pd
from pathlib import Path

RAW_DIR = Path("./dados_brutos")   # ajuste para a pasta com os 8 parquets
OUT_DIR = Path("./dados_processados")
OUT_DIR.mkdir(exist_ok=True)


def carregar_brutos():
    precos = pd.read_parquet(RAW_DIR / "precos.parquet")
    modelos = pd.read_parquet(RAW_DIR / "modelos.parquet")
    marcas = pd.read_parquet(RAW_DIR / "marcas.parquet")
    return precos, modelos, marcas


def filtrar_e_juntar(precos: pd.DataFrame, modelos: pd.DataFrame, marcas: pd.DataFrame) -> pd.DataFrame:
    modelos_carro = modelos[modelos.tipo_veiculo == "carro"].copy()

    df = precos.merge(
        modelos_carro[["codigo_modelo", "codigo_marca", "modelo", "modelo_curto"]],
        on="codigo_modelo",
        how="inner",   # inner: so mantem precos cujo modelo e carro
    )

    df = df.merge(
        marcas[marcas.tipo_veiculo == "carro"][["codigo_marca", "marca"]],
        on="codigo_marca",
        how="left",
    )
    return df


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    antes = len(df)
    df = df.dropna(subset=["ano_modelo"]).copy()
    df["ano_modelo"] = df["ano_modelo"].astype(int)
    depois = len(df)
    print(f"Linhas removidas por ano_modelo nulo: {antes - depois} ({(antes-depois)/antes:.1%})")
    return df


def main():
    precos, modelos, marcas = carregar_brutos()
    df = filtrar_e_juntar(precos, modelos, marcas)
    df = limpar(df)

    saida = OUT_DIR / "precos_carros_full.parquet"
    df.to_parquet(saida)
    print(f"Salvo: {saida} | shape={df.shape}")


if __name__ == "__main__":
    main()
