from pathlib import Path
from itertools import permutations

import math
import random
import pandas as pd
from faker import Faker

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "synthetic"

OUTPUT.mkdir(parents=True, exist_ok=True)

SEED = 42

random.seed(SEED)
Faker.seed(SEED)

fake = Faker("pt_BR")

# Cidades e coordenadas aproximadas

cidades = [
    ("Sao Paulo", "SP", -23.55, -46.63),
    ("Campinas", "SP", -22.90, -47.06),
    ("Sorocaba", "SP", -23.50, -47.45),
    ("Belo Horizonte", "MG", -19.92, -43.94),
    ("Uberlandia", "MG", -18.92, -48.28),
    ("Juiz de Fora", "MG", -21.76, -43.35),
    ("Rio de Janeiro", "RJ", -22.91, -43.17),
    ("Volta Redonda", "RJ", -22.52, -44.10),
    ("Petropolis", "RJ", -22.51, -43.18),
    ("Vitoria", "ES", -20.32, -40.34),
    ("Serra", "ES", -20.13, -40.31),
    ("Vila Velha", "ES", -20.34, -40.29),
    ("Curitiba", "PR", -25.43, -49.27),
    ("Londrina", "PR", -23.31, -51.16),
    ("Maringa", "PR", -23.42, -51.93),
    ("Florianopolis", "SC", -27.60, -48.55),
    ("Joinville", "SC", -26.30, -48.85),
    ("Blumenau", "SC", -26.92, -49.07),
    ("Porto Alegre", "RS", -30.03, -51.23),
    ("Caxias do Sul", "RS", -29.17, -51.18),
    ("Santa Maria", "RS", -29.69, -53.81)
]

# 1. Clientes

segmentos = [
    "Varejo",
    "Industria",
    "E-commerce",
    "Alimentos",
    "Farmaceutico",
    "Autopecas",
    "Distribuicao"
]

clientes = []

for i in range(1, 251):

    cidade, uf, _, _ = random.choice(cidades)
    segmento = random.choice(segmentos)

    clientes.append({
        "cliente_id": i,
        "nome_empresa": f"Cliente Simulado {i:03d}",
        "segmento": segmento,
        "cidade": cidade,
        "uf": uf,
        "data_cadastro": fake.date_between(
            start_date=pd.Timestamp("2018-01-01").date(),
            end_date=pd.Timestamp("2024-12-31").date()
        )
    })

df_clientes = pd.DataFrame(clientes)

# 2. Veiculos

tipos_veiculos = [
    ("VUC", 3000, 7.5),
    ("Toco", 6000, 5.0),
    ("Truck", 14000, 3.8),
    ("Carreta", 28000, 2.5)
]

veiculos = []

for i in range(1, 81):

    tipo, capacidade, consumo = random.choice(
        tipos_veiculos
    )

    veiculos.append({
        "veiculo_id": i,
        "tipo_veiculo": tipo,
        "marca": random.choice([
            "Fabricante A",
            "Fabricante B",
            "Fabricante C",
            "Fabricante D"
        ]),
        "modelo": f"{tipo} Diesel S10",
        "ano_fabricacao": random.randint(2013, 2024),
        "capacidade_kg": capacidade,
        "consumo_referencia_km_l": consumo,
        "status": "ATIVO"
    })

df_veiculos = pd.DataFrame(veiculos)

# 3. Motoristas

motoristas = []

for i in range(1, 101):

    motoristas.append({
        "motorista_id": i,
        "nome": f"Motorista Simulado {i:03d}",
        "data_admissao": fake.date_between(
            start_date=pd.Timestamp("2018-01-01").date(),
            end_date=pd.Timestamp("2024-12-31").date()
        ),
        "categoria_cnh": random.choices(
            ["C", "D", "E"],
            weights=[25, 15, 60]
        )[0],
        "status": "ATIVO"
    })

df_motoristas = pd.DataFrame(motoristas)

# 4. Rotas

def distancia_geografica(origem, destino):

    lat1, lon1 = map(math.radians, origem[2:])
    lat2, lon2 = map(math.radians, destino[2:])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    distancia = (
        6371
        * 2
        * math.asin(min(1, math.sqrt(a)))
    )

    # Fator aproximado de distancia rodoviaria

    return round(distancia * 1.25, 2)

candidatas = []

for origem, destino in permutations(cidades, 2):

    distancia = distancia_geografica(
        origem, destino
    )

    if 30 <= distancia <= 850:
        candidatas.append(
            (origem, destino, distancia)
        )

# Garantir a presenca dos sete estados na origem

selecionadas = []

for uf in ["SP", "RJ", "MG", "ES", "PR", "SC", "RS"]:

    opcoes = [
        rota for rota in candidatas
        if rota[0][1] == uf
    ]

    selecionadas.append(random.choice(opcoes))

restantes = [
    rota for rota in candidatas
    if rota not in selecionadas
]

selecionadas.extend(
    random.sample(restantes, 120 - len(selecionadas))
)

rotas = []

for i, (origem, destino, distancia) in enumerate(
    selecionadas, start=1
):

    rotas.append({
        "rota_id": i,
        "cidade_origem": origem[0],
        "uf_origem": origem[1],
        "cidade_destino": destino[0],
        "uf_destino": destino[1],
        "distancia_prevista_km": distancia,
        "tempo_previsto_horas": round(
            distancia / 60 + 0.75, 2
        )
    })

df_rotas = pd.DataFrame(rotas)

# Validacoes e exportacao

tabelas = {
    "clientes": df_clientes,
    "veiculos": df_veiculos,
    "motoristas": df_motoristas,
    "rotas": df_rotas
}

for nome, df in tabelas.items():

    assert not df.isna().any().any()
    assert df.iloc[:, 0].is_unique

    caminho = OUTPUT / f"{nome}.csv"

    df.to_csv(caminho, index=False)

    print(f"{nome}: {len(df)} registros")
    print(df.head(3).to_string(index=False))
    print("=" * 60)

print("\nDados cadastrais gerados com sucesso!")
