
BEGIN;

CREATE SCHEMA IF NOT EXISTS dw;

-- ==========================================
-- DIMENSAO CALENDARIO
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_calendario AS

SELECT
    dia::date AS data,

    EXTRACT(YEAR FROM dia)::integer AS ano,

    EXTRACT(MONTH FROM dia)::integer AS mes,

    TO_CHAR(dia, 'YYYY-MM') AS ano_mes,

    EXTRACT(QUARTER FROM dia)::integer
        AS trimestre,

    EXTRACT(DAY FROM dia)::integer
        AS dia_mes,

    EXTRACT(ISODOW FROM dia)::integer
        AS dia_semana,

    DATE_TRUNC('week', dia)::date
        AS inicio_semana,

    CASE
        WHEN EXTRACT(ISODOW FROM dia) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS fim_de_semana

FROM GENERATE_SERIES(
    DATE '2024-12-01',
    DATE '2026-01-31',
    INTERVAL '1 day'
) AS calendario(dia);


-- ==========================================
-- DIMENSAO CLIENTE
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_cliente AS

SELECT
    cliente_id,
    nome_empresa,
    segmento,
    cidade,
    uf,
    data_cadastro

FROM operacional.clientes;


-- ==========================================
-- DIMENSAO VEICULO
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_veiculo AS

SELECT
    veiculo_id,
    tipo_veiculo,
    marca,
    modelo,
    ano_fabricacao,

    2025 - ano_fabricacao AS idade_veiculo,

    capacidade_kg,
    consumo_referencia_km_l,
    status

FROM operacional.veiculos;


-- ==========================================
-- DIMENSAO MOTORISTA
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_motorista AS

SELECT
    motorista_id,
    nome,
    data_admissao,
    categoria_cnh,
    status

FROM operacional.motoristas;


-- ==========================================
-- DIMENSAO ROTA
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_rota AS

SELECT
    rota_id,
    cidade_origem,
    uf_origem,
    cidade_destino,
    uf_destino,
    distancia_prevista_km,
    tempo_previsto_horas,

    cidade_origem || ' - ' || cidade_destino
        AS nome_rota

FROM operacional.rotas;


-- ==========================================
-- DIMENSAO ESTADO
-- ==========================================

CREATE OR REPLACE VIEW dw.dim_estado AS

SELECT *

FROM (
    VALUES
        ('SP', 'Sao Paulo', 'Sudeste'),
        ('RJ', 'Rio de Janeiro', 'Sudeste'),
        ('MG', 'Minas Gerais', 'Sudeste'),
        ('ES', 'Espirito Santo', 'Sudeste'),
        ('PR', 'Parana', 'Sul'),
        ('SC', 'Santa Catarina', 'Sul'),
        ('RS', 'Rio Grande do Sul', 'Sul')
) AS estados(uf, estado, regiao);


-- ==========================================
-- FATO ENTREGAS
-- ==========================================

CREATE OR REPLACE VIEW dw.fato_entregas AS

SELECT
    e.entrega_id,
    e.viagem_id,
    e.cliente_id,
    e.veiculo_id,
    e.rota_id,
    v.motorista_id,
    e.uf_origem,

    e.data_saida::date AS data,

    e.data_prevista_entrega,
    e.data_real_entrega,

    e.status_entrega,
    e.quantidade_prevista,
    e.quantidade_entregue,
    e.peso_carga_kg,

    e.receita_liquida_contratada,
    e.receita_liquida_estimada,
    e.custo_rateado,
    e.margem_contribuicao,

    e.elegivel_sla,
    e.entrega_no_prazo,
    e.otif,
    e.necessita_reentrega

FROM analytics.vw_entregas e

JOIN operacional.viagens v
USING (viagem_id);


-- ==========================================
-- FATO VIAGENS
-- ==========================================

CREATE OR REPLACE VIEW dw.fato_viagens AS

SELECT
    viagem_id,
    veiculo_id,
    motorista_id,
    rota_id,
    uf_origem,

    data_saida::date AS data,

    distancia_real_km,
    litros_consumidos,
    peso_transportado_kg,
    capacidade_kg,

    custo_total,
    custo_combustivel,
    custo_pedagio,
    custo_operacao

FROM analytics.vw_viagens;


-- ==========================================
-- FATO MANUTENCOES
-- ==========================================

CREATE OR REPLACE VIEW dw.fato_manutencoes AS

SELECT
    manutencao_id,
    veiculo_id,
    data_manutencao AS data,
    tipo_manutencao,
    quilometragem,
    valor_manutencao,
    horas_indisponibilidade

FROM operacional.manutencoes;


-- ==========================================
-- FATO PRECOS COMBUSTIVEIS
-- ==========================================

CREATE OR REPLACE VIEW
dw.fato_precos_combustiveis AS

SELECT
    preco_id,
    data_referencia AS data,
    uf,
    tipo_combustivel,
    preco_medio_litro

FROM operacional.precos_combustiveis;

COMMIT;

