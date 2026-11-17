"""
Historical Record Storage & Persistence Module
Week 4 - Soil Analysis and Crop Recommendation System
"""

import os
import csv
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd

DEFAULT_HISTORY_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "history"
)
DEFAULT_HISTORY_FILE = os.path.join(DEFAULT_HISTORY_DIR, "analysis_history.csv")

HISTORY_COLUMNS = [
    "timestamp",
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
    "predicted_crop",
    "confidence",
    "fertility_score",
    "fertility_grade",
    "deficiencies",
    "primary_recommendation"
]


def ensure_history_file(filepath: str = DEFAULT_HISTORY_FILE) -> None:
    """Ensure that the history directory and CSV file with header exist."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    if not os.path.exists(filepath):
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HISTORY_COLUMNS)


def save_analysis_record(
    inputs: Dict[str, float],
    prediction: Dict[str, Any],
    analysis: Dict[str, Any],
    suggestions: List[Dict[str, Any]],
    filepath: str = DEFAULT_HISTORY_FILE
) -> Dict[str, Any]:
    """
    Append an analysis and recommendation record to the historical CSV file.
    
    Returns:
        The record dictionary that was appended.
    """
    ensure_history_file(filepath)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    deficiencies = "; ".join(analysis.get("deficiencies", [])) if analysis.get("deficiencies") else "None"
    
    primary_rec = "Maintain balanced organic matter"
    if suggestions:
        primary_rec = suggestions[0].get("primary_action", primary_rec)

    record = {
        "timestamp": timestamp,
        "N": inputs.get("N", 0.0),
        "P": inputs.get("P", 0.0),
        "K": inputs.get("K", 0.0),
        "temperature": inputs.get("temperature", 0.0),
        "humidity": inputs.get("humidity", 0.0),
        "ph": inputs.get("ph", 0.0),
        "rainfall": inputs.get("rainfall", 0.0),
        "predicted_crop": prediction.get("recommended_crop", "Unknown"),
        "confidence": round(float(prediction.get("confidence", 0.0)), 4),
        "fertility_score": float(analysis.get("fertility_score", 0.0)),
        "fertility_grade": analysis.get("fertility_grade", "Unknown"),
        "deficiencies": deficiencies,
        "primary_recommendation": primary_rec
    }

    with open(filepath, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HISTORY_COLUMNS)
        writer.writerow(record)

    return record


def load_history(filepath: str = DEFAULT_HISTORY_FILE) -> pd.DataFrame:
    """
    Load all historical analysis records as a pandas DataFrame.
    """
    if not os.path.exists(filepath):
        return pd.DataFrame(columns=HISTORY_COLUMNS)

    try:
        df = pd.read_csv(filepath)
        return df
    except Exception as e:
        print(f"[Storage] Error reading history file: {e}")
        return pd.DataFrame(columns=HISTORY_COLUMNS)


def clear_history(filepath: str = DEFAULT_HISTORY_FILE) -> bool:
    """Clear all historical records and reset header."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HISTORY_COLUMNS)
        return True
    except Exception as e:
        print(f"[Storage] Error clearing history: {e}")
        return False

