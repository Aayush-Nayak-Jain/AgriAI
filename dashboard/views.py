"""
Django Views for Soil Health & Crop Recommendation Dashboard
Includes User Authentication & User-Based Diagnostic Search History
"""

import re
from typing import Dict, Any
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q

from src.validator import validate_all
from src.predictor import get_default_predictor
from src.soil_analyzer import analyze_soil
from src.suggestions import generate_recommendations
from src.ai_explainer import AIExplainer
from src.visualizer import (
    plot_nutrient_balance,
    plot_ph_scale,
    plot_top_predictions,
    fig_to_base64
)
from .models import DiagnosticRecord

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


def format_ai_advisory_html(text: str) -> str:
    """
    Format raw AI advisory markdown into clean, beautifully organized, semantic HTML cards.
    Strips raw markdown symbols like '###' and '####', cleans double percent signs ('%%' -> '%'),
    and organizes sections into visually appealing Bootstrap cards with icons.
    """
    if not text:
        return ""

    # 1. Clean double percent signs or escape artifacts
    clean_text = text.replace("%%", "%")

    lines = clean_text.splitlines()
    html_parts = []
    in_list = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            continue

        # Check blockquote / disclaimer (e.g. > *Generated via AI Plan Generation Engine*)
        if stripped.startswith(">"):
            content = stripped.lstrip("> *").rstrip("*").strip()
            content = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", content)
            html_parts.append(
                f'<div class="alert alert-success-subtle border-0 py-2 px-3 small d-flex align-items-center mb-3">'
                f'<i class="bi bi-stars text-success me-2 fs-6"></i>'
                f'<span class="fw-semibold text-success-emphasis">{content}</span>'
                f'</div>'
            )
            continue

        # Check Main Title (e.g. ### 🌾 Agronomic Advisory Report: Rice)
        if stripped.startswith("### "):
            title_text = stripped[4:].strip()
            html_parts.append(
                f'<div class="p-3 mb-3 bg-success-subtle text-success-emphasis rounded-3 border border-success-subtle">'
                f'<h4 class="fw-bold mb-0 d-flex align-items-center">'
                f'<i class="bi bi-clipboard2-pulse me-2"></i>{title_text}'
                f'</h4>'
                f'</div>'
            )
            continue

        # Check Section Subheaders (e.g. #### 1. Why Rice is Recommended)
        if stripped.startswith("#### ") or stripped.startswith("## ") or re.match(r"^\d+\.\s+[A-Za-z]", stripped):
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            sub_text = re.sub(r"^#+\s*", "", stripped)
            sub_text = re.sub(r"\*\*(.*?)\*\*", r"\1", sub_text)

            icon = "bi-check2-circle"
            lower_sub = sub_text.lower()
            if "why" in lower_sub or "recommended" in lower_sub or "suitability" in lower_sub:
                icon = "bi-shield-check"
            elif "soil" in lower_sub or "health" in lower_sub or "fertility" in lower_sub:
                icon = "bi-heart-pulse"
            elif "action" in lower_sub or "remed" in lower_sub:
                icon = "bi-lightning-charge"
            elif "practice" in lower_sub or "advice" in lower_sub or "tip" in lower_sub:
                icon = "bi-lightbulb"

            html_parts.append(
                f'<div class="d-flex align-items-center mt-3 mb-2 pb-1 border-bottom">'
                f'<i class="bi {icon} text-success me-2 fs-5"></i>'
                f'<h6 class="fw-bold text-success mb-0">{sub_text}</h6>'
                f'</div>'
            )
            continue

        # Check Bullet points (- or *)
        if stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                html_parts.append('<ul class="list-group list-group-flush mb-3 small">')
                in_list = True
            item_text = stripped[2:].strip()
            item_text = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", item_text)
            item_text = re.sub(r"\*(.*?)\*", r"<em>\1</em>", item_text)
            html_parts.append(
                f'<li class="list-group-item px-0 py-1 bg-transparent border-0 d-flex align-items-start">'
                f'<i class="bi bi-arrow-right-short text-success fs-5 me-1 mt-n1"></i>'
                f'<div>{item_text}</div>'
                f'</li>'
            )
            continue

        # Normal paragraph text
        if in_list:
            html_parts.append("</ul>")
            in_list = False

        p_text = stripped
        p_text = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", p_text)
        p_text = re.sub(r"\*(.*?)\*", r"<em>\1</em>", p_text)
        p_text = re.sub(r"^#+\s*", "", p_text)
        html_parts.append(f'<p class="mb-2 text-secondary small">{p_text}</p>')

    if in_list:
        html_parts.append("</ul>")

    return "\n".join(html_parts)


def diagnostic_view(request):
    """
    Main diagnostic and recommendation studio view.
    Handles parameter inputs, validation, ML inference, and visual rendering.
    Saves record to user's personal diagnostic history when authenticated.
    """
    selected_preset_key = request.GET.get("preset", "paddy")
    initial_values = PRESETS.get(selected_preset_key, PRESETS["paddy"])

    context: Dict[str, Any] = {
        "presets": PRESETS,
        "selected_preset": selected_preset_key,
        "inputs": initial_values,
        "results_ready": False,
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
        ai_res["explanation"] = ai_res.get("explanation", "").replace("%%", "%")
        ai_res["explanation_html"] = format_ai_advisory_html(ai_res["explanation"])

        # Step 3: Base64 Visual Diagnostics Charts
        chart_nutrients = fig_to_base64(plot_nutrient_balance(cleaned_inputs))
        chart_ph = fig_to_base64(plot_ph_scale(cleaned_inputs["ph"]))
        chart_predictions = fig_to_base64(plot_top_predictions(prediction["top_recommendations"]))

        # Step 4: Persist User-Based Diagnostic Record in Database
        user = request.user if request.user.is_authenticated else None
        deficiencies_str = "; ".join(analysis.get("deficiencies", [])) if analysis.get("deficiencies") else "None"
        primary_rec = suggestions[0].get("primary_action", "") if suggestions else ""

        record = DiagnosticRecord.objects.create(
            user=user,
            n_value=cleaned_inputs["N"],
            p_value=cleaned_inputs["P"],
            k_value=cleaned_inputs["K"],
            ph_value=cleaned_inputs["ph"],
            temperature=cleaned_inputs["temperature"],
            humidity=cleaned_inputs["humidity"],
            rainfall=cleaned_inputs["rainfall"],
            predicted_crop=prediction["recommended_crop"],
            confidence=round(float(prediction["confidence"]), 4),
            fertility_score=float(analysis["fertility_score"]),
            fertility_grade=analysis["fertility_grade"],
            deficiencies=deficiencies_str,
            primary_recommendation=primary_rec,
            ai_advisory=ai_res.get("explanation", "")
        )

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
            "record_saved": bool(user)
        })
        messages.success(request, f"Diagnostic complete! Optimal crop identified: {context['recommended_crop']}")

    return render(request, "dashboard/index.html", context)


@login_required(login_url="login")
def history_view(request):
    """
    User-based diagnostic search history view.
    Filters exclusively for the authenticated user and allows keyword searching.
    """
    search_query = request.GET.get("q", "").strip()
    user_records = DiagnosticRecord.objects.filter(user=request.user)

    if search_query:
        user_records = user_records.filter(
            Q(predicted_crop__icontains=search_query) |
            Q(deficiencies__icontains=search_query) |
            Q(primary_recommendation__icontains=search_query)
        )

    total_analyses = user_records.count()
    top_crop = "N/A"
    avg_score = "0.0"

    if total_analyses > 0:
        # Calculate most recommended crop
        from django.db.models import Count
        crop_counts = user_records.values("predicted_crop").annotate(count=Count("predicted_crop")).order_by("-count")
        if crop_counts:
            top_crop = crop_counts[0]["predicted_crop"].capitalize()
        # Average fertility score
        from django.db.models import Avg
        avg_result = user_records.aggregate(Avg("fertility_score"))["fertility_score__avg"]
        if avg_result is not None:
            avg_score = f"{avg_result:.1f}"

    record_list = list(user_records)
    for r in record_list:
        r.ai_advisory_html = format_ai_advisory_html(r.ai_advisory)

    context = {
        "search_query": search_query,
        "total_analyses": total_analyses,
        "top_crop": top_crop,
        "avg_score": avg_score,
        "records": record_list,
        "has_records": total_analyses > 0
    }
    return render(request, "dashboard/history.html", context)


@require_POST
@login_required(login_url="login")
def clear_history_view(request):
    """Reset historical diagnostic records for the authenticated user only."""
    DiagnosticRecord.objects.filter(user=request.user).delete()
    messages.success(request, "Your personal diagnostic history has been cleared.")
    return redirect("history")


def login_view(request):
    """User authentication login view with per-field error handling."""
    if request.user.is_authenticated:
        return redirect("diagnostic")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}! Logged in successfully.")
            next_url = request.GET.get("next") or "diagnostic"
            # Prevent redirecting to empty string or external URLs
            if not next_url or not next_url.startswith("/"):
                next_url = "diagnostic"
            return redirect(next_url)
        else:
            # Provide a clear, specific error without leaking which field is wrong
            messages.error(request, "Sign-in failed: incorrect username or password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, "auth/login.html", {"form": form})


def register_view(request):
    """New user registration view with granular per-field validation feedback."""
    if request.user.is_authenticated:
        return redirect("diagnostic")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Account created successfully! Welcome aboard, {user.username}!")
            return redirect("diagnostic")
        else:
            # Collect all field-level and non-field errors into a single flash for screen-reader users
            all_errors = []
            for field, errors in form.errors.items():
                for error in errors:
                    if field == "__all__":
                        all_errors.append(error)
                    else:
                        label = form.fields[field].label if field in form.fields else field.replace("_", " ").title()
                        all_errors.append(f"{label}: {error}")
            if all_errors:
                messages.error(request, " — ".join(all_errors))
    else:
        form = UserCreationForm()

    return render(request, "auth/register.html", {"form": form})


def logout_view(request):
    """User logout view."""
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, "You have been successfully logged out.")
    return redirect("login")


def guide_view(request):
    """System architecture and agronomic reference guide view."""
    return render(request, "dashboard/guide.html", {})


def preset_api_view(request, preset_key):
    """JSON API endpoint returning scenario parameters for instant frontend auto-fill."""
    preset = PRESETS.get(preset_key)
    if preset:
        return JsonResponse({"status": "success", "preset": preset})
    return JsonResponse({"status": "error", "message": "Preset not found"}, status=404)
