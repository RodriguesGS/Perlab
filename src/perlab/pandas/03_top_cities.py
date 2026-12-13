import time
from pathlib import Path

import pandas as pd

PARQUET = Path(__file__).resolve().parents[3] / "data" / "parquet"


def main():
    # 1. Leitura
    initial_time = time.perf_counter()

    estabelecimentos = pd.read_parquet(
        PARQUET / "estabelecimentos",
        columns=["municipio", "uf"],
        filters=[("situacao_cadastral", "==", "02")],
    )
    municipios = pd.read_parquet(PARQUET / "municipios.parquet")

    time_read = time.perf_counter() - initial_time

    memory_mb = estabelecimentos.memory_usage(deep=True).sum() / 1024**2
    print(f"Memória: {memory_mb:.0f} MB")

    # 2. Cálculo
    initial_time = time.perf_counter()

    ranking = (
        estabelecimentos.groupby(["municipio", "uf"])
        .size()
        .nlargest(10)
        .reset_index(name="total_estabelecimentos_ativos")
    )
    res = ranking.merge(municipios, left_on="municipio", right_on="codigo")
    res = res[["descricao", "uf", "total_estabelecimentos_ativos"]]
    res = res.sort_values("total_estabelecimentos_ativos", ascending=False)

    calc_time = time.perf_counter() - initial_time

    # 3. Resultado
    print(res.to_string(index=False))
    print(f"Leitura: {time_read * 1000:.0f} ms")
    print(f"Cálculo: {calc_time * 1000:.0f} ms")


if __name__ == "__main__":
    main()