"""
Django Views for Soil Health & Crop Recommendation Dashboard
"""

import csv
from typing import Dict, Any
from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST

from src.validator import validate_all, PARAM_CONSTRAINTS
from src.predictor import get_default_predictor
from src.soil_analyzer import analyze_soil
from src.suggestions import generate_recommendations
from src.ai_explainer import AIExplainer, get_api_key
from src.storage import save_analysis_record, load_history, clear_history
from src.visualizer import (
    plot_nutrient_balance,
    plot_ph_scale,
    plot_top_predictions,
    fig_to_base64
)

# Shared predictor and explainer singletons
predictor = get_default_predictor()
explainer = AIExplainer()

PRESETS = {
    "custom": {
        "title": "Custom Values (User Input)",
        "N": 50.0, "P": 50.0, "K": 50.0, "ph": 6.5,
        "temperature": 25.0, "humidity": 70.0, "rainfall": 100.0
    },
    "paddy": {
        "title": "Paddy / Rice (High Rain, Neutral Soil)",
        "N": 80.0, "P": 40.0, "K": 40.0, "ph": 6.5,
        "temperature": 24.0, "humidity": 82.0, "rainfall": 220.0
    },
    "coffee": {
        "title": "Coffee Plantation (Cool, Acidic, Moderate Rain)",
        "N": 100.0, "P": 30.0, "K": 30.0, "ph": 6.8,
        "temperature": 26.0, "humidity": 58.0, "rainfall": 160.0
    },
    "cotton": {
        "title": "Cotton Soil (High Nutrients, Warm Climate)",
        "N": 120.0, "P": 45.0, "K": 20.0, "ph": 6.9,
        "temperature": 24.0, "humidity": 80.0, "rainfall": 80.0
    },
    "acidic": {
        "title": "Degraded Acidic Soil (Low NPK, High Acidity)",
        "N": 20.0, "P": 12.0, "K": 15.0, "ph": 4.8,
        "temperature": 27.0, "humidity": 65.0, "rainfall": 110.0
    },
    "alkaline": {
        "title": "Alkaline Saline Soil (High pH & Potassium)",
        "N": 65.0, "P": 35.0, "K": 95.0, "ph": 8.4,
        "temperature": 29.0, "humidity": 45.0, "rainfall": 60.0
    }
}


def diagnostic_view(request):
    """
    Main diagnostic and recommendation studio view.
    Handles parameter inputs, validation, ML inference, and visual rendering.
    """
    selected_preset_key = request.GET.get("preset", "paddy")
    initial_values = PRESETS.get(selected_preset_key, PRESETS["paddy"])

    context: Dict[str, Any] = {
        "presets": PRESETS,
        "selected_preset": selected_preset_key,
        "inputs": initial_values,
        "results_ready": False,
        "has_api_key": bool(get_api_key()),
        "model_accuracy": "99.55%"
    }

    if request.method == "POST":
        raw_inputs = {
            "N": request.POST.get("N", initial_values["N"]),
            "P": request.POST.get("P", initial_values["P"]),
            "K": request.POST.get("K", initial_values["K"]),
            "ph": request.POST.get("ph", initial_values["ph"]),
            "temperature": request.POST.get("temperature", initial_values["temperature"]),
            "humidity": request.POST.get("humidity", initial_values["humidity"]),
            "rainfall": request.POST.get("rainfall", initial_values["rainfall"]),
        }

        # Step 1: Input Validation
        is_valid, cleaned_inputs, errors = validate_all(raw_inputs)
        context["inputs"] = raw_inputs

        if not is_valid:
            context["errors"] = errors
            messages.error(request, "Please correct the input validation errors below.")
            return render(request, "dashboard/index.html", context)

        # Step 2: ML Model Inference & Agronomic Analysis
        prediction = predictor.predict(cleaned_inputs)
        analysis = analyze_soil(cleaned_inputs)
        suggestions = generate_recommendations(analysis)
        ai_res = explainer.explain(prediction, analysis, suggestions)

        # Step 3: Base64 Visual Diagnostics Charts
        chart_nutrients = fig_to_base64(plot_nutrient_balance(cleaned_inputs))
        chart_ph = fig_to_base64(plot_ph_scale(cleaned_inputs["ph"]))
        chart_predictions = fig_to_base64(plot_top_predictions(prediction["top_recommendations"]))

        # Step 4: Persist Analysis Record
        save_analysis_record(cleaned_inputs, prediction, analysis, suggestions)

        # Step 5: Format context for presentation
        context.update({
            "results_ready": True,
            "inputs": cleaned_inputs,
            "prediction": prediction,
            "recommended_crop": prediction["recommended_crop"].capitalize(),
            "confidence_pct": f"{prediction['confidence'] * 100:.1f}",
            "analysis": analysis,
            "suggestions": suggestions,
            "ai_res": ai_res,
            "chart_nutrients": chart_nutrients,
            "chart_ph": chart_ph,
            "chart_predictions": chart_predictions,
        })
        messages.success(request, f"Diagnostic complete! Optimal crop identified: {context['recommended_crop']}")

    return render(request, "dashboard/index.html", context)


def history_view(request):
    """View to review historical analysis logs and KPI summaries."""
    df_history = load_history()

    total_analyses = len(df_history)
    top_crop = "N/A"
    avg_score = "0.0"
    records = []

    if not df_history.empty:
        records = df_history.to_dict(orient="records")
        top_crop = df_history["predicted_crop"].mode().iloc[0].capitalize()
        if "fertility_score" in df_history.columns:
            avg_score = f"{df_history['fertility_score'].mean():.1f}"

    context = {
        "total_analyses": total_analyses,
        "top_crop": top_crop,
        "avg_score": avg_score,
        "records": records,
        "has_records": total_analyses > 0
    }
    return render(request, "dashboard/history.html", context)


def export_history_view(request):
    """Download historical database as CSV."""
    df_history = load_history()
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="soil_analysis_history.csv"'

    df_history.to_csv(path_or_buf=response, index=False, encoding="utf-8")
    return response


@require_POST
def clear_history_view(request):
    """Reset historical record log."""
    clear_history()
    messages.success(request, "Historical diagnostic records have been cleared.")
    return redirect("history")


def guide_view(request):
    """System architecture and agronomic reference guide view."""
    return render(request, "dashboard/guide.html", {})


def preset_api_view(request, preset_key):
    """JSON API endpoint returning scenario parameters for instant frontend auto-fill."""
    preset = PRESETS.get(preset_key)
    if preset:
        return JsonResponse({"status": "success", "preset": preset})
    return JsonResponse({"status": "error", "message": "Preset not found"}, status=404)
