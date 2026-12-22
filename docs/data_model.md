# Data Model — Vertice Logistics

## 1. Objetivo

Documentar a estrutura lógica dos dados operacionais
e financeiros utilizados no projeto.

## 2. Entidades

### clientes

Granularidade: um registro por cliente.

- cliente_id (PK)
- nome_empresa
- segmento
- cidade
- uf
- data_cadastro

### veiculos

Granularidade: um registro por veículo.

- veiculo_id (PK)
- tipo_veiculo
- marca
- modelo
- ano_fabricacao
- capacidade_kg
- consumo_referencia_km_l
- status

### motoristas

Granularidade: um registro por motorista.

- motorista_id (PK)
- nome
- data_admissao
- categoria_cnh
- status

### rotas

Granularidade: um registro por rota.

- rota_id (PK)
- cidade_origem
- uf_origem
- cidade_destino
- uf_destino
- distancia_prevista_km
- tempo_previsto_horas

### viagens

Granularidade: um registro por viagem.

- viagem_id (PK)
- veiculo_id (FK)
- motorista_id (FK)
- rota_id (FK)
- data_saida
- data_chegada
- distancia_real_km
- litros_consumidos
- peso_transportado_kg
- status_viagem

### entregas

Granularidade: um registro por entrega contratada.

- entrega_id (PK)
- viagem_id (FK)
- cliente_id (FK)
- data_pedido
- data_prevista_entrega
- data_real_entrega
- quantidade_prevista
- quantidade_entregue
- peso_carga_kg
- valor_frete
- valor_desconto
- status_entrega

### custos_operacionais

Granularidade: um registro por lançamento de custo.

- custo_id (PK)
- viagem_id (FK)
- data_custo
- categoria_custo
- valor_custo

### ocorrencias

Granularidade: um registro por ocorrência logística.

- ocorrencia_id (PK)
- entrega_id (FK)
- data_ocorrencia
- tipo_ocorrencia
- gravidade
- descricao

### manutencoes

Granularidade: um registro por manutenção.

- manutencao_id (PK)
- veiculo_id (FK)
- data_manutencao
- tipo_manutencao
- quilometragem
- valor_manutencao
- horas_indisponibilidade

### precos_combustiveis

Granularidade: um preço médio por estado,
tipo de combustível e período semanal.

- preco_id (PK)
- data_referencia
- uf
- tipo_combustivel
- preco_medio_litro

## 3. Relacionamentos

- Clientes 1:N Entregas
- Veiculos 1:N Viagens
- Motoristas 1:N Viagens
- Rotas 1:N Viagens
- Viagens 1:N Entregas
- Viagens 1:N Custos Operacionais
- Entregas 1:N Ocorrencias
- Veiculos 1:N Manutencoes

## 4. Regras de integridade

- Chaves primárias devem ser únicas e não nulas.
- Chaves estrangeiras devem referenciar registros válidos.
- Valores monetários devem ser não negativos.
- Distâncias e pesos devem ser positivos.
- Datas de entrega não podem anteceder o pedido.
- A carga não deve exceder a capacidade do veículo,
  exceto em registros de anomalia identificados.
- Entregas pendentes podem possuir data real nula.

## 5. Regras de análise

- Os custos serão registrados no nível da viagem.
- O custo por entrega será calculado por rateio
  proporcional ao peso transportado.
- O rateio é uma premissa da simulação.
- Custos de manutenção serão analisados separadamente
  para evitar dupla contabilização.
- A margem de contribuição considerará a receita
  líquida e os custos variáveis atribuídos.
- O custo por quilômetro utilizará a distância real.
- OTIF considerará entregas completas e no prazo,
  entre as entregas com prazo vencido no período.
- Reentregas serão registradas como ocorrências,
  sem duplicar a entrega contratada ou sua receita.

## 6. Fontes de dados

- Dados operacionais: geração sintética em Python.
- Preços de combustíveis: dados públicos da ANP.

## 7. Evolução do modelo

O modelo lógico será utilizado como referência para
a criação das tabelas PostgreSQL e, posteriormente,
para a construção do modelo dimensional analítico.
