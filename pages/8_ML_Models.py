from pathlib import Path

import pandas as pd
import streamlit as st

try:
    from services.theme import apply_styles
    apply_styles()
except Exception:
    pass

from services.ml_models import (
    MODEL_NAMES,
    feature_importance,
    guess_column,
    make_synthetic_target,
    make_who_target,
    predict_one,
    train_and_evaluate,
)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FILES = {
    "Synthetic ICU dataset": DATA_DIR / "icu_lab_results.csv",
    "WHO GLASS dataset": DATA_DIR / "who_glass_aggregated.csv",
}

st.title("ML Models: Random Forest and Logistic Regression")
st.write(
    "Both models are trained separately on each dataset. Results are a demonstration, "
    "not clinical advice or validated prediction."
)

choice = st.radio("Choose dataset", list(FILES), horizontal=True)
path = FILES[choice]
if not path.exists():
    st.error("File not found: " + str(path))
    st.stop()

df = pd.read_csv(path)
cols = list(df.columns)
st.write("Rows loaded: " + format(len(df), ","))

if choice == "Synthetic ICU dataset":
    guesses = [
        guess_column(cols, ["organism"]),
        guess_column(cols, ["antibiotic", "drug"]),
        guess_column(cols, ["unit", "ward"]),
        guess_column(cols, ["specimen", "sample"]),
    ]
    default_features = [g for g in guesses if g]
    target_guess = guess_column(
        cols, ["susceptib", "interpret", "sir", "result", "status"],
        exclude=("date", "id"),
    )
    target_col = st.selectbox(
        "Result column (S / I / R)", cols,
        index=cols.index(target_guess) if target_guess in cols else 0,
    )
    features = st.multiselect(
        "Input features", [c for c in cols if c != target_col], default=default_features
    )
    st.write("Target: Resistant (R) = 1; Susceptible or Intermediate = 0.")
else:
    res_guess = guess_column(
        cols, ["resistant", "resist"], exclude=("pct", "percent", "%", "rate", "calc")
    )
    tested_guess = guess_column(
        cols, ["interpretable", "ast", "tested", "total"], exclude=("pct", "percent", "%")
    )
    res_col = st.selectbox(
        "Resistant count column", cols,
        index=cols.index(res_guess) if res_guess in cols else 0,
    )
    tested_col = st.selectbox(
        "Interpretable AST count column", cols,
        index=cols.index(tested_guess) if tested_guess in cols else 0,
    )
    threshold = st.slider("High resistance threshold (%)", 10, 90, 50, 5)
    guesses = [
        guess_column(cols, ["country"]),
        guess_column(cols, ["year"]),
        guess_column(cols, ["specimen"]),
        guess_column(cols, ["organism", "bacteria", "pathogen"]),
        guess_column(cols, ["antibiotic", "drug"]),
    ]
    default_features = [g for g in guesses if g]
    features = st.multiselect(
        "Input features",
        [c for c in cols if c not in (res_col, tested_col)],
        default=default_features,
    )
    st.write(
        "Target: High resistance = 1 when resistant count / interpretable count "
        "is at or above the threshold. Rows are country summaries, not patients."
    )

state_key = "ml_" + choice
if st.button("Train both models"):
    if not features:
        st.warning("Select at least one input feature.")
    else:
        try:
            if choice == "Synthetic ICU dataset":
                target = make_synthetic_target(df[target_col])
            else:
                target, _ = make_who_target(df, res_col, tested_col, threshold)
            table, fitted, matrices, info = train_and_evaluate(df, features, target)
            st.session_state[state_key] = {
                "table": table, "fitted": fitted, "matrices": matrices,
                "info": info, "features": features, "df": df,
            }
        except Exception as exc:
            st.error("Training failed: " + str(exc))

saved = st.session_state.get(state_key)
if saved:
    info = saved["info"]
    st.subheader("Model comparison")
    st.write(
        "Training rows: " + format(info["train_rows"], ",")
        + " | Test rows: " + format(info["test_rows"], ",")
        + " | Positive class share: " + str(info["resistant_share"]) + "%"
    )
    st.dataframe(saved["table"], use_container_width=True, hide_index=True)

    st.subheader("Confusion matrices")
    left, right = st.columns(2)
    for column, name in zip((left, right), MODEL_NAMES):
        with column:
            st.write(name)
            st.dataframe(saved["matrices"][name], use_container_width=True)

    st.subheader("Random Forest feature importance")
    st.bar_chart(feature_importance(saved["fitted"]["Random Forest"], saved["features"]))

    st.subheader("Try a prediction")
    values = {}
    form_cols = st.columns(2)
    for i, feat in enumerate(saved["features"]):
        options = sorted(saved["df"][feat].dropna().astype(str).unique())
        values[feat] = form_cols[i % 2].selectbox(feat, options, key=state_key + feat)
    if st.button("Predict"):
        st.dataframe(
            predict_one(saved["fitted"], saved["features"], values),
            use_container_width=True, hide_index=True,
        )

st.subheader("5-fold cross-validation")
st.write(
    "Cross-validation trains and tests each model on 5 different splits. "
    "The average score and spread are more reliable than one train-test split."
)
if st.button("Run cross-validation"):
    try:
        from services.ml_models import cross_validate_models
        if choice == "Synthetic ICU dataset":
            cv_target = make_synthetic_target(df[target_col])
        else:
            cv_target, _ = make_who_target(df, res_col, tested_col, threshold)
        with st.spinner("Running cross-validation..."):
            cv_table = cross_validate_models(df, features, cv_target)
        st.dataframe(cv_table, use_container_width=True, hide_index=True)
    except Exception as exc:
        st.error("Cross-validation failed: " + str(exc))