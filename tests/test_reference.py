"""The packaged models must reproduce the premiums computed by the development notebook."""

from pathlib import Path

import pandas as pd
import pytest

from pricing.config import DATA_DIR
from pricing.predict import load_models

REFERENCE = Path(__file__).parent / "reference" / "premiums_notebook.csv"


@pytest.mark.skipif(not (DATA_DIR / "test.csv").exists(), reason="data/test.csv is not versioned")
def test_premiums_match_the_notebook():
    reference = pd.read_csv(REFERENCE)
    contracts = pd.read_csv(DATA_DIR / "test.csv", dtype={"code_postal": str}).head(len(reference))
    models = load_models()
    premiums = models.frequency.predict_proba(contracts)[:, 1] * models.severity.predict(contracts)
    assert list(contracts["index"]) == list(reference["index"])
    assert premiums == pytest.approx(reference["pred"].to_numpy(), rel=1e-6)
