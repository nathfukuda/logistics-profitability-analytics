# Logistics Profitability & Operational Analytics

## Live Demo

[Access the interactive dashboard](https://vertice-logistics-analytics.streamlit.app)

The public demonstration uses preprocessed analytical data and does not require a local database connection.

**End-to-end Business Analytics project for logistics
profitability, operational efficiency and decision support.**

Developed by Nathalia Costa Fukuda.

[Versão em Português](README.pt-BR.md)

![Python](https://img.shields.io/badge/Python-3.14-3776AB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![SQL](https://img.shields.io/badge/SQL-Analytics-168568)
![Tests](https://img.shields.io/badge/Tests-9%20Passed-success)

## Executive Summary

This project simulates a logistics company operating
in Southern and Southeastern Brazil.

The business challenge is to understand how operational
costs, delivery performance, customer profitability
and fleet efficiency affect financial results.

The solution combines synthetic operational data
with real Brazilian fuel price data from ANP.

## Key Results

| Business Metric | Result |
|---|---:|
| Estimated net revenue | BRL 16.90M |
| Direct operational costs | BRL 13.58M |
| Contribution margin | BRL 3.31M |
| Contribution margin rate | 19.60% |
| Deliveries | 30,000 |
| Trips | 8,000 |
| OTIF | 85.04% |
| Unprofitable deliveries | 11.04% |

A hypothetical 5% reduction in fuel costs could
generate approximately BRL 374,307 in annual savings,
increasing the contribution margin rate to 21.81%,
assuming all other factors remain constant.

These results are based on simulated business operations.

## Business Questions

- Which customers have the lowest profitability?
- Which routes negatively affect financial performance?
- What are the major operational cost drivers?
- How does delivery performance relate to profitability?
- Which vehicles require further maintenance analysis?
- What is the potential impact of cost-reduction scenarios?

## Data Sources

### Public Data

Brazilian National Agency of Petroleum,
Natural Gas and Biofuels (ANP).

- Period: January to December 2025.
- Fuel: Diesel S-10.
- Geographic coverage: seven Brazilian states.
- Raw observations: 813,731.
- Aggregated weekly price records: 371.

[Official ANP data source](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)

### Synthetic Data

Reproducible operational data generated using Python
and fixed random seeds.

| Entity | Records |
|---|---:|
| Customers | 250 |
| Vehicles | 80 |
| Drivers | 100 |
| Routes | 120 |
| Trips | 8,000 |
| Deliveries | 30,000 |
| Operational costs | 24,000 |
| Logistics incidents | 6,669 |
| Maintenance records | 1,200 |
| Total synthetic records | 70,419 |

## Data Architecture

    ANP Public Data + Synthetic Operational Data
                       |
                   Python ETL
                       |
                 PostgreSQL Staging
                       |
                Operational Schema
                       |
                 Analytical Views
                       |
               Dimensional Data Mart
                       |
              Streamlit BI Dashboard

## Technology Stack

- Python
- Pandas and NumPy
- Faker
- PostgreSQL
- SQL and SQLAlchemy
- Psycopg2
- Jupyter Notebook
- Matplotlib and Seaborn
- Streamlit and Plotly
- Pytest
- Git and GitHub

## Data Quality

The project includes validation of:

- Primary key uniqueness.
- Referential integrity.
- Missing mandatory identifiers.
- Vehicle load capacity.
- Delivery quantity consistency.
- Fuel cost reconciliation.
- Trip and delivery cost allocation.
- Dimensional model relationships.

No discrepancies were found in the trip cost
allocation validation.

## Analytical Methods

- Exploratory data analysis.
- Descriptive statistics.
- Customer ABC classification.
- Pareto analysis.
- Pearson correlation.
- Monthly performance analysis.
- Profitability analysis.
- Financial scenario simulation.

### Negative Contribution Margin Analysis

![Pareto analysis](reports/figures/pareto_margens_negativas.png)

### Monthly Performance

![Monthly performance](reports/figures/evolucao_mensal.png)

### Customer ABC Classification

![ABC analysis](reports/figures/curva_abc_clientes.png)

## Key Business Findings

1. Fuel accounts for 55.11% of direct operational costs.
2. A total of 3,311 deliveries have negative contribution margins.
3. Approximately 88.36% of accumulated negative margins
   are associated with incomplete or unsuccessful deliveries.
4. Two customers have negative contribution margins.
5. Several low-margin routes also have below-average OTIF.
6. Fleet maintenance represents a significant additional
   expense outside the direct trip contribution margin.

## Business Recommendations

- Investigate fuel consumption efficiency by vehicle type.
- Prioritize routes with low profitability and service levels.
- Review unprofitable customer contracts.
- Investigate incomplete and unsuccessful deliveries.
- Improve maintenance cost monitoring by vehicle type.
- Evaluate potential savings through controlled pilot projects.

## Interactive Dashboard

The application provides five analytical pages:

1. Executive Overview
2. Customer Profitability
3. Route Performance
4. Fleet Efficiency
5. Financial Scenario Simulation

The dashboard includes date, state and vehicle-type filters.

## Project Structure

    dashboards/    Streamlit application
    data/          Raw, processed and synthetic data
    docs/          Business and technical documentation
    notebooks/     Exploratory data analysis
    reports/       Executive report and visualizations
    sql/           Database and analytical SQL scripts
    src/           ETL and data generation scripts
    tests/         Automated dashboard tests

## How to Run

See the [reproduction guide](docs/setup.md)
for environment configuration, data preparation,
database initialization and dashboard execution.

## Testing

The application was validated with nine automated tests
using Pytest and Streamlit AppTest.

    python -m pytest tests/test_dashboard.py -v

Result: 9 tests passed against the generated dataset.

## Documentation

- [Executive Report (Portuguese)](reports/executive_summary.md)
- [Business Requirements](docs/business_requirements.md)
- [Logical Data Model](docs/data_model.md)
- [Entity Relationship Diagram](docs/entity_relationship.md)
- [Exploratory Data Analysis](notebooks/01_exploratory_analysis.ipynb)
- [Reproduction Guide](docs/setup.md)

## Limitations

- The logistics company is fictional.
- Internal operational records are synthetic.
- Fuel prices are based on public ANP observations.
- Estimated revenue is calculated according to
  simplified delivery-completion assumptions.
- Financial metrics cover the cohort of trips
  initiated in 2025.
- SLA metrics consider eligible deliveries due in 2025.
- Contribution margin is not equivalent to net profit.
- Correlations may reflect the synthetic data-generation rules.
- Estimated savings are hypothetical, not realized outcomes.


## Dashboard Preview

### Executive Overview

![Executive Dashboard](reports/figures/dashboard_overview.png)

### Route Performance

![Route Performance](reports/figures/dashboard_routes.png)

### Financial Simulation

![Financial Simulation](reports/figures/dashboard_simulation.png)

## Author

**Nathalia Costa Fukuda**

Data Analyst | Business Intelligence | Data Science Student

[LinkedIn](https://www.linkedin.com/in/nathaliacostafukuda)
