# Project Setup and Reproduction

## Requirements

- Python 3.14 (validated local version).
- PostgreSQL 17.
- Git.
- Access to a terminal.

## 1. Python Environment

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

## 2. Data Acquisition

Download both 2025 automotive fuel CSV files
from the official ANP website:

https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis

Save them as:

    data/raw/anp_combustiveis_2025_s1.csv
    data/raw/anp_combustiveis_2025_s2.csv

Raw and generated datasets are excluded from Git.

## 3. Database Initialization

Start your PostgreSQL service.

Create a new project database:

    createdb vertice_logistics

Create the operational tables:

    psql -d vertice_logistics -v ON_ERROR_STOP=1 -f sql/01_create_tables.sql

Run the initialization on a new, empty project database.

## 4. Public Data ETL

    python src/01_profile_anp.py
    python src/02_transform_anp.py
    python src/03_load_anp.py

## 5. Synthetic Data Generation

    python src/04_generate_master_data.py
    python src/05_generate_operations.py
    python src/06_generate_costs_and_events.py

## 6. Data Integration

    python src/07_load_synthetic_data.py

## 7. Analytical Views

    psql -d vertice_logistics -v ON_ERROR_STOP=1 -f sql/02_analytics_views.sql

## 8. SQL Business Analysis

    psql -d vertice_logistics -v ON_ERROR_STOP=1 -f sql/03_business_analysis.sql

    psql -d vertice_logistics -v ON_ERROR_STOP=1 -f sql/04_scenario_analysis.sql

## 9. Exploratory Data Analysis

Register the virtual environment as a Jupyter kernel:

    python -m ipykernel install --user --name vertice-logistics --display-name "Python (Vertice Logistics)"

Open notebooks/01_exploratory_analysis.ipynb
using VS Code or Jupyter.

Alternatively, execute:

    jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=vertice-logistics --ExecutePreprocessor.timeout=180 notebooks/01_exploratory_analysis.ipynb

## 10. Dimensional Model

    psql -d vertice_logistics -v ON_ERROR_STOP=1 -f sql/05_dimensional_model.sql

## 11. Dashboard

    python -m streamlit run dashboards/app.py --server.address 127.0.0.1

Open:

http://localhost:8501

## 12. Automated Tests

    python -m pytest tests/test_dashboard.py -v

## Notes

The validated development environment was macOS.

The default database connection uses a local PostgreSQL
installation and the current operating-system user.

Database authentication or connection settings may
require adaptation in other environments.

Generated data depends on the supplied ANP files,
the random seeds and dependency versions.

A fresh database is recommended for initial reproduction.

## 13. Standalone Dashboard Demo

The repository includes a fixed analytical snapshot
in Parquet format for public demonstration purposes.

The demo can be executed without PostgreSQL:

    DATA_SOURCE=demo python -m streamlit run dashboards/app.py

The snapshot can be regenerated from the local database:

    python src/08_export_demo_data.py

To execute the dashboard tests in demo mode:

    DATA_SOURCE=demo python -m pytest tests/test_dashboard.py -v

The public demo represents the 2025 analytical snapshot,
not a live database connection.
