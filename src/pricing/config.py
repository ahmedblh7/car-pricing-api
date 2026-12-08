"""Model variables, hyperparameters and file locations.

Values come from the development notebook (parts 10 to 13). Driver sex is deliberately
absent: it cannot be used for insurance pricing in the EU.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = Path(os.environ.get("MODELS_DIR", PROJECT_ROOT / "models"))

LOGISTIC_C = 0.01
GAMMA_ALPHA = 0.3
# Categories seen in less than 1 % of contracts are grouped together.
RARE_THRESHOLD = 0.01
# The largest claim in the training data is about 22 000. Beyond this ceiling the Gamma GLM
# is only extrapolating, so the contract is rejected instead of being priced.
MAX_AMOUNT = 1_000_000

# Frequency model: the 23 variables kept by the variable selection (notebook part 12).
FREQUENCY_NUMERIC = [
    "bonus",
    "age_conducteur1",
    "anciennete_vehicule",
    "debut_vente_vehicule",
    "fin_vente_vehicule",
    "vitesse_vehicule",
    "prix_vehicule",
    "poids_vehicule",
    "age_obtention_permis1",
    "poids_puissance",
    "prix_par_cv",
    "part_situation_actuelle",
    "jeune_conducteur2",
    "maxi_x_anciennete_vehicule",
    "maxi_x_log_prix",
]
FREQUENCY_CATEGORICAL = [
    "type_contrat",
    "freq_paiement",
    "paiement",
    "utilisation",
    "essence_vehicule",
    "type_vehicule",
    "marque_vehicule",
    "departement",
]

# Amount model: all variables, plus two describing old vehicles (notebook part 10).
SEVERITY_NUMERIC = [
    "bonus",
    "duree_contrat",
    "anciennete_info",
    "age_conducteur1",
    "age_conducteur2",
    "anciennete_permis1",
    "anciennete_permis2",
    "permis1_inconnu",
    "permis2_inconnu",
    "anciennete_vehicule",
    "cylindre_vehicule",
    "din_vehicule",
    "debut_vente_vehicule",
    "fin_vente_vehicule",
    "vitesse_vehicule",
    "prix_vehicule",
    "poids_vehicule",
    "age_obtention_permis1",
    "age_obtention_permis2",
    "poids_puissance",
    "prix_par_cv",
    "duree_commercialisation",
    "part_situation_actuelle",
    "ecart_age_conducteurs",
    "jeune_conducteur2",
    "maxi_x_anciennete_vehicule",
    "maxi_x_log_prix",
    "vehicule_16_ans_plus",
    "log_anciennete_vehicule",
]
SEVERITY_CATEGORICAL = [
    "type_contrat",
    "freq_paiement",
    "paiement",
    "utilisation",
    "conducteur2",
    "essence_vehicule",
    "type_vehicule",
    "marque_vehicule",
    "departement",
]
