import numpy as np
import pytest

from pricing.predict import (
    Models,
    OutOfDomainError,
    load_models,
    predict_amount,
    predict_premium,
)

EXPECTED_FREQUENCY = 0.07140843948105516
EXPECTED_AMOUNT = 1537.037880407555


@pytest.fixture(scope="module")
def models():
    return load_models()


def test_premium_is_frequency_times_amount(models, contract):
    result = predict_premium(models, contract)
    assert 0 <= result["frequency"] <= 1
    assert result["amount"] >= 0
    assert result["premium"] == result["frequency"] * result["amount"]


def test_same_input_gives_same_prediction(models, contract):
    assert predict_premium(models, contract) == predict_premium(models, contract)


@pytest.mark.parametrize(
    "changes", [{"anciennete_vehicule": None}, {"marque_vehicule": "UNKNOWN BRAND"}]
)
def test_unusual_contracts_are_still_priced(models, contract, changes):
    assert predict_premium(models, {**contract, **changes})["premium"] >= 0


def test_non_finite_prediction_is_rejected(models, contract):
    class Overflowing:
        def predict(self, contracts):
            return np.array([np.inf])

    broken = Models(frequency=models.frequency, severity=Overflowing())
    with pytest.raises(OutOfDomainError):
        predict_amount(broken, contract)


def test_example_prediction_does_not_drift(models, contract):
    """Fails if the committed models change without this value being reviewed."""
    result = predict_premium(models, contract)
    assert result["frequency"] == pytest.approx(EXPECTED_FREQUENCY, rel=1e-6)
    assert result["amount"] == pytest.approx(EXPECTED_AMOUNT, rel=1e-6)
