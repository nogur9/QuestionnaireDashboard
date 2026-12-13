"""
Column registry for the clinician C-SSRS questionnaire (Questionnaire.c_ssrs_clin).

Variable names match cssrs-clin.csv / immi ETL_IMMI output.
Reference: Columbia C-SSRS Scoring and Data Analysis Guide v2.0 (Feb 2013).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Suicidal ideation — Categories 1–5 (binary items)
# Guide: "Suicidal Ideation Score = maximum category (1–5) present; 0 if none."
# ---------------------------------------------------------------------------

IDEATION_2WEEKS: List[str] = [
    "c_ssrs_t_2weeks_1_clin",  # Cat 1 – Wish to be dead
    "c_ssrs_t_2weeks_2_clin",  # Cat 2 – Non-specific active suicidal thoughts
    "c_ssrs_t_2weeks_3_clin",  # Cat 3 – Active SI, methods, no intent
    "c_ssrs_t_2weeks_4_clin",  # Cat 4 – Active SI, intent, no specific plan
    "c_ssrs_t_2weeks_5_clin",  # Cat 5 – Active SI, specific plan and intent
]

IDEATION_LAST: List[str] = [
    "c_ssrs_t_last_1_clin",
    "c_ssrs_t_last_2_clin",
    "c_ssrs_t_last_3_clin",
    "c_ssrs_t_last_4_clin",
    "c_ssrs_t_last_5_clin",
]

IDEATION_LIFE: List[str] = [
    "c_ssrs_t_life_1_clin",
    "c_ssrs_t_life_2_clin",
    "c_ssrs_t_life_3_clin",
    "c_ssrs_t_life_4_clin",
    "c_ssrs_t_life_5_clin",
]

# Category weights 1..5 (same as student CSSRS_Ideation_Scorer logic for endorsed items)
IDEATION_CATEGORY_WEIGHTS: Tuple[int, ...] = (1, 2, 3, 4, 5)

# ---------------------------------------------------------------------------
# Intensity items (ordinal 1–5 each; summed to 0–25 per guide)
# Guide: "Add the five intensity item scores … If no ideation, set intensity to 0."
# ---------------------------------------------------------------------------

# Past 2 weeks — items explicitly labelled "בשבוע/בשבועיים האחרונים" in cssrs-clin.csv
INTENSITY_2WEEKS: List[str] = [
    "c_ssrs_t_6_clin_2",   # Frequency
    "c_ssrs_t_7_clin_2",   # Duration
    "c_ssrs_t_8_clin_2",   # Controllability
    "c_ssrs_t_9_clin_2",   # Deterrents
    "c_ssrs_t_10_clin_2",  # Reasons / motivations
]

# Lifetime / most-recent severe episode block (items 6–10 without _2 suffix)
INTENSITY_LIFE: List[str] = [
    "c_ssrs_t_6_clin",
    "c_ssrs_t_7_clin",
    "c_ssrs_t_8_clin",
    "c_ssrs_t_9_clin",
    "c_ssrs_t_10_clin",
]

# ---------------------------------------------------------------------------
# Suicidal behavior — Categories 6–10 (binary)
# Guide: "Suicidal behavior: yes to any of categories 6–10."
# Column order follows the clinician form (see cssrs-clin.csv Hebrew labels).
# ---------------------------------------------------------------------------

# Past 2 weeks (form items 11–15; cat 10 not assessed in this window)
BEHAVIOR_2WEEKS = [
    "c_ssrs_t_11_2weeks_clin",   # 9. Actual attempt (non-fatal)
    "c_ssrs_t_12_2weeks_clin",   # 8. Interrupted attempt
    "c_ssrs_t_13_2weeks_clin",   # 7. Aborted attempt
    "c_ssrs_t_14_2weeks_clin",   # 6. Preparatory acts / behavior
     "c_ssrs_t_15_2weeks_clin"  # Form-level "any suicidal behavior"
    # Cat 10 (completed suicide) — not in 2-week block
]

NSSI_2WEEKS = "c_ssrs_t_16_2weeks_clin"  # Self-injury without suicidal intent

BEHAVIOR_LAST = [
    "suicidal_behavior_last_11_clin",
     "suicidal_behavior_last_12_clin",
    "suicidal_behavior_last_13_clin",
    "suicidal_behavior_last_14_clin",
    "suicidal_behavior_last_15_clin",
    "suicidal_behavior_last_17_clin"  # Cat 10 – Completed suicide
]

NSSI_LAST = "suicidal_behavior_last_16_clin"

BEHAVIOR_LIFE = [
    "c_ssrs_t_11_life_clin",
    "c_ssrs_t_12_life_clin",
    "c_ssrs_t_13_life_clin",
    "c_ssrs_t_14_life_clin",
    "c_ssrs_t_15_life_clin",
    "c_ssrs_t_17_life_clin"
]
NSSI_LIFE = "c_ssrs_t_16_life_clin"

# Lethality (research / safety monitoring; guide — not primary trial endpoint)
LETHALITY_LAST_ACTUAL = "suicidal_behavior_last_18_clin"
LETHALITY_LAST_POTENTIAL = "suicidal_behavior_last_19_clin"
LETHALITY_LIFE_ACTUAL = "c_ssrs_t_18_life_clin"
LETHALITY_LIFE_POTENTIAL = "c_ssrs_t_19_life_clin"

# All item columns used by the scorer (for metadata / export)
ALL_CLINICIAN_CSSRS_COLUMNS: List[str] = (
    IDEATION_2WEEKS
    + IDEATION_LAST
    + IDEATION_LIFE
    + INTENSITY_2WEEKS
    + INTENSITY_LIFE
    + BEHAVIOR_2WEEKS
    + BEHAVIOR_LAST
    + BEHAVIOR_LIFE

    + [NSSI_2WEEKS,
        NSSI_LAST,
        LETHALITY_LAST_ACTUAL,
        LETHALITY_LAST_POTENTIAL,
        LETHALITY_LIFE_ACTUAL,
        LETHALITY_LIFE_POTENTIAL,
        NSSI_LIFE,

       ]
)


@dataclass(frozen=True)
class CssrsClinTimePeriod:
    """One temporal block on the clinician C-SSRS."""

    key: str  # '2weeks' | 'last' | 'life'
    ideation_columns: List[str]
    intensity_columns: List[str]
    behavior_columns: List[str]
    nssi_column: str | None


TIME_PERIODS: Tuple[CssrsClinTimePeriod, ...] = (
    CssrsClinTimePeriod(
        key="2weeks",
        ideation_columns=IDEATION_2WEEKS,
        intensity_columns=INTENSITY_2WEEKS,
        behavior_columns=BEHAVIOR_2WEEKS,
        nssi_column=NSSI_2WEEKS,
    ),
    CssrsClinTimePeriod(
        key="last",
        ideation_columns=IDEATION_LAST,
        # Items 6–10 on the clinician form describe the most severe episode (not
        # re-asked for "since last visit"). Intensity is scored for 2weeks and life only.
        intensity_columns=[],
        behavior_columns=BEHAVIOR_LAST,
        nssi_column=NSSI_LAST,
    ),
    CssrsClinTimePeriod(
        key="life",
        ideation_columns=IDEATION_LIFE,
        intensity_columns=INTENSITY_LIFE,
        behavior_columns=BEHAVIOR_LIFE,
        nssi_column=NSSI_LIFE,
    ),
)
