import numpy as np
import pandas as pd
import pytest
from conftest import EXAMPLE

from pricing.predict import load_models, predict_premium
from pricing.train import save_models, train


def synthetic_data(size=400, seed=0):
    """Random contracts with targets, so that CI can train without the real CSV files."""
    rng = np.random.default_rng(seed)
    data = pd.DataFrame([EXAMPLE] * size)
    data["type_contrat"] = rng.choice(["Mini", "Median1", "Median2", "Maxi"], size)
    data["conducteur2"] = rng.choice(["Yes", "No"], size)
    data["age_conducteur2"] = rng.integers(19, 70, size)
    data["anciennete_permis2"] = rng.integers(1, 3, size)
    data["bonus"] = rng.uniform(0.5, 1.5, size)
    data["prix_vehicule"] = rng.integers(5_000, 50_000, size)
    data["din_vehicule"] = rng.integers(50, 200, size)
    data["anciennete_vehicule"] = rng.integers(1, 30, size).astype(float)
    data["nombre_sinistres"] = (rng.random(size) < 0.3).astype(int)
    data["montant_sinistre"] = data["nombre_sinistres"] * rng.gamma(2.0, 800.0, size)
    return data


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    directory = tmp_path_factory.mktemp("models")
    save_models(*train(synthetic_data()), directory)
    return load_models(directory)


def test_amount_model_only_learns_from_claims(trained, contract, tmp_path):
    data = synthetic_data()
    data.loc[data["nombre_sinistres"] == 0, "montant_sinistre"] = 123_456.0
    save_models(*train(data), tmp_path)
    assert predict_premium(load_models(tmp_path), contract) == predict_premium(trained, contract)


def test_driver_sex_has_no_effect(trained, contract):
    other = {**contract, "sex_conducteur1": "F", "sex_conducteur2": "F"}
    assert predict_premium(trained, other) == predict_premium(trained, contract)


def test_saved_models_predict_like_the_trained_ones(trained, make_frame):
    frequency, severity = train(synthetic_data())
    frame = make_frame()
    assert trained.frequency.predict_proba(frame) == pytest.approx(frequency.predict_proba(frame))
    assert trained.severity.predict(frame) == pytest.approx(severity.predict(frame))
