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


def _text(description: str, max_length: int = 100):
    return Field(description=description, min_length=1, max_length=max_length)


def _between(low: float, high: float, description: str):
    return Field(description=description, ge=low, le=high)


def _choice(description: str):
    return Field(description=description)


class Contract(BaseModel):
    """One insurance contract. Every field is required; unknown extra fields are ignored."""

    model_config = ConfigDict(
        strict=True,
        extra="ignore",
        allow_inf_nan=False,
        json_schema_extra={"examples": [EXAMPLE_CONTRACT]},
    )

    id_client: str = _text("Client identifier (not used by the models)")
    id_vehicule: str = _text("Vehicle identifier for this client (not used)")
    id_contrat: str = _text("Contract identifier (not used)")
    bonus: float = _between(0, 5, "No-claims coefficient: below 1 is a bonus, above 1 a penalty")
    type_contrat: Literal["Mini", "Median1", "Median2", "Maxi"] = _choice(
        "Cover level, from third party (Mini) to comprehensive (Maxi)"
    )
    duree_contrat: int = _between(1, 150, "Years since the contract was subscribed")
    anciennete_info: int = _between(0, 150, "Years since the contract was last modified")
    freq_paiement: Literal["Monthly", "Quarterly", "Biannual", "Yearly"] = _choice(
        "Premium payment frequency"
    )
    paiement: Literal["Yes", "No"] = _choice("Pay-as-you-drive offer")
    utilisation: Literal["Retired", "WorkPrivate", "Professional", "AllTrips"] = _choice(
        "Vehicle use"
    )
    code_postal: str = _text("Postal code; only the department (first 2 characters) is used", 10)
    conducteur2: Literal["Yes", "No"] = _choice("Is there a second driver?")
    age_conducteur1: int = _between(0, 150, "Age of the main driver")
    age_conducteur2: int = _between(0, 150, "Age of the second driver, 0 if none")
    sex_conducteur1: Literal["F", "M"] = _choice("Sex of the main driver (not used for pricing)")
    sex_conducteur2: Literal["F", "M"] | None = _choice(
        "Sex of the second driver, null if none (not used for pricing)"
    )
    anciennete_permis1: int = _between(0, 150, "Years of licence, driver 1 (111 means unknown)")
    anciennete_permis2: int = _between(0, 150, "Years of licence, driver 2, 0 if none")
    anciennete_vehicule: float | None = _between(0, 150, "Vehicle age in years, null if unknown")
    cylindre_vehicule: int = _between(0, 20_000, "Engine displacement in cm3, 0 if unknown")
    din_vehicule: int = _between(1, 2_000, "Engine power in DIN horsepower")
    essence_vehicule: Literal["Gasoline", "Diesel", "Hybrid"] = _choice("Fuel")
    marque_vehicule: str = _text("Vehicle brand; unknown brands are accepted")
    modele_vehicule: str = _text("Vehicle model (not used by the models)")
    debut_vente_vehicule: int = _between(0, 150, "Years since the model went on sale")
    fin_vente_vehicule: int = _between(0, 150, "Years since the model stopped being sold")
    vitesse_vehicule: int = _between(0, 600, "Top speed in km/h")
    type_vehicule: Literal["Tourism", "Commercial"] = _choice("Vehicle type")
    prix_vehicule: int = _between(0, 1_000_000, "Price of the new vehicle in euros, 0 if unknown")
    poids_vehicule: int = _between(0, 100_000, "Vehicle weight in kg, 0 if unknown")


class ErrorItem(BaseModel):
    loc: list[str | int] = Field(description="Where the problem is, e.g. body, bonus")
    msg: str = Field(description="What is wrong")
    type: str = Field(description="Error code")


class Error(BaseModel):
    detail: list[ErrorItem] | str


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
