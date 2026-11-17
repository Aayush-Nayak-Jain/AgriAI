"""
Unit Tests for Storage and Persistence Module
Week 4 Test Suite
"""

import os
import pytest
import pandas as pd
from src.storage import (
    ensure_history_file,
    save_analysis_record,
    load_history,
    clear_history,
    HISTORY_COLUMNS
)


@pytest.fixture
def temp_history_path(tmp_path):
    return str(tmp_path / "test_history.csv")


def test_ensure_history_file(temp_history_path):
    ensure_history_file(temp_history_path)
    assert os.path.exists(temp_history_path)
    df = pd.read_csv(temp_history_path)
    assert list(df.columns) == HISTORY_COLUMNS
    assert len(df) == 0


def test_save_and_load_record(temp_history_path):
    inputs = {
        "N": 80.0,
        "P": 40.0,
        "K": 40.0,
        "temperature": 25.0,
        "humidity": 80.0,
        "ph": 6.5,
        "rainfall": 200.0
    }
    prediction = {
        "recommended_crop": "rice",
        "confidence": 0.98
    }
    analysis = {
        "fertility_score": 92.5,
        "fertility_grade": "Excellent",
        "deficiencies": []
    }
    suggestions = [
        {"category": "Soil Conservation", "primary_action": "Apply Vermicompost"}
    ]

    record = save_analysis_record(inputs, prediction, analysis, suggestions, filepath=temp_history_path)
    assert record["predicted_crop"] == "rice"
    assert record["confidence"] == 0.98

    df = load_history(filepath=temp_history_path)
    assert len(df) == 1
    assert df.iloc[0]["predicted_crop"] == "rice"
    assert df.iloc[0]["fertility_grade"] == "Excellent"


def test_clear_history(temp_history_path):
    inputs = {"N": 50, "P": 30, "K": 50, "temperature": 20, "humidity": 70, "ph": 6.0, "rainfall": 100}
    pred = {"recommended_crop": "maize", "confidence": 0.90}
    analysis = {"fertility_score": 85.0, "fertility_grade": "Good", "deficiencies": []}
    suggs = []

    save_analysis_record(inputs, pred, analysis, suggs, filepath=temp_history_path)
    assert len(load_history(filepath=temp_history_path)) == 1

    success = clear_history(filepath=temp_history_path)
    assert success is True
    assert len(load_history(filepath=temp_history_path)) == 0

