import time

import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


MAX_ROWS = 3000
MAX_CLASSES = 20


def train_model(df, target, task):

    start_time = time.time()

    # --------------------------------
    # VALIDATION
    # --------------------------------

    if target not in df.columns:
        raise ValueError("Selected target column does not exist.")

    if task not in ["classification", "regression"]:
        raise ValueError("Choose classification or regression.")

    data = df.dropna(subset=[target]).copy()

    if len(data) < 30:
        raise ValueError("At least 30 valid records are required.")

    # --------------------------------
    # LIMIT DATASET SIZE
    # --------------------------------

    if len(data) > MAX_ROWS:
        data = data.sample(
            n=MAX_ROWS,
            random_state=42
        )

    X = data.drop(columns=[target])
    y = data[target]

    # --------------------------------
    # REMOVE UNUSABLE FEATURES
    # --------------------------------

    X = X.loc[:, X.nunique(dropna=True) > 1]

    if X.empty:
        raise ValueError("No useful feature columns are available.")

    # Remove likely identifiers
    id_keywords = [
        "customerid",
        "invoice",
        "transactionid",
        "recordid",
        "serialnumber",
        "uniquekey"
    ]

    id_columns = [
        col for col in X.columns
        if any(
            word in str(col).lower().replace("_", "").replace(" ", "")
            for word in id_keywords
        )
    ]

    X = X.drop(columns=id_columns, errors="ignore")

    # Remove columns with extremely high uniqueness
    high_cardinality = []

    for col in X.columns:

        if (
            X[col].dtype == "object"
            and X[col].nunique(dropna=True) > 100
            and X[col].nunique(dropna=True) / len(X) > 0.50
        ):
            high_cardinality.append(col)

    X = X.drop(columns=high_cardinality, errors="ignore")

    if X.empty:
        raise ValueError("No usable feature columns remain.")

    # --------------------------------
    # PREPARE TARGET
    # --------------------------------

    if task == "classification":

        y = y.astype(str)

        if y.nunique() < 2:
            raise ValueError(
                "Classification requires at least two classes."
            )

        if y.nunique() > MAX_CLASSES:
            raise ValueError(
                f"Classification supports a maximum of {MAX_CLASSES} classes."
            )

        if y.value_counts().min() < 2:
            raise ValueError(
                "Each target category must have at least two records."
            )

        stratify = y

    else:

        y = pd.to_numeric(y, errors="coerce")

        valid = y.notna()

        X = X.loc[valid]
        y = y.loc[valid]

        if len(y) < 30:
            raise ValueError(
                "Not enough valid numerical target values."
            )

        stratify = None

    # --------------------------------
    # DETECT FEATURE TYPES
    # --------------------------------

    numeric_features = X.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_features = [
        col for col in X.columns
        if col not in numeric_features
    ]

    transformers = []

    if numeric_features:

        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ])

        transformers.append(
            ("numeric", numeric_pipeline, numeric_features)
        )

    if categorical_features:

        categorical_pipeline = Pipeline([
            (
                "imputer",
                SimpleImputer(strategy="most_frequent")
            ),
            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore",
                    min_frequency=5,
                    max_categories=30
                )
            )
        ])

        transformers.append(
            ("categorical", categorical_pipeline, categorical_features)
        )

    if not transformers:
        raise ValueError("No supported features were found.")

    preprocessor = ColumnTransformer(transformers)

    # --------------------------------
    # SELECT MODEL
    # --------------------------------

    if task == "classification":

        model = RandomForestClassifier(
            n_estimators=40,
            max_depth=12,
            min_samples_leaf=2,
            max_features="sqrt",
            random_state=42,
            n_jobs=-1
        )

    else:

        model = RandomForestRegressor(
            n_estimators=40,
            max_depth=12,
            min_samples_leaf=2,
            max_features="sqrt",
            random_state=42,
            n_jobs=-1
        )

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    # --------------------------------
    # TRAIN / TEST SPLIT
    # --------------------------------

    test_size = 0.20

    if task == "classification":

        number_of_classes = y.nunique()

        test_count = max(
            int(np.ceil(len(y) * test_size)),
            number_of_classes
        )

        train_count = len(y) - test_count

        if train_count < number_of_classes:
            raise ValueError(
                "Not enough records to split all classes into training "
                "and testing sets."
            )

        test_size = test_count

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=42,
        stratify=stratify
    )

    # --------------------------------
    # TRAIN MODEL
    # --------------------------------

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    # --------------------------------
    # EVALUATION
    # --------------------------------

    if task == "classification":

        metrics = {
            "accuracy": round(
                accuracy_score(y_test, predictions) * 100, 2
            ),

            "f1_score": round(
                f1_score(
                    y_test,
                    predictions,
                    average="weighted",
                    zero_division=0
                ) * 100, 2
            )
        }

    else:

        metrics = {
            "mae": round(
                mean_absolute_error(y_test, predictions), 3
            ),

            "rmse": round(
                float(
                    np.sqrt(
                        mean_squared_error(y_test, predictions)
                    )
                ), 3
            ),

            "r2": round(
                r2_score(y_test, predictions), 3
            )
        }

    # --------------------------------
    # SAMPLE PREDICTIONS
    # --------------------------------

    sample_results = []

    for actual, predicted in zip(
        y_test.iloc[:10],
        predictions[:10]
    ):

        sample_results.append({
            "actual": str(actual),
            "predicted": str(predicted)
        })

    training_time = round(
        time.time() - start_time, 2
    )

    # --------------------------------
    # RETURN RESULTS
    # --------------------------------

    return {
        "task": task,
        "target": str(target),

        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),

        "feature_count": int(X.shape[1]),

        "metrics": metrics,

        "predictions": sample_results,

        "training_time": training_time
    }