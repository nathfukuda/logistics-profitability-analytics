from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "dashboards" / "demo_data"

OUTPUT.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    "postgresql+psycopg2:///vertice_logistics"
)

queries = {
    "entregas": """
        SELECT
            f.*,
            c.nome_empresa,
            c.segmento,
            r.nome_rota,
            v.tipo_veiculo
        FROM dw.fato_entregas f
        JOIN dw.dim_cliente c USING (cliente_id)
        JOIN dw.dim_rota r USING (rota_id)
        JOIN dw.dim_veiculo v USING (veiculo_id)
    """,

    "viagens": """
        SELECT
            f.*,
            v.tipo_veiculo,
            r.nome_rota
        FROM dw.fato_viagens f
        JOIN dw.dim_veiculo v USING (veiculo_id)
        JOIN dw.dim_rota r USING (rota_id)
    """,

    "manutencoes": """
        SELECT
            f.*,
            v.tipo_veiculo,
            v.ano_fabricacao
        FROM dw.fato_manutencoes f
        JOIN dw.dim_veiculo v USING (veiculo_id)
    """
}

expected = {
    "entregas": 30000,
    "viagens": 8000,
    "manutencoes": 1200
}

with engine.connect() as connection:

    for nome, query in queries.items():

        df = pd.read_sql_query(query, connection)

        assert len(df) == expected[nome]

        df["data"] = pd.to_datetime(df["data"])

        arquivo = OUTPUT / f"{nome}.parquet"

        df.to_parquet(
            arquivo,
            index=False,
            compression="snappy"
        )

        print(
            nome,
            "| Registros:", len(df),
            "| Tamanho:", round(
                arquivo.stat().st_size / 1024, 2
            ), "KB"
        )

engine.dispose()

print("\nDados de demonstracao exportados!")
