import pandas as pd
import time 
from pathlib import Path

ESTABELECIMENTOS = Path(__file__).resolve().parents[3] / "data" / "parquet" / "estabelecimentos"

SITUACOES = {
  "01": "Nula",
  "02": "Ativa",
  "03": "Suspensa",
  "04": "Inapta",
  "08": "Baixada",
}

def main():
  
  initial_time = time.perf_counter()
  df = pd.read_parquet(ESTABELECIMENTOS, columns=["situacao_cadastral"])
  time_read = time.perf_counter() - initial_time
  
  
  memory_mb = df.memory_usage(deep=True).sum() / 1024**2
  print(f"Memória: {memory_mb:.0f} MB")
  
  initial_time = time.perf_counter()
  
  res = df["situacao_cadastral"].value_counts().reset_index()
  res.columns = ["codigo", "quantidade"]
  res["situacao"] = res["codigo"].map(SITUACOES).fillna("Inválido")
  total = res["quantidade"].sum()
  
  res["percentual"] = (res["quantidade"] * 100 / total).round(2)
  res = res[["situacao", "quantidade", "percentual"]]
  
  calc_time = time.perf_counter() - initial_time
  
  print(res.to_string(index=False))
  print(f"Leitura: {time_read * 1000:.0f} ms")
  print(f"Cálculo: {calc_time * 1000:.0f} ms")


if __name__ == "__main__":
  main()