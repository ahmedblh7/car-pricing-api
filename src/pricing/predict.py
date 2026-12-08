"""Load the saved models and predict for one contract."""

import math
import pickle
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from pricing import config


class OutOfDomainError(ValueError):
    """The contract is so unusual that the model cannot give a finite number."""


@dataclass(frozen=True)
class Models:
    frequency: Any
    severity: Any


def load_models(models_dir: Path = config.MODELS_DIR) -> Models:
    """Read both pickles. Only load files produced by this project: pickle runs code."""
    loaded = {}
    for name in ["frequency", "severity"]:
        with open(models_dir / f"{name}.pkl", "rb") as file:
            loaded[name] = pickle.load(file)
    return Models(**loaded)


def _finite(value: float) -> float:
    if not math.isfinite(value):
        raise OutOfDomainError("the contract is outside the range the model can price")
    return value


def predict_frequency(models: Models, contract: Mapping[str, Any]) -> float:
    frame = pd.DataFrame([dict(contract)])
    return _finite(float(models.frequency.predict_proba(frame)[0, 1]))


def predict_amount(models: Models, contract: Mapping[str, Any]) -> float:
    frame = pd.DataFrame([dict(contract)])
    amount = _finite(float(models.severity.predict(frame)[0]))
    if amount > config.MAX_AMOUNT:
        raise OutOfDomainError("the contract is outside the range the model can price")
    return amount


def predict_premium(models: Models, contract: Mapping[str, Any]) -> dict[str, float]:
    """Pure premium = claim frequency x claim amount."""
    frequency = predict_frequency(models, contract)
    amount = predict_amount(models, contract)
    return {"frequency": frequency, "amount": amount, "premium": frequency * amount}
