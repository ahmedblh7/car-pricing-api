import pandas as pd
import pytest

from pricing.api.schemas import EXAMPLE_CONTRACT as EXAMPLE


@pytest.fixture
def contract():
    return dict(EXAMPLE)


@pytest.fixture
def make_frame():
    def make(**changes):
        return pd.DataFrame([{**EXAMPLE, **changes}])

    return make
