
import pandas as pd
import numpy as np


def is_identifier(column, series):
    """Identify columns that represent IDs rather than measurements."""
    name = str(column).lower().replace("_", "").replace(" ", "")

    id_keywords = [
        "id", "invoice", "stockcode", "postcode",
        "zipcode", "reference", "serial", "transaction"
    ]

    if any(keyword in name for keyword in id_keywords):
        return True

    if series.nunique(dropna=True) > len(series) * 0.90:
        return True

    return False


def is_date_column(column, series):
    """Identify date and time columns."""
    name = str(column).lower()

    if any(word in name for word in ["date", "time", "timestamp"]):
        return True

    if pd.api.types.is_datetime64_any_dtype(series):
        return True

    return False


def generate_insights(df):
    insights = []

    rows, columns = df.shape

    def add(category, title, description, kind="info"):
        insights.append({
            "category": category,
            "title": title,
            "description": description,
            "type": kind
        })

    # 1. Dataset overview
    add(
        "Dataset Overview",
        "Dataset successfully analyzed",
        f"The dataset contains {rows:,} records and {columns:,} columns."
    )

    # 2. Missing values
    missing = df.isnull().sum()
    total_missing = int(missing.sum())

    if total_missing:
        highest_column = missing.idxmax()
        highest_count = int(missing.max())
        percentage = highest_count / rows * 100 if rows else 0

        add(
            "Data Quality",
            "Missing values detected",
            f"There are {total_missing:,} missing cells. "
            f"'{highest_column}' has the most: {highest_count:,} "
            f"({percentage:.2f}%).",
            "warning"
        )
    else:
        add(
            "Data Quality",
            "No missing values",
            "No missing cells were detected.",
            "success"
        )

    # 3. Duplicate records
    duplicates = int(df.duplicated().sum())

    if duplicates:
        add(
            "Data Quality",
            "Duplicate records found",
            f"{duplicates:,} duplicate rows were detected. "
            "Review them before deciding whether to remove them.",
            "warning"
        )
    else:
        add(
            "Data Quality",
            "No duplicate records",
            "No completely duplicated rows were detected.",
            "success"
        )

    # 4. Identify column types
    numeric_columns = []
    categorical_columns = []
    date_columns = []
    identifier_columns = []

    for column in df.columns:
        series = df[column]

        if is_identifier(column, series):
            identifier_columns.append(column)
        elif is_date_column(column, series):
            date_columns.append(column)
        elif pd.api.types.is_numeric_dtype(series):
            numeric_columns.append(column)
        elif (
            pd.api.types.is_object_dtype(series)
            or isinstance(series.dtype, pd.CategoricalDtype)
            or pd.api.types.is_bool_dtype(series)
        ):
            categorical_columns.append(column)

    # 5. Identifier observations
    if identifier_columns:
        add(
            "Column Detection",
            "Identifier columns excluded",
            "The following columns appear to contain identifiers "
            "and are excluded from numerical analysis: "
            + ", ".join(map(str, identifier_columns)) + "."
        )

    # 6. Date observations
    for column in date_columns[:3]:
        dates = pd.to_datetime(df[column], errors="coerce").dropna()

        if not dates.empty:
            add(
                "Time Analysis",
                f"{column}: Date range",
                f"Recorded dates range from "
                f"{dates.min().strftime('%Y-%m-%d')} to "
                f"{dates.max().strftime('%Y-%m-%d')}."
            )

    # 7. Numeric summaries and possible anomalies
    for column in numeric_columns[:6]:
        values = pd.to_numeric(
            df[column], errors="coerce"
        ).dropna()

        if values.empty:
            continue

        mean_value = float(values.mean())
        median_value = float(values.median())

        add(
            "Numerical Analysis",
            f"{column}: Statistical summary",
            f"Mean: {mean_value:,.2f}; "
            f"Median: {median_value:,.2f}; "
            f"Minimum: {values.min():,.2f}; "
            f"Maximum: {values.max():,.2f}."
        )

        # Negative value check
        negative_count = int((values < 0).sum())

        if negative_count:
            add(
                "Anomaly Detection",
                f"{column}: Negative values detected",
                f"{negative_count:,} records contain negative values. "
                "Check whether these represent returns, adjustments "
                "or invalid entries.",
                "warning"
            )

        # IQR-based outlier detection
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        if iqr > 0:
            lower_limit = q1 - 1.5 * iqr
            upper_limit = q3 + 1.5 * iqr

            outlier_count = int(
                ((values < lower_limit) | (values > upper_limit)).sum()
            )

            if outlier_count:
                outlier_percentage = (
                    outlier_count / len(values) * 100
                )

                add(
                    "Anomaly Detection",
                    f"{column}: Potential outliers",
                    f"{outlier_count:,} values "
                    f"({outlier_percentage:.2f}%) fall outside "
                    "the IQR-based range. Investigate before removing.",
                    "warning"
                )

    # 8. Categorical analysis
    for column in categorical_columns[:6]:
        values = df[column].dropna().astype(str)

        if values.empty:
            continue

        counts = values.value_counts()
        top_value = counts.index[0]
        top_count = int(counts.iloc[0])
        percentage = top_count / len(values) * 100

        add(
            "Categorical Analysis",
            f"{column}: Most frequent category",
            f"'{top_value}' occurs {top_count:,} times "
            f"({percentage:.2f}% of non-missing records)."
        )

        if percentage >= 80:
            add(
                "Business Pattern",
                f"{column}: High category concentration",
                f"'{top_value}' represents {percentage:.2f}% "
                "of the available values. The distribution is "
                "strongly concentrated in this category.",
                "warning"
            )

    # 9. Numeric correlations, excluding identifiers
    if len(numeric_columns) >= 2:
        correlation = df[numeric_columns].corr()

        for i in range(len(numeric_columns)):
            for j in range(i + 1, len(numeric_columns)):
                value = correlation.iloc[i, j]

                if pd.notna(value) and abs(value) >= 0.70:
                    direction = (
                        "positive" if value > 0 else "negative"
                    )

                    add(
                        "Relationship Analysis",
                        "Strong numerical correlation",
                        f"'{numeric_columns[i]}' and "
                        f"'{numeric_columns[j]}' have a "
                        f"{direction} correlation of {value:.2f}. "
                        "Correlation does not imply causation."
                    )

    return insights
