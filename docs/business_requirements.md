# Business Requirements Document (BRD)

## 1. Identificação do projeto

- Projeto: Logistics Profitability & Operational Analytics
- Empresa: Vértice Logistics (fictícia)
- Responsável pela análise: Nathalia Costa Fukuda
- Período de análise: janeiro a dezembro de 2025
- Versão do documento: 1.0

## 2. Contexto empresarial

A Vértice Logistics é uma transportadora rodoviária
de cargas que atua nas regiões Sul e Sudeste do Brasil.

A empresa enfrenta dificuldades para acompanhar
a rentabilidade das operações, identificar custos
excessivos e avaliar a eficiência das entregas.

## 3. Problema de negócio

A diretoria possui informações operacionais e
financeiras fragmentadas, dificultando a identificação
de rotas, clientes e operações pouco rentáveis.

A organização necessita de uma solução analítica
centralizada para apoiar a tomada de decisões.

## 4. Objetivo geral

Desenvolver uma solução de Business Analytics
capaz de avaliar a rentabilidade e a eficiência
operacional da transportadora.

## 5. Objetivos específicos

- Identificar os principais custos operacionais.
- Analisar a rentabilidade por cliente e rota.
- Avaliar a eficiência da frota.
- Monitorar a pontualidade das entregas.
- Identificar padrões de atrasos e reentregas.
- Avaliar a influência dos custos de combustível.
- Simular oportunidades de redução de custos.
- Propor recomendações estratégicas.

## 6. Stakeholders

- Diretoria executiva.
- Departamento financeiro.
- Departamento comercial.
- Departamento de logística.
- Gestão de frota.

## 7. Perguntas de negócio

1. Quais clientes possuem menor margem de contribuição?
2. Quais rotas apresentam maior custo por quilômetro?
3. Quais fatores estão associados aos atrasos?
4. Quais veículos apresentam maior consumo de combustível?
5. Qual é o impacto financeiro estimado das reentregas?
6. Como os preços dos combustíveis afetam os custos?
7. Quais operações deveriam ser priorizadas para revisão?
8. Qual é o potencial de economia em cenários simulados?

## 8. Indicadores de desempenho

- Faturamento líquido.
- Custos operacionais diretos.
- Margem de contribuição.
- Margem de contribuição percentual.
- Custo por quilômetro.
- Taxa de entregas no prazo.
- OTIF (On Time In Full).
- Taxa de reentrega.
- Taxa de ocupação dos veículos.
- Consumo médio de combustível.
- Rentabilidade por cliente e rota.

## 9. Escopo do projeto

### Incluído

- Coleta de dados públicos.
- Geração de dados sintéticos.
- Modelagem de banco de dados.
- Desenvolvimento de pipeline ETL.
- Validação da qualidade dos dados.
- Análise exploratória.
- Desenvolvimento de consultas SQL.
- Modelagem dimensional.
- Dashboard analítico.
- Relatório executivo.
- Simulação de cenários.

### Não incluído

- Rastreamento de veículos em tempo real.
- Otimização automática de rotas.
- Integração com sistemas empresariais reais.
- Implantação em ambiente corporativo.

## 10. Fontes de dados

- Dados públicos da ANP sobre preços de combustíveis.
- Dados operacionais e financeiros sintéticos,
  gerados em Python.

## 11. Critérios de sucesso

- Pipeline de dados reproduzível.
- Integridade dos relacionamentos entre tabelas.
- Indicadores documentados e validados.
- Conciliação entre receitas e custos registrados.
- Respostas às perguntas prioritárias de negócio.
- Recomendações fundamentadas nos resultados.
- Dashboard funcional.
- Documentação completa no GitHub.

## 12. Premissas e limitações

- A empresa estudada é fictícia.
- Os dados internos são sintéticos.
- Os preços públicos de combustível representam
  referências de mercado, não preços negociados.
- A margem de contribuição não representa lucro líquido.
- Os impactos financeiros são estimativas simuladas.
- Associações estatísticas não comprovam causalidade.
- As conclusões não representam empresas reais.

## 13. Entregáveis

- Banco de dados relacional.
- Scripts Python e SQL.
- Pipeline ETL.
- Notebooks de análise exploratória.
- Dashboard.
- Dicionário de dados.
- Documentação das regras de negócio.
- Relatório executivo.
- Repositório GitHub.
