
import pandas as pd

from services.dataset_service import generate_basic_profile
from services.insights_service import generate_insights


def generate_report_data(df, filename):
    """Prepare dataset information for the downloadable report."""

    profile = generate_basic_profile(df)
    insights = generate_insights(df)

    numeric_summary = []

    for column, values in profile["numeric_summary"].items():
        numeric_summary.append({
            "column": column,
            "count": values["count"],
            "mean": values["mean"],
            "median": values["median"],
            "minimum": values["minimum"],
            "maximum": values["maximum"],
            "std": values["std"]
        })

    categorical_summary = []

    for column, values in profile["categorical_summary"].items():
        categorical_summary.append({
            "column": column,
            "unique_values": values["unique_values"],
            "most_frequent_value": values["most_frequent_value"],
            "most_frequent_count": values["most_frequent_count"]
        })

    return {
        "filename": filename,
        "total_rows": profile["total_rows"],
        "total_columns": profile["total_columns"],
        "total_missing": profile["total_missing_values"],
        "duplicate_rows": profile["duplicate_rows"],
        "memory_usage": profile["memory_usage_mb"],
        "column_details": profile["column_details"],
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "insights": insights
    }
