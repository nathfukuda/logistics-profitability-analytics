from pathlib import Path
from datetime import timedelta

import random
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = ROOT / "data" / "synthetic"
PROCESSED = ROOT / "data" / "processed"

random.seed(44)

# Carregar os dados existentes

viagens = pd.read_csv(SYNTHETIC / "viagens.csv")
entregas = pd.read_csv(SYNTHETIC / "entregas.csv")
veiculos = pd.read_csv(SYNTHETIC / "veiculos.csv")
rotas = pd.read_csv(SYNTHETIC / "rotas.csv")

precos = pd.read_csv(
    PROCESSED / "precos_combustiveis.csv"
)

viagens["data_saida"] = pd.to_datetime(
    viagens["data_saida"], format="mixed"
)

viagens["data_chegada"] = pd.to_datetime(
    viagens["data_chegada"], format="mixed"
)

entregas["data_prevista_entrega"] = pd.to_datetime(
    entregas["data_prevista_entrega"]
)

entregas["data_real_entrega"] = pd.to_datetime(
    entregas["data_real_entrega"]
)

# 1. Custos operacionais

referencia_precos = {
    (r.uf, r.data_referencia): r.preco_medio_litro
    for r in precos.itertuples()
}

referencia_rotas = (
    rotas.set_index("rota_id")
    .to_dict("index")
)

custos = []
custo_id = 1

for viagem in viagens.itertuples():

    rota = referencia_rotas[viagem.rota_id]

    semana = (
        viagem.data_saida
        .to_period("W-SUN")
        .start_time
        .strftime("%Y-%m-%d")
    )

    preco_diesel = referencia_precos[
        (rota["uf_origem"], semana)
    ]

    custo_combustivel = round(
        viagem.litros_consumidos * preco_diesel,
        2
    )

    custo_pedagio = round(
        viagem.distancia_real_km
        * random.uniform(0.22, 0.42),
        2
    )

    custo_operacao = round(
        viagem.distancia_real_km
        * random.uniform(0.65, 0.90)
        + 160,
        2
    )

    categorias = [
        ("COMBUSTIVEL", custo_combustivel),
        ("PEDAGIO", custo_pedagio),
        ("OPERACAO", custo_operacao)
    ]

    for categoria, valor in categorias:

        custos.append({
            "custo_id": custo_id,
            "viagem_id": viagem.viagem_id,
            "data_custo": viagem.data_saida.date(),
            "categoria_custo": categoria,
            "valor_custo": valor
        })

        custo_id += 1

df_custos = pd.DataFrame(custos)

# 2. Ocorrencias logisticas

chegadas = viagens.set_index(
    "viagem_id"
)["data_chegada"].to_dict()

ocorrencias = []

def adicionar_ocorrencia(
    entrega_id,
    data,
    tipo,
    gravidade,
    descricao
):

    ocorrencias.append({
        "ocorrencia_id": len(ocorrencias) + 1,
        "entrega_id": entrega_id,
        "data_ocorrencia": data,
        "tipo_ocorrencia": tipo,
        "gravidade": gravidade,
        "descricao": descricao
    })

for entrega in entregas.itertuples():

    data_ocorrencia = chegadas[
        entrega.viagem_id
    ].date()

    # Entrega realizada com atraso

    if (
        pd.notna(entrega.data_real_entrega)
        and entrega.data_real_entrega
        > entrega.data_prevista_entrega
    ):

        dias_atraso = (
            entrega.data_real_entrega
            - entrega.data_prevista_entrega
        ).days

        adicionar_ocorrencia(
            entrega.entrega_id,
            data_ocorrencia,
            "ATRASO",
            "ALTA" if dias_atraso >= 2 else "MEDIA",
            f"Entrega com {dias_atraso} dia(s) de atraso."
        )

    # Entrega parcial

    if entrega.status_entrega == "ENTREGUE_PARCIAL":

        adicionar_ocorrencia(
            entrega.entrega_id,
            data_ocorrencia,
            "ENTREGA_PARCIAL",
            "MEDIA",
            "Quantidade entregue inferior a prevista."
        )

        adicionar_ocorrencia(
            entrega.entrega_id,
            data_ocorrencia,
            "REENTREGA_NECESSARIA",
            "MEDIA",
            "Nova tentativa necessaria para o saldo."
        )

    # Entrega nao realizada

    if entrega.status_entrega == "NAO_ENTREGUE":

        adicionar_ocorrencia(
            entrega.entrega_id,
            data_ocorrencia,
            "FALHA_ENTREGA",
            "ALTA",
            "Pedido nao entregue ao destinatario."
        )

        adicionar_ocorrencia(
            entrega.entrega_id,
            data_ocorrencia,
            "REENTREGA_NECESSARIA",
            "ALTA",
            "Nova tentativa de entrega necessaria."
        )

df_ocorrencias = pd.DataFrame(ocorrencias)

# 3. Manutencoes

manutencoes = []

datas_ano = pd.date_range(
    "2025-01-01",
    "2025-12-31",
    freq="D"
)

for veiculo in veiculos.itertuples():

    historico = viagens[
        viagens["veiculo_id"] == veiculo.veiculo_id
    ].copy()

    dias_ocupados = set()

    for viagem in historico.itertuples():

        dias_ocupados.update(
            pd.date_range(
                viagem.data_saida.normalize(),
                viagem.data_chegada.normalize(),
                freq="D"
            )
        )

    dias_livres = [
        dia for dia in datas_ano
        if dia not in dias_ocupados
    ]

    if len(dias_livres) < 15:
        raise ValueError(
            "Dias insuficientes para manutencao."
        )

    datas_manutencao = sorted(
        random.sample(dias_livres, 15)
    )

    idade = 2025 - veiculo.ano_fabricacao

    km_inicial = (
        idade * random.uniform(25000, 45000)
    )

    for data in datas_manutencao:

        km_acumulado = historico.loc[
            historico["data_chegada"] < data,
            "distancia_real_km"
        ].sum()

        tipo = random.choices(
            ["PREVENTIVA", "CORRETIVA"],
            weights=[75, 25]
        )[0]

        if tipo == "PREVENTIVA":

            valor_base = random.uniform(200, 1500)
            horas = random.uniform(1, 5)

        else:

            valor_base = random.uniform(900, 6000)
            horas = random.uniform(4, 20)

        fator_idade = 1 + idade * 0.04

        fator_porte = {
            "VUC": 1.0,
            "Toco": 1.2,
            "Truck": 1.5,
            "Carreta": 1.8
        }[veiculo.tipo_veiculo]

        manutencoes.append({
            "manutencao_id": len(manutencoes) + 1,
            "veiculo_id": veiculo.veiculo_id,
            "data_manutencao": data.date(),
            "tipo_manutencao": tipo,
            "quilometragem": round(
                km_inicial + km_acumulado, 2
            ),
            "valor_manutencao": round(
                valor_base * fator_idade * fator_porte,
                2
            ),
            "horas_indisponibilidade": round(horas, 2)
        })

df_manutencoes = pd.DataFrame(manutencoes)

# 4. Validacoes

assert len(df_custos) == len(viagens) * 3
assert len(df_manutencoes) == len(veiculos) * 15

assert df_custos["custo_id"].is_unique

assert df_ocorrencias["ocorrencia_id"].is_unique

assert df_manutencoes["manutencao_id"].is_unique

assert df_custos["viagem_id"].isin(
    viagens["viagem_id"]
).all()

assert df_ocorrencias["entrega_id"].isin(
    entregas["entrega_id"]
).all()

assert df_manutencoes["veiculo_id"].isin(
    veiculos["veiculo_id"]
).all()

assert df_custos["valor_custo"].ge(0).all()

assert df_manutencoes["valor_manutencao"].ge(0).all()

# 5. Exportacao

tabelas = {
    "custos_operacionais": df_custos,
    "ocorrencias": df_ocorrencias,
    "manutencoes": df_manutencoes
}

for nome, df in tabelas.items():

    df.to_csv(
        SYNTHETIC / f"{nome}.csv",
        index=False
    )

    print(nome, ":", len(df), "registros")

print("\n===== CUSTOS POR CATEGORIA =====")

print(
    df_custos.groupby("categoria_custo")
    ["valor_custo"].sum().round(2)
)

print("\n===== TIPOS DE OCORRENCIA =====")

print(
    df_ocorrencias["tipo_ocorrencia"]
    .value_counts()
)

print("\n===== CUSTOS DE MANUTENCAO =====")

print(
    df_manutencoes.groupby("tipo_manutencao")
    ["valor_manutencao"].sum().round(2)
)

print("\nValidacoes concluidas com sucesso!")
print("Dados gerados com sucesso!")
