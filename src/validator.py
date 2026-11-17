"""
Input Validation and Sanitization Module
Week 2 - Soil Analysis and Crop Recommendation System
"""

from typing import Dict, Any, Tuple, List

# Realistic Agronomic and Environmental Constraints
PARAM_CONSTRAINTS = {
    "N": {
        "min": 0.0,
        "max": 200.0,
        "unit": "kg/ha",
        "label": "Nitrogen (N)",
        "default": 50.0
    },
    "P": {
        "min": 0.0,
        "max": 200.0,
        "unit": "kg/ha",
        "label": "Phosphorus (P)",
        "default": 50.0
    },
    "K": {
        "min": 0.0,
        "max": 300.0,
        "unit": "kg/ha",
        "label": "Potassium (K)",
        "default": 50.0
    },
    "temperature": {
        "min": -10.0,
        "max": 60.0,
        "unit": "°C",
        "label": "Temperature",
        "default": 25.0
    },
    "humidity": {
        "min": 0.0,
        "max": 100.0,
        "unit": "%",
        "label": "Relative Humidity",
        "default": 70.0
    },
    "ph": {
        "min": 0.0,
        "max": 14.0,
        "unit": "pH",
        "label": "Soil pH",
        "default": 6.5
    },
    "rainfall": {
        "min": 0.0,
        "max": 1000.0,
        "unit": "mm",
        "label": "Rainfall",
        "default": 100.0
    }
}


def validate_parameter(name: str, value: Any) -> Tuple[bool, float, str]:
    """
    Validate and cast an individual parameter.
    
    Args:
        name: Name of parameter ('N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall')
        value: Input value (numeric or string convertible to float)
        
    Returns:
        (is_valid, cast_value, error_message)
    """
    if name not in PARAM_CONSTRAINTS:
        return False, 0.0, f"Unknown parameter '{name}'."

    meta = PARAM_CONSTRAINTS[name]
    
    # Check numeric type
    try:
        val = float(value)
    except (ValueError, TypeError):
        return False, 0.0, f"{meta['label']} must be a valid numeric value, got '{value}'."

    # Check bounds
    if val < meta["min"] or val > meta["max"]:
        return (
            False,
            val,
            f"{meta['label']} ({val} {meta['unit']}) is out of acceptable bounds "
            f"[{meta['min']}, {meta['max']} {meta['unit']}]."
        )

    return True, val, ""


def validate_all(inputs: Dict[str, Any]) -> Tuple[bool, Dict[str, float], List[str]]:
    """
    Validate full parameter dictionary for inference and analysis.
    
    Args:
        inputs: Dictionary of raw inputs
        
    Returns:
        (is_valid, cleaned_inputs, error_messages)
    """
    cleaned: Dict[str, float] = {}
    errors: List[str] = []

    for param_name, meta in PARAM_CONSTRAINTS.items():
        if param_name not in inputs:
            errors.append(f"Missing required parameter '{param_name}' ({meta['label']}).")
            continue

        is_valid, val, err = validate_parameter(param_name, inputs[param_name])
        if not is_valid:
            errors.append(err)
        else:
            cleaned[param_name] = round(val, 2)

    return (len(errors) == 0), cleaned, errors

