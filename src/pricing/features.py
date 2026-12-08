"""Row-wise data processing shared by training and serving.

Nothing here is learned from the data, so one contract is processed exactly like a full
dataset. Column names are the French names of the dataset.
"""

import numpy as np
import pandas as pd

NUMERIC_COLUMNS = [
    "bonus",
    "duree_contrat",
    "anciennete_info",
    "age_conducteur1",
    "age_conducteur2",
    "anciennete_permis1",
    "anciennete_permis2",
    "anciennete_vehicule",
    "cylindre_vehicule",
    "din_vehicule",
    "debut_vente_vehicule",
    "fin_vente_vehicule",
    "vitesse_vehicule",
    "prix_vehicule",
    "poids_vehicule",
]
# A licence seniority of 111 years is the dataset code for "unknown".
UNKNOWN_LICENCE_CODE = 111
MINIMUM_LICENCE_AGE = 16


def build_features(contracts: pd.DataFrame) -> pd.DataFrame:
    """Clean raw contracts and add the derived variables used by the models."""
    df = contracts.copy()
    # A single null value would otherwise give an "object" column that numpy cannot handle.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column]).astype(float)
    _clean(df)
    _add_derived_variables(df)
    return df.replace([np.inf, -np.inf], np.nan)


def _clean(df: pd.DataFrame) -> None:
    # Department: first two characters of the postal code (handles Corsica, 2A / 2B).
    df["departement"] = df["code_postal"].astype(str).str.zfill(5).str[:2]

    # Zero is impossible for these variables: it means "missing".
    for column in ["poids_vehicule", "cylindre_vehicule", "prix_vehicule"]:
        df[column] = df[column].replace(0, np.nan)

    for driver in ["1", "2"]:
        seniority = f"anciennete_permis{driver}"
        df[f"permis{driver}_inconnu"] = (df[seniority] == UNKNOWN_LICENCE_CODE).astype(int)
        df[seniority] = df[seniority].replace(UNKNOWN_LICENCE_CODE, np.nan)
        too_young = (df[f"age_conducteur{driver}"] - df[seniority]) < MINIMUM_LICENCE_AGE
        df.loc[too_young, seniority] = np.nan

    # Without a second driver, an age of 0 is not a real age.
    df.loc[df["conducteur2"] == "No", ["age_conducteur2", "anciennete_permis2"]] = np.nan
    df["sex_conducteur2"] = df["sex_conducteur2"].fillna("Absent")

    # Rare categories merged with the closest one.
    df["utilisation"] = df["utilisation"].replace({"AllTrips": "Professional"})
    df["essence_vehicule"] = df["essence_vehicule"].replace({"Hybrid": "Gasoline"})


def _add_derived_variables(df: pd.DataFrame) -> None:
    for driver in ["1", "2"]:
        df[f"age_obtention_permis{driver}"] = (
            df[f"age_conducteur{driver}"] - df[f"anciennete_permis{driver}"]
        )
    df["poids_puissance"] = df["poids_vehicule"] / df["din_vehicule"]
    df["prix_par_cv"] = df["prix_vehicule"] / df["din_vehicule"]
    df["duree_commercialisation"] = df["debut_vente_vehicule"] - df["fin_vente_vehicule"]
    df["part_situation_actuelle"] = df["anciennete_info"] / df["duree_contrat"]
    df["ecart_age_conducteurs"] = (df["age_conducteur1"] - df["age_conducteur2"]).abs()
    df["jeune_conducteur2"] = (df["age_conducteur2"] < 25).astype(int)
    full_cover = (df["type_contrat"] == "Maxi").astype(int)
    df["maxi_x_anciennete_vehicule"] = full_cover * df["anciennete_vehicule"]
    df["maxi_x_log_prix"] = full_cover * np.log(df["prix_vehicule"])
    df["vehicule_16_ans_plus"] = (df["anciennete_vehicule"] >= 16).astype(int)
    df["log_anciennete_vehicule"] = np.log1p(df["anciennete_vehicule"])
