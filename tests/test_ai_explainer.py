"""
Unit Tests for AI Explanation Module
Week 3 Test Suite
"""

import os
from unittest.mock import MagicMock, patch
import pytest

from src.ai_explainer import (
    AIExplainer,
    get_api_key,
    generate_offline_fallback_explanation,
    build_agronomic_prompt
)


@pytest.fixture
def sample_payload():
    prediction = {
        "recommended_crop": "rice",
        "confidence": 0.95,
        "inputs": {
            "N": 80.0,
            "P": 40.0,
            "K": 40.0,
            "temperature": 24.0,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 220.0
        }
    }
    analysis = {
        "fertility_score": 90.0,
        "fertility_grade": "Excellent",
        "deficiencies": []
    }
    suggestions = [
        {
            "category": "Soil Organic Structure & Conservation",
            "primary_action": "Apply Vermicompost",
            "recommended_dosage": "3 tonnes/ha"
        }
    ]
    return prediction, analysis, suggestions


def test_get_api_key_ignores_placeholder(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "your_gemini_api_key_here")
    assert get_api_key() is None


def test_get_api_key_returns_valid_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test_actual_key_12345")
    assert get_api_key() == "test_actual_key_12345"


def test_offline_fallback_content(sample_payload):
    pred, analysis, suggs = sample_payload
    text = generate_offline_fallback_explanation(pred, analysis, suggs)
    assert "Rice" in text
    assert "95.0%" in text
    assert "Excellent" in text
    assert "Apply Vermicompost" in text
    assert "Agronomic Advisory Report" in text


def test_build_agronomic_prompt(sample_payload):
    pred, analysis, suggs = sample_payload
    prompt = build_agronomic_prompt(pred, analysis, suggs)
    assert "rice" in prompt.lower()
    assert "95.0%" in prompt
    assert "Nitrogen=80.0" in prompt
    assert "Apply Vermicompost" in prompt
    assert "expert agronomist" in prompt.lower()


def test_explainer_fallback_when_no_api_key(sample_payload, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    explainer = AIExplainer(api_key=None)
    pred, analysis, suggs = sample_payload

    result = explainer.explain(pred, analysis, suggs)
    assert result["mode"] == "offline_fallback"
    assert result["model"] == "rule_based_engine"
    assert "Rice" in result["explanation"]


def test_explainer_gemini_success_mocked(sample_payload):
    explainer = AIExplainer(api_key="mock_key")
    pred, analysis, suggs = sample_payload

    # Mock Gemini client response
    mock_response = MagicMock()
    mock_response.text = "Generated AI advice from Gemini: Rice is ideal for high rainfall."
    explainer.client = MagicMock()
    explainer.client.models.generate_content.return_value = mock_response

    result = explainer.explain(pred, analysis, suggs)
    assert result["mode"] == "gemini"
    assert "Generated AI advice from Gemini" in result["explanation"]


def test_explainer_exception_triggers_graceful_fallback(sample_payload):
    explainer = AIExplainer(api_key="mock_key")
    pred, analysis, suggs = sample_payload

    # Simulate network timeout or quota exceeded
    explainer.client = MagicMock()
    explainer.client.models.generate_content.side_effect = ConnectionError("Simulated network failure")

    result = explainer.explain(pred, analysis, suggs)
    assert result["mode"] == "offline_fallback"
    assert "error_notice" in result
    assert "Rice" in result["explanation"]

