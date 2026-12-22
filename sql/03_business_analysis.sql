-- ==========================================
-- 0. VALIDACAO DO RATEIO
-- ==========================================

\echo '===== VALIDACAO DO RATEIO ====='

SELECT COUNT(*) AS viagens_com_divergencia
FROM analytics.vw_viagens v
LEFT JOIN (
    SELECT
        viagem_id,
        SUM(custo_rateado) AS total_rateado
    FROM analytics.vw_entregas
    GROUP BY viagem_id
) e USING (viagem_id)
WHERE v.custo_total IS DISTINCT FROM
      e.total_rateado;


-- ==========================================
-- 1. CLIENTES COM MENOR RENTABILIDADE
-- ==========================================

\echo '===== CLIENTES COM MENOR RENTABILIDADE ====='

SELECT
    cliente_id,
    nome_empresa,
    segmento,
    COUNT(*) AS entregas,
    ROUND(SUM(receita_liquida_estimada), 2)
        AS receita,
    ROUND(SUM(custo_rateado), 2)
        AS custo,
    ROUND(SUM(margem_contribuicao), 2)
        AS margem,
    ROUND(
        SUM(margem_contribuicao)
        / NULLIF(
            SUM(receita_liquida_estimada), 0
        ) * 100,
        2
    ) AS margem_pct

FROM analytics.vw_entregas

GROUP BY
    cliente_id,
    nome_empresa,
    segmento

ORDER BY margem ASC

LIMIT 10;


-- ==========================================
-- 2. ROTAS COM MENOR RENTABILIDADE
-- ==========================================

\echo '===== ROTAS COM MENOR RENTABILIDADE ====='

SELECT
    r.rota_id,
    r.cidade_origem,
    r.cidade_destino,
    COUNT(DISTINCT e.viagem_id) AS viagens,
    COUNT(*) AS entregas,

    ROUND(
        SUM(e.receita_liquida_estimada), 2
    ) AS receita,

    ROUND(
        SUM(e.custo_rateado), 2
    ) AS custo,

    ROUND(
        SUM(e.margem_contribuicao), 2
    ) AS margem,

    ROUND(
        SUM(e.margem_contribuicao)
        / NULLIF(
            SUM(e.receita_liquida_estimada), 0
        ) * 100,
        2
    ) AS margem_pct,

    ROUND(
        AVG(e.otif::numeric)
        FILTER (WHERE e.elegivel_sla = 1)
        * 100,
        2
    ) AS otif_pct

FROM analytics.vw_entregas e

JOIN operacional.rotas r
USING (rota_id)

GROUP BY
    r.rota_id,
    r.cidade_origem,
    r.cidade_destino

ORDER BY margem ASC

LIMIT 10;


-- ==========================================
-- 3. COMPOSICAO DOS CUSTOS
-- ==========================================

\echo '===== COMPOSICAO DOS CUSTOS ====='

SELECT
    categoria_custo,

    ROUND(
        SUM(valor_custo), 2
    ) AS custo_total,

    ROUND(
        SUM(valor_custo)
        / SUM(SUM(valor_custo)) OVER ()
        * 100,
        2
    ) AS participacao_pct

FROM operacional.custos_operacionais

GROUP BY categoria_custo

ORDER BY custo_total DESC;


-- ==========================================
-- 4. CUSTOS DE MANUTENCAO POR VEICULO
-- ==========================================

\echo '===== VEICULOS COM MAIOR MANUTENCAO ====='

WITH manutencao AS (

    SELECT
        veiculo_id,
        COUNT(*) AS manutencoes,
        SUM(valor_manutencao) AS custo_manutencao,
        SUM(horas_indisponibilidade) AS horas_parado
    FROM operacional.manutencoes
    GROUP BY veiculo_id

),

quilometragem AS (

    SELECT
        veiculo_id,
        SUM(distancia_real_km) AS total_km
    FROM operacional.viagens
    GROUP BY veiculo_id

)

SELECT
    v.veiculo_id,
    v.tipo_veiculo,
    v.ano_fabricacao,
    2025 - v.ano_fabricacao AS idade_veiculo,
    m.manutencoes,

    ROUND(m.custo_manutencao, 2)
        AS custo_manutencao,

    ROUND(m.horas_parado, 2)
        AS horas_parado,

    ROUND(
        m.custo_manutencao
        / NULLIF(q.total_km, 0),
        4
    ) AS manutencao_por_km

FROM manutencao m

JOIN operacional.veiculos v
USING (veiculo_id)

LEFT JOIN quilometragem q
USING (veiculo_id)

ORDER BY custo_manutencao DESC

LIMIT 10;


-- ==========================================
-- 5. EVOLUCAO MENSAL DO RESULTADO
-- ==========================================

\echo '===== EVOLUCAO MENSAL ====='

SELECT
    TO_CHAR(data_saida, 'YYYY-MM') AS mes,

    COUNT(*) AS entregas,

    ROUND(
        SUM(receita_liquida_estimada), 2
    ) AS receita,

    ROUND(
        SUM(custo_rateado), 2
    ) AS custo,

    ROUND(
        SUM(margem_contribuicao), 2
    ) AS margem,

    ROUND(
        SUM(margem_contribuicao)
        / NULLIF(
            SUM(receita_liquida_estimada), 0
        ) * 100,
        2
    ) AS margem_pct,

    ROUND(
        AVG(otif::numeric)
        FILTER (WHERE elegivel_sla = 1)
        * 100,
        2
    ) AS otif_pct

FROM analytics.vw_entregas

GROUP BY 1

ORDER BY 1;


-- ==========================================
-- 6. ENTREGAS COM MARGEM NEGATIVA
-- ==========================================

\echo '===== ENTREGAS DEFICITARIAS ====='

SELECT

    COUNT(*) AS total_entregas,

    COUNT(*) FILTER (
        WHERE margem_contribuicao < 0
    ) AS entregas_deficitarias,

    ROUND(
        COUNT(*) FILTER (
            WHERE margem_contribuicao < 0
        )::numeric
        / COUNT(*) * 100,
        2
    ) AS percentual_deficitarias,

    ROUND(
        SUM(margem_contribuicao) FILTER (
            WHERE margem_contribuicao < 0
        ),
        2
    ) AS soma_margens_negativas

FROM analytics.vw_entregas;
