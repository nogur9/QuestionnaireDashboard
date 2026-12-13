from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np
import pandas as pd

from source.data_processing.questionnaire_scores.utils.questionnaire_scorer import QuestionnaireScorer
from sklearn.preprocessing import MinMaxScaler, StandardScaler


class CustomScorer(QuestionnaireScorer):
    def __init__(
        self,
        score_columns,
        score_name,
        reverse_columns=None,
        max_score=0,
        normalization='MinMax',
    ):
        self.normalization = normalization
        self.reverse_columns = reverse_columns
        self.max_score = max_score

        super().__init__(
            score_name,
            score_columns,
            reversed_columns=self.reverse_columns,
            max_score=self.max_score,
        )


    def _calculate_aggregated_score(self, df, columns):

        if self.normalization == 'z-score':
            from sklearn.preprocessing import StandardScaler

            scaler = StandardScaler()

        elif self.normalization == 'MinMax':
            from sklearn.preprocessing import MinMaxScaler

            scaler = MinMaxScaler()

        elif self.normalization == 'None':
            scaler = None
        else:
            raise ValueError("missing normalization method")
        if scaler is None:
            normalized_df = df.copy()
        else:
            normalized_values = scaler.fit_transform(df[columns])
            normalized_df = df.copy()
            normalized_df[columns] = normalized_values

        return normalized_df[columns].mean(axis=1, skipna=True)



class SumScorer(QuestionnaireScorer):
    def __init__(self, **params):
        super().__init__(**params)

    def _calculate_aggregated_score(self, df, columns):
        return df[columns].sum(axis=1, skipna=True)


class AverageScorer(QuestionnaireScorer):
    def __init__(self, **params):
        super().__init__(**params)

    def _calculate_aggregated_score(self, df, columns):
        return df[columns].mean(axis=1, skipna=True)


class SciBinaryScorer(AverageScorer):
    """
    SCI questionnaires: average main/subscale scores, optional sum via additional scorer,
    plus per-item, per-subscale, and questionnaire-level binary scores (0-2=no, 3-4=yes).
    """

    BINARY_SUFFIX = "_binary"
    YES_THRESHOLD = 3

    def _get_final_binary_score_name(self) -> str:
        return f"{self.name}_binary_score"

    @staticmethod
    def _item_to_binary(series: pd.Series) -> pd.Series:
        return series.apply(
            lambda value: np.nan if pd.isna(value) else (1 if value >= SciBinaryScorer.YES_THRESHOLD else 0)
        )

    def _compute_item_binary_columns(
        self, df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, List[str]]:
        columns = [column for column in self.columns if column in df.columns]
        output_columns: List[str] = []
        for column in columns:
            binary_column = f"{column}{self.BINARY_SUFFIX}"
            df[binary_column] = self._item_to_binary(df[column])
            output_columns.append(binary_column)
        return df, output_columns

    def _compute_subscale_binary_columns(
        self, df: pd.DataFrame, item_binary_columns: Sequence[str]
    ) -> Tuple[pd.DataFrame, List[str]]:
        output_columns: List[str] = []
        item_to_binary = {
            column.removesuffix(self.BINARY_SUFFIX): column for column in item_binary_columns
        }
        for subscale_name, subscale_items in self.clusters.items():
            binary_items = [
                item_to_binary[item] for item in subscale_items if item in item_to_binary
            ]
            if not binary_items:
                continue
            subscale_binary_column = f"{subscale_name}{self.BINARY_SUFFIX}"
            df[subscale_binary_column] = df[binary_items].max(axis=1, skipna=True)
            output_columns.append(subscale_binary_column)
        return df, output_columns

    def _compute_final_binary_score(
        self, df: pd.DataFrame, subscale_binary_columns: Sequence[str]
    ) -> Tuple[pd.DataFrame, List[str]]:
        if not subscale_binary_columns:
            return df, []
        final_binary_score_name = self._get_final_binary_score_name()
        df[final_binary_score_name] = df[list(subscale_binary_columns)].min(
            axis=1, skipna=True
        )
        return df, [final_binary_score_name]

    def compute_scores(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df, output_columns = super().compute_scores(df)
        df, item_binary_columns = self._compute_item_binary_columns(df)
        df, subscale_binary_columns = self._compute_subscale_binary_columns(
            df, item_binary_columns
        )
        df, final_binary_columns = self._compute_final_binary_score(
            df, subscale_binary_columns
        )
        output_columns.extend(
            item_binary_columns + subscale_binary_columns + final_binary_columns
        )
        return df, output_columns


SciAfCaScorer = SciBinaryScorer


class SasScorer(QuestionnaireScorer):
    """SAS mean score; response option 6 ('cannot answer') is excluded from the average."""

    EXCLUDED_VALUE = 6

    def __init__(self, **params):
        super().__init__(**params)

    def _mask_excluded_values(self, df, columns):
        values = df[columns].copy()
        return values.mask(values == self.EXCLUDED_VALUE)

    def _calculate_aggregated_score(self, df, columns):
        return self._mask_excluded_values(df, columns).mean(axis=1, skipna=True)

    @staticmethod
    def _calculate_missing_ratio(df, columns):
        values = df[columns]
        missing_or_excluded = values.isnull() | (values == SasScorer.EXCLUDED_VALUE)
        return missing_or_excluded.sum(axis=1) / len(columns)


class SingleItemScorer(QuestionnaireScorer):
    def __init__(self, **params):
        super().__init__(**params)

    def _calculate_aggregated_score(self, df, columns):
        return df[columns[0]]


class CSSRS_ScorerBase(QuestionnaireScorer):
    """
    Shared C-SSRS preprocessing: when items 1–2 are both 0 and items 3+ are missing,
    treat the missing items as 0 (negative screen).
    """
    def __init__(self, six_items = True, **args):
        self.six_items = six_items
        super().__init__(**args)

    def _prepare_cssrs_columns(self, df, columns):
        df = df.copy()
        print(f"{columns = }")
        c1, c2, c3, c4, c5 = columns[:5]

        skipped = df[(df[c1] == 0) & (df[c2] == 0)]
        # assert skipped[[c3, c4, c5]].isna().all().all(), "C_SSRS not skipped data"
        df.loc[(df[c1] == 0) & (df[c2] == 0), [c3, c4, c5]] = 0
        return df


class CSSRS_Risk_Scorer(CSSRS_ScorerBase):
    """
    C-SSRS suicidal behavior (risk) severity: 0 = none, 1 = low, 2 = moderate, 3 = high.
    """

    def _calculate_aggregated_score(self, df, columns):
        if self.six_items and len(columns) < 6:
            raise ValueError(
                "CSSRS_Risk_Scorer expects at least 6 columns (c_ssrs_1 .. c_ssrs_6)."
            )
        elif len(columns) < 5:
            raise ValueError(
                "CSSRS_Risk_Scorer expects at least 5 columns (c_ssrs_1 .. c_ssrs_5)."
            )
        df = df.copy()
        df = self._prepare_cssrs_columns(df, columns)

        c1, c2, c3, c4, c5 = columns[:5]

        if self.six_items:
            c6 = columns[5]
            high = df[[c4, c5, c6]].eq(1).any(axis=1)
        else:
            high = df[[c4, c5]].eq(1).any(axis=1)

        moderate = (~high) & (df[c3] == 1)
        low = (~high) & (~moderate) & ((df[c1] == 1) | (df[c2] == 1))

        return high.astype(int) * 3 + moderate.astype(int) * 2 + low.astype(int) * 1


class CSSRS_Ideation_Scorer(CSSRS_ScorerBase):
    """C-SSRS suicidal ideation severity (max of weighted items 1–5; item 6 forces 5)."""

    def _calculate_aggregated_score(self, df, columns):

        if self.six_items and len(columns) < 6:
            raise ValueError(
                "CSSRS_Risk_Scorer expects at least 6 columns (c_ssrs_1 .. c_ssrs_6)."
            )
        elif len(columns) < 5:
            raise ValueError(
                "CSSRS_Risk_Scorer expects at least 5 columns (c_ssrs_1 .. c_ssrs_5)."
            )
        df = df.copy()
        df = self._prepare_cssrs_columns(df, columns)

        c1, c2, c3, c4, c5 = columns[:5]

        base = (
            df[[c1, c2, c3, c4, c5]]
            .mul([1, 2, 3, 4, 5], axis=1)
            .max(axis=1)
        )

        if self.six_items:
            c6 = columns[5]
            return base.mask(df[c6] == 1, 5)

        else:
            return base

class SWAN_Scorer(QuestionnaireScorer):

    def __init__(self, **params):

        super().__init__(**params)

    def _calculate_aggregated_score(self, df, columns):
        df = df.copy()
        df[columns] = (df[columns] < 2).astype(int)

        return df[columns].sum(axis=1, skipna=True)


class CSSRS_Clinician_Scorer(QuestionnaireScorer):
    """
    Columbia C-SSRS — clinician-rated version (Questionnaire.c_ssrs_clin).

    Scoring follows ScoringandDataAnalysisGuide-for-Clinical-Trials-1.pdf and column
    definitions in cssrs-clin.csv. See cssrs_clin_scoring.py for algorithm details.
    """

    def compute_scores(self, df, columns=None):
        from source.data_processing.questionnaire_scores.computation.c_ssrs.cssrs_clin_scoring import (
            compute_all_clinician_cssrs_scores,
        )

        scores_df, score_columns = compute_all_clinician_cssrs_scores(df)
        result = df.copy()
        for col in score_columns:
            result[col] = scores_df[col]
        return result, score_columns

    def _calculate_aggregated_score(self, df, columns):
        # Not used — this questionnaire overrides compute_scores entirely.
        raise NotImplementedError(
            "CSSRS_Clinician_Scorer uses compute_scores(); do not call aggregation directly."
        )


class MARIS_SF_Scorer(QuestionnaireScorer):

    def __init__(self, **params):
        super().__init__(**params)

    def _calculate_aggregated_score(self, df, columns):
        df = df.copy()
        df[columns] = df[columns] - 1

        return df[columns].sum(axis=1, skipna=True)

