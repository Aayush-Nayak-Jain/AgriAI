"""
AI Explanation Module using Google Gemini API
Week 3 - Soil Analysis and Crop Recommendation System
"""

import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Load local environment variables from .env if present
load_dotenv()


def get_api_key() -> Optional[str]:
    """Retrieve Gemini API key from environment or Streamlit secrets."""
    # 1. Check OS environment / .env
    key = os.environ.get("GEMINI_API_KEY")
    if key and key.strip() and key != "your_gemini_api_key_here":
        return key.strip()

    # 2. Check Streamlit secrets if running in Streamlit context
    try:
        import streamlit as st
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            secret_key = st.secrets["GEMINI_API_KEY"]
            if secret_key and secret_key.strip():
                return secret_key.strip()
    except Exception:
        pass

    return None


def generate_offline_fallback_explanation(
    prediction: Dict[str, Any],
    analysis: Dict[str, Any],
    suggestions: List[Dict[str, Any]]
) -> str:
    """
    Generate a high-quality deterministic agronomic explanation when
    the Gemini API key is unavailable, quota is exceeded, or network is offline.
    """
    crop = prediction.get("recommended_crop", "Recommended Crop").capitalize()
    confidence = prediction.get("confidence", 1.0) * 100
    fertility_grade = analysis.get("fertility_grade", "Moderate")
    score = analysis.get("fertility_score", 0)
    deficiencies = analysis.get("deficiencies", [])

    # Format deficiencies string
    if deficiencies:
        deficiencies_text = ", ".join(deficiencies)
    else:
        deficiencies_text = "No severe deficiencies identified; soil is well balanced."

    # Format key suggestions
    remedy_bullets = []
    for s in suggestions[:3]:
        remedy_bullets.append(f"- **{s.get('category', 'Action')}:** {s.get('primary_action', '')}. *Dosage:* {s.get('recommended_dosage', 'Standard application rate')}.")

    remedy_str = "\n".join(remedy_bullets) if remedy_bullets else "- Maintain regular organic mulching and routine fertility monitoring."

    explanation = f"""### 🌾 Agronomic Advisory Report: {crop}

> *Generated via Local Agronomic Intelligence Engine (Offline Mode)*

#### 1. Why **{crop}** is Recommended
Based on your environmental and soil profile, the Machine Learning classifier recommended **{crop}** with a confidence score of **{confidence:.1f}%**.
- **Environmental Compatibility:** The ambient temperature, moisture levels, and rainfall in your region match the physiological growth requirements for {crop}.
- **Nutrient Utilization:** {crop} develops healthy root structures and optimal foliage under these current nutrient dynamics.

#### 2. Soil Health Assessment
- **Fertility Rating:** **{fertility_grade}** ({score}/100)
- **Status Summary:** {deficiencies_text}

#### 3. Immediate Recommended Actions
To maximize yield and ensure long-term soil health, apply the following field practices:
{remedy_str}

#### 4. Farmer Best-Practice Advice
- **Organic Conditioning:** Regular incorporation of farmyard manure or vermicompost will improve water retention and nutrient buffering.
- **Water Management:** Maintain appropriate furrow or drip irrigation corresponding to seasonal humidity and drainage conditions.
"""
    return explanation.strip()


def build_agronomic_prompt(
    prediction: Dict[str, Any],
    analysis: Dict[str, Any],
    suggestions: List[Dict[str, Any]]
) -> str:
    """Construct a structured, context-rich prompt for Gemini."""
    crop = prediction.get("recommended_crop", "Crop")
    confidence = prediction.get("confidence", 0.0) * 100
    inputs = prediction.get("inputs", {})
    deficiencies = analysis.get("deficiencies", [])
    fertility_score = analysis.get("fertility_score", 0)
    fertility_grade = analysis.get("fertility_grade", "Moderate")

    suggestions_summary = "\n".join([
        f"- {s.get('category')}: {s.get('primary_action')} (Dosage: {s.get('recommended_dosage')})"
        for s in suggestions
    ])

    prompt = f"""You are an expert agronomist and agricultural extension specialist.
Generate a clear, encouraging, and farmer-friendly advisory report based on the following diagnostic data:

### Diagnostic Data:
- Recommended Crop: {crop} (Model Prediction Confidence: {confidence:.1f}%)
- Soil Fertility Score: {fertility_score}/100 ({fertility_grade})
- Soil Nutrients: Nitrogen={inputs.get('N')} kg/ha, Phosphorus={inputs.get('P')} kg/ha, Potassium={inputs.get('K')} kg/ha, pH={inputs.get('ph')}
- Climate Conditions: Temperature={inputs.get('temperature')}°C, Relative Humidity={inputs.get('humidity')}%, Rainfall={inputs.get('rainfall')} mm
- Identified Deficiencies: {', '.join(deficiencies) if deficiencies else 'None (Optimal Balance)'}
- Agronomic Remedy Recommendations:
{suggestions_summary}

### Requirements for the Report:
1. **Crop Suitability**: Explain in simple, accessible language why {crop} is suitable for these exact soil and weather conditions.
2. **Soil Health & Deficiency Remediation**: Detail what fertilizers or amendments (like lime, gypsum, compost, urea) the farmer should apply and why.
3. **Actionable Farm Management Tips**: Provide 2-3 practical tips for irrigation, organic care, or seasonal preparation.
4. **Tone**: Warm, supportive, practical, and easy to understand for small farmers or agriculture students. Use Markdown with clean headers and bullet points. Avoid excessive academic jargon.
"""
    return prompt.strip()


class AIExplainer:
    """Manages AI explanation generation using Google Gemini with robust offline fallback."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.0-flash"):
        self.api_key = api_key or get_api_key()
        self.model_name = model_name
        self.client = None

        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[AIExplainer] Warning: Failed to initialize Google GenAI Client: {e}")
                self.client = None

    def explain(
        self,
        prediction: Dict[str, Any],
        analysis: Dict[str, Any],
        suggestions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate explanation using Gemini API or fallback to rule-based summary.
        
        Returns:
            Dict containing:
                - explanation: str (Markdown)
                - mode: 'gemini' | 'offline_fallback'
                - model: str
        """
        # If no client or API key is available, use fallback
        if not self.client:
            return {
                "explanation": generate_offline_fallback_explanation(prediction, analysis, suggestions),
                "mode": "offline_fallback",
                "model": "rule_based_engine"
            }

        prompt = build_agronomic_prompt(prediction, analysis, suggestions)

        try:
            # Generate explanation via Gemini API
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if response and hasattr(response, "text") and response.text:
                return {
                    "explanation": response.text.strip(),
                    "mode": "gemini",
                    "model": self.model_name
                }
            else:
                # Empty response fallback
                return {
                    "explanation": generate_offline_fallback_explanation(prediction, analysis, suggestions),
                    "mode": "offline_fallback",
                    "model": "rule_based_engine"
                }

        except Exception as e:
            # Graceful error handling for rate limits, network timeouts, or invalid keys
            print(f"[AIExplainer] Gemini API call error ({type(e).__name__}): {e}")
            fallback_text = generate_offline_fallback_explanation(prediction, analysis, suggestions)
            return {
                "explanation": fallback_text,
                "mode": "offline_fallback",
                "model": "rule_based_engine",
                "error_notice": f"Live Gemini API unavailable ({type(e).__name__}); fallback report provided."
            }


if __name__ == "__main__":
    explainer = AIExplainer()
    sample_pred = {
        "recommended_crop": "rice",
        "confidence": 0.98,
        "inputs": {"N": 80, "P": 40, "K": 40, "temperature": 24, "humidity": 82, "ph": 6.5, "rainfall": 220}
    }
    sample_analysis = {
        "fertility_score": 92.0,
        "fertility_grade": "Excellent",
        "deficiencies": []
    }
    sample_suggestions = [
        {"category": "Soil Organic Structure", "primary_action": "Apply Vermicompost", "recommended_dosage": "3 tonnes/ha"}
    ]

    res = explainer.explain(sample_pred, sample_analysis, sample_suggestions)
    print(f"Mode: {res['mode']} | Model: {res['model']}")
    print("-" * 60)
    print(res["explanation"])

