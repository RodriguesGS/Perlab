import time
from pathlib import Path

import pandas as pd

PARQUET = Path(__file__).resolve().parents[3] / "data" / "parquet"

def main():
  
  initial_time = time.perf_counter()
  
  municipios = pd.read_parquet(PARQUET / "municipios.parquet")
  codigo = municipios.loc[municipios["descricao"] == "CURITIBA", "codigo"].iloc[0]
  
  estabelecimentos = pd.read_parquet(PARQUET / "estabelecimentos", columns=["cnpj_basico", "nome_fantasia", "tipo_logradouro", "logradouro", "numero", "complemento", "bairro", "cep"], filters=[("municipio", "==", codigo), ("situacao_cadastral", "==", "02")])
  
  cnpjs = estabelecimentos["cnpj_basico"].unique().tolist()
  empresas = pd.read_parquet(
      PARQUET / "empresas",
      columns=["cnpj_basico", "razao_social"],
      filters=[("cnpj_basico", "in", cnpjs)],
  )

  time_read = time.perf_counter() - initial_time

  memory_mb = (
      estabelecimentos.memory_usage(deep=True).sum() + empresas.memory_usage(deep=True).sum()
  ) / 1024**2
  print(f"Memória: {memory_mb:.0f} MB")

  initial_time = time.perf_counter()

  t = time.perf_counter()
  res = estabelecimentos.merge(empresas, on="cnpj_basico")
  print(f"  merge: {(time.perf_counter() - t) * 1000:.0f} ms")

  t = time.perf_counter()
  res["endereco"] = (
      res["tipo_logradouro"].fillna("")
      + (", " + res["logradouro"]).fillna("")
      + (", " + res["numero"]).fillna("")
      + (", " + res["complemento"]).fillna("")
  ).str.removeprefix(", ")
  print(f"  endereço: {(time.perf_counter() - t) * 1000:.0f} ms")

  t = time.perf_counter()
  res = res[["razao_social", "nome_fantasia", "endereco", "bairro", "cep"]]
  res = res.sort_values("razao_social")
  print(f"  ordenação: {(time.perf_counter() - t) * 1000:.0f} ms")

  calc_time = time.perf_counter() - initial_time
  
  print(f"Linhas: {len(res)}")
  print(res.head(10).to_string(index=False))
  print(f"Leitura: {time_read * 1000:.0f} ms")
  print(f"Cálculo: {calc_time * 1000:.0f} ms")


if __name__ == "__main__":
    main()