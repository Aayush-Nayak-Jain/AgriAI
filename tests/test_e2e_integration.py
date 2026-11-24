"""
End-to-End (E2E) System Integration Test Suite
Week 5 - Soil Analysis and Crop Recommendation System
"""

import os
import pytest
from src.validator import validate_all
from src.predictor import CropPredictor
from src.soil_analyzer import analyze_soil
from src.suggestions import generate_recommendations
from src.ai_explainer import AIExplainer
from src.storage import save_analysis_record, load_history
from src.visualizer import plot_nutrient_balance, plot_ph_scale, plot_top_predictions


@pytest.fixture(scope="module")
def pipeline():
    return {
        "predictor": CropPredictor(),
        "explainer": AIExplainer(api_key=None)  # Tests offline deterministic engine
    }


def test_full_pipeline_lifecycle(pipeline, tmp_path):
    temp_csv = str(tmp_path / "e2e_history.csv")
    predictor = pipeline["predictor"]
    explainer = pipeline["explainer"]

    raw_input = {
        "N": "85.0",
        "P": "42.0",
        "K": "45.0",
        "ph": "6.6",
        "temperature": "24.5",
        "humidity": "82.0",
        "rainfall": "210.0"
    }

    # Step 1: Input Validation
    is_valid, cleaned, errors = validate_all(raw_input)
    assert is_valid is True
    assert len(errors) == 0

    # Step 2: Crop Prediction
    pred = predictor.predict(cleaned)
    assert pred["recommended_crop"] == "rice"
    assert pred["confidence"] > 0.5
    assert len(pred["top_recommendations"]) == 3

    # Step 3: Soil Health Analysis
    analysis = analyze_soil(cleaned)
    assert analysis["fertility_score"] > 80.0
    assert analysis["fertility_grade"] == "Excellent"
    assert analysis["has_deficiencies"] is False

    # Step 4: Suggestion Generation
    recs = generate_recommendations(analysis)
    assert len(recs) >= 1
    assert any("Organic" in r["category"] for r in recs)

    # Step 5: AI Explanation
    advisory = explainer.explain(pred, analysis, recs)
    assert advisory["mode"] == "ai_plan_generation"
    assert "Rice" in advisory["explanation"]

    # Step 6: Data Persistence
    record = save_analysis_record(cleaned, pred, analysis, recs, filepath=temp_csv)
    assert record["predicted_crop"] == "rice"

    # Step 7: Verification in Storage
    df_history = load_history(filepath=temp_csv)
    assert len(df_history) == 1
    assert df_history.iloc[0]["predicted_crop"] == "rice"

    # Step 8: Visualization Generation
    fig_nutrients = plot_nutrient_balance(cleaned)
    fig_ph = plot_ph_scale(cleaned["ph"])
    fig_crops = plot_top_predictions(pred["top_recommendations"])

    assert fig_nutrients is not None
    assert fig_ph is not None
    assert fig_crops is not None


def test_pipeline_degraded_acidic_scenario(pipeline, tmp_path):
    temp_csv = str(tmp_path / "acidic_history.csv")
    predictor = pipeline["predictor"]
    explainer = pipeline["explainer"]

    acidic_input = {
        "N": 20.0,
        "P": 12.0,
        "K": 18.0,
        "ph": 4.8,
        "temperature": 26.0,
        "humidity": 65.0,
        "rainfall": 110.0
    }

    is_valid, cleaned, _ = validate_all(acidic_input)
    assert is_valid is True

    analysis = analyze_soil(cleaned)
    assert analysis["has_deficiencies"] is True
    assert any("Acidic Soil" in d for d in analysis["deficiencies"])
    assert any("Low Nitrogen" in d for d in analysis["deficiencies"])

    recs = generate_recommendations(analysis)
    # Check that agricultural lime is prescribed
    assert any("Lime" in r["primary_action"] for r in recs)

    pred = predictor.predict(cleaned)
    advisory = explainer.explain(pred, analysis, recs)
    assert "Lime" in advisory["explanation"] or "Acidity" in advisory["explanation"]

    save_analysis_record(cleaned, pred, analysis, recs, filepath=temp_csv)
    df = load_history(filepath=temp_csv)
    assert len(df) == 1
    assert "Acidic Soil" in df.iloc[0]["deficiencies"]

