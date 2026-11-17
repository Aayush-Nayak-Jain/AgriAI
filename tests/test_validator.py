"""
Unit Tests for Input Validation and Sanitization Module
Week 2 Test Suite
"""

import pytest
from src.validator import validate_parameter, validate_all, PARAM_CONSTRAINTS


def test_valid_single_parameter():
    is_valid, val, err = validate_parameter("N", 75.5)
    assert is_valid is True
    assert val == 75.5
    assert err == ""


def test_valid_string_numeric_cast():
    is_valid, val, err = validate_parameter("ph", "6.8")
    assert is_valid is True
    assert val == 6.8
    assert err == ""


def test_invalid_string_parameter():
    is_valid, val, err = validate_parameter("rainfall", "heavy_rain")
    assert is_valid is False
    assert "must be a valid numeric value" in err


def test_out_of_bounds_parameter():
    # Negative N
    is_valid, val, err = validate_parameter("N", -10)
    assert is_valid is False
    assert "out of acceptable bounds" in err

    # pH > 14
    is_valid, val, err = validate_parameter("ph", 15.5)
    assert is_valid is False
    assert "out of acceptable bounds" in err

    # Humidity > 100%
    is_valid, val, err = validate_parameter("humidity", 120)
    assert is_valid is False
    assert "out of acceptable bounds" in err


def test_validate_all_success():
    valid_inputs = {
        "N": 80,
        "P": 40,
        "K": 40,
        "temperature": 25.5,
        "humidity": 80.0,
        "ph": 6.5,
        "rainfall": 150.0
    }
    is_valid, cleaned, errors = validate_all(valid_inputs)
    assert is_valid is True
    assert len(errors) == 0
    assert cleaned["N"] == 80.0
    assert cleaned["ph"] == 6.5


def test_validate_all_missing_parameters():
    incomplete = {
        "N": 80,
        "P": 40
    }
    is_valid, cleaned, errors = validate_all(incomplete)
    assert is_valid is False
    assert len(errors) == 5  # Missing K, temp, humidity, ph, rainfall
    assert any("Missing required parameter 'ph'" in e for e in errors)


def test_unknown_parameter():
    is_valid, val, err = validate_parameter("altitude", 1500)
    assert is_valid is False
    assert "Unknown parameter 'altitude'" in err

