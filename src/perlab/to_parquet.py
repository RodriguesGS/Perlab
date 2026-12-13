from pathlib import Path
import shutil

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PARQUET_DIR = DATA_DIR / "parquet"

CSV_OPTIONS = {"sep": ";", "encoding": "latin1", "header": None, "dtype": str}

EMPRESAS_COLUMNS = [
    "cnpj_basico", "razao_social", "natureza_juridica", "qualificacao_responsavel",
    "capital_social", "porte", "ente_federativo",
]

ESTABELECIMENTOS_COLUMNS = [
    "cnpj_basico", "cnpj_ordem", "cnpj_dv", "identificador_matriz_filial", "nome_fantasia",
    "situacao_cadastral", "data_situacao_cadastral", "motivo_situacao_cadastral",
    "cidade_exterior", "pais", "data_inicio", "cnae_principal", "cnae_secundario",
    "tipo_logradouro", "logradouro", "numero", "complemento", "bairro", "cep", "uf",
    "municipio", "ddd_1", "telefone_1", "ddd_2", "telefone_2", "ddd_fax", "fax",
    "correio_eletronico", "situacao_especial", "data_situacao_especial",
]

AUXILIARY_TABLES = {
    "municipios": "*.MUNICCSV",
    "cnaes": "*.CNAECSV",
    "naturezas": "*.NATJUCSV",
    "qualificacoes": "*.QUALSCSV",
    "motivos": "*.MOTICSV",
    "paises": "*.PAISCSV",
}


def convert_auxiliary(table, pattern):
    csv_file = next(DATA_DIR.glob(pattern))
    df = pd.read_csv(csv_file, names=["codigo", "descricao"], **CSV_OPTIONS)
    df.to_parquet(PARQUET_DIR / f"{table}.parquet", index=False)
    print(f"{table}: {len(df)} linhas")


def convert_in_chunks(table, pattern, columns, chunk_size, transform):
    out_dir = PARQUET_DIR / table
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)

    part = 0
    total = 0
    for csv_file in sorted(DATA_DIR.glob(pattern)):
        reader = pd.read_csv(csv_file, names=columns, chunksize=chunk_size, **CSV_OPTIONS)
        for chunk in reader:
            chunk = transform(chunk)
            chunk.to_parquet(out_dir / f"part_{part:04d}.parquet", index=False)
            part += 1
            total += len(chunk)
        print(f"{table}: {csv_file.name} convertido")
    print(f"{table}: {total} linhas em {part} arquivos")


def transform_empresas(df):
    ghost = (df["cnpj_basico"] == "08314885") & (df["natureza_juridica"] == "0000")
    df = df[~ghost].copy()
    df["capital_social"] = df["capital_social"].str.replace(",", ".").astype(float)
    return df


def transform_estabelecimentos(df):
    for column in ["data_inicio", "data_situacao_cadastral"]:
        df[column] = pd.to_datetime(df[column], format="%Y%m%d", errors="coerce").dt.date
    return df


def main():
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)

    for table, pattern in AUXILIARY_TABLES.items():
        convert_auxiliary(table, pattern)

    convert_in_chunks("empresas", "*.EMPRECSV", EMPRESAS_COLUMNS, 2_000_000, transform_empresas)
    convert_in_chunks(
        "estabelecimentos", "*.ESTABELE", ESTABELECIMENTOS_COLUMNS, 1_000_000, transform_estabelecimentos
    )


if __name__ == "__main__":
    main()