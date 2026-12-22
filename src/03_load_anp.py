from pathlib import Path

import pandas as pd
import psycopg2

ROOT = Path(__file__).resolve().parents[1]

FILE = ROOT / "data" / "processed" / "precos_combustiveis.csv"

if not FILE.exists():
    raise SystemExit("Arquivo tratado nao encontrado.")

df = pd.read_csv(FILE)

print("Registros disponiveis:", len(df))

if df.empty:
    raise SystemExit("Arquivo tratado vazio.")

# Validacao inicial

assert df["preco_id"].is_unique

assert not df.duplicated(
    ["data_referencia", "uf", "tipo_combustivel"]
).any()

assert df["preco_medio_litro"].gt(0).all()
assert not df.isna().any().any()

# Conexao local com PostgreSQL

conn = psycopg2.connect(
    dbname="vertice_logistics",
    port=5432
)

try:
    with conn:
        with conn.cursor() as cursor:

            # Tabela temporaria para o carregamento

            cursor.execute("""
                CREATE TEMP TABLE staging_combustiveis (
                    LIKE operacional.precos_combustiveis
                    INCLUDING ALL
                ) ON COMMIT DROP;
            """)

            # Importacao do CSV

            with FILE.open("r", encoding="utf-8") as file:
                cursor.copy_expert("""
                    COPY staging_combustiveis (
                        preco_id,
                        data_referencia,
                        uf,
                        tipo_combustivel,
                        preco_medio_litro
                    )
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE);
                """, file)

            # Validacao do carregamento temporario

            cursor.execute("""
                SELECT COUNT(*)
                FROM staging_combustiveis;
            """)

            total_staging = cursor.fetchone()[0]

            if total_staging != len(df):
                raise ValueError(
                    "Divergencia na quantidade de registros."
                )

            # Insercao ou atualizacao

            cursor.execute("""
                INSERT INTO operacional.precos_combustiveis (
                    preco_id,
                    data_referencia,
                    uf,
                    tipo_combustivel,
                    preco_medio_litro
                )
                SELECT
                    preco_id,
                    data_referencia,
                    uf,
                    tipo_combustivel,
                    preco_medio_litro
                FROM staging_combustiveis
                ON CONFLICT (
                    data_referencia,
                    uf,
                    tipo_combustivel
                )
                DO UPDATE SET
                    preco_medio_litro =
                    EXCLUDED.preco_medio_litro;
            """)

            print("Registros processados:", cursor.rowcount)

            # Validacao final

            cursor.execute("""
                SELECT COUNT(*)
                FROM operacional.precos_combustiveis;
            """)

            total_final = cursor.fetchone()[0]

    print("Total no PostgreSQL:", total_final)
    print("Carregamento concluido com sucesso!")

finally:
    conn.close()
