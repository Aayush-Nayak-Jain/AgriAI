"""
Unit Tests for Soil Health & Nutrient Analysis Module
Week 2 Test Suite
"""

import pytest
from src.soil_analyzer import classify_ph, classify_nutrient, calculate_fertility_score, analyze_soil


def test_classify_ph_levels():
    # Strongly Acidic
    res = classify_ph(5.0)
    assert res["category"] == "Strongly Acidic"
    assert res["status"] == "DEFICIENT"

    # Moderately Acidic
    res = classify_ph(6.0)
    assert res["category"] == "Moderately Acidic"
    assert res["status"] == "ACCEPTABLE"

    # Neutral / Optimal
    res = classify_ph(7.0)
    assert res["category"] == "Neutral (Optimal)"
    assert res["status"] == "OPTIMAL"

    # Moderately Alkaline
    res = classify_ph(8.0)
    assert res["category"] == "Moderately Alkaline"
    assert res["status"] == "ACCEPTABLE"

    # Strongly Alkaline
    res = classify_ph(9.0)
    assert res["category"] == "Strongly Alkaline"
    assert res["status"] == "EXCESS"


def test_classify_nutrient_thresholds():
    # Low Nitrogen
    res = classify_nutrient("N", 30.0)
    assert res["category"] == "Low"
    assert res["status"] == "DEFICIENT"

    # Optimal Nitrogen
    res = classify_nutrient("N", 75.0)
    assert res["category"] == "Optimal"
    assert res["status"] == "OPTIMAL"

    # Excess Nitrogen
    res = classify_nutrient("N", 130.0)
    assert res["category"] == "High / Excess"
    assert res["status"] == "EXCESS"


def test_calculate_fertility_score_ideal():
    # Ideal values: N=75, P=37.5, K=60, ph=7.0
    score, grade, breakdown = calculate_fertility_score(75.0, 37.5, 60.0, 7.0)
    assert score == 100.0
    assert grade == "Excellent"
    assert breakdown["nitrogen_score"] == 25.0
    assert breakdown["phosphorus_score"] == 25.0
    assert breakdown["potassium_score"] == 25.0
    assert breakdown["ph_score"] == 25.0


def test_calculate_fertility_score_severely_degraded():
    # Low values: N=5, P=2, K=5, pH=4.0
    score, grade, breakdown = calculate_fertility_score(5.0, 2.0, 5.0, 4.0)
    assert score < 50.0
    assert grade == "Poor / Degraded"


def test_analyze_soil_deficiency_detection():
    sample = {
        "N": 30.0,   # Low (< 50)
        "P": 15.0,   # Low (< 25)
        "K": 95.0,   # High (> 80)
        "ph": 5.2,   # Acidic (< 6.0)
        "temperature": 25.0,
        "humidity": 70.0,
        "rainfall": 100.0
    }
    report = analyze_soil(sample)
    assert report["has_deficiencies"] is True
    assert "Low Nitrogen (N)" in report["deficiencies"]
    assert "Low Phosphorus (P)" in report["deficiencies"]
    assert "Excess Potassium (K)" in report["deficiencies"]
    assert any("Acidic Soil" in d for d in report["deficiencies"])


def test_analyze_soil_optimal_conditions():
    sample = {
        "N": 80.0,
        "P": 40.0,
        "K": 60.0,
        "ph": 6.8,
        "temperature": 25.0,
        "humidity": 70.0,
        "rainfall": 100.0
    }
    report = analyze_soil(sample)
    assert report["has_deficiencies"] is False
    assert len(report["deficiencies"]) == 0
    assert report["fertility_grade"] == "Excellent"

