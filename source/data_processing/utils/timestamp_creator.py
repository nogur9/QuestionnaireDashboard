import pandas as pd

from source.consts.standard_names import TIMESTAMP_COLUMN_NAME

# Extra visit-day fields that are not named *_timestamp.
_EXTRA_VISIT_TIMESTAMP_COLUMNS: tuple[str, ...] = ("visit_date_stu",)
# ER-referral / opening complaint date — not when the visit forms were filled.
_EXCLUDED_VISIT_TIMESTAMP_COLUMNS: frozenset[str] = frozenset({"complaint_date"})


class TimestampCreator:
    """
    Create a unified timestamp column **before** splitting into measurement times.

    Behaviour:
    - Looks for all columns whose name ends with ``"_timestamp"``, plus ``visit_date_stu``.
    - Drops ``complaint_date`` (ER-referral time, not visit clock).
    - Converts each of these columns to ``datetime`` (invalid values become ``NaT``).
    - For each row, takes the **earliest (minimum) non-null timestamp** across those
      columns and stores it in ``self.timestamp_column``.
    """

    def __init__(self, timestamp_column: str = TIMESTAMP_COLUMN_NAME):
        self.timestamp_column = timestamp_column

    def _visit_timestamp_columns(self, df: pd.DataFrame) -> list[str]:
        timestamp_columns = [col for col in df.columns if col.endswith("_timestamp")]
        timestamp_columns.extend(
            col for col in _EXTRA_VISIT_TIMESTAMP_COLUMNS if col in df.columns
        )
        return [
            col
            for col in timestamp_columns
            if col not in _EXCLUDED_VISIT_TIMESTAMP_COLUMNS
        ]

    def get(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        timestamp_columns = self._visit_timestamp_columns(df)

        # If there are no timestamp columns, just create an all-NaT column and return
        if not timestamp_columns:
            df[self.timestamp_column] = pd.NaT
            return df

        # Ensure all candidate columns are proper datetimes
        for col in timestamp_columns:
            df[col] = df[col].apply(self.convert_to_datetime)

        df[timestamp_columns] = df[timestamp_columns].mask(df[timestamp_columns] < pd.Timestamp("2000-01-01"))

        # For each row, choose the earliest non-null timestamp across all *_timestamp columns
        df[self.timestamp_column] = df[timestamp_columns].min(axis=1)

        return df

    @staticmethod
    def convert_to_datetime(date_str):

        if pd.isna(date_str): return pd.NaT
        if pd.notna(pd.to_numeric(date_str, errors='coerce')): return pd.NaT
        try:
            # ex. r"1/7/2025  5:24:57 PM"
            return pd.to_datetime(date_str, format=r'%m/%d/%Y %H:%M:%S %p')
        except ValueError:
            try:
                # ex. 1/19/2020
                return pd.to_datetime(date_str, format=r'%m/%d/%Y')
            except ValueError:
                try:
                    return pd.to_datetime(date_str.split(" ")[0], errors='coerce')
                except AttributeError:
                    return pd.NaT
            #
            # except TypeError:
            #     print(f"{date_str = }")



    @staticmethod
    def is_datetime_column(col_name):
        is_timestamp = 'timestamp' in col_name
        is_date = 'date' in col_name
        return is_timestamp or is_date


