import time
from datetime import date
from pathlib import Path

import pandas as pd

PARQUET = Path(__file__).resolve().parents[3] / "data" / "parquet"


def main():
    # 1. Leitura
    initial_time = time.perf_counter()

    estabelecimentos = pd.read_parquet(
        PARQUET / "estabelecimentos",
        columns=["data_inicio", "uf"],
        filters=[
            ("identificador_matriz_filial", "==", "1"),
            ("data_inicio", ">=", date(2015, 1, 1)),
            ("data_inicio", "<", date(2026, 1, 1)),
        ],
        dtype_backend="pyarrow",
    )

    time_read = time.perf_counter() - initial_time

    memory_mb = estabelecimentos.memory_usage(deep=True).sum() / 1024**2
    print(f"Memória: {memory_mb:.0f} MB")

    # 2. Cálculo
    initial_time = time.perf_counter()

    estabelecimentos["ano_abertura"] = estabelecimentos["data_inicio"].dt.year
    res = (
        estabelecimentos.groupby(["ano_abertura", "uf"])
        .size()
        .reset_index(name="total_empresas")
        .sort_values(["uf", "ano_abertura"])
    )

    calc_time = time.perf_counter() - initial_time

    # 3. Resultado
    print(f"Linhas: {len(res)}")
    print(res.head(12).to_string(index=False))
    print(f"Leitura: {time_read * 1000:.0f} ms")
    print(f"Cálculo: {calc_time * 1000:.0f} ms")


if __name__ == "__main__":
    main()