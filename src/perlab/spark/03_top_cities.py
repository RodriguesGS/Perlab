import time
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

PARQUET = Path(__file__).resolve().parents[3] / "data" / "parquet"


def main():
    spark = (
        SparkSession.builder.master("local[*]")
        .appName("perlab")
        .config("spark.driver.memory", "6g")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    initial_time = time.perf_counter()

    estabelecimentos = spark.read.parquet(str(PARQUET / "estabelecimentos"))
    municipios = spark.read.parquet(str(PARQUET / "municipios.parquet"))

    ranking = (
        estabelecimentos.filter(F.col("situacao_cadastral") == "02")
        .groupBy("municipio", "uf")
        .count()
        .orderBy(F.col("count").desc())
        .limit(10)
    )
    res = (
        ranking.join(municipios, ranking.municipio == municipios.codigo)
        .select("descricao", "uf", F.col("count").alias("total_estabelecimentos_ativos"))
        .orderBy(F.col("total_estabelecimentos_ativos").desc())
    )
    res.show()

    total_time = time.perf_counter() - initial_time
    print(f"Tempo total: {total_time * 1000:.0f} ms")

    spark.stop()


if __name__ == "__main__":
    main()