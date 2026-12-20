
import pandas as pd
import numpy as np
from pathlib import Path


def load_dataset(file_path):
    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format.")

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    if len(df.columns) == 0:
        raise ValueError("The dataset has no columns.")

    return df


def detect_column_type(series):
    if pd.api.types.is_bool_dtype(series):
        return "Boolean"

    if pd.api.types.is_numeric_dtype(series):
        return "Numeric"

    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date/Time"

    non_null = series.dropna()

    if len(non_null) > 0:
        converted = pd.to_datetime(
            non_null.astype(str),
            errors="coerce"
        )

        if converted.notna().mean() >= 0.8:
            return "Date/Time"

    return "Categorical"


def generate_basic_profile(df):
    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = df.isnull().sum()
    duplicate_rows = int(df.duplicated().sum())

    column_details = []

    numeric_summary = {}
    categorical_summary = {}

    for column in df.columns:
        series = df[column]
        column_type = detect_column_type(series)

        missing_count = int(series.isnull().sum())
        missing_percentage = (
            round((missing_count / total_rows) * 100, 2)
            if total_rows > 0 else 0
        )

        details = {
            "column_name": str(column),
            "data_type": str(series.dtype),
            "detected_type": column_type,
            "missing_values": missing_count,
            "missing_percentage": missing_percentage,
            "unique_values": int(series.nunique(dropna=True))
        }

        column_details.append(details)

        if column_type == "Numeric":
            numeric_series = pd.to_numeric(
                series, errors="coerce"
            ).dropna()

            if len(numeric_series) > 0:
                numeric_summary[str(column)] = {
                    "count": int(numeric_series.count()),
                    "mean": round(float(numeric_series.mean()), 3),
                    "median": round(float(numeric_series.median()), 3),
                    "minimum": round(float(numeric_series.min()), 3),
                    "maximum": round(float(numeric_series.max()), 3),
                    "std": round(float(numeric_series.std()), 3)
                    if len(numeric_series) > 1 else 0
                }

        elif column_type == "Categorical":
            values = series.dropna()

            top_values = values.astype(str).value_counts().head(5)

            categorical_summary[str(column)] = {
                "unique_values": int(values.nunique()),
                "most_frequent_value": (
                    str(top_values.index[0])
                    if len(top_values) else None
                ),
                "most_frequent_count": (
                    int(top_values.iloc[0])
                    if len(top_values) else 0
                ),
                "top_values": {
                    str(key): int(value)
                    for key, value in top_values.items()
                }
            }

    profile = {
        "total_rows": int(total_rows),
        "total_columns": int(total_columns),
        "column_names": [str(col) for col in df.columns],
        "missing_values": {
            str(col): int(value)
            for col, value in missing_values.items()
        },
        "total_missing_values": int(missing_values.sum()),
        "duplicate_rows": duplicate_rows,
        "data_types": {
            str(col): str(dtype)
            for col, dtype in df.dtypes.items()
        },
        "column_details": column_details,
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "memory_usage_mb": round(
            float(df.memory_usage(deep=True).sum()) / (1024 ** 2),
            3
        )
    }

    return profile


def get_dataset_preview(df, limit=10):
    preview = df.head(limit).copy()

    preview = preview.astype(object).where(
        pd.notna(preview),
        None
    )

    return preview.to_dict(orient="records")
