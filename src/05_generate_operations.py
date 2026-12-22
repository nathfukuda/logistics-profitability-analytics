from pathlib import Path
from datetime import datetime, timedelta

import math
import random
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = ROOT / "data" / "synthetic"
PROCESSED = ROOT / "data" / "processed"

random.seed(43)

N_VIAGENS = 8000
N_ENTREGAS = 30000

# Carregar tabelas existentes

clientes = pd.read_csv(
    SYNTHETIC / "clientes.csv"
).to_dict("records")

veiculos = pd.read_csv(
    SYNTHETIC / "veiculos.csv"
).to_dict("records")

motoristas = pd.read_csv(
    SYNTHETIC / "motoristas.csv"
).to_dict("records")

rotas = pd.read_csv(
    SYNTHETIC / "rotas.csv"
).to_dict("records")

precos = pd.read_csv(
    PROCESSED / "precos_combustiveis.csv"
)

precos_referencia = {
    (row.uf, row.data_referencia): row.preco_medio_litro
    for row in precos.itertuples()
}

# Caracteristicas comerciais simuladas

fator_cliente = {
    c["cliente_id"]: random.uniform(0.85, 1.25)
    for c in clientes
}

rotas_criticas = set(
    random.sample(
        [r["rota_id"] for r in rotas],
        15
    )
)

# Distribuicao sazonal de viagens

dias = pd.date_range(
    "2025-01-01",
    "2025-12-31",
    freq="D"
)

pesos = [
    1.25 if d.month in [10, 11, 12]
    else 0.85 if d.month in [1, 2]
    else 1.0
    for d in dias
]

total_pesos = sum(pesos)

cotas = [
    N_VIAGENS * p / total_pesos
    for p in pesos
]

quantidades = [
    math.floor(cota)
    for cota in cotas
]

restante = N_VIAGENS - sum(quantidades)

ordem = sorted(
    range(len(dias)),
    key=lambda i: cotas[i] - quantidades[i],
    reverse=True
)

for i in ordem[:restante]:
    quantidades[i] += 1

partidas = []

for dia, quantidade in zip(dias, quantidades):

    for j in range(quantidade):

        partida = (
            dia.to_pydatetime()
            + timedelta(
                hours=6 + (j % 5) * 2,
                minutes=random.randint(0, 59)
            )
        )

        partidas.append(partida)

partidas.sort()

# Disponibilidade dos recursos

inicio = datetime(2025, 1, 1)

disponibilidade_veiculos = {
    v["veiculo_id"]: inicio
    for v in veiculos
}

disponibilidade_motoristas = {
    m["motorista_id"]: inicio
    for m in motoristas
}

# Distribuicao exata das entregas

entregas_por_viagem = (
    [4] * 6000 + [3] * 2000
)

random.shuffle(entregas_por_viagem)

viagens = []
entregas = []

entrega_id = 1

# Geracao das operacoes

for viagem_id, saida in enumerate(partidas, start=1):

    veiculos_livres = [
        v for v in veiculos
        if disponibilidade_veiculos[
            v["veiculo_id"]
        ] <= saida
    ]

    motoristas_livres = [
        m for m in motoristas
        if disponibilidade_motoristas[
            m["motorista_id"]
        ] <= saida
    ]

    elegiveis = [
        v for v in veiculos_livres
        if any(
            v["tipo_veiculo"] != "Carreta"
            or m["categoria_cnh"] == "E"
            for m in motoristas_livres
        )
    ]

    if not elegiveis:
        raise RuntimeError(
            f"Sem recursos disponiveis em {saida}"
        )

    veiculo = random.choice(elegiveis)

    motorista = random.choice([
        m for m in motoristas_livres
        if veiculo["tipo_veiculo"] != "Carreta"
        or m["categoria_cnh"] == "E"
    ])

    rota = random.choice(rotas)

    # Distancia e consumo

    distancia = round(
        rota["distancia_prevista_km"]
        * random.uniform(1.0, 1.12),
        2
    )

    ocupacao = random.uniform(0.45, 0.97)

    peso_total = int(
        veiculo["capacidade_kg"] * ocupacao
    )

    consumo_efetivo = (
        veiculo["consumo_referencia_km_l"]
        * random.uniform(0.85, 1.05)
    )

    litros = round(
        distancia / consumo_efetivo,
        2
    )

    # Calculo do periodo de referencia da ANP

    semana = (
        pd.Timestamp(saida)
        .to_period("W-SUN")
        .start_time
        .strftime("%Y-%m-%d")
    )

    preco_diesel = precos_referencia[
        (rota["uf_origem"], semana)
    ]

    # Prazo e risco operacional

    tempo_previsto = rota["tempo_previsto_horas"]

    descanso_estimado = (
        8 if tempo_previsto > 9 else 0
    )

    tempo_planejado = (
        tempo_previsto + descanso_estimado
    )

    risco_atraso = (
        0.28
        if rota["rota_id"] in rotas_criticas
        else 0.10
    )

    atraso = (
        random.uniform(12, 36)
        if random.random() < risco_atraso
        else random.uniform(0, 2)
    )

    chegada = saida + timedelta(
        hours=tempo_planejado + atraso
    )

    prazo = (
        saida
        + timedelta(hours=tempo_planejado + 6)
    ).date()

    # Intervalo estimado entre operacoes

    intervalo = max(12, distancia / 60)

    proxima_disponibilidade = chegada + timedelta(
        hours=intervalo
    )

    disponibilidade_veiculos[
        veiculo["veiculo_id"]
    ] = proxima_disponibilidade

    disponibilidade_motoristas[
        motorista["motorista_id"]
    ] = proxima_disponibilidade

    # Registro da viagem

    viagens.append({
        "viagem_id": viagem_id,
        "veiculo_id": veiculo["veiculo_id"],
        "motorista_id": motorista["motorista_id"],
        "rota_id": rota["rota_id"],
        "data_saida": saida,
        "data_chegada": chegada,
        "distancia_real_km": distancia,
        "litros_consumidos": litros,
        "peso_transportado_kg": peso_total,
        "status_viagem": "CONCLUIDA"
    })

    # Base comercial estimada

    custo_referencia = (
        litros * preco_diesel
        + distancia * 1.10
        + 160
    )

    qtd_entregas = entregas_por_viagem[
        viagem_id - 1
    ]

    pesos_relativos = [
        random.uniform(0.6, 1.4)
        for _ in range(qtd_entregas)
    ]

    soma_pesos = sum(pesos_relativos)

    pesos_entregas = [
        int(peso_total * p / soma_pesos)
        for p in pesos_relativos
    ]

    pesos_entregas[-1] += (
        peso_total - sum(pesos_entregas)
    )

    # Geracao das entregas da viagem

    for peso in pesos_entregas:

        cliente = random.choice(clientes)

        participacao = peso / peso_total

        fator_rota = (
            0.82
            if rota["rota_id"] in rotas_criticas
            else 1.0
        )

        frete = round(
            custo_referencia
            * participacao
            * random.uniform(1.15, 1.45)
            * fator_cliente[cliente["cliente_id"]]
            * fator_rota,
            2
        )

        desconto = round(
            frete * random.uniform(0, 0.08),
            2
        )

        quantidade = max(
            1,
            int(peso / random.uniform(15, 40))
        )

        sorteio = random.random()

        if sorteio < 0.02:

            status = "NAO_ENTREGUE"
            quantidade_entregue = 0
            data_real = None

        elif sorteio < 0.07:

            status = "ENTREGUE_PARCIAL"

            quantidade_entregue = int(
                quantidade * random.uniform(0.5, 0.9)
            )

            data_real = chegada.date()

        else:

            status = "ENTREGUE"
            quantidade_entregue = quantidade
            data_real = chegada.date()

        entregas.append({
            "entrega_id": entrega_id,
            "viagem_id": viagem_id,
            "cliente_id": cliente["cliente_id"],
            "data_pedido": (
                saida -
                timedelta(days=random.randint(1, 5))
            ).date(),
            "data_prevista_entrega": prazo,
            "data_real_entrega": data_real,
            "quantidade_prevista": quantidade,
            "quantidade_entregue": quantidade_entregue,
            "peso_carga_kg": peso,
            "valor_frete": frete,
            "valor_desconto": desconto,
            "status_entrega": status
        })

        entrega_id += 1

# DataFrames finais

df_viagens = pd.DataFrame(viagens)
df_entregas = pd.DataFrame(entregas)

# Validacoes

assert len(df_viagens) == N_VIAGENS
assert len(df_entregas) == N_ENTREGAS

assert df_viagens["viagem_id"].is_unique
assert df_entregas["entrega_id"].is_unique

assert df_entregas["viagem_id"].isin(
    df_viagens["viagem_id"]
).all()

# Verificar capacidade dos veiculos

capacidades = pd.DataFrame(veiculos)[
    ["veiculo_id", "capacidade_kg"]
]

checagem = df_viagens.merge(
    capacidades,
    on="veiculo_id"
)

assert (
    checagem["peso_transportado_kg"]
    <= checagem["capacidade_kg"]
).all()

# Conciliar pesos das entregas e viagens

pesos = df_entregas.groupby(
    "viagem_id"
)["peso_carga_kg"].sum()

assert (
    df_viagens.set_index("viagem_id")[
        "peso_transportado_kg"
    ] == pesos
).all()

# Verificar sobreposicao das viagens

for recurso in ["veiculo_id", "motorista_id"]:

    for _, grupo in df_viagens.groupby(recurso):

        grupo = grupo.sort_values("data_saida")

        chegada_anterior = grupo["data_chegada"].shift()

        assert (
            chegada_anterior.isna()
            | (grupo["data_saida"] >= chegada_anterior)
        ).all()

# Exportacao

df_viagens.to_csv(
    SYNTHETIC / "viagens.csv",
    index=False
)

df_entregas.to_csv(
    SYNTHETIC / "entregas.csv",
    index=False
)

print("\n===== RESULTADO =====")
print("Viagens:", len(df_viagens))
print("Entregas:", len(df_entregas))

faturamento_contratado = (
    df_entregas["valor_frete"]
    - df_entregas["valor_desconto"]
).sum()

print(
    "Valor liquido contratado:",
    round(faturamento_contratado, 2)
)

print("\n===== STATUS DAS ENTREGAS =====")
print(df_entregas["status_entrega"].value_counts())

print("\n===== VIAGENS POR MES =====")
print(
    df_viagens["data_saida"]
    .dt.month.value_counts()
    .sort_index()
)

print("\nValidacoes concluidas com sucesso!")
print("Dados operacionais gerados com sucesso!")
