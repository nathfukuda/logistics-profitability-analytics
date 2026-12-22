from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

files = sorted(RAW_DIR.glob("anp_*.csv"))

if len(files) != 2:
    raise SystemExit(
        "Esperados dois arquivos CSV da ANP."
    )

for file in files:

    print("\n" + "=" * 70)
    print(f"ARQUIVO: {file.name}")
    print("=" * 70)

    try:
        df = pd.read_csv(
            file,
            sep=";",
            encoding="utf-8-sig",
            low_memory=False
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            file,
            sep=";",
            encoding="latin-1",
            low_memory=False
        )

    print("\n===== DIMENSÕES =====")
    print(f"Registros: {len(df):,}")
    print(f"Colunas: {len(df.columns)}")

    print("\n===== NOMES DAS COLUNAS =====")
    for column in df.columns:
        print(f"- {column}")

    print("\n===== TIPOS DE DADOS =====")
    print(df.dtypes)

    print("\n===== VALORES AUSENTES =====")
    nulls = df.isna().sum()
    nulls_pct = (nulls / len(df) * 100).round(2)

    quality = pd.DataFrame({
        "nulos": nulls,
        "percentual": nulls_pct
    })

    print(quality.to_string())

    print("\n===== REGISTROS DUPLICADOS =====")
    print(df.duplicated().sum())

    print("\n===== AMOSTRA =====")
    print(df.head(3).to_string(index=False))

    if "Produto" in df.columns:
        print("\n===== PRODUTOS DISPONÍVEIS =====")
        print(df["Produto"].value_counts())

    if "Estado - Sigla" in df.columns:
        print("\n===== ESTADOS DISPONÍVEIS =====")
        print(
            df["Estado - Sigla"]
            .value_counts()
            .to_string()
        )

print("\nDiagnóstico concluído com sucesso!")
