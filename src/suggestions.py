"""
Agronomic Soil Improvement and Remediation Suggestion Engine
Week 2 - Soil Analysis and Crop Recommendation System
"""

from typing import Dict, Any, List


def get_ph_remediation(ph: float) -> List[Dict[str, Any]]:
    """Generate recommendations for correcting soil pH imbalances."""
    suggestions: List[Dict[str, Any]] = []

    if ph < 5.5:
        suggestions.append({
            "category": "pH Neutralization (Severe Acidity)",
            "target": "Soil pH",
            "condition": f"Strongly Acidic (pH {ph:.2f})",
            "primary_action": "Apply Agricultural Lime (Calcium Carbonate, CaCO3) or Dolomite",
            "recommended_dosage": "2.0 - 3.5 tonnes/ha, incorporated 15-20 cm into soil 4 weeks before sowing",
            "organic_alternatives": "Aged hardwood ash (1.0 - 1.5 tonnes/ha) or crushed eggshells",
            "rationale": "Severe acidity causes aluminum/manganese toxicity and locks up phosphorus. Liming restores buffering capacity."
        })
    elif 5.5 <= ph < 6.0:
        suggestions.append({
            "category": "pH Neutralization (Mild Acidity)",
            "target": "Soil pH",
            "condition": f"Moderately Acidic (pH {ph:.2f})",
            "primary_action": "Apply Calcitic Lime or Dolomitic Limestone",
            "recommended_dosage": "1.0 - 1.5 tonnes/ha during land preparation",
            "organic_alternatives": "Composted manure and moderate applications of wood ash",
            "rationale": "Brings root-zone pH into the ideal 6.2 - 6.8 range, improving nutrient availability for sensitive crops."
        })
    elif 7.5 < ph <= 8.5:
        suggestions.append({
            "category": "pH Neutralization (Alkaline Soil)",
            "target": "Soil pH",
            "condition": f"Moderately Alkaline (pH {ph:.2f})",
            "primary_action": "Apply Agricultural Gypsum (Calcium Sulfate, CaSO4·2H2O)",
            "recommended_dosage": "1.0 - 2.0 tonnes/ha with adequate irrigation",
            "organic_alternatives": "Elemental sulfur (200 - 400 kg/ha) or acidic organic matter (peat moss, pine needle compost)",
            "rationale": "Calcium replaces sodium on exchange sites without raising pH, loosening soil and enhancing water infiltration."
        })
    elif ph > 8.5:
        suggestions.append({
            "category": "pH Neutralization (Severe Saline/Alkaline)",
            "target": "Soil pH",
            "condition": f"Strongly Alkaline (pH {ph:.2f})",
            "primary_action": "Intensive Gypsum Application + Drainage Leaching",
            "recommended_dosage": "3.0 - 5.0 tonnes/ha followed by deep flooding/flushing with low-sodium water",
            "organic_alternatives": "Elemental sulfur (500 kg/ha) combined with green manuring (Sesbania/Dhaincha)",
            "rationale": "Severe alkalinity destroys soil structure. Deep gypsum incorporation flushes harmful salts past the root zone."
        })

    return suggestions


def get_nitrogen_remediation(n_value: float) -> List[Dict[str, Any]]:
    """Generate recommendations for Nitrogen balance."""
    suggestions: List[Dict[str, Any]] = []

    if n_value < 50.0:
        suggestions.append({
            "category": "Nitrogen Enrichment",
            "target": "Nitrogen (N)",
            "condition": f"Low Nitrogen ({n_value:.1f} kg/ha)",
            "primary_action": "Apply Split-Dose Nitrogenous Fertilizer (Urea 46% N or Ammonium Sulfate)",
            "recommended_dosage": "80 - 120 kg/ha of Urea split into basal (at sowing) and top-dressing (at active tillering)",
            "organic_alternatives": "Well-decomposed Farmyard Manure (FYM) 10-15 tonnes/ha or intercropping with legumes (clover, cowpea)",
            "rationale": "Nitrogen is critical for chlorophyll formation and vegetative vigor. Split applications prevent leaching losses."
        })
    elif n_value > 100.0:
        suggestions.append({
            "category": "Nitrogen Moderation",
            "target": "Nitrogen (N)",
            "condition": f"Excess Nitrogen ({n_value:.1f} kg/ha)",
            "primary_action": "Suspend Synthetic Nitrogen Applications",
            "recommended_dosage": "Zero basal N fertilizer; apply high-carbon mulch (paddy straw or sawdust)",
            "organic_alternatives": "Plant heavy-feeder cover crops (sorghum, brassicas) to uptake surplus N",
            "rationale": "Excessive nitrogen delays flowering, creates weak/lodging vegetative growth, and increases pest susceptibility."
        })

    return suggestions


def get_phosphorus_remediation(p_value: float) -> List[Dict[str, Any]]:
    """Generate recommendations for Phosphorus balance."""
    suggestions: List[Dict[str, Any]] = []

    if p_value < 25.0:
        suggestions.append({
            "category": "Phosphorus Enrichment",
            "target": "Phosphorus (P)",
            "condition": f"Low Phosphorus ({p_value:.1f} kg/ha)",
            "primary_action": "Apply Single Superphosphate (SSP 16% P2O5) or DAP (Diammonium Phosphate)",
            "recommended_dosage": "100 - 150 kg/ha of SSP band-placed near root zone at sowing",
            "organic_alternatives": "Steamed bone meal (200 - 300 kg/ha) and Phosphate Solubilizing Bacteria (PSB) bio-fertilizer",
            "rationale": "Phosphorus accelerates early root proliferation and energy transfer (ATP). Placement near seed prevents fixation."
        })
    elif p_value > 50.0:
        suggestions.append({
            "category": "Phosphorus Moderation",
            "target": "Phosphorus (P)",
            "condition": f"Excess Phosphorus ({p_value:.1f} kg/ha)",
            "primary_action": "Avoid Phosphatic Fertilizers",
            "recommended_dosage": "Omit SSP/DAP for current season",
            "organic_alternatives": "Maintain regular aeration and monitor zinc/iron uptake",
            "rationale": "Surplus phosphorus can inhibit zinc and iron absorption and increase risk of agricultural runoff."
        })

    return suggestions


def get_potassium_remediation(k_value: float) -> List[Dict[str, Any]]:
    """Generate recommendations for Potassium balance."""
    suggestions: List[Dict[str, Any]] = []

    if k_value < 40.0:
        suggestions.append({
            "category": "Potassium Enrichment",
            "target": "Potassium (K)",
            "condition": f"Low Potassium ({k_value:.1f} kg/ha)",
            "primary_action": "Apply Muriate of Potash (MOP 60% K2O) or Potassium Sulfate (SOP)",
            "recommended_dosage": "50 - 75 kg/ha applied as basal dressing or early flowering split",
            "organic_alternatives": "Wood ash (200 - 400 kg/ha) or composted banana/crop residues",
            "rationale": "Potassium governs stomatal regulation, disease tolerance, drought resilience, and grain/fruit filling."
        })
    elif k_value > 80.0:
        suggestions.append({
            "category": "Potassium Moderation",
            "target": "Potassium (K)",
            "condition": f"Excess Potassium ({k_value:.1f} kg/ha)",
            "primary_action": "Limit Potash Applications",
            "recommended_dosage": "No supplemental potassium required",
            "organic_alternatives": "Ensure balanced magnesium and calcium ratios",
            "rationale": "High potassium can antagonize magnesium and calcium uptake, resulting in physiological leaf scorch."
        })

    return suggestions


def get_soil_health_best_practices() -> Dict[str, Any]:
    """Universal organic and conservation farming recommendations."""
    return {
        "category": "Soil Organic Structure & Conservation",
        "target": "Soil Biology & Structure",
        "condition": "Maintenance & Conditioning",
        "primary_action": "Incorporate Decomposed Organic Compost or Vermicompost",
        "recommended_dosage": "3.0 - 5.0 tonnes/ha annually prior to primary tillage",
        "organic_alternatives": "Biochar (1 tonne/ha), green manuring, and organic mulch (crop residue)",
        "rationale": "Enhances microbial diversity, improves soil cation exchange capacity (CEC), and increases water-holding capacity."
    }


def generate_recommendations(analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Main suggestion engine entry point. Synthesizes soil deficiencies
    and generates prioritized remediation items.
    
    Args:
        analysis_report: Report generated by `soil_analyzer.analyze_soil()`
        
    Returns:
        List of remediation suggestion objects
    """
    suggestions: List[Dict[str, Any]] = []

    nutrients = analysis_report.get("nutrients", {})
    
    # 1. pH Remediation (Highest Priority)
    if "ph" in nutrients:
        ph_val = float(nutrients["ph"]["value"])
        suggestions.extend(get_ph_remediation(ph_val))

    # 2. Nitrogen Remediation
    if "N" in nutrients:
        n_val = float(nutrients["N"]["value"])
        suggestions.extend(get_nitrogen_remediation(n_val))

    # 3. Phosphorus Remediation
    if "P" in nutrients:
        p_val = float(nutrients["P"]["value"])
        suggestions.extend(get_phosphorus_remediation(p_val))

    # 4. Potassium Remediation
    if "K" in nutrients:
        k_val = float(nutrients["K"]["value"])
        suggestions.extend(get_potassium_remediation(k_val))

    # 5. Always include organic soil health conditioning best practices
    suggestions.append(get_soil_health_best_practices())

    return suggestions


if __name__ == "__main__":
    from soil_analyzer import analyze_soil
    sample = {"N": 35.0, "P": 15.0, "K": 70.0, "ph": 5.2, "temperature": 25.0, "humidity": 70.0, "rainfall": 100.0}
    report = analyze_soil(sample)
    recs = generate_recommendations(report)
    print(f"Generated {len(recs)} suggestions:")
    for idx, r in enumerate(recs, 1):
        print(f"  {idx}. [{r['category']}] -> {r['primary_action']}")

