import time
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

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

    res = (
        estabelecimentos.groupBy("situacao_cadastral")
        .count()
        .withColumn(
            "situacao",
            F.when(F.col("situacao_cadastral") == "01", "Nula")
            .when(F.col("situacao_cadastral") == "02", "Ativa")
            .when(F.col("situacao_cadastral") == "03", "Suspensa")
            .when(F.col("situacao_cadastral") == "04", "Inapta")
            .when(F.col("situacao_cadastral") == "08", "Baixada")
            .otherwise("Inválido"),
        )
        .withColumn(
            "percentual",
            F.round(F.col("count") * 100 / F.sum("count").over(Window.partitionBy()), 2),
        )
        .select("situacao", F.col("count").alias("quantidade"), "percentual")
        .orderBy(F.col("quantidade").desc())
    )
    res.show()

    total_time = time.perf_counter() - initial_time
    print(f"Tempo total: {total_time * 1000:.0f} ms")

    spark.stop()


if __name__ == "__main__":
    main()