from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

ESTADOS = ["SP", "RJ", "MG", "ES", "PR", "SC", "RS"]

files = sorted(RAW_DIR.glob("anp_*.csv"))

if len(files) != 2:
    raise SystemExit("Esperados dois arquivos da ANP.")

frames = []

for file in files:

    try:
        temp = pd.read_csv(
            file,
            sep=";",
            encoding="utf-8-sig",
            dtype="string"
        )
    except UnicodeDecodeError:
        temp = pd.read_csv(
            file,
            sep=";",
            encoding="latin-1",
            dtype="string"
        )

    frames.append(temp)

# Consolidacao dos arquivos

df = pd.concat(frames, ignore_index=True)

total_original = len(df)
print("Registros originais:", total_original)

# Remocao de linhas completamente vazias

linhas_vazias = int(df.isna().all(axis=1).sum())
df = df.dropna(how="all")

print("Linhas vazias removidas:", linhas_vazias)

# Remocao de duplicidades restantes

duplicados = int(df.duplicated().sum())
df = df.drop_duplicates()

print("Duplicados restantes removidos:", duplicados)

# Selecao das colunas relevantes

df = df[
    [
        "Estado - Sigla",
        "CNPJ da Revenda",
        "Produto",
        "Data da Coleta",
        "Valor de Venda",
        "Unidade de Medida"
    ]
].copy()

# Padronizacao dos nomes

df = df.rename(columns={
    "Estado - Sigla": "uf",
    "CNPJ da Revenda": "cnpj",
    "Produto": "tipo_combustivel",
    "Data da Coleta": "data_coleta",
    "Valor de Venda": "preco_venda",
    "Unidade de Medida": "unidade"
})

# Padronizacao dos campos de texto

df["uf"] = df["uf"].str.strip().str.upper()

df["tipo_combustivel"] = (
    df["tipo_combustivel"].str.strip().str.upper()
)

df["cnpj"] = (
    df["cnpj"]
    .str.replace(r"\D", "", regex=True)
    .str.zfill(14)
)

# Filtragem do escopo

df = df[
    df["uf"].isin(ESTADOS)
    & (df["tipo_combustivel"] == "DIESEL S10")
    & (df["unidade"].str.strip() == "R$ / litro")
].copy()

total_escopo = len(df)

print("Registros dentro do escopo:", total_escopo)

# Conversao de datas

df["data_coleta"] = pd.to_datetime(
    df["data_coleta"],
    format="%d/%m/%Y",
    errors="coerce"
)

# Conversao dos precos

df["preco_venda"] = pd.to_numeric(
    df["preco_venda"].str.replace(
        ",", ".", regex=False
    ),
    errors="coerce"
)

# Validacao dos campos obrigatorios

validos = (
    df["data_coleta"].notna()
    & df["preco_venda"].notna()
    & df["preco_venda"].gt(0)
    & df["cnpj"].str.fullmatch(r"\d{14}", na=False)
    & df["cnpj"].ne("00000000000000")
)

registros_invalidos = int((~validos).sum())
df = df.loc[validos].copy()

# Filtro temporal

df = df[df["data_coleta"].dt.year == 2025].copy()

print("Registros invalidos removidos:", registros_invalidos)
print("Observacoes validas em 2025:", len(df))

if df.empty:
    raise SystemExit("Nenhum registro valido encontrado.")

# Uma observacao por posto, produto e dia

dados_diarios = (
    df.groupby(
        ["uf", "cnpj", "tipo_combustivel", "data_coleta"],
        as_index=False
    )
    .agg(preco_venda=("preco_venda", "mean"))
)

# Semana com inicio na segunda-feira

dados_diarios["data_referencia"] = (
    dados_diarios["data_coleta"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

# Agregacao semanal por estado

weekly = (
    dados_diarios.groupby(
        ["data_referencia", "uf", "tipo_combustivel"],
        as_index=False
    )
    .agg(
        preco_medio_litro=("preco_venda", "mean"),
        numero_observacoes=("preco_venda", "size")
    )
    .sort_values(["data_referencia", "uf"])
    .reset_index(drop=True)
)

weekly["preco_medio_litro"] = (
    weekly["preco_medio_litro"].round(3)
)

weekly.insert(0, "preco_id", range(1, len(weekly) + 1))

# Validacoes finais

assert set(weekly["uf"]) == set(ESTADOS)
assert weekly["preco_medio_litro"].gt(0).all()

assert not weekly.duplicated(
    ["data_referencia", "uf", "tipo_combustivel"]
).any()

# Arquivo compativel com o PostgreSQL

output = weekly[
    [
        "preco_id",
        "data_referencia",
        "uf",
        "tipo_combustivel",
        "preco_medio_litro"
    ]
]

output.to_csv(
    PROCESSED_DIR / "precos_combustiveis.csv",
    index=False
)

# Relatorio complementar de cobertura

weekly.to_csv(
    REPORTS_DIR / "anp_cobertura_semanal.csv",
    index=False
)

print("\n===== RESULTADO FINAL =====")
print("Registros agregados:", len(output))
print("Estados:", output["uf"].nunique())
print("Primeira semana:", output["data_referencia"].min())
print("Ultima semana:", output["data_referencia"].max())

print("\n===== COBERTURA POR ESTADO =====")

print(
    weekly.groupby("uf").agg(
        semanas=("data_referencia", "nunique"),
        observacoes=("numero_observacoes", "sum"),
        preco_minimo=("preco_medio_litro", "min"),
        preco_maximo=("preco_medio_litro", "max")
    ).to_string()
)

print("\n===== AMOSTRA DO RESULTADO =====")
print(output.head(10).to_string(index=False))

print("\nTransformacao concluida com sucesso!")
