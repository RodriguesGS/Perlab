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

    estabelecimentos = spark.read.parquet(str(PARQUET / "estabelecimentos"))

    res = (
        estabelecimentos.filter(
            (F.col("identificador_matriz_filial") == "1")
            & (F.col("data_inicio") >= "2015-01-01")
            & (F.col("data_inicio") < "2026-01-01")
        )
        .groupBy(F.year("data_inicio").alias("ano_abertura"), "uf")
        .count()
        .withColumnRenamed("count", "total_empresas")
        .orderBy("uf", "ano_abertura")
    )

    initial_time = time.perf_counter()
    res.write.format("noop").mode("overwrite").save()
    total_time = time.perf_counter() - initial_time

    print(f"Linhas: {res.count()}")
    res.show(12)
    print(f"Tempo total: {total_time * 1000:.0f} ms")

    spark.stop()


if __name__ == "__main__":
    main()