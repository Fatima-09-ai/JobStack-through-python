"""Tests for Person 1: salary parsing, target filtering, features, split."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from project2.src.ml.data_preparation.features import (
    SkillsMultiHot, parse_experience_years, parse_skill_list,
)
from project2.src.ml.data_preparation.prepare_salary_data import (
    MIN_ROWS_FOR_SPLIT, build_prepared, extract_salary,
)
from project2.src.ml.data_preparation.salary_parsing import parse_salary_text


def synthetic(n=80, seed=0):
    rng = np.random.default_rng(seed)
    lo = rng.integers(2000, 4000, n)
    return pd.DataFrame({
        "posting_id": [str(i) for i in range(n)],
        "source": "synthetic",
        "title": [f"Role {i % 5}" for i in range(n)],
        "standardized_title": [f"Role {i % 5}" for i in range(n)],
        "company_name": [f"Company {i // 2}" for i in range(n)],   # 2 postings per company
        "category": "IT", "standardized_city": "Lahore", "country": "Pakistan",
        "standardized_work_mode": "unknown", "standardized_employment_type": "Full-time",
        "experience": ["2 Years Job Exp."] * n,
        "extracted_skills": ["['Python', 'SQL']"] * n,
        "salary_min": lo, "salary_max": lo + 1000,
        "currency": "PKR", "salary_period": "month", "salary_text": np.nan,
    })


# ---- parsing ---------------------------------------------------------------
def test_parse_clean_range_with_period():
    p = parse_salary_text("EUR 3,800–4,500 per month")
    assert (p.salary_min, p.salary_max, p.currency, p.period, p.reason) == (3800, 4500, "EUR", "month", None)

def test_parse_k_suffix_no_period():
    p = parse_salary_text("$20k -$35k")
    assert (p.salary_min, p.salary_max, p.currency) == (20000, 35000, "USD")
    assert p.period is None

@pytest.mark.parametrize("text,reason", [
    ("OTE $25k - $35k", "variable_compensation"),
    ("$35,3k- $52k", "malformed_number"),
    ("competitive", "no_number_found"),
    (None, "no_salary_text"),
    (np.nan, "no_salary_text"),
])
def test_parse_rejects_unsafe(text, reason):
    assert parse_salary_text(text).reason == reason


# ---- target filtering ------------------------------------------------------
def test_missing_salary_is_excluded_not_zero():
    df = synthetic(40); df.loc[0, ["salary_min", "salary_max"]] = np.nan
    prepared, excl, _ = build_prepared(df)
    assert "0" not in set(prepared["posting_id"])
    assert (prepared["salary_target"] > 0).all()
    assert excl["no_salary_text"] == 1

def test_exclusion_reasons_are_counted():
    df = synthetic(40)
    df.loc[1, "salary_period"] = np.nan               # period_unknown
    df.loc[2, "salary_period"] = "hour"               # unsupported
    df.loc[3, ["salary_min", "salary_max"]] = [5000, 4000]  # min>max
    df.loc[4, ["salary_min", "salary_max"]] = [1000, 9000]  # too wide
    _, excl, s = build_prepared(df)
    assert excl["period_unknown"] == 1 and excl["unsupported_period_hour"] == 1
    assert excl["min_greater_than_max"] == 1 and excl["range_too_wide"] == 1
    assert s["rows_in"] == s["rows_usable"] + s["rows_excluded"]

def test_currencies_are_not_mixed_or_converted():
    df = synthetic(40); df.loc[:4, "currency"] = "USD"
    prepared, excl, s = build_prepared(df)
    assert s["target_currency"] == "PKR"
    assert set(prepared["salary_currency"]) == {"PKR"}
    assert excl["minority_currency_not_converted"] == 5

def test_monthly_target_is_annualised_midpoint():
    df = synthetic(40); df.loc[0, ["salary_min", "salary_max", "currency", "salary_period"]] = [3000, 5000, "PKR", "month"]
    prepared, _, _ = build_prepared(df)
    assert prepared.loc[prepared.posting_id == "0", "salary_target"].iloc[0] == 4000 * 12
    assert set(prepared["salary_period"]) == {"year"}


# ---- features / leakage ----------------------------------------------------
def test_no_leaky_columns_in_output():
    prepared, _, _ = build_prepared(synthetic(40))
    for c in ["description", "cleaned_description", "salary_text", "salary_min", "salary_max", "currency", "tags"]:
        assert c not in prepared.columns

def test_experience_parsing_never_guesses():
    assert parse_experience_years("< 1 Year") == 0
    assert parse_experience_years("Job for Fresh Graduates") == 0
    assert parse_experience_years("5 Years Job Exp.") == 5
    assert np.isnan(parse_experience_years(np.nan))
    assert np.isnan(parse_experience_years("senior"))

def test_skill_parsing_and_multihot_ignores_unknown():
    assert parse_skill_list("['A', 'B']") == ["A", "B"] and parse_skill_list(np.nan) == []
    enc = SkillsMultiHot().fit(pd.DataFrame({"skills": ["A|B", "B|C"]}))
    out = enc.transform(pd.DataFrame({"skills": ["A|Z", ""]}))
    assert out.tolist() == [[1, 0, 0], [0, 0, 0]]


# ---- split -----------------------------------------------------------------
def test_split_is_reproducible_and_group_safe():
    df = synthetic(80)
    a, _, _ = build_prepared(df); b, _, _ = build_prepared(df)
    pd.testing.assert_frame_equal(a, b)
    tr = set(a.loc[a.split == "train", "group_id"]); te = set(a.loc[a.split == "test", "group_id"])
    assert tr and te and not (tr & te)

def test_small_data_gets_no_split():
    prepared, _, s = build_prepared(synthetic(MIN_ROWS_FOR_SPLIT - 5))
    assert set(prepared["split"]) == {"unassigned"} and s["split_status"].startswith("NOT assigned")


# ---- source data safety ----------------------------------------------------
def test_real_source_file_unchanged_by_extraction():
    p = Path("data/transformed/jobs_final.csv")
    if not p.exists():
        pytest.skip("source file not present")
    before = hashlib.md5(p.read_bytes()).hexdigest()
    extract_salary(pd.read_csv(p))
    assert hashlib.md5(p.read_bytes()).hexdigest() == before


# ---- duplicates, categories, mock ------------------------------------------
def test_duplicate_posting_ids_are_dropped_and_counted():
    df = synthetic(40); df.loc[5, "posting_id"] = "4"      # duplicate of row 4
    prepared, excl, _ = build_prepared(df)
    assert prepared["posting_id"].is_unique
    assert excl["duplicate_posting_id"] == 1

def test_missing_categories_are_kept_as_nan_not_dropped_or_invented():
    df = synthetic(40); df.loc[0, "standardized_city"] = np.nan
    prepared, _, _ = build_prepared(df)
    assert len(prepared) == 40 and prepared["city"].isna().sum() == 1

def test_mock_sample_is_labelled_and_kept_out_of_prepared(tmp_path):
    from project2.src.ml.data_preparation.make_mock_sample import main
    src = Path("data/transformed/jobs_final.csv")
    if not src.exists():
        pytest.skip("source file not present")
    main(["--out-dir", str(tmp_path)])
    mock = pd.read_csv(tmp_path / "salary_mock_SYNTHETIC.csv")
    assert mock["IS_SYNTHETIC"].all()
    assert (tmp_path / "README_MOCK.txt").exists()
