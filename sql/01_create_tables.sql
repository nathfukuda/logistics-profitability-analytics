BEGIN;

CREATE SCHEMA IF NOT EXISTS operacional;

SET search_path TO operacional;

-- 1. Clientes

CREATE TABLE clientes (
    cliente_id INTEGER PRIMARY KEY,
    nome_empresa VARCHAR(150) NOT NULL,
    segmento VARCHAR(80) NOT NULL,
    cidade VARCHAR(100) NOT NULL,
    uf CHAR(2) NOT NULL,
    data_cadastro DATE NOT NULL
);

-- 2. Veiculos

CREATE TABLE veiculos (
    veiculo_id INTEGER PRIMARY KEY,
    tipo_veiculo VARCHAR(50) NOT NULL,
    marca VARCHAR(50) NOT NULL,
    modelo VARCHAR(80) NOT NULL,
    ano_fabricacao INTEGER NOT NULL,
    capacidade_kg NUMERIC(12,2) NOT NULL
        CHECK (capacidade_kg > 0),
    consumo_referencia_km_l NUMERIC(6,2) NOT NULL
        CHECK (consumo_referencia_km_l > 0),
    status VARCHAR(30) NOT NULL
);

-- 3. Motoristas

CREATE TABLE motoristas (
    motorista_id INTEGER PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    data_admissao DATE NOT NULL,
    categoria_cnh VARCHAR(5) NOT NULL,
    status VARCHAR(30) NOT NULL
);

-- 4. Rotas

CREATE TABLE rotas (
    rota_id INTEGER PRIMARY KEY,
    cidade_origem VARCHAR(100) NOT NULL,
    uf_origem CHAR(2) NOT NULL,
    cidade_destino VARCHAR(100) NOT NULL,
    uf_destino CHAR(2) NOT NULL,
    distancia_prevista_km NUMERIC(10,2) NOT NULL
        CHECK (distancia_prevista_km > 0),
    tempo_previsto_horas NUMERIC(8,2) NOT NULL
        CHECK (tempo_previsto_horas > 0)
);

-- 5. Viagens

CREATE TABLE viagens (
    viagem_id INTEGER PRIMARY KEY,
    veiculo_id INTEGER NOT NULL
        REFERENCES veiculos(veiculo_id),
    motorista_id INTEGER NOT NULL
        REFERENCES motoristas(motorista_id),
    rota_id INTEGER NOT NULL
        REFERENCES rotas(rota_id),
    data_saida TIMESTAMP NOT NULL,
    data_chegada TIMESTAMP,
    distancia_real_km NUMERIC(10,2)
        CHECK (distancia_real_km >= 0),
    litros_consumidos NUMERIC(10,2)
        CHECK (litros_consumidos >= 0),
    peso_transportado_kg NUMERIC(12,2) NOT NULL
        CHECK (peso_transportado_kg > 0),
    status_viagem VARCHAR(30) NOT NULL,
    CHECK (
        data_chegada IS NULL
        OR data_chegada >= data_saida
    )
);

-- 6. Entregas

CREATE TABLE entregas (
    entrega_id INTEGER PRIMARY KEY,
    viagem_id INTEGER NOT NULL
        REFERENCES viagens(viagem_id),
    cliente_id INTEGER NOT NULL
        REFERENCES clientes(cliente_id),
    data_pedido DATE NOT NULL,
    data_prevista_entrega DATE NOT NULL,
    data_real_entrega DATE,
    quantidade_prevista INTEGER NOT NULL
        CHECK (quantidade_prevista > 0),
    quantidade_entregue INTEGER
        CHECK (quantidade_entregue >= 0),
    peso_carga_kg NUMERIC(12,2) NOT NULL
        CHECK (peso_carga_kg > 0),
    valor_frete NUMERIC(12,2) NOT NULL
        CHECK (valor_frete >= 0),
    valor_desconto NUMERIC(12,2) NOT NULL
        DEFAULT 0 CHECK (valor_desconto >= 0),
    status_entrega VARCHAR(30) NOT NULL,
    CHECK (valor_desconto <= valor_frete),
    CHECK (data_prevista_entrega >= data_pedido),
    CHECK (
        data_real_entrega IS NULL
        OR data_real_entrega >= data_pedido
    )
);

-- 7. Custos operacionais

CREATE TABLE custos_operacionais (
    custo_id INTEGER PRIMARY KEY,
    viagem_id INTEGER NOT NULL
        REFERENCES viagens(viagem_id),
    data_custo DATE NOT NULL,
    categoria_custo VARCHAR(80) NOT NULL,
    valor_custo NUMERIC(12,2) NOT NULL
        CHECK (valor_custo >= 0)
);

-- 8. Ocorrencias

CREATE TABLE ocorrencias (
    ocorrencia_id INTEGER PRIMARY KEY,
    entrega_id INTEGER NOT NULL
        REFERENCES entregas(entrega_id),
    data_ocorrencia DATE NOT NULL,
    tipo_ocorrencia VARCHAR(80) NOT NULL,
    gravidade VARCHAR(30) NOT NULL,
    descricao TEXT
);

-- 9. Manutencoes

CREATE TABLE manutencoes (
    manutencao_id INTEGER PRIMARY KEY,
    veiculo_id INTEGER NOT NULL
        REFERENCES veiculos(veiculo_id),
    data_manutencao DATE NOT NULL,
    tipo_manutencao VARCHAR(80) NOT NULL,
    quilometragem NUMERIC(12,2) NOT NULL
        CHECK (quilometragem >= 0),
    valor_manutencao NUMERIC(12,2) NOT NULL
        CHECK (valor_manutencao >= 0),
    horas_indisponibilidade NUMERIC(8,2) NOT NULL
        CHECK (horas_indisponibilidade >= 0)
);

-- 10. Precos de combustiveis

CREATE TABLE precos_combustiveis (
    preco_id INTEGER PRIMARY KEY,
    data_referencia DATE NOT NULL,
    uf CHAR(2) NOT NULL,
    tipo_combustivel VARCHAR(50) NOT NULL,
    preco_medio_litro NUMERIC(8,3) NOT NULL
        CHECK (preco_medio_litro > 0),
    UNIQUE (
        data_referencia,
        uf,
        tipo_combustivel
    )
);

COMMIT;
