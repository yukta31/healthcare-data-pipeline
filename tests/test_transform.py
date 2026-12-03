import pandas as pd
import pytest
import os

DATA_AVAILABLE = os.path.exists("data/hospital_general_information.csv")

from transform import clean_hospitals, clean_care


# ---------- Small fake data so tests run fast ----------

@pytest.fixture
def raw_hospitals():
    return pd.DataFrame({
        "Facility ID": ["010001", "010001", "010005"],
        "Facility Name": ["A", "A", "B"],
        "City/Town": ["X", "X", "Y"],
        "State": ["AL", "AL", "AL"],
        "ZIP Code": ["11111", "11111", "22222"],
        "Hospital Type": ["Acute", "Acute", "Acute"],
        "Hospital Ownership": ["Private", "Private", "Public"],
        "Emergency Services": ["Yes", "Yes", "No"],
        "Hospital overall rating": ["4", "4", "Not Available"],
    })


@pytest.fixture
def raw_care():
    return pd.DataFrame({
        "Facility ID": ["010001", "010005"],
        "Condition": ["Emergency Department", "Emergency Department"],
        "Measure ID": ["OP_18b", "OP_18b"],
        "Measure Name": ["ER time", "ER time"],
        "Score": ["150", "Not Available"],
        "Sample": ["500", "Not Available"],
        "Start Date": ["01/01/2025", "01/01/2025"],
        "End Date": ["12/31/2025", "12/31/2025"],
    })


# ---------- Hospital cleaning tests ----------

def test_duplicate_hospitals_removed(raw_hospitals):
    clean = clean_hospitals(raw_hospitals)
    assert clean["facility_id"].is_unique


def test_not_available_rating_becomes_empty(raw_hospitals):
    clean = clean_hospitals(raw_hospitals)
    rating_b = clean.loc[clean["facility_id"] == "010005", "overall_rating"].iloc[0]
    assert pd.isna(rating_b)


def test_ratings_are_between_1_and_5(raw_hospitals):
    clean = clean_hospitals(raw_hospitals)
    ratings = clean["overall_rating"].dropna()
    assert ratings.between(1, 5).all()


def test_emergency_services_is_true_false(raw_hospitals):
    clean = clean_hospitals(raw_hospitals)
    assert set(clean["emergency_services"]) <= {True, False}


def test_column_names_are_bigquery_safe(raw_hospitals):
    clean = clean_hospitals(raw_hospitals)
    for col in clean.columns:
        assert " " not in col and "/" not in col


# ---------- Care cleaning tests ----------

def test_numeric_score_parsed(raw_care):
    clean = clean_care(raw_care)
    assert clean.loc[0, "score"] == 150


def test_text_score_becomes_empty_but_raw_kept(raw_care):
    clean = clean_care(raw_care)
    assert pd.isna(clean.loc[1, "score"])
    assert clean.loc[1, "score_raw"] == "Not Available"


def test_dates_are_parsed(raw_care):
    clean = clean_care(raw_care)
    assert str(clean.loc[0, "start_date"]) == "2025-01-01"


# ---------- Test on the REAL data ----------
@pytest.mark.skipif(not DATA_AVAILABLE, reason="Real CMS data not available (e.g., in CI)")

def test_real_data_every_care_row_has_a_hospital():
    hospitals = clean_hospitals(pd.read_csv("data/hospital_general_information.csv", dtype=str))
    care = clean_care(pd.read_csv("data/timely_effective_care.csv", dtype=str))
    orphans = ~care["facility_id"].isin(hospitals["facility_id"])
    assert orphans.sum() == 0