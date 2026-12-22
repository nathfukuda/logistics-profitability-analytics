from pathlib import Path
import csv

import psycopg2
from psycopg2 import sql

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = ROOT / "data" / "synthetic"

# Ordem de carregamento

TABLES = [
    ("clientes", "cliente_id"),
    ("veiculos", "veiculo_id"),
    ("motoristas", "motorista_id"),
    ("rotas", "rota_id"),
    ("viagens", "viagem_id"),
    ("entregas", "entrega_id"),
    ("custos_operacionais", "custo_id"),
    ("ocorrencias", "ocorrencia_id"),
    ("manutencoes", "manutencao_id")
]

def qualified(schema, table):

    return sql.Identifier(schema, table)


def validate_zero(cursor, nome, query):

    cursor.execute(query)

    total = cursor.fetchone()[0]

    if total != 0:
        raise ValueError(
            f"{nome}: {total} inconsistencias."
        )

    print(f"[OK] {nome}")


conn = psycopg2.connect(
    dbname="vertice_logistics",
    port=5432
)

try:

    with conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE SCHEMA IF NOT EXISTS staging;
            """)

            print("\n===== CARREGAMENTO STAGING =====")

            for tabela, pk in TABLES:

                arquivo = SYNTHETIC / f"{tabela}.csv"

                if not arquivo.exists():
                    raise FileNotFoundError(arquivo)

                origem = qualified(
                    "operacional", tabela
                )

                destino = qualified(
                    "staging", tabela
                )

                # Criacao da tabela intermediaria

                cursor.execute(
                    sql.SQL("""
                        CREATE TABLE IF NOT EXISTS {}
                        AS SELECT * FROM {}
                        WITH NO DATA;
                    """).format(destino, origem)
                )

                # Limpeza apenas da camada staging

                cursor.execute(
                    sql.SQL("TRUNCATE TABLE {};")
                    .format(destino)
                )

                # Conferencia dos cabecalhos

                with arquivo.open(
                    "r", encoding="utf-8", newline=""
                ) as file:

                    reader = csv.reader(file)

                    colunas = next(reader)

                    quantidade = sum(
                        1 for _ in reader
                    )

                cursor.execute("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'operacional'
                    AND table_name = %s
                    ORDER BY ordinal_position;
                """, (tabela,))

                colunas_banco = [
                    row[0] for row in cursor.fetchall()
                ]

                if colunas != colunas_banco:
                    raise ValueError(
                        f"Colunas incompativeis: {tabela}"
                    )

                # Importacao do CSV

                colunas_sql = sql.SQL(", ").join(
                    map(sql.Identifier, colunas)
                )

                comando = sql.SQL("""
                    COPY {} ({})
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE);
                """).format(destino, colunas_sql)

                with arquivo.open(
                    "r", encoding="utf-8"
                ) as file:

                    cursor.copy_expert(
                        comando.as_string(conn),
                        file
                    )

                # Validacao de quantidade

                cursor.execute(
                    sql.SQL("SELECT COUNT(*) FROM {};")
                    .format(destino)
                )

                total = cursor.fetchone()[0]

                if total != quantidade:
                    raise ValueError(
                        f"Divergencia em {tabela}"
                    )

                print(
                    f"{tabela}: {total} registros"
                )

            print("\n===== TESTES DE QUALIDADE =====")

            # Validar chaves primarias

            for tabela, pk in TABLES:

                destino = qualified(
                    "staging", tabela
                )

                validate_zero(
                    cursor,
                    f"{tabela}: IDs duplicados",
                    sql.SQL("""
                        SELECT COUNT(*) FROM (
                            SELECT {}
                            FROM {}
                            GROUP BY {}
                            HAVING COUNT(*) > 1
                        ) AS duplicados;
                    """).format(
                        sql.Identifier(pk),
                        destino,
                        sql.Identifier(pk)
                    )
                )

                validate_zero(
                    cursor,
                    f"{tabela}: IDs nulos",
                    sql.SQL("""
                        SELECT COUNT(*)
                        FROM {}
                        WHERE {} IS NULL;
                    """).format(
                        destino,
                        sql.Identifier(pk)
                    )
                )

            # Integridade referencial

            relacionamentos = [
                ("viagens", "veiculo_id", "veiculos"),
                ("viagens", "motorista_id", "motoristas"),
                ("viagens", "rota_id", "rotas"),
                ("entregas", "cliente_id", "clientes"),
                ("entregas", "viagem_id", "viagens"),
                ("custos_operacionais", "viagem_id", "viagens"),
                ("ocorrencias", "entrega_id", "entregas"),
                ("manutencoes", "veiculo_id", "veiculos")
            ]

            for filha, chave, pai in relacionamentos:

                validate_zero(
                    cursor,
                    f"{filha} -> {pai}",
                    sql.SQL("""
                        SELECT COUNT(*)
                        FROM {} f
                        LEFT JOIN {} p
                        ON f.{} = p.{}
                        WHERE p.{} IS NULL;
                    """).format(
                        qualified("staging", filha),
                        qualified("staging", pai),
                        sql.Identifier(chave),
                        sql.Identifier(chave),
                        sql.Identifier(chave)
                    )
                )

            # Capacidade da frota

            validate_zero(
                cursor,
                "Capacidade dos veiculos",
                """
                SELECT COUNT(*)
                FROM staging.viagens vi
                JOIN staging.veiculos ve
                USING (veiculo_id)
                WHERE vi.peso_transportado_kg
                      > ve.capacidade_kg;
                """
            )

            # Conciliacao de pesos

            validate_zero(
                cursor,
                "Peso das entregas e viagens",
                """
                SELECT COUNT(*)
                FROM staging.viagens vi
                LEFT JOIN (
                    SELECT
                        viagem_id,
                        SUM(peso_carga_kg) AS peso
                    FROM staging.entregas
                    GROUP BY viagem_id
                ) e USING (viagem_id)
                WHERE e.peso IS DISTINCT FROM
                      vi.peso_transportado_kg;
                """
            )

            # Quantidades de entrega

            validate_zero(
                cursor,
                "Quantidade entregue",
                """
                SELECT COUNT(*)
                FROM staging.entregas
                WHERE quantidade_entregue IS NULL
                   OR quantidade_entregue < 0
                   OR quantidade_entregue
                      > quantidade_prevista;
                """
            )

            # Custos por viagem

            validate_zero(
                cursor,
                "Tres categorias de custo por viagem",
                """
                SELECT COUNT(*)
                FROM staging.viagens vi
                LEFT JOIN (
                    SELECT
                        viagem_id,
                        COUNT(*) AS total,
                        COUNT(DISTINCT categoria_custo)
                            AS categorias
                    FROM staging.custos_operacionais
                    GROUP BY viagem_id
                ) c USING (viagem_id)
                WHERE c.total IS DISTINCT FROM 3::bigint
                   OR c.categorias
                      IS DISTINCT FROM 3::bigint;
                """
            )

            # Conciliacao com precos reais da ANP

            validate_zero(
                cursor,
                "Conciliacao dos custos de combustivel",
                """
                SELECT COUNT(*)
                FROM staging.viagens v
                JOIN staging.rotas r USING (rota_id)
                LEFT JOIN operacional.precos_combustiveis p
                    ON p.uf = r.uf_origem
                    AND p.data_referencia =
                        DATE_TRUNC(
                            'week', v.data_saida
                        )::date
                    AND p.tipo_combustivel = 'DIESEL S10'
                LEFT JOIN staging.custos_operacionais c
                    ON c.viagem_id = v.viagem_id
                    AND c.categoria_custo = 'COMBUSTIVEL'
                WHERE p.preco_id IS NULL
                   OR c.custo_id IS NULL
                   OR ABS(
                       c.valor_custo -
                       ROUND(
                           v.litros_consumidos
                           * p.preco_medio_litro, 2
                       )
                   ) > 0.01;
                """
            )

            print("\n===== CARGA OPERACIONAL =====")

            for tabela, pk in TABLES:

                origem = qualified(
                    "staging", tabela
                )

                destino = qualified(
                    "operacional", tabela
                )

                cursor.execute(
                    sql.SQL("""
                        INSERT INTO {}
                        SELECT * FROM {}
                        ON CONFLICT ({}) DO NOTHING;
                    """).format(
                        destino,
                        origem,
                        sql.Identifier(pk)
                    )
                )

                print(
                    f"{tabela}: "
                    f"{cursor.rowcount} novos registros"
                )

                # Verificar se os dados sao identicos

                for a, b in [
                    (origem, destino),
                    (destino, origem)
                ]:

                    validate_zero(
                        cursor,
                        f"{tabela}: conciliacao da carga",
                        sql.SQL("""
                            SELECT COUNT(*) FROM (
                                SELECT * FROM {}
                                EXCEPT
                                SELECT * FROM {}
                            ) AS divergencias;
                        """).format(a, b)
                    )

    print("\nCarga concluida com sucesso!")

finally:

    conn.close()
