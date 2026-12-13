import time
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

PARQUET = Path(__file__).resolve().parents[3] / "data" / "parquet"

CIDADE = "MARINGA"


def main():
    spark = (
        SparkSession.builder.master("local[*]")
        .appName("perlab")
        .config("spark.driver.memory", "6g")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    estabelecimentos = spark.read.parquet(str(PARQUET / "estabelecimentos"))
    empresas = spark.read.parquet(str(PARQUET / "empresas"))
    municipios = spark.read.parquet(str(PARQUET / "municipios.parquet"))

    res = (
        estabelecimentos.join(municipios, estabelecimentos.municipio == municipios.codigo)
        .filter((F.col("situacao_cadastral") == "02") & (F.col("descricao") == CIDADE))
        .join(empresas, "cnpj_basico")
        .withColumn(
            "endereco",
            F.concat_ws(", ", "tipo_logradouro", "logradouro", "numero", "complemento"),
        )
        .select("razao_social", "nome_fantasia", "endereco", "bairro", "cep")
        .orderBy("razao_social")
    )

    initial_time = time.perf_counter()
    res.write.format("noop").mode("overwrite").save()
    total_time = time.perf_counter() - initial_time

    print(f"Linhas: {res.count()}")
    res.show(10, truncate=False)
    print(f"Tempo total: {total_time * 1000:.0f} ms")

    spark.stop()


if __name__ == "__main__":
    main()