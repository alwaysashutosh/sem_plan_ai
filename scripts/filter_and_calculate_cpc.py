import os
from pathlib import Path
import pandas as pd
import yaml


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_raw_keywords() -> pd.DataFrame:
    """Read keywords from data/raw_keywords.csv if present, otherwise from input/seed_keywords.txt.

    Returns a DataFrame with a single column 'Keyword'.
    """
    data_dir = Path("data")
    input_dir = Path("input")
    data_dir.mkdir(parents=True, exist_ok=True)
    input_dir.mkdir(parents=True, exist_ok=True)

    raw_csv = data_dir / "raw_keywords.csv"
    if raw_csv.exists() and raw_csv.stat().st_size > 0:
        try:
            df = pd.read_csv(raw_csv)
            # Try common column names
            for col in ["Keyword", "keyword", "keywords", "term", "query"]:
                if col in df.columns:
                    return pd.DataFrame({"Keyword": df[col].astype(str)})
            # If no expected column, treat first column as keywords
            first_col = df.columns[0]
            return pd.DataFrame({"Keyword": df[first_col].astype(str)})
        except Exception:
            pass

    seed_txt = input_dir / "seed_keywords.txt"
    if seed_txt.exists():
        lines = [line.strip() for line in seed_txt.read_text(encoding="utf-8").splitlines()]
        lines = [line for line in lines if line]
        return pd.DataFrame({"Keyword": lines})

    # If nothing found, return empty
    return pd.DataFrame({"Keyword": []})


def clean_and_deduplicate_keywords(df: pd.DataFrame) -> pd.DataFrame:
    # Normalize spacing and strip
    df["Keyword"] = df["Keyword"].astype(str).str.replace("\s+", " ", regex=True).str.strip()
    # Drop empties
    df = df[df["Keyword"] != ""]
    # Deduplicate case-insensitively while preserving first occurrence
    seen = set()
    unique_keywords = []
    for kw in df["Keyword"].tolist():
        key = kw.lower()
        if key not in seen:
            seen.add(key)
            unique_keywords.append(kw)
    return pd.DataFrame({"Keyword": unique_keywords})


def filter_keywords(df: pd.DataFrame) -> pd.DataFrame:
    # Basic heuristic filters
    df = df.copy()
    df = df[df["Keyword"].str.len().between(2, 80)]
    word_counts = df["Keyword"].str.split().map(len)
    df = df[(word_counts >= 1) & (word_counts <= 6)]
    return df.reset_index(drop=True)


def compute_estimated_cpc(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    conversion_rate = float(config.get("conversion_rate", 0.02))
    target_cpa = float(config.get("target_cpa", 100))
    # CPA = CPC / CR  =>  CPC = CPA * CR
    estimated_cpc = target_cpa * conversion_rate
    df = df.copy()
    df["Estimated_CPC"] = round(estimated_cpc, 2)
    return df


def main() -> None:
    config = load_config()
    df_raw = read_raw_keywords()
    df_clean = clean_and_deduplicate_keywords(df_raw)
    df_filtered = filter_keywords(df_clean)
    df_with_cpc = compute_estimated_cpc(df_filtered, config)

    output_path = Path("data") / "filtered_keywords.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_with_cpc.to_csv(output_path, index=False)
    print(f"Saved filtered keywords to {output_path}")


if __name__ == "__main__":
    main()

