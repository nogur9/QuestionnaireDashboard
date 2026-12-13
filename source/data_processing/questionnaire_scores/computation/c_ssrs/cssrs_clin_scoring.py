"""
Core scoring functions for the clinician Columbia C-SSRS (c_ssrs_clin).

Implements outcomes from:
  ScoringandDataAnalysisGuide-for-Clinical-Trials-1.pdf (v2.0, Feb 2013)

Primary outputs per time period (2weeks / last / life):
  - ideation_score (0–5): max endorsed ideation category
  - intensity_score (0–25): sum of five intensity ordinals; 0 if ideation_score == 0
  - suicidal_behavior (0/1): any behavior category 6–10 endorsed
  - serious_ideation (0/1): ideation_score in {4, 5}
  - nssi (0/1): self-injury without suicidal intent
  - per-category behavior flags (optional columns)

Binary items are coded 0/1 in immi. Intensity items are ordinal 1–5 (numeric or
label-mapped via pd.to_numeric).
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Sequence

import numpy as np
import pandas as pd

from source.data_processing.questionnaire_scores.computation.c_ssrs.cssrs_clin_columns import (
    IDEATION_CATEGORY_WEIGHTS,
    CssrsClinTimePeriod,
    TIME_PERIODS,
)
from source.data_processing.questionnaire_scores.computation.c_ssrs.scores_utils import (
    c_ssrs_roll_negative,
)
from source.data_processing.questionnaire_scores.utils.predefined_scorers import CSSRS_Ideation_Scorer, \
    CSSRS_Risk_Scorer


def _is_yes(value: pd.Series) -> pd.Series:
    """Treat 1 (and truthy numeric) as 'yes' on binary C-SSRS items."""
    numeric = pd.to_numeric(value, errors="coerce")
    return numeric.eq(1)


def compute_ideation_score(
    df: pd.DataFrame,
    ideation_columns: Sequence[str],
    compute_risk = False,
) -> pd.Series:
    """
    Suicidal Ideation Score (guide p.2–3).

    For each row, take the maximum C-SSRS ideation category (1–5) with a "yes"
    response. Returns 0 when no category is endorsed.

    This matches the student CSSRS_Ideation_Scorer logic on items 1–5, and the
    legacy clinician `get_max_index` approach in scores_utils.py.
    """
    if not all([col in df.columns for col in ideation_columns]):
        raise ValueError(
           "Missing column in CSSRS clinician computation"
        )

    df = df.copy()
    if compute_risk:
        idea_scorer  = CSSRS_Risk_Scorer(six_items=False)
    else:
        idea_scorer = CSSRS_Ideation_Scorer(six_items=False)

    return idea_scorer._calculate_aggregated_score(df, ideation_columns)



def compute_intensity_score(
    df: pd.DataFrame,
    intensity_columns: Sequence[str],
    ideation_score: pd.Series,
) -> pd.Series:
    """
    Suicidal ideation intensity rating (guide p.4).

    Sum of five intensity items (each scored 1–5). If ideation_score is 0, intensity
    is forced to 0 (patient did not endorse suicidal ideation in that period).
    """
    if not all([col in df.columns for col in intensity_columns]):
        raise ValueError(
           "Missing column in CSSRS clinician computation"
        )

    intensity_values = pd.DataFrame(
        {_col:  pd.to_numeric(df[_col], errors="coerce") for _col in intensity_columns},
        index=df.index,
    )

    filled = df[intensity_columns].apply(
    lambda row: row.replace(0, row[row != 0].mean()),
    axis=1
)

    total = filled.sum(axis=1)

    # Guide: no ideation → intensity 0 (ignore partial intensity answers)
    total = total.where(ideation_score > 0, 0)
    # All intensity missing & ideation present → NaN
    all_missing = intensity_values.isna().all(axis=1)
    has_ideation = ideation_score > 0
    total = total.where(~(all_missing & has_ideation), np.nan)
    return total


def compute_suicidal_behavior_flag(
    df: pd.DataFrame,
    behavior_columns: List[str] = None,
) -> pd.Series:
    """
  Suicidal behavior composite (guide p.2–3): yes if any behavior category 6–10.

    Uses individual category columns when present; also checks the form composite
    item (e.g. c_ssrs_t_15_2weeks_clin) and completed suicide when defined.
    """

    if not all([col in df.columns for col in behavior_columns]):
        raise ValueError(
           "Missing column in CSSRS clinician computation"
        )

    flags = []

    for col in behavior_columns:
        flags.append(_is_yes(pd.to_numeric(df[col], errors="coerce")))

    combined = flags[0]
    for f in flags[1:]:
        combined = combined | f
    return combined.astype(int)



def compute_period_scores(df: pd.DataFrame, period: CssrsClinTimePeriod) -> pd.DataFrame:
    """
    Compute all derived scores for one clinician C-SSRS time period.

    Returns a DataFrame of new columns (one row per input row).
    """
    prefix = f"c_ssrs_clin_{period.key}"
    out = pd.DataFrame(index=df.index)

    ideation_score = compute_ideation_score(df, period.ideation_columns)
    out[f"{prefix}_ideation_score"] = ideation_score

    # Serious suicidal ideation: categories 4 or 5 (guide endpoints)
    out[f"{prefix}_serious_ideation"] = ideation_score.isin([4, 5]).astype(int)

    # Any suicidal ideation (categories 1–5)
    out[f"{prefix}_suicidal_ideation"] = (ideation_score > 0).astype(int)

    risk = compute_ideation_score(df, period.ideation_columns, compute_risk=True)
    out[f"{prefix}_risk_score"] = risk

    out[f"{prefix}_intensity_score"] = compute_intensity_score(
        df, period.intensity_columns, ideation_score
    )

    out[f"{prefix}_suicidal_behavior"] = compute_suicidal_behavior_flag(
        df,
        period.behavior_columns,
    )

    # Ideation OR behavior (guide composite, categories 1–10)
    out[f"{prefix}_ideation_or_behavior"] = (
        (out[f"{prefix}_suicidal_ideation"] == 1)
        | (out[f"{prefix}_suicidal_behavior"] == 1)
    ).astype(int)

    return out


def compute_all_clinician_cssrs_scores(df: pd.DataFrame) -> tuple[pd.DataFrame, List[str]]:
    """
    Score the full clinician C-SSRS for all configured time periods.

    Returns:
        (scores_df, column_names)
    """
    score_parts: List[pd.DataFrame] = []
    for period in TIME_PERIODS:
        score_parts.append(compute_period_scores(df, period))

    scores = pd.concat(score_parts, axis=1)
    return scores, list(scores.columns)
