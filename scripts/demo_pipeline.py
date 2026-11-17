"""
Console Demonstration Script
Executes full diagnostic and recommendation pipeline across diverse agricultural profiles.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.validator import validate_all
from src.predictor import get_default_predictor
from src.soil_analyzer import analyze_soil
from src.suggestions import generate_recommendations
from src.ai_explainer import AIExplainer

SCENARIOS = [
    {
        "name": "Paddy / Rice Field (High Moisture, Neutral Soil)",
        "inputs": {"N": 80, "P": 40, "K": 40, "temperature": 24.0, "humidity": 82.0, "ph": 6.5, "rainfall": 220.0}
    },
    {
        "name": "Degraded Acidic Soil (Severe Nutrient Depletion)",
        "inputs": {"N": 20, "P": 12, "K": 18, "temperature": 26.0, "humidity": 65.0, "ph": 4.8, "rainfall": 110.0}
    },
    {
        "name": "Coffee Plantation (Cooler Altitude, Slightly Acidic)",
        "inputs": {"N": 100, "P": 30, "K": 30, "temperature": 25.5, "humidity": 60.0, "ph": 6.7, "rainfall": 160.0}
    }
]


def run_demo():
    print("=" * 70)
    print("🌱 SOIL ANALYSIS AND CROP RECOMMENDATION SYSTEM — E2E DEMO")
    print("=" * 70)

    predictor = get_default_predictor()
    explainer = AIExplainer()

    for idx, sc in enumerate(SCENARIOS, 1):
        print(f"\n[{idx}] Testing Scenario: {sc['name']}")
        print("-" * 70)
        
        # 1. Validation
        is_valid, cleaned, errors = validate_all(sc["inputs"])
        if not is_valid:
            print(f"Validation failed: {errors}")
            continue

        # 2. ML Prediction
        pred = predictor.predict(cleaned)
        print(f"  🌾 Predicted Crop:    {pred['recommended_crop'].upper()} (Confidence: {pred['confidence']*100:.1f}%)")
        alts = [f"{r['crop']} ({r['probability']*100:.1f}%)" for r in pred['top_recommendations'][1:]]
        print(f"  🥈 Alternative Crops: {', '.join(alts)}")

        # 3. Soil Health Analysis
        analysis = analyze_soil(cleaned)
        print(f"  🧪 Fertility Score:   {analysis['fertility_score']}/100 ({analysis['fertility_grade']})")
        if analysis["has_deficiencies"]:
            print(f"  ⚠️  Deficiencies:     {', '.join(analysis['deficiencies'])}")
        else:
            print(f"  ✅ Deficiencies:     None (Balanced soil)")

        # 4. Remediation Suggestions
        suggestions = generate_recommendations(analysis)
        print("  🛠️ Key Recommended Actions:")
        for s in suggestions[:2]:
            print(f"     • [{s['category']}]: {s['primary_action']}")

        # 5. AI Advisory
        ai_res = explainer.explain(pred, analysis, suggestions)
        print(f"  🤖 AI Advisory Mode:  {ai_res['mode']} ({ai_res['model']})")

    print("\n" + "=" * 70)
    print("✅ DEMONSTRATION RUN COMPLETED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    run_demo()
