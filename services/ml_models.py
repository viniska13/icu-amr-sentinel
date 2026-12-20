import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

MODEL_NAMES = ["Random Forest", "Logistic Regression"]


def guess_column(columns, keywords, exclude=()):
    for kw in keywords:
        for col in columns:
            name = str(col).lower().replace("_", " ")
            if kw in name and not any(bad in name for bad in exclude):
                return col
    return None


def make_synthetic_target(series):
    text = series.astype(str).str.strip().str.upper()
    resistant = {"R", "RESISTANT"}
    not_resistant = {"S", "I", "SUSCEPTIBLE", "INTERMEDIATE", "SENSITIVE"}
    target = pd.Series(np.nan, index=series.index)
    target[text.isin(resistant)] = 1
    target[text.isin(not_resistant)] = 0
    return target


def make_who_target(df, resistant_col, tested_col, threshold):
    resistant = pd.to_numeric(df[resistant_col], errors="coerce")
    tested = pd.to_numeric(df[tested_col], errors="coerce")
    pct = (resistant / tested.where(tested > 0)) * 100
    target = pd.Series(np.nan, index=df.index)
    valid = pct.notna()
    target[valid] = (pct[valid] >= threshold).astype(int)
    return target, pct


def build_pipeline(model_name, feature_cols):
    encoder = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), feature_cols)]
    )
    if model_name == "Random Forest":
        model = RandomForestClassifier(
            n_estimators=200, random_state=42, class_weight="balanced"
        )
    else:
        model = LogisticRegression(max_iter=1000, class_weight="balanced")
    return Pipeline([("prep", encoder), ("model", model)])


def train_and_evaluate(df, feature_cols, target):
    data = df[feature_cols].astype(str).copy()
    data["_target"] = target
    data = data.dropna(subset=["_target"])
    y = data["_target"].astype(int)
    X = data[feature_cols]
    if y.nunique() < 2:
        raise ValueError("Only one class found in the target. Change the target or threshold.")
    stratify = y if y.value_counts().min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )
    rows, fitted, matrices = [], {}, {}
    for name in MODEL_NAMES:
        pipe = build_pipeline(name, feature_cols)
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        rows.append(
            {
                "Model": name,
                "Accuracy": round(accuracy_score(y_test, pred), 3),
                "Precision": round(precision_score(y_test, pred, zero_division=0), 3),
                "Recall": round(recall_score(y_test, pred, zero_division=0), 3),
                "F1-score": round(f1_score(y_test, pred, zero_division=0), 3),
            }
        )
        fitted[name] = pipe
        matrices[name] = pd.DataFrame(
            confusion_matrix(y_test, pred, labels=[0, 1]),
            index=["Actual: Not resistant", "Actual: Resistant"],
            columns=["Predicted: Not resistant", "Predicted: Resistant"],
        )
    info = {
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "resistant_share": round(float(y.mean()) * 100, 1),
    }
    return pd.DataFrame(rows), fitted, matrices, info


def feature_importance(pipe, feature_cols):
    names = pipe.named_steps["prep"].get_feature_names_out()
    values = pipe.named_steps["model"].feature_importances_
    totals = {col: 0.0 for col in feature_cols}
    ordered = sorted(feature_cols, key=len, reverse=True)
    for name, value in zip(names, values):
        for col in ordered:
            if name.startswith("cat__" + col + "_"):
                totals[col] += float(value)
                break
    out = pd.DataFrame({"Feature": list(totals), "Importance": list(totals.values())})
    return out.sort_values("Importance", ascending=False).set_index("Feature")


def predict_one(fitted, feature_cols, values):
    row = pd.DataFrame([{c: str(values[c]) for c in feature_cols}])
    out = []
    for name, pipe in fitted.items():
        proba = float(pipe.predict_proba(row)[0][1])
        out.append(
            {
                "Model": name,
                "Prediction": "Resistant" if proba >= 0.5 else "Not resistant",
                "Probability of resistance": round(proba, 3),
            }
        )
    return pd.DataFrame(out)

from sklearn.model_selection import StratifiedKFold, cross_validate


def cross_validate_models(df, feature_cols, target, folds=5):
    data = df[feature_cols].astype(str).copy()
    data["_target"] = target
    data = data.dropna(subset=["_target"])
    y = data["_target"].astype(int)
    X = data[feature_cols]
    splits = int(min(folds, y.value_counts().min()))
    if y.nunique() < 2 or splits < 2:
        raise ValueError("Not enough rows in each class for cross-validation.")
    cv = StratifiedKFold(n_splits=splits, shuffle=True, random_state=42)
    scoring = {
        "Accuracy": "accuracy",
        "Precision": "precision",
        "Recall": "recall",
        "F1-score": "f1",
    }
    rows = []
    for name in MODEL_NAMES:
        scores = cross_validate(
            build_pipeline(name, feature_cols), X, y, cv=cv, scoring=scoring
        )
        row = {"Model": name, "Folds": splits}
        for label in scoring:
            vals = scores["test_" + label]
            row[label] = format(vals.mean(), ".3f") + " +/- " + format(vals.std(), ".3f")
        rows.append(row)
    return pd.DataFrame(rows)