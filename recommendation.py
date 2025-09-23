from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import math
import pandas as pd


# Default fallback map; can be overridden in load_data if provided
DEFAULT_FALLBACK_ORDER: Dict[str, List[str]] = {
    "1R": ["1R", "1G", "GM"],
    "1K": ["1K", "1G", "GM"],
    "1G": ["1G", "GM"],
    "2AR": ["2AR", "2AG", "GM"],
    "2AK": ["2AK", "2AG", "GM"],
    "2AG": ["2AG", "GM"],
    "2BR": ["2BR", "2BG", "GM"],
    "2BK": ["2BK", "2BG", "GM"],
    "2BG": ["2BG", "GM"],
    "3AK": ["3AK", "3AG", "GM"],
    "3AR": ["3AR", "3AG", "GM"],
    "3AG": ["3AG", "GM"],
    "3BK": ["3BK", "3BG", "GM"],
    "3BR": ["3BR", "3BG", "GM"],
    "3BG": ["3BG", "GM"],
    "STK": ["STK", "STG", "GM"],
    "STR": ["STR", "STG", "GM"],
    "STG": ["STG", "GM"],
    "SCK": ["SCK", "SCG", "GM"],
    "SCR": ["SCR", "SCG", "GM"],
    "SCG": ["SCG", "GM"],
    "GMR": ["GMR", "GM"],
    "GMK": ["GMK", "GM"],
    "GM": ["GM"],
}


@dataclass
class Recommendation:
    college: str
    branch: str
    last_three: Dict[int, Optional[float]]
    predicted_cutoff: Optional[float]
    level: str  # Safe, Moderate, Risky


def load_data(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    # Standardize columns
    expected = ["college", "branch", "year", "round", "category", "cutoff_rank"]
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"CSV missing columns: {missing}")

    # Clean cutoff -> numeric; keep NaN for missing
    def _to_num(x):
        if pd.isna(x):
            return math.nan
        if isinstance(x, str):
            x = x.strip()
            if x == "--" or x == "":
                return math.nan
        try:
            return float(x)
        except Exception:
            return math.nan

    df["cutoff_rank"] = df["cutoff_rank"].apply(_to_num)

    return df


def get_last_n_years(df: pd.DataFrame, n_years: int = 3) -> List[int]:
    years = sorted(df["year"].dropna().unique().tolist())
    if not years:
        return []
    return years[-n_years:]


def predict_cutoff(last_three_values: List[Optional[float]]) -> Optional[float]:
    # Average of available values among last three
    values = [v for v in last_three_values if v is not None and not math.isnan(v)]
    if not values:
        return None
    return float(sum(values) / len(values))


def classify_choice(user_rank: float, predicted: Optional[float]) -> str:
    # Without predicted cutoff, we cannot classify reliably
    if predicted is None or math.isnan(predicted):
        return "Unknown"

    # Define thresholds with ±5% margin
    lower = predicted * 0.95  # 5% easier
    upper = predicted * 1.05  # 5% tougher

    if user_rank <= lower:
        return "Safe"
    if lower < user_rank <= upper:
        return "Moderate"
    # Allow some risk window up to +15% of predicted
    if user_rank <= predicted * 1.15:
        return "Risky"
    return "Not Recommended"


def find_category_cutoff(
    df: pd.DataFrame,
    college: str,
    branch: str,
    year: int,
    user_category: str,
    fallback_order: Dict[str, List[str]] = DEFAULT_FALLBACK_ORDER,
) -> Optional[float]:
    subset = df[(df["college"] == college) & (df["branch"] == branch) & (df["year"] == year)]
    if subset.empty:
        return None

    preferred = fallback_order.get(user_category, [user_category, "GM"])  # default to GM
    for cat in preferred:
        s = subset[subset["category"] == cat]
        if not s.empty:
            # Use best available among rounds: take max (toughest) or min (easiest)?
            # Typically, lower rank value is better (smaller rank number is harder to get).
            # We'll take the minimum cutoff across rounds to be conservative.
            val = s["cutoff_rank"].min()
            if not pd.isna(val):
                return float(val)
    return None


def build_recommendations(
    df: pd.DataFrame,
    user_rank: float,
    user_category: str,
    fallback_order: Dict[str, List[str]] = DEFAULT_FALLBACK_ORDER,
) -> List[Recommendation]:
    results: List[Recommendation] = []

    last_years = get_last_n_years(df, n_years=3)
    if not last_years:
        return results

    key_cols = ["college", "branch"]
    for (college, branch), grp in df.groupby(key_cols):
        # Collect last 3 year cutoffs using fallback per year
        last_three_map: Dict[int, Optional[float]] = {}
        last_three_values: List[Optional[float]] = []
        for y in last_years:
            val = find_category_cutoff(df, college, branch, y, user_category, fallback_order)
            last_three_map[y] = val
            last_three_values.append(val)

        predicted = predict_cutoff(last_three_values)
        level = classify_choice(user_rank, predicted)

        results.append(
            Recommendation(
                college=college,
                branch=branch,
                last_three=last_three_map,
                predicted_cutoff=predicted,
                level=level,
            )
        )

    # Sort by level then predicted cutoff ascending
    priority = {"Safe": 0, "Moderate": 1, "Risky": 2, "Unknown": 3, "Not Recommended": 4}
    results.sort(key=lambda r: (priority.get(r.level, 9), (r.predicted_cutoff or float("inf"))))
    return results


def recommendations_to_dicts(recs: List[Recommendation]) -> List[Dict]:
    out: List[Dict] = []
    for r in recs:
        out.append({
            "college": r.college,
            "branch": r.branch,
            "last_three": r.last_three,
            "predicted_cutoff": r.predicted_cutoff,
            "level": r.level,
        })
    return out


