import numpy as np
import pandas as pd
import pytest

from pricing.features import build_features


def test_null_vehicle_age_does_not_crash(make_frame):
    out = build_features(make_frame(anciennete_vehicule=None))
    assert np.isnan(out["log_anciennete_vehicule"][0])
    assert out["vehicule_16_ans_plus"][0] == 0


def test_zero_horsepower_gives_nan_not_infinity(make_frame):
    out = build_features(make_frame(din_vehicule=0))
    assert np.isnan(out["poids_puissance"][0])
    assert np.isnan(out["prix_par_cv"][0])


@pytest.mark.parametrize("code,department", [("36233", "36"), ("2A004", "2A"), ("1000", "01")])
def test_department_comes_from_postal_code(make_frame, code, department):
    assert build_features(make_frame(code_postal=code))["departement"][0] == department


def test_zero_weight_is_missing(make_frame):
    assert np.isnan(build_features(make_frame(poids_vehicule=0))["poids_vehicule"][0])


def test_licence_code_111_means_unknown(make_frame):
    out = build_features(make_frame(anciennete_permis1=111))
    assert out["permis1_inconnu"][0] == 1
    assert np.isnan(out["anciennete_permis1"][0])


def test_second_driver_data_is_ignored_when_there_is_none(make_frame):
    out = build_features(make_frame(conducteur2="No", age_conducteur2=22))
    assert np.isnan(out["age_conducteur2"][0])
    assert out["jeune_conducteur2"][0] == 0
    assert out["sex_conducteur2"][0] == "Absent"


def test_rare_values_are_grouped(make_frame):
    out = build_features(make_frame(utilisation="AllTrips", essence_vehicule="Hybrid"))
    assert out["utilisation"][0] == "Professional"
    assert out["essence_vehicule"][0] == "Gasoline"


def test_same_result_alone_or_in_a_batch(make_frame):
    first = make_frame()
    second = make_frame(anciennete_vehicule=None, type_contrat="Mini")
    batch = build_features(pd.concat([first, second], ignore_index=True))
    pd.testing.assert_frame_equal(batch.iloc[[0]], build_features(first))


def test_input_is_not_modified(make_frame):
    frame = make_frame()
    before = frame.copy()
    build_features(frame)
    pd.testing.assert_frame_equal(frame, before)
