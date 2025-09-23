from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "clean_data"
OUTPUT_FILE = DATA_DIR / "merged_cutoffs.xlsx"


def _standardize_columns(columns: List[str]) -> Dict[str, str]:
    """Return a mapping from existing column name -> standardized name.

    Standard names: 'college_name', 'college_code', 'branch_name', 'branch_code',
    'year', 'round', 'category', 'cutoff_rank'.
    The function tries to guess reasonable mappings from common variants.
    """
    normalized = {}
    for col in columns:
        key = col.strip().lower().replace(" ", "_").replace("-", "_")

        if key in {"college", "institute", "institute_name", "college_name", "college__name"}:
            normalized[col] = "college_name"
        elif key in {"branch", "program", "course", "stream", "branch_name"}:
            normalized[col] = "branch_name"
        elif key in {"college_code", "clg_code", "institute_code", "code", "collegecode"}:
            normalized[col] = "college_code"
        elif key in {"branch_code", "prog_code", "course_code", "program_code"}:
            normalized[col] = "branch_code"
        elif key in {"year", "academic_year", "session_year"}:
            normalized[col] = "year"
        elif key in {"round", "round_no", "round_number"}:
            normalized[col] = "round"
        elif key in {"category", "quota", "caste", "seat_type"}:
            normalized[col] = "category"
        elif key in {"cutoff_rank", "closing_rank", "closing", "cutoff", "rank"}:
            normalized[col] = "cutoff_rank"
        else:
            # leave unmapped columns out
            continue

    return normalized


def _extract_year_round_from_filename(path: Path) -> Dict[str, int]:
    """Infer year and round from filenames like 'cleaned_2024_R3.xlsx'."""
    m = re.search(r"(20\d{2}).*?r(\d+)", path.stem, flags=re.IGNORECASE)
    if not m:
        return {}
    year = int(m.group(1))
    rnd = int(m.group(2))
    return {"year": year, "round": rnd}


def _format_cutoff(value) -> str:
    """Format cutoff rank; if missing/NaN/empty, return '--'."""
    if pd.isna(value):
        return "--"
    if isinstance(value, str):
        txt = value.strip()
        return txt if txt else "--"
    # numeric -> int if whole, else keep as is
    try:
        num = float(value)
        if pd.isna(num):
            return "--"
        if abs(num - int(num)) < 1e-9:
            return str(int(num))
        return str(num)
    except Exception:
        return str(value)


def load_and_normalize(file_path: Path) -> pd.DataFrame:
    df = pd.read_excel(file_path)

    # Map columns to standardized names
    mapping = _standardize_columns(list(df.columns))
    df = df.rename(columns=mapping)

    # Inject year/round if missing by filename pattern
    inferred = _extract_year_round_from_filename(file_path)
    if "year" not in df.columns and "year" in inferred:
        df["year"] = inferred["year"]
    if "round" not in df.columns and "round" in inferred:
        df["round"] = inferred["round"]

    # Keep only required columns if present
    required = [
        "college_name",
        "branch_name",
        "year",
        "round",
        "category",
        "cutoff_rank",
        # optional codes
        "college_code",
        "branch_code",
    ]
    missing_minimal = {c for c in ["college_name", "branch_name", "category"] if c not in df.columns}
    if missing_minimal:
        raise ValueError(
            f"File '{file_path.name}' is missing required columns: {sorted(missing_minimal)}"
        )

    # Ensure 'year' and 'round' exist (fallback to None if not inferrable)
    if "year" not in df.columns:
        df["year"] = pd.NA
    if "round" not in df.columns:
        df["round"] = pd.NA

    if "cutoff_rank" not in df.columns:
        df["cutoff_rank"] = pd.NA

    # Fill cutoff formatting
    df["cutoff_rank"] = df["cutoff_rank"].apply(_format_cutoff)

    # Ensure optional codes exist even if missing in input
    if "college_code" not in df.columns:
        df["college_code"] = pd.NA
    if "branch_code" not in df.columns:
        df["branch_code"] = pd.NA

    # Prepare output with exact column names and order
    df_out = pd.DataFrame({
        "College Code": df["college_code"],
        "College Name": df["college_name"],
        "Branch Name": df["branch_name"],
        "Branch Code": df["branch_code"],
        "year": df["year"],
        "round": df["round"],
        "Category": df["category"],
        "Cutoff": df["cutoff_rank"],
    })

    return df_out


def main() -> None:
    excel_files = sorted(DATA_DIR.glob("cleaned_*.xlsx"))
    if not excel_files:
        raise SystemExit(
            f"No input files found in '{DATA_DIR}'. Expected files like 'cleaned_2024_R3.xlsx'."
        )

    frames: List[pd.DataFrame] = []
    for f in excel_files:
        try:
            frames.append(load_and_normalize(f))
        except Exception as exc:
            raise SystemExit(f"Failed to process '{f.name}': {exc}")

    merged = pd.concat(frames, ignore_index=True)

    # Sort for readability
    merged = merged.sort_values(by=["College Name", "Branch Name", "year", "round", "Category"], kind="stable")

    # Write output
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    merged.to_excel(OUTPUT_FILE, index=False)

    # Also drop a CSV for convenience
    merged.to_csv(OUTPUT_FILE.with_suffix(".csv"), index=False)

    print(f"Merged {len(frames)} files -> {OUTPUT_FILE}")


if __name__ == "__main__":
    main()


