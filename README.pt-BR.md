# Logistics Profitability & Operational Analytics

## Demonstração interativa

[Acesse o dashboard interativo](https://vertice-logistics-analytics.streamlit.app)

A demonstração pública utiliza dados analíticos previamente processados e não depende de uma conexão com o banco de dados local.

**Projeto de Business Analytics para análise de rentabilidade,
eficiência operacional e apoio à tomada de decisão.**

Desenvolvido por Nathalia Costa Fukuda.

[English version](README.md)

## Contexto empresarial

A Vértice Logistics é uma transportadora fictícia
que atua nas regiões Sul e Sudeste do Brasil.

O projeto busca investigar a estrutura de custos,
a rentabilidade das operações e os indicadores
de desempenho logístico.

## Objetivo

Transformar dados operacionais e financeiros
em informações estratégicas para apoiar decisões
de gestão.

## Principais indicadores

| Indicador | Resultado |
|---|---:|
| Receita líquida estimada | R$ 16.895.376,85 |
| Custos operacionais diretos | R$ 13.584.113,04 |
| Margem de contribuição | R$ 3.311.263,81 |
| Margem percentual | 19,60% |
| Viagens | 8.000 |
| Entregas | 30.000 |
| OTIF | 85,04% |
| Entregas deficitárias | 11,04% |

## Fontes de dados

- 813.731 observações brutas de combustíveis da ANP.
- 371 registros consolidados de preços semanais.
- 70.419 registros operacionais sintéticos.

[Fonte oficial da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)

## Arquitetura

A solução inclui geração e coleta de dados,
pipeline ETL, camada staging, banco operacional,
views analíticas, modelagem dimensional
e dashboard interativo.

## Tecnologias utilizadas

Python, Pandas, NumPy, PostgreSQL, SQL,
Faker, SQLAlchemy, Jupyter, Matplotlib,
Seaborn, Streamlit, Plotly, Pytest e Git.

## Principais descobertas

- O combustível representa 55,11% dos custos diretos.
- 3.311 entregas possuem margem de contribuição negativa.
- Dois clientes apresentam margem negativa.
- Algumas rotas apresentam baixa rentabilidade
  e nível de serviço inferior à média.
- A manutenção da frota representa uma despesa relevante.
- Entregas parciais ou não realizadas concentram
  aproximadamente 88,36% das margens negativas.

## Análise exploratória

![Pareto](reports/figures/pareto_margens_negativas.png)

![Evolução mensal](reports/figures/evolucao_mensal.png)

![Curva ABC](reports/figures/curva_abc_clientes.png)

## Simulação de impacto financeiro

Uma redução hipotética de 5% nos custos de combustível
representaria uma economia anual estimada
de R$ 374.306,87.

A margem de contribuição passaria de 19,60%
para 21,81%, mantendo as demais variáveis constantes.

## Recomendações

- Investigar a eficiência do consumo de combustível.
- Revisar contratos e rotas pouco rentáveis.
- Investigar falhas operacionais nas entregas.
- Monitorar os custos de manutenção da frota.
- Avaliar oportunidades de melhoria por meio de projetos-piloto.

## Dashboard

A aplicação possui cinco páginas interativas:

- Visão executiva.
- Clientes.
- Rotas.
- Frota.
- Simulações.

## Qualidade e testes

O projeto inclui validações de integridade,
relacionamentos e regras de negócio.

Nove testes automatizados foram aprovados
na execução local com Pytest.

## Como executar

Consulte o [guia de reprodução](docs/setup.md).

## Documentação

- [Relatório executivo](reports/executive_summary.md)
- [Requisitos de negócio](docs/business_requirements.md)
- [Modelo de dados](docs/data_model.md)
- [Diagrama de relacionamentos](docs/entity_relationship.md)
- [Notebook de análise exploratória](notebooks/01_exploratory_analysis.ipynb)

## Limitações

A empresa e seus dados operacionais são fictícios.

Os preços de combustível são derivados de dados
públicos da ANP.

Os resultados financeiros e cenários representam
estimativas de uma operação simulada.

A margem de contribuição não representa lucro líquido,
e correlações não comprovam causalidade.


## Visualização do Dashboard

### Visão executiva

![Visão executiva](reports/figures/dashboard_overview.png)

### Análise de rotas

![Análise de rotas](reports/figures/dashboard_routes.png)

### Simulação financeira

![Simulação financeira](reports/figures/dashboard_simulation.png)

## Autora

**Nathalia Costa Fukuda**

Analista de Dados | Business Intelligence | Ciência de Dados

[LinkedIn](https://www.linkedin.com/in/nathaliacostafukuda)
