import pandas as pd
import pytest
from conftest import EXAMPLE
from pydantic import ValidationError

from pricing.api.schemas import Contract
from pricing.config import DATA_DIR


@pytest.mark.parametrize("field", list(EXAMPLE))
def test_every_field_is_required(contract, field):
    del contract[field]
    with pytest.raises(ValidationError):
        Contract.model_validate(contract)


@pytest.mark.parametrize("value", ["29", 29.5, True])
def test_types_are_strict(contract, value):
    with pytest.raises(ValidationError):
        Contract.model_validate({**contract, "duree_contrat": value})


@pytest.mark.parametrize("name", ["train.csv", "test.csv"])
def test_every_row_of_the_dataset_is_accepted(contract, name):
    if not (DATA_DIR / name).exists():
        pytest.skip(f"data/{name} is not versioned")
    data = pd.read_csv(DATA_DIR / name, dtype={"code_postal": str})
    rows = data.astype(object).where(data.notna(), None).to_dict(orient="records")
    identifiers = {key: contract[key] for key in ["id_client", "id_vehicule", "id_contrat"]}
    for row in rows:
        Contract.model_validate({**identifiers, **row})
