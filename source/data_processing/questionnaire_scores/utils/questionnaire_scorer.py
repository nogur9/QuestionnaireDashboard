from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence, Tuple, Type

import numpy as np
import pandas as pd



class QuestionnaireScorer:
    """
    Base class for computing questionnaire scores.

    Responsibilities:
    - Handle reverse-coded items given min/max score.
    - Apply a missingness threshold per score / subscale.
    - Delegate the core aggregation logic to subclasses via _calculate_aggregated_score.

  missing_threshold semantics:
    - ``> 0``: invalidate the score when the share of missing items exceeds this value
      (e.g. ``0.2`` allows up to 20% missing).
    - ``0`` (default): only invalidate when *all* items are missing. Partial missing
      values are still aggregated (pandas ``skipna=True`` on sum/mean).
    """

    def __init__(
        self,
        name: str,
        columns: Sequence[str],
        reversed_columns: Sequence[str] | None = None,
        clusters: Dict[str, Sequence[str]] | None = None,
        min_score: float | None = None,
        max_score: float | None = None,
        missing_threshold: float = 1,
        thresholds: Dict[str, Dict[str, Any]] | None = None,
        skip_main_score: bool = False,
        score_name: str | None = None,
        additional_scorer_class: Type["QuestionnaireScorer"] | None = None,
        additional_score_suffix: str | None = None,
    ):
        self.name = name
        self.columns = list(columns)
        self.reversed_columns = list(reversed_columns or [])
        self.clusters = dict(clusters or {})
        self.min_score = min_score
        self.max_score = max_score
        self.missing_threshold = missing_threshold
        self.thresholds = dict(thresholds or {})
        self.skip_main_score = skip_main_score
        self.score_name = score_name
        self.additional_scorer_class = additional_scorer_class
        self.additional_score_suffix = additional_score_suffix

        from source.data_processing.questionnaire_scores.utils.predefined_scorers import CSSRS_ScorerBase

        if issubclass(type(self), CSSRS_ScorerBase):  # CSSRS have different threshold
            self.missing_threshold /= 3

        self._validate_reverse_cols()

    def _validate_reverse_cols(self) -> None:
        if self.reversed_columns:

            assert (
                self.min_score is not None and self.max_score is not None
            ), f"min_score and max_score must be set when using reversed_columns. {self.name = }"

    def compute_scores(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Compute main score and subscale scores for this questionnaire.

        Returns:
            (updated_df, score_columns)
        """
        df = df.copy()
        output_columns: List[str] = []

        df = self._reverse_items(df)

        if not self.skip_main_score:
            main_score_column = self._get_main_score_column()
            print(f"{self.name = }")
            score_values = self._calculate_aggregated_score(df, self.columns)

            if main_score_column not in df.columns:
                df[main_score_column] = score_values
                df = self._apply_missing_threshold(df, main_score_column, self.columns)
            else:
                df[f'{main_score_column}_dummy'] = score_values
                df = self._apply_missing_threshold(df, f'{main_score_column}_dummy', self.columns)
                df[main_score_column] = df[main_score_column].fillna(df[f'{main_score_column}_dummy'])
                df = df.drop(columns=f'{main_score_column}_dummy')


            output_columns.append(main_score_column)

            if self.additional_scorer_class is not None:
                additional_column = self._derive_score_column(
                    main_score_column, self._get_additional_score_suffix()
                )
                additional_scorer = self._build_additional_scorer()

                additional_score_values = additional_scorer._calculate_aggregated_score(
                    df, self.columns
                )
                if additional_column not in df.columns:
                    df[additional_column] = additional_score_values
                    df = self._apply_missing_threshold(df, additional_column, self.columns)
                else:
                    df[f'{additional_column}_dummy'] = additional_score_values
                    df = self._apply_missing_threshold(df, f'{additional_column}_dummy', self.columns)
                    df[additional_column] = df[additional_column].fillna(df[f'{additional_column}_dummy'])
                    df = df.drop(columns=f'{additional_column}_dummy')

                output_columns.append(additional_column)

        df, subscale_columns = self._calculate_subscales(df)
        output_columns.extend(subscale_columns)
        df = self._reverse_items(df)  # return items to original coding

        return df, output_columns

    def _reverse_items(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Reverse-score selected items in-place (1 <-> max, etc.).
        """
        if not self.reversed_columns:
            return df

        existing_cols = [c for c in self.reversed_columns if c in df.columns]
        if not existing_cols:
            return df

        df[existing_cols] = self.max_score - df[existing_cols] + self.min_score
        return df

    def _apply_missing_threshold(
        self, df: pd.DataFrame, score_column: str, columns: Iterable[str]
    ) -> pd.DataFrame:
        columns = [c for c in columns if c in df.columns]
        if not columns:
            return df

        if self.missing_threshold > 0:
            missing_ratio_column = self._get_missing_ratio_column(score_column)
            df[missing_ratio_column] = self._calculate_missing_ratio(df, list(columns))
            df.loc[df[missing_ratio_column] > self.missing_threshold, score_column] = np.nan
            df = df.drop(columns=missing_ratio_column)
        else:
            df.loc[df[columns].isna().all(axis=1), score_column] = np.nan
        return df


    # ToDo: add overriding in this function too
    def _calculate_subscales(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        subscale_columns: List[str] = []
        for subscale_name, subscale_items in self.clusters.items():
            df[subscale_name] = self._calculate_aggregated_score(df, subscale_items)
            df = self._apply_missing_threshold(df, subscale_name, subscale_items)
            subscale_columns.append(subscale_name)

            if self.additional_scorer_class is not None:
                suffix = self._get_additional_score_suffix()
                additional_column = self._derive_score_column(subscale_name, suffix)
                additional_scorer = self._build_additional_scorer()
                df[additional_column] = additional_scorer._calculate_aggregated_score(
                    df, subscale_items
                )
                df = self._apply_missing_threshold(
                    df, additional_column, subscale_items
                )
                subscale_columns.append(additional_column)

        return df, subscale_columns

    @staticmethod
    def _calculate_missing_ratio(df: pd.DataFrame, columns: Sequence[str]) -> pd.Series:
        missing_values_sum = df[columns].isnull().sum(axis=1)
        return missing_values_sum / len(columns)

    def _calculate_aggregated_score(
        self, df: pd.DataFrame, columns: Sequence[str]
    ) -> pd.Series:
        """
        Subclasses must implement the actual aggregation over `columns`
        (e.g. sum, mean, custom weighted scores, etc.).
        """
        raise NotImplementedError(
            "Each questionnaire scorer must implement `_calculate_aggregated_score`."
        )

    def _get_main_score_column(self) -> str:
        if self.score_name:
            return self.score_name
        return f"{self.name}_score"

    def get_primary_score_column(self) -> str | None:
        """Return the main score column name, or None when skip_main_score is set."""
        if self.skip_main_score:
            return None
        return self._get_main_score_column()

    def _get_additional_score_suffix(self) -> str:
        if self.additional_score_suffix:
            return self.additional_score_suffix
        if self.additional_scorer_class is not None:
            return self.additional_scorer_class.__name__.removesuffix("_Scorer").lower()
        return "additional"

    @staticmethod
    def _derive_score_column(base_column: str, suffix: str) -> str:
        base = base_column.removesuffix("_score")
        return f"{base}_{suffix}_score"

    def _build_additional_scorer(self) -> "QuestionnaireScorer":
        assert self.additional_scorer_class is not None
        return self.additional_scorer_class(
            name=self.name,
            columns=self.columns,
            reversed_columns=self.reversed_columns,
            clusters={},
            min_score=self.min_score,
            max_score=self.max_score,
            missing_threshold=self.missing_threshold,
            skip_main_score=True,
        )

    def _get_missing_ratio_column(self, score_column: str) -> str:
        return f"{score_column}_missing_ratio"

    def _get_reverse_column_name(self, column: str) -> str:
        return f"{column}_reverse"
