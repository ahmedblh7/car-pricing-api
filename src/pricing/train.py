"""Train the frequency and amount models and save them with pickle.

Usage: uv run python -m pricing.train
"""

import pickle
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import GammaRegressor, LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from pricing import config
from pricing.features import build_features


def _build_pipeline(numeric: list[str], categorical: list[str], model) -> Pipeline:
    numeric_steps = Pipeline(
        [
            ("imputation", SimpleImputer(strategy="median", add_indicator=True)),
            ("scaling", StandardScaler()),
        ]
    )
    encoder = OneHotEncoder(
        min_frequency=config.RARE_THRESHOLD,
        handle_unknown="infrequent_if_exist",
        sparse_output=False,
    )
    return Pipeline(
        [
            ("features", FunctionTransformer(build_features)),
            (
                "prep",
                ColumnTransformer([("num", numeric_steps, numeric), ("cat", encoder, categorical)]),
            ),
            ("model", model),
        ]
    )


def build_frequency_pipeline() -> Pipeline:
    """Logistic regression: probability of having at least one claim."""
    return _build_pipeline(
        config.FREQUENCY_NUMERIC,
        config.FREQUENCY_CATEGORICAL,
        LogisticRegression(C=config.LOGISTIC_C, max_iter=3000),
    )


def build_severity_pipeline() -> Pipeline:
    """Gamma GLM: cost of a claim, suited to positive and skewed amounts."""
    return _build_pipeline(
        config.SEVERITY_NUMERIC,
        config.SEVERITY_CATEGORICAL,
        GammaRegressor(alpha=config.GAMMA_ALPHA, max_iter=2000),
    )


def train(data: pd.DataFrame) -> tuple[Pipeline, Pipeline]:
    """Fit both models; the amount model only sees contracts with a claim."""
    has_claim = data["nombre_sinistres"] > 0
    frequency = build_frequency_pipeline().fit(data, has_claim.astype(int))
    severity = build_severity_pipeline().fit(
        data[has_claim], data.loc[has_claim, "montant_sinistre"]
    )
    return frequency, severity


def save_models(frequency: Pipeline, severity: Pipeline, models_dir: Path) -> None:
    models_dir.mkdir(parents=True, exist_ok=True)
    for name, model in [("frequency", frequency), ("severity", severity)]:
        with open(models_dir / f"{name}.pkl", "wb") as file:
            pickle.dump(model, file)


def main() -> None:
    data = pd.read_csv(config.DATA_DIR / "train.csv", dtype={"code_postal": str})
    save_models(*train(data), config.MODELS_DIR)
    print(f"Models saved in {config.MODELS_DIR}")


if __name__ == "__main__":
    main()
