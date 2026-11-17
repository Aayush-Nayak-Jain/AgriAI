"""
Unit Tests for Suggestion Engine
Week 2 Test Suite
"""

import pytest
from src.soil_analyzer import analyze_soil
from src.suggestions import (
    generate_recommendations,
    get_ph_remediation,
    get_nitrogen_remediation,
    get_phosphorus_remediation,
    get_potassium_remediation,
    get_soil_health_best_practices
)


def test_ph_remediation_acidic():
    # Acidic pH
    recs = get_ph_remediation(5.2)
    assert len(recs) == 1
    assert "Lime" in recs[0]["primary_action"]
    assert "CaCO3" in recs[0]["primary_action"]


def test_ph_remediation_alkaline():
    # Alkaline pH
    recs = get_ph_remediation(8.2)
    assert len(recs) == 1
    assert "Gypsum" in recs[0]["primary_action"]


def test_nitrogen_remediation_low():
    recs = get_nitrogen_remediation(35.0)
    assert len(recs) == 1
    assert "Urea" in recs[0]["primary_action"]
    assert "FYM" in recs[0]["organic_alternatives"] or "Farmyard Manure" in recs[0]["organic_alternatives"]


def test_phosphorus_remediation_low():
    recs = get_phosphorus_remediation(15.0)
    assert len(recs) == 1
    assert "SSP" in recs[0]["primary_action"] or "Superphosphate" in recs[0]["primary_action"]


def test_potassium_remediation_low():
    recs = get_potassium_remediation(30.0)
    assert len(recs) == 1
    assert "MOP" in recs[0]["primary_action"] or "Potash" in recs[0]["primary_action"]


def test_generate_recommendations_integration():
    sample = {
        "N": 30.0,   # Low
        "P": 15.0,   # Low
        "K": 35.0,   # Low
        "ph": 5.0,   # Strongly Acidic
        "temperature": 25.0,
        "humidity": 70.0,
        "rainfall": 100.0
    }
    report = analyze_soil(sample)
    recs = generate_recommendations(report)

    # Should have 5 items: pH, N, P, K, and soil health best practices
    assert len(recs) == 5

    categories = [r["category"] for r in recs]
    assert any("pH Neutralization" in c for c in categories)
    assert any("Nitrogen Enrichment" in c for c in categories)
    assert any("Phosphorus Enrichment" in c for c in categories)
    assert any("Potassium Enrichment" in c for c in categories)
    assert any("Soil Organic Structure" in c for c in categories)


def test_balanced_soil_includes_organic_maintenance():
    sample = {
        "N": 75.0,
        "P": 35.0,
        "K": 60.0,
        "ph": 6.8,
        "temperature": 25.0,
        "humidity": 70.0,
        "rainfall": 100.0
    }
    report = analyze_soil(sample)
    recs = generate_recommendations(report)
    
    # Balanced soil has no deficiencies, so only maintenance practice
    assert len(recs) == 1
    assert recs[0]["category"] == "Soil Organic Structure & Conservation"

