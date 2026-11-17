"""
Soil Health and Nutrient Deficiency Analysis Module
Week 2 - Soil Analysis and Crop Recommendation System
"""

from typing import Dict, Any, List, Tuple


# Standard Agronomic Reference Thresholds (in kg/ha, except pH)
NUTRIENT_THRESHOLDS = {
    "N": {
        "name": "Nitrogen",
        "unit": "kg/ha",
        "low": 50.0,
        "high": 100.0,
        "optimal_min": 50.0,
        "optimal_max": 100.0,
        "ideal_target": 75.0
    },
    "P": {
        "name": "Phosphorus",
        "unit": "kg/ha",
        "low": 25.0,
        "high": 50.0,
        "optimal_min": 25.0,
        "optimal_max": 50.0,
        "ideal_target": 37.5
    },
    "K": {
        "name": "Potassium",
        "unit": "kg/ha",
        "low": 40.0,
        "high": 80.0,
        "optimal_min": 40.0,
        "optimal_max": 80.0,
        "ideal_target": 60.0
    }
}


def classify_ph(ph: float) -> Dict[str, Any]:
    """
    Classify soil pH into standard agronomic acidity/alkalinity classifications.
    """
    if ph < 5.5:
        category = "Strongly Acidic"
        status = "DEFICIENT"  # Acid stress
        description = "Soil is strongly acidic, which severely restricts phosphorus and molybdenum availability."
    elif 5.5 <= ph < 6.5:
        category = "Moderately Acidic"
        status = "ACCEPTABLE"
        description = "Soil is slightly acidic; suitable for tea, potato, and sweet potato, but needs slight buffering for legumes."
    elif 6.5 <= ph <= 7.5:
        category = "Neutral (Optimal)"
        status = "OPTIMAL"
        description = "Soil pH is in the optimal range for maximum nutrient solubility and microbial activity."
    elif 7.5 < ph <= 8.5:
        category = "Moderately Alkaline"
        status = "ACCEPTABLE"
        description = "Soil is alkaline; may reduce micronutrient (iron, zinc, manganese) availability."
    else:
        category = "Strongly Alkaline"
        status = "EXCESS"  # Salinity/alkalinity stress
        description = "Soil is strongly alkaline/saline, hindering root respiration and nutrient uptake."

    return {
        "parameter": "pH",
        "value": ph,
        "category": category,
        "status": status,
        "ideal_range": "6.0 - 7.5",
        "description": description
    }


def classify_nutrient(param: str, value: float) -> Dict[str, Any]:
    """
    Classify N, P, or K levels against agronomic benchmarks.
    """
    meta = NUTRIENT_THRESHOLDS[param]
    name = meta["name"]
    unit = meta["unit"]
    
    if value < meta["low"]:
        status = "DEFICIENT"
        category = "Low"
        description = f"{name} level ({value} {unit}) is below the threshold of {meta['low']} {unit}."
    elif meta["low"] <= value <= meta["high"]:
        status = "OPTIMAL"
        category = "Optimal"
        description = f"{name} level ({value} {unit}) is within the balanced range ({meta['low']} - {meta['high']} {unit})."
    else:
        status = "EXCESS"
        category = "High / Excess"
        description = f"{name} level ({value} {unit}) is above the optimal threshold of {meta['high']} {unit}."

    return {
        "parameter": param,
        "name": name,
        "value": value,
        "unit": unit,
        "category": category,
        "status": status,
        "optimal_range": f"{meta['low']} - {meta['high']} {unit}",
        "description": description
    }


def calculate_fertility_score(n: float, p: float, k: float, ph: float) -> Tuple[float, str, Dict[str, float]]:
    """
    Compute a composite Soil Fertility Index (0 to 100) based on N, P, K, and pH.
    Each of the 4 components contributes up to 25 points.
    """
    # 1. Nitrogen Score (0 - 25)
    if 50.0 <= n <= 100.0:
        n_score = 25.0
    elif n < 50.0:
        n_score = max(5.0, (n / 50.0) * 25.0)
    else:  # n > 100
        n_score = max(10.0, 25.0 - ((n - 100.0) / 100.0) * 15.0)

    # 2. Phosphorus Score (0 - 25)
    if 25.0 <= p <= 50.0:
        p_score = 25.0
    elif p < 25.0:
        p_score = max(5.0, (p / 25.0) * 25.0)
    else:
        p_score = max(10.0, 25.0 - ((p - 50.0) / 100.0) * 15.0)

    # 3. Potassium Score (0 - 25)
    if 40.0 <= k <= 80.0:
        k_score = 25.0
    elif k < 40.0:
        k_score = max(5.0, (k / 40.0) * 25.0)
    else:
        k_score = max(10.0, 25.0 - ((k - 80.0) / 120.0) * 15.0)

    # 4. pH Score (0 - 25)
    if 6.0 <= ph <= 7.5:
        ph_score = 25.0
    elif ph < 6.0:
        # Distance from 6.0 down to 3.5
        ph_score = max(5.0, 25.0 - ((6.0 - ph) / 2.5) * 20.0)
    else:  # ph > 7.5
        # Distance from 7.5 up to 9.5
        ph_score = max(5.0, 25.0 - ((ph - 7.5) / 2.0) * 20.0)

    total_score = round(n_score + p_score + k_score + ph_score, 1)

    if total_score >= 80.0:
        grade = "Excellent"
    elif total_score >= 65.0:
        grade = "Good"
    elif total_score >= 50.0:
        grade = "Moderate"
    else:
        grade = "Poor / Degraded"

    breakdown = {
        "nitrogen_score": round(n_score, 1),
        "phosphorus_score": round(p_score, 1),
        "potassium_score": round(k_score, 1),
        "ph_score": round(ph_score, 1)
    }

    return total_score, grade, breakdown


def analyze_soil(soil_data: Dict[str, float]) -> Dict[str, Any]:
    """
    Comprehensive soil analysis evaluating nutrient balances, pH status,
    deficiency flags, and composite fertility score.
    
    Args:
        soil_data: Cleaned dict containing 'N', 'P', 'K', 'ph', and climate values
        
    Returns:
        Structured analysis report
    """
    n_val = float(soil_data["N"])
    p_val = float(soil_data["P"])
    k_val = float(soil_data["K"])
    ph_val = float(soil_data["ph"])

    n_analysis = classify_nutrient("N", n_val)
    p_analysis = classify_nutrient("P", p_val)
    k_analysis = classify_nutrient("K", k_val)
    ph_analysis = classify_ph(ph_val)

    score, grade, score_breakdown = calculate_fertility_score(n_val, p_val, k_val, ph_val)

    # Identify primary deficiencies
    deficiencies: List[str] = []
    if n_analysis["status"] == "DEFICIENT":
        deficiencies.append("Low Nitrogen (N)")
    elif n_analysis["status"] == "EXCESS":
        deficiencies.append("Excess Nitrogen (N)")

    if p_analysis["status"] == "DEFICIENT":
        deficiencies.append("Low Phosphorus (P)")
    elif p_analysis["status"] == "EXCESS":
        deficiencies.append("Excess Phosphorus (P)")

    if k_analysis["status"] == "DEFICIENT":
        deficiencies.append("Low Potassium (K)")
    elif k_analysis["status"] == "EXCESS":
        deficiencies.append("Excess Potassium (K)")

    if ph_val < 6.0:
        deficiencies.append(f"Acidic Soil (pH {ph_val:.1f})")
    elif ph_val > 7.5:
        deficiencies.append(f"Alkaline Soil (pH {ph_val:.1f})")

    has_deficiencies = len(deficiencies) > 0

    return {
        "fertility_score": score,
        "fertility_grade": grade,
        "score_breakdown": score_breakdown,
        "nutrients": {
            "N": n_analysis,
            "P": p_analysis,
            "K": k_analysis,
            "ph": ph_analysis
        },
        "deficiencies": deficiencies,
        "has_deficiencies": has_deficiencies,
        "summary": (
            f"Soil Fertility is rated as {grade} ({score}/100). "
            + (f"Deficiencies detected: {', '.join(deficiencies)}." if has_deficiencies else "Nutrient levels and pH are well balanced.")
        )
    }


if __name__ == "__main__":
    test_sample = {
        "N": 35.0,
        "P": 18.0,
        "K": 60.0,
        "ph": 5.2,
        "temperature": 25.0,
        "humidity": 70.0,
        "rainfall": 120.0
    }
    report = analyze_soil(test_sample)
    print("Soil Analysis Summary:")
    print(f"  Score:        {report['fertility_score']}/100 ({report['fertility_grade']})")
    print(f"  Deficiencies: {report['deficiencies']}")
    print(f"  Summary:      {report['summary']}")
