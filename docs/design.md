# Design: car insurance pricing API

## Goal

Put the pure premium model built during the Data Science course into production: an API that
receives one contract as JSON and returns the claim frequency, the claim amount and the premium.

The application must be simple, tested and explainable.

**Out of scope:** improving the model, retraining through the API, authentication, database, UI.

## API contract (imposed by the assignment)

| Route | Method | Response |
|---|---|---|
| `/health` | GET | `{"status": "ok"}` |
| `/predict_frequency` | POST | `{"frequency": 0.12}` |
| `/predict_amount` | POST | `{"amount": 1500.0}` |
| `/predict` | POST | `{"frequency": 0.12, "amount": 1500.0, "premium": 180.0}` |

- Input fields are the dataset columns without the two targets. Column names are in French
  because the contract imposes them.
- `sex_conducteur2` and `anciennete_vehicule` may be `null`.
- Predictions are non-negative JSON numbers, identical for identical inputs.
- `premium = frequency * amount`.
- An invalid input returns a 4xx error, never a 500.
- Documentation is served on `/docs` and `/openapi.json`.

## Approaches considered

### Where data processing lives

| Approach | Pro | Con |
|---|---|---|
| **A. Inside the scikit-learn pipeline** (chosen) | Same code for training and serving | The pickle depends on the project module |
| B. Function called before the pipeline | Simpler pickle | The call can be forgotten or diverge |
| C. Rewrite for a single contract, without pandas | Faster | Two versions of the same processing |

A guarantees that data is processed the same way in training and in production.

### API framework

**FastAPI** (chosen) provides validation and OpenAPI documentation. Flask needs extensions for
both. Django is too heavy for four routes.

## Models

Taken from part 13 of the development notebook:

- **Frequency:** logistic regression (`C = 0.01`).
- **Amount:** Gamma GLM (`alpha = 0.3`), trained on contracts with a claim.
- **Processing:** row-wise cleaning and feature creation, median imputation with indicator,
  scaling, categories under 1 % grouped together.
- Driver sex is required by the API contract but **not used** by the models (forbidden for
  pricing in the EU).

## Input validation

- Strict types: `"29"` is rejected where an integer is expected.
- Every field is required, including the identifiers shown in the assignment example.
- Extra fields (such as `index`) are ignored.
- Closed lists for known categories. Brand, model and postal code are free text, so that an
  unknown value can still be priced.
- Numeric fields have bounds. `din_vehicule` and `duree_contrat` must be positive.
- `prix_vehicule`, `poids_vehicule` and `cylindre_vehicule` accept 0, which means "missing" in
  the data.
- `NaN` and `Infinity` are rejected and never echoed in error messages.
- A prediction that is not a finite number, or an amount above 1,000,000, returns 422.

## Tests

| Level | Checks |
|---|---|
| Unit | Each processing rule, on one contract at a time |
| Model | Predictions are non-negative, stable, and match the notebook |
| API | The four routes, the contract, invalid inputs |
| Container | The image starts and `/health` and `/predict` answer |

CI does not need the CSV files: tests that use them are skipped when they are absent.

## Integration and deployment

- **CI (GitHub Actions):** `uv` install, `ruff` lint and format, `pytest` with coverage, image
  build and container smoke test.
- **CD:** the image is published to GitHub Container Registry on every merge into `main`.
- **Hosting:** Render runs the published image. See `docs/deployment_research.md`.

## Git workflow

Public repository. CSV files are not published. One branch and one pull request per step.
Commit messages follow `type: description`.
