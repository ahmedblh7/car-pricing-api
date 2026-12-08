"""Input and output formats of the API. Field names are the dataset column names."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EXAMPLE_CONTRACT = {
    "id_client": "A00000001",
    "id_vehicule": "V01",
    "id_contrat": "A00000001-V01",
    "bonus": 0.5,
    "type_contrat": "Maxi",
    "duree_contrat": 29,
    "anciennete_info": 9,
    "freq_paiement": "Biannual",
    "paiement": "No",
    "utilisation": "Retired",
    "code_postal": "36233",
    "conducteur2": "No",
    "age_conducteur1": 85,
    "age_conducteur2": 0,
    "sex_conducteur1": "M",
    "sex_conducteur2": None,
    "anciennete_permis1": 62,
    "anciennete_permis2": 0,
    "anciennete_vehicule": 10,
    "cylindre_vehicule": 1587,
    "din_vehicule": 98,
    "essence_vehicule": "Gasoline",
    "marque_vehicule": "PEUGEOT",
    "modele_vehicule": "306",
    "debut_vente_vehicule": 10,
    "fin_vente_vehicule": 9,
    "vitesse_vehicule": 182,
    "type_vehicule": "Tourism",
    "prix_vehicule": 20700,
    "poids_vehicule": 1210,
}


def _text(max_length: int = 100):
    return Field(min_length=1, max_length=max_length)


def _between(low: float, high: float):
    return Field(ge=low, le=high)


class Contract(BaseModel):
    """One insurance contract. Every field is required; unknown extra fields are ignored."""

    model_config = ConfigDict(
        strict=True,
        extra="ignore",
        allow_inf_nan=False,
        json_schema_extra={"examples": [EXAMPLE_CONTRACT]},
    )

    id_client: str = _text()
    id_vehicule: str = _text()
    id_contrat: str = _text()
    bonus: float = _between(0, 5)
    type_contrat: Literal["Mini", "Median1", "Median2", "Maxi"]
    duree_contrat: int = _between(1, 150)
    anciennete_info: int = _between(0, 150)
    freq_paiement: Literal["Monthly", "Quarterly", "Biannual", "Yearly"]
    paiement: Literal["Yes", "No"]
    utilisation: Literal["Retired", "WorkPrivate", "Professional", "AllTrips"]
    code_postal: str = _text(10)
    conducteur2: Literal["Yes", "No"]
    age_conducteur1: int = _between(0, 150)
    age_conducteur2: int = _between(0, 150)
    sex_conducteur1: Literal["F", "M"]
    sex_conducteur2: Literal["F", "M"] | None
    anciennete_permis1: int = _between(0, 150)
    anciennete_permis2: int = _between(0, 150)
    anciennete_vehicule: float | None = _between(0, 150)
    cylindre_vehicule: int = _between(0, 20_000)
    din_vehicule: int = _between(1, 2_000)
    essence_vehicule: Literal["Gasoline", "Diesel", "Hybrid"]
    marque_vehicule: str = _text()
    modele_vehicule: str = _text()
    debut_vente_vehicule: int = _between(0, 150)
    fin_vente_vehicule: int = _between(0, 150)
    vitesse_vehicule: int = _between(0, 600)
    type_vehicule: Literal["Tourism", "Commercial"]
    prix_vehicule: int = _between(0, 1_000_000)
    poids_vehicule: int = _between(0, 100_000)


class Health(BaseModel):
    status: str


class Frequency(BaseModel):
    frequency: float


class Amount(BaseModel):
    amount: float


class Premium(BaseModel):
    frequency: float
    amount: float
    premium: float
