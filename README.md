# Car insurance pricing API

Machine learning API that prices one car insurance contract:
**pure premium = claim frequency × claim amount**.

**Live API:** <https://car-pricing-api-hi5l.onrender.com/docs> (free Render instance: after
15 minutes without traffic, the first request takes about a minute).

| Route | Method | Response |
|---|---|---|
| `/health` | GET | `{"status": "ok"}` |
| `/predict_frequency` | POST | `{"frequency": ...}` |
| `/predict_amount` | POST | `{"amount": ...}` |
| `/predict` | POST | `{"frequency": ..., "amount": ..., "premium": ...}` |

Interactive documentation is served on `/docs`, the OpenAPI schema on `/openapi.json`.
Field names are the French column names of the dataset, as imposed by the assignment.

## Quick start

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run uvicorn pricing.api.main:app
curl -X POST http://localhost:8000/predict \
     -H "content-type: application/json" -d @examples/contract.json
```

With Docker:

```bash
docker build -t pricing-api .
docker run -p 8000:8000 pricing-api
```

## Models

| Model | Algorithm | Trained on |
|---|---|---|
| Frequency | Logistic regression, 23 variables | All contracts |
| Amount | Gamma GLM | Contracts with a claim |

Driver sex is accepted by the API but not used: it is forbidden for pricing in the EU.

To retrain, put `train.csv` in `data/` (not versioned), then run
`uv run python -m pricing.train`. Pickles must be loaded with the same scikit-learn version,
which `uv.lock` pins.

## Tests and quality

```bash
uv run pytest --cov=pricing
uv run ruff check
uv run ruff format --check
```

| Level | File | Checks |
|---|---|---|
| Unit | `tests/test_features.py` | Each processing rule on one contract |
| Model | `tests/test_train.py`, `tests/test_predict.py` | Training and predictions |
| Reproduction | `tests/test_reference.py` | Same premiums as the notebook |
| Input | `tests/test_schemas.py` | Validation rules, every dataset row accepted |
| API | `tests/test_api.py` | Contract of the four routes, invalid inputs |
| Container | `scripts/smoke_test.py` | The image starts and answers |

Tests that need the CSV files are skipped when the files are absent (as in CI).

## Project layout

```
src/pricing/     config, data processing, training, prediction, API
models/          frequency.pkl, severity.pkl
tests/           automated tests
notebooks/       development notebook (exploration and model selection)
docs/            design and deployment research
.github/         CI/CD pipeline
```

## Documentation

- [Design](docs/design.md)
- [Deployment research](docs/deployment_research.md)
