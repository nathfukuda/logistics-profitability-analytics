# Vértice Logistics
## Relatório Executivo de Inteligência Logística

**Responsável:** Nathalia Costa Fukuda  
**Área:** Data Analytics & Business Intelligence  
**Período analisado:** 2025  
**Natureza:** Estudo de caso com operação simulada

## 1. Resumo executivo

O projeto teve como objetivo investigar a rentabilidade
e a eficiência operacional da Vértice Logistics,
uma transportadora fictícia com atuação nas regiões
Sul e Sudeste do Brasil.

A análise identificou oportunidades relacionadas à
eficiência do consumo de combustível, à qualidade
das entregas, à manutenção da frota e à rentabilidade
dos contratos comerciais.

## 2. Principais indicadores

| Indicador | Resultado |
|---|---:|
| Receita líquida contratada | R$ 17.500.662,51 |
| Receita líquida estimada | R$ 16.895.376,85 |
| Custos operacionais diretos | R$ 13.584.113,04 |
| Margem de contribuição | R$ 3.311.263,81 |
| Margem percentual | 19,60% |
| Viagens | 8.000 |
| Entregas | 30.000 |
| Entregas no prazo | 89,57% |
| OTIF | 85,04% |
| Necessidade de reentrega | 6,89% |
| Entregas deficitárias | 3.311 |

## 3. Principais descobertas

### 3.1. Dependência dos custos de combustível

Os gastos com combustível totalizaram
R$ 7.486.137,44, representando 55,11% dos
custos operacionais diretos.

Essa categoria representa uma área prioritária
para investigação de eficiência operacional.

### 3.2. Entregas deficitárias

Foram identificadas 3.311 entregas com margem
negativa, correspondendo a 11,04% do total.

A soma absoluta das margens negativas foi de
R$ 412.314,22.

Aproximadamente 88,36% desse valor está associado
às entregas parciais ou não realizadas.

![Pareto das margens negativas](figures/pareto_margens_negativas.png)

### 3.3. Rentabilidade dos clientes

Dois clientes apresentaram margem de contribuição
negativa no período analisado.

O Cliente 009 apresentou margem de -2,53%,
enquanto o Cliente 062 apresentou margem de -0,02%.

Recomenda-se revisar as condições comerciais,
a composição dos custos e o nível de serviço
antes de uma eventual renegociação.

### 3.4. Rentabilidade das rotas

A rota Volta Redonda - Campinas apresentou
margem de contribuição de -0,07% e OTIF de 71,05%.

Seu desempenho financeiro e operacional
justifica uma investigação prioritária.

### 3.5. Sazonalidade operacional

Outubro apresentou a maior receita estimada
do período, aproximadamente R$ 1,74 milhão,
mas também o menor OTIF mensal, de 83,13%.

Recomenda-se investigar a capacidade operacional
durante períodos de maior demanda.

A associação observada não comprova causalidade.

![Evolução mensal](figures/evolucao_mensal.png)

### 3.6. Manutenção da frota

As despesas de manutenção totalizaram
R$ 3.091.248,82.

Após deduzir esse valor da margem de contribuição,
o saldo estimado é de R$ 220.014,99, antes dos
demais gastos empresariais.

Esse saldo não deve ser interpretado
como lucro líquido.

## 4. Simulação de impacto financeiro

Foi desenvolvida uma análise de sensibilidade
considerando diferentes percentuais hipotéticos
de redução dos custos de combustível.

| Redução | Economia anual potencial | Margem simulada |
|---:|---:|---:|
| 0% | R$ 0,00 | 19,60% |
| 3% | R$ 224.584,12 | 20,93% |
| 5% | R$ 374.306,87 | 21,81% |
| 8% | R$ 598.891,00 | 23,14% |
| 10% | R$ 748.613,74 | 24,03% |

No cenário de redução de 5%, a economia
estimada é de R$ 374.306,87, mantendo receitas,
volumes e demais custos constantes.

Os cenários são hipotéticos e não incluem
custos de implementação.

## 5. Recomendações estratégicas

### Prioridade 1 - Eficiência de combustível

- Monitorar consumo por tipo de veículo.
- Investigar desvios em relação ao consumo de referência.
- Avaliar oportunidades de redução de deslocamentos.
- Mensurar economia efetiva após ações-piloto.

Responsável sugerido: Gestão de Frota.

### Prioridade 2 - Qualidade das entregas

- Investigar as causas das entregas não realizadas.
- Monitorar entregas parciais e necessidade de reentrega.
- Acompanhar o OTIF por rota e período.
- Avaliar a capacidade operacional nos meses de pico.

Responsável sugerido: Gestão de Logística.

### Prioridade 3 - Rentabilidade comercial

- Revisar contratos com margem negativa.
- Avaliar políticas de preço e desconto.
- Considerar custos reais e nível de serviço.
- Simular alternativas antes da renegociação.

Responsáveis sugeridos: Comercial e Financeiro.

### Prioridade 4 - Manutenção da frota

- Monitorar custo de manutenção por quilômetro.
- Comparar veículos de categorias equivalentes.
- Avaliar frequência, custo e indisponibilidade.
- Investigar alternativas de manutenção preventiva.

Responsável sugerido: Gestão de Frota.

## 6. Plano de ação proposto

| Prazo | Ação | Indicador de acompanhamento |
|---|---|---|
| 30 dias | Diagnosticar o consumo da frota | km/l e custo/km |
| 30 dias | Investigar entregas deficitárias | Margem por entrega |
| 60 dias | Testar melhorias nas rotas críticas | OTIF |
| 60 dias | Revisar contratos deficitários | Margem por cliente |
| 90 dias | Avaliar resultados dos projetos-piloto | Economia e nível de serviço |

Os prazos e ações são propostas para o cenário fictício.

## 7. Conclusão

A análise demonstrou como a integração entre dados
financeiros e operacionais pode apoiar decisões
estratégicas em uma operação logística.

As principais oportunidades identificadas estão
relacionadas ao controle dos custos de combustível,
à qualidade das entregas, à revisão da rentabilidade
e ao acompanhamento da manutenção da frota.

## 8. Premissas e limitações

- A Vértice Logistics é uma empresa fictícia.
- Os dados operacionais são sintéticos.
- Os preços de combustíveis possuem origem na ANP.
- Os preços consolidados representam médias calculadas
  a partir das observações públicas disponíveis.
- A receita estimada segue uma premissa simplificada
  baseada na quantidade entregue.
- Os indicadores financeiros consideram viagens
  iniciadas em 2025.
- Os indicadores de prazo consideram entregas
  elegíveis com vencimento em 2025.
- Os cenários financeiros não representam economias
  efetivamente realizadas.
- A margem de contribuição não representa lucro líquido.
- Os padrões podem refletir as regras da geração sintética.

---

**Desenvolvido por Nathalia Costa Fukuda**

Business Analytics | Data Analytics | Business Intelligence
