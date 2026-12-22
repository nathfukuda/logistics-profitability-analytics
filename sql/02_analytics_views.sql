BEGIN;

CREATE SCHEMA IF NOT EXISTS analytics;

-- ==========================================
-- VIEW 1: ANALISE POR VIAGEM
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_viagens AS

WITH custos AS (

    SELECT
        viagem_id,

        SUM(valor_custo) AS custo_total,

        SUM(valor_custo) FILTER (
            WHERE categoria_custo = 'COMBUSTIVEL'
        ) AS custo_combustivel,

        SUM(valor_custo) FILTER (
            WHERE categoria_custo = 'PEDAGIO'
        ) AS custo_pedagio,

        SUM(valor_custo) FILTER (
            WHERE categoria_custo = 'OPERACAO'
        ) AS custo_operacao

    FROM operacional.custos_operacionais

    GROUP BY viagem_id

)

SELECT
    vi.viagem_id,
    vi.veiculo_id,
    vi.motorista_id,
    vi.rota_id,
    vi.data_saida,
    vi.data_chegada,

    r.cidade_origem,
    r.uf_origem,
    r.cidade_destino,
    r.uf_destino,

    ve.tipo_veiculo,
    ve.capacidade_kg,

    vi.distancia_real_km,
    vi.litros_consumidos,
    vi.peso_transportado_kg,

    c.custo_total,
    c.custo_combustivel,
    c.custo_pedagio,
    c.custo_operacao,

    ROUND(
        c.custo_total /
        NULLIF(vi.distancia_real_km, 0),
        4
    ) AS custo_por_km,

    ROUND(
        vi.distancia_real_km /
        NULLIF(vi.litros_consumidos, 0),
        4
    ) AS consumo_km_l,

    ROUND(
        vi.peso_transportado_kg /
        NULLIF(ve.capacidade_kg, 0) * 100,
        4
    ) AS ocupacao_pct

FROM operacional.viagens vi

JOIN operacional.rotas r
    USING (rota_id)

JOIN operacional.veiculos ve
    USING (veiculo_id)

JOIN custos c
    USING (viagem_id);


-- ==========================================
-- VIEW 2: ANALISE POR ENTREGA
-- ==========================================

CREATE OR REPLACE VIEW analytics.vw_entregas AS

WITH base AS (

    SELECT
        e.entrega_id,
        e.viagem_id,
        e.cliente_id,

        cl.nome_empresa,
        cl.segmento,

        v.rota_id,
        v.veiculo_id,
        v.uf_origem,
        v.uf_destino,

        v.data_saida,

        e.data_prevista_entrega,
        e.data_real_entrega,
        e.status_entrega,

        e.quantidade_prevista,
        e.quantidade_entregue,
        e.peso_carga_kg,

        v.peso_transportado_kg,
        v.custo_total AS custo_viagem,

        e.valor_frete -
        e.valor_desconto
            AS receita_liquida_contratada,

        ROUND(
            (e.valor_frete - e.valor_desconto)
            * e.quantidade_entregue::numeric
            / NULLIF(e.quantidade_prevista, 0),
            2
        ) AS receita_liquida_estimada,

        ROUND(
            v.custo_total
            * e.peso_carga_kg
            / NULLIF(v.peso_transportado_kg, 0),
            2
        ) AS custo_rateado_inicial,

        ROW_NUMBER() OVER (
            PARTITION BY e.viagem_id
            ORDER BY e.entrega_id DESC
        ) AS ordem_rateio,

        CASE
            WHEN e.data_prevista_entrega
                BETWEEN DATE '2025-01-01'
                    AND DATE '2025-12-31'
            THEN 1 ELSE 0
        END AS elegivel_sla,

        CASE
            WHEN e.data_real_entrega IS NOT NULL
                AND e.data_real_entrega
                    <= e.data_prevista_entrega
            THEN 1 ELSE 0
        END AS entrega_no_prazo,

        CASE
            WHEN e.data_real_entrega IS NOT NULL
                AND e.data_real_entrega
                    <= e.data_prevista_entrega
                AND e.quantidade_entregue
                    >= e.quantidade_prevista
            THEN 1 ELSE 0
        END AS otif,

        CASE
            WHEN EXISTS (
                SELECT 1
                FROM operacional.ocorrencias o
                WHERE o.entrega_id = e.entrega_id
                AND o.tipo_ocorrencia =
                    'REENTREGA_NECESSARIA'
            )
            THEN 1 ELSE 0
        END AS necessita_reentrega

    FROM operacional.entregas e

    JOIN operacional.clientes cl
        USING (cliente_id)

    JOIN analytics.vw_viagens v
        USING (viagem_id)

),

rateio AS (

    SELECT
        *,

        CASE
            WHEN ordem_rateio = 1
            THEN custo_rateado_inicial
                 + custo_viagem
                 - SUM(custo_rateado_inicial) OVER (
                     PARTITION BY viagem_id
                 )

            ELSE custo_rateado_inicial

        END AS custo_rateado

    FROM base

)

SELECT
    entrega_id,
    viagem_id,
    cliente_id,
    nome_empresa,
    segmento,
    rota_id,
    veiculo_id,
    uf_origem,
    uf_destino,
    data_saida,
    data_prevista_entrega,
    data_real_entrega,
    status_entrega,
    quantidade_prevista,
    quantidade_entregue,
    peso_carga_kg,
    receita_liquida_contratada,
    receita_liquida_estimada,
    custo_rateado,

    receita_liquida_estimada -
    custo_rateado
        AS margem_contribuicao,

    ROUND(
        (
            receita_liquida_estimada
            - custo_rateado
        )
        / NULLIF(receita_liquida_estimada, 0)
        * 100,
        4
    ) AS margem_pct,

    elegivel_sla,
    entrega_no_prazo,
    otif,
    necessita_reentrega

FROM rateio;

COMMIT;
