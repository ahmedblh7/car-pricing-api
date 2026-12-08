import json

import pytest
from fastapi.testclient import TestClient

from pricing.api.main import create_app

JSON_HEADERS = {"content-type": "application/json"}


@pytest.fixture(scope="module")
def client():
    with TestClient(create_app()) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "route,keys",
    [
        ("/predict_frequency", {"frequency"}),
        ("/predict_amount", {"amount"}),
        ("/predict", {"frequency", "amount", "premium"}),
    ],
)
def test_prediction_routes_follow_the_contract(client, contract, route, keys):
    response = client.post(route, json=contract)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == keys
    assert all(isinstance(value, float) and value >= 0 for value in body.values())
    assert client.post(route, json=contract).json() == body


def test_premium_is_consistent_across_routes(client, contract):
    body = client.post("/predict", json=contract).json()
    assert client.post("/predict_frequency", json=contract).json()["frequency"] == body["frequency"]
    assert client.post("/predict_amount", json=contract).json()["amount"] == body["amount"]
    assert body["premium"] == body["frequency"] * body["amount"]


@pytest.mark.parametrize("payload", [b"", b"{}", b"[]", b"null", b"not json"])
def test_unusable_body_is_a_client_error(client, payload):
    response = client.post("/predict", content=payload, headers=JSON_HEADERS)
    assert 400 <= response.status_code < 500


@pytest.mark.parametrize(
    "field,value",
    [
        ("age_conducteur1", "85"),
        ("age_conducteur1", None),
        ("age_conducteur1", -1),
        ("din_vehicule", 0),
        ("type_contrat", "Premium"),
        ("prix_vehicule", 10**12),
        ("bonus", 10**400),
    ],
)
def test_invalid_value_returns_422(client, contract, field, value):
    assert client.post("/predict", json={**contract, field: value}).status_code == 422


@pytest.mark.parametrize("literal", ["NaN", "Infinity"])
def test_non_finite_number_returns_422(client, contract, literal):
    raw = json.dumps(contract).replace('"bonus": 0.5', f'"bonus": {literal}')
    assert client.post("/predict", content=raw, headers=JSON_HEADERS).status_code == 422


@pytest.mark.parametrize("field", ["sex_conducteur2", "anciennete_vehicule"])
def test_nullable_fields_accept_null(client, contract, field):
    assert client.post("/predict", json={**contract, field: None}).status_code == 200


def test_extra_fields_are_ignored(client, contract):
    extra = {**contract, "index": 3, "montant_sinistre": 999}
    expected = client.post("/predict", json=contract).json()
    assert client.post("/predict", json=extra).json() == expected


@pytest.mark.parametrize("path", ["/docs", "/openapi.json"])
def test_documentation_is_served(client, path):
    assert client.get(path).status_code == 200


def test_absurd_amount_is_rejected(client, contract):
    """Each value is within bounds, but together they are far outside the training data."""
    extremes = {
        "prix_vehicule": 1_000_000,
        "poids_vehicule": 100_000,
        "din_vehicule": 1,
        "cylindre_vehicule": 20_000,
        "vitesse_vehicule": 600,
    }
    assert client.post("/predict", json={**contract, **extremes}).status_code == 422


def test_root_redirects_to_the_documentation(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


@pytest.fixture(scope="module")
def openapi(client):
    return client.get("/openapi.json").json()


def test_example_shown_in_swagger_is_accepted(client, openapi):
    """Swagger "Try it out" sends this example: null values must not be lost."""
    example = openapi["components"]["schemas"]["Contract"]["examples"][0]
    assert client.post("/predict", json=example).status_code == 200


def test_every_input_field_is_described(openapi):
    fields = openapi["components"]["schemas"]["Contract"]["properties"]
    assert [name for name, field in fields.items() if not field.get("description")] == []


@pytest.mark.parametrize("route", ["/predict_frequency", "/predict_amount", "/predict"])
def test_documented_error_format_is_the_real_one(openapi, route):
    schema = openapi["paths"][route]["post"]["responses"]["422"]["content"]["application/json"]
    assert schema["schema"]["$ref"].endswith("/Error")
    assert "input" not in openapi["components"]["schemas"]["ErrorItem"]["properties"]
