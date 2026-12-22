
-- ==========================================
-- CENARIOS DE REDUCAO DE COMBUSTIVEL
-- ==========================================

\echo '===== SIMULACAO DE ECONOMIA ====='

WITH financeiro AS (

    SELECT
        SUM(receita_liquida_estimada) AS receita,
        SUM(margem_contribuicao) AS margem

    FROM analytics.vw_entregas

),

combustivel AS (

    SELECT SUM(valor_custo) AS custo_combustivel

    FROM operacional.custos_operacionais

    WHERE categoria_custo = 'COMBUSTIVEL'

),

cenarios AS (

    SELECT *
    FROM (VALUES
        (0.00),
        (0.03),
        (0.05),
        (0.08),
        (0.10)
    ) AS c(reducao)

)

SELECT
    ROUND(reducao * 100, 2)
        AS reducao_pct,

    ROUND(custo_combustivel * reducao, 2)
        AS economia_anual,

    ROUND(
        custo_combustivel * reducao / 12, 2
    ) AS economia_mensal_media,

    ROUND(
        margem + custo_combustivel * reducao,
        2
    ) AS nova_margem,

    ROUND(
        (margem + custo_combustivel * reducao)
        / NULLIF(receita, 0) * 100,
        2
    ) AS nova_margem_pct

FROM financeiro
CROSS JOIN combustivel
CROSS JOIN cenarios

ORDER BY reducao;


-- ==========================================
-- CLIENTES DEFICITARIOS
-- SIMULACAO DE MARGEM ALVO DE 10%
-- ==========================================

\echo '===== SIMULACAO DE RENEGOCIACAO ====='

WITH clientes AS (

    SELECT
        cliente_id,
        nome_empresa,

        SUM(receita_liquida_estimada)
            AS receita,

        SUM(custo_rateado)
            AS custo,

        SUM(margem_contribuicao)
            AS margem

    FROM analytics.vw_entregas

    GROUP BY
        cliente_id,
        nome_empresa

)

SELECT
    nome_empresa,

    ROUND(receita, 2)
        AS receita_atual,

    ROUND(custo, 2)
        AS custo_atual,

    ROUND(margem, 2)
        AS margem_atual,

    ROUND(custo / 0.90, 2)
        AS receita_alvo,

    ROUND(
        custo / 0.90 - receita,
        2
    ) AS incremento_receita,

    ROUND(
        (
            (custo / 0.90)
            / NULLIF(receita, 0)
            - 1
        ) * 100,
        2
    ) AS incremento_receita_pct

FROM clientes

WHERE margem < 0

ORDER BY margem;


-- ==========================================
-- ENTREGAS DEFICITARIAS POR STATUS
-- ==========================================

\echo '===== MARGENS NEGATIVAS POR STATUS ====='

SELECT
    status_entrega,

    COUNT(*) AS entregas,

    COUNT(*) FILTER (
        WHERE margem_contribuicao < 0
    ) AS deficitarias,

    ROUND(
        COUNT(*) FILTER (
            WHERE margem_contribuicao < 0
        )::numeric
        / COUNT(*) * 100,
        2
    ) AS percentual_deficitarias,

    ROUND(
        SUM(margem_contribuicao)
        FILTER (
            WHERE margem_contribuicao < 0
        ),
        2
    ) AS soma_margens_negativas

FROM analytics.vw_entregas

GROUP BY status_entrega

ORDER BY soma_margens_negativas;

