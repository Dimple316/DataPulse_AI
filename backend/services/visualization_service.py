
import pandas as pd
import plotly.express as px  # type: ignore[reportMissingImports]


def generate_visualizations(df):
    """
    Automatically generate charts based on the uploaded dataset.
    Supports different CSV and Excel datasets.
    """

    charts = []

    # 1. Identify numeric and categorical columns
    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # 2. Numeric column distributions
    for column in numeric_columns[:4]:

        values = df[column].dropna()

        if len(values) == 0:
            continue

        fig = px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}",
            nbins=30,
            template="plotly_white",
            color_discrete_sequence=["#0caaa4"]
        )

        fig.update_layout(
            title_x=0.02,
            margin=dict(l=40, r=25, t=65, b=40),
            height=350
        )

        charts.append({
            "title": f"{column} Distribution",
            "description": f"Frequency distribution of {column}.",
            "figure": fig.to_json()
        })

    # 3. Categorical column analysis
    for column in categorical_columns[:4]:

        values = df[column].dropna().astype(str)

        if values.empty:
            continue

        counts = (
            values.value_counts()
            .head(10)
            .reset_index()
        )

        counts.columns = [column, "Count"]

        fig = px.bar(
            counts,
            x=column,
            y="Count",
            title=f"Top values in {column}",
            template="plotly_white",
            color_discrete_sequence=["#0caaa4"]
        )

        fig.update_layout(
            title_x=0.02,
            margin=dict(l=40, r=25, t=65, b=80),
            height=350,
            xaxis_title=column,
            yaxis_title="Records"
        )

        charts.append({
            "title": f"{column} Analysis",
            "description": f"Top 10 most frequent values in {column}.",
            "figure": fig.to_json()
        })

    # 4. Numeric correlation heatmap
    if len(numeric_columns) >= 2:

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="Teal",
            title="Numerical Feature Correlation",
            aspect="auto"
        )

        fig.update_layout(
            title_x=0.02,
            height=450,
            margin=dict(l=40, r=25, t=65, b=40)
        )

        charts.append({
            "title": "Correlation Heatmap",
            "description": "Shows relationships between numeric columns.",
            "figure": fig.to_json()
        })

    return charts
