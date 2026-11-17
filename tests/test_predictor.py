"""
Unit Tests for CropPredictor
Week 1 Test Suite
"""

import pytest
import os
from src.predictor import CropPredictor, FEATURE_COLUMNS


@pytest.fixture(scope="module")
def predictor():
    """Fixture that initializes the CropPredictor."""
    return CropPredictor()


def test_predictor_initialization(predictor):
    """Test that predictor loads model and sets classes correctly."""
    assert predictor.model is not None
    assert len(predictor.classes) == 22
    assert "rice" in predictor.classes
    assert "maize" in predictor.classes


def test_rice_prediction(predictor):
    """Test prediction for typical rice conditions."""
    rice_input = {
        "N": 80,
        "P": 40,
        "K": 40,
        "temperature": 24.0,
        "humidity": 82.0,
        "ph": 6.5,
        "rainfall": 220.0
    }
    res = predictor.predict(rice_input)
    assert res["recommended_crop"] == "rice"
    assert res["confidence"] > 0.5
    assert len(res["top_recommendations"]) == 3
    assert res["top_recommendations"][0]["crop"] == "rice"


def test_coffee_prediction(predictor):
    """Test prediction for typical coffee conditions."""
    coffee_input = {
        "N": 100,
        "P": 30,
        "K": 30,
        "temperature": 26.0,
        "humidity": 58.0,
        "ph": 6.8,
        "rainfall": 160.0
    }
    res = predictor.predict(coffee_input)
    assert isinstance(res["recommended_crop"], str)
    assert res["recommended_crop"] in predictor.classes
    assert res["confidence"] > 0.0


def test_missing_feature_raises_error(predictor):
    """Test that missing required features raises ValueError."""
    incomplete_input = {
        "N": 90,
        "P": 40,
        # Missing K and climate features
    }
    with pytest.raises(ValueError) as excinfo:
        predictor.predict(incomplete_input)
    assert "Missing required input features" in str(excinfo.value)

