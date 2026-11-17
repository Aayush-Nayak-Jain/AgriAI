"""
Data Visualization Module for Soil Parameters and ML Predictions
Week 4 - Soil Analysis and Crop Recommendation System
"""

from typing import Dict, Any, List
import matplotlib.pyplot as plt
import numpy as np


def plot_nutrient_balance(inputs: Dict[str, float]) -> plt.Figure:
    """
    Generate horizontal bar chart comparing user soil N, P, K levels
    against optimal agronomic reference intervals.
    """
    nutrients = ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)"]
    user_values = [inputs.get("N", 0.0), inputs.get("P", 0.0), inputs.get("K", 0.0)]
    
    # Agronomic reference intervals [low, high]
    ideal_ranges = [
        (50.0, 100.0),  # N
        (25.0, 50.0),   # P
        (40.0, 80.0)    # K
    ]

    # Bar colors based on whether values fall in optimal range
    colors = []
    for val, (low, high) in zip(user_values, ideal_ranges):
        if val < low:
            colors.append("#E67E22")  # Orange/Amber (Deficient)
        elif low <= val <= high:
            colors.append("#27AE60")  # Green (Optimal)
        else:
            colors.append("#8E44AD")  # Purple/Dark (Excess)

    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=120)
    
    y_pos = np.arange(len(nutrients))
    bars = ax.barh(y_pos, user_values, color=colors, height=0.45, zorder=3)
    
    # Shade optimal zones
    for i, (low, high) in enumerate(ideal_ranges):
        ax.axvspan(low, high, ymin=(i * 0.33) + 0.04, ymax=((i + 1) * 0.33) - 0.04,
                   color="#2ECC71", alpha=0.18, zorder=1)
        ax.text(high + 2, i, f"Optimal: {int(low)}-{int(high)} kg/ha",
                va="center", fontsize=8.5, color="#2C3E50", style="italic")

    # Add numeric labels on bars
    for bar, val in zip(bars, user_values):
        ax.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"{val:.1f} kg/ha",
                va="center", ha="left", fontsize=9, fontweight="bold", color="#1B2631")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(nutrients, fontsize=10, fontweight="semibold")
    ax.set_xlabel("Nutrient Concentration (kg/ha)", fontsize=9.5, labelpad=8)
    ax.set_title("Soil Nutrient Balance vs. Agronomic Benchmarks", fontsize=11, fontweight="bold", pad=10)
    ax.set_xlim(0, max(max(user_values) + 30, 150))
    ax.grid(axis="x", linestyle="--", alpha=0.5, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    return fig


def plot_ph_scale(ph: float) -> plt.Figure:
    """
    Generate horizontal visual spectrum bar illustrating soil pH level (0 to 14).
    """
    fig, ax = plt.subplots(figsize=(8, 1.8), dpi=120)

    # pH color gradient bands
    # Strongly Acidic: 0-5.5, Moderately Acidic: 5.5-6.5, Neutral: 6.5-7.5, Alkaline: 7.5-14
    ax.axvspan(0, 5.5, color="#E74C3C", alpha=0.65, label="Acidic (< 5.5)")
    ax.axvspan(5.5, 6.5, color="#F39C12", alpha=0.60, label="Mod. Acidic (5.5 - 6.5)")
    ax.axvspan(6.5, 7.5, color="#2ECC71", alpha=0.75, label="Optimal (6.5 - 7.5)")
    ax.axvspan(7.5, 8.5, color="#3498DB", alpha=0.60, label="Mod. Alkaline (7.5 - 8.5)")
    ax.axvspan(8.5, 14.0, color="#9B59B6", alpha=0.65, label="Alkaline (> 8.5)")

    # Current pH pointer line and marker
    clamped_ph = max(0.0, min(14.0, ph))
    ax.axvline(clamped_ph, color="#000000", linewidth=3.0, linestyle="-", zorder=4)
    ax.plot(clamped_ph, 0.5, marker="v", markersize=12, color="#000000", zorder=5)

    ax.text(clamped_ph, 0.72, f"Your Soil pH: {ph:.2f}",
            ha="center", va="bottom", fontsize=10, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#000000", alpha=0.9))

    ax.set_xlim(0, 14)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(range(0, 15))
    ax.set_yticks([])
    ax.set_xlabel("pH Scale (0 = Acidic, 7 = Neutral, 14 = Alkaline)", fontsize=9, labelpad=6)
    ax.set_title("Soil pH Classification", fontsize=11, fontweight="bold", pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()

    return fig


def plot_top_predictions(top_recs: List[Dict[str, Any]]) -> plt.Figure:
    """
    Generate horizontal bar chart displaying top-ranked crop recommendations
    and their model confidence probabilities.
    """
    if not top_recs:
        top_recs = [{"crop": "N/A", "probability": 1.0}]

    crops = [r["crop"].capitalize() for r in reversed(top_recs)]
    probs = [r["probability"] * 100 for r in reversed(top_recs)]

    fig, ax = plt.subplots(figsize=(6, 2.5), dpi=120)
    y_pos = np.arange(len(crops))
    
    colors = ["#7DCEA0", "#52BE80", "#27AE60"][-len(crops):]
    bars = ax.barh(y_pos, probs, color=colors, height=0.45, zorder=3)

    for bar, p in zip(bars, probs):
        ax.text(p + 1.5, bar.get_y() + bar.get_height() / 2, f"{p:.1f}%",
                va="center", ha="left", fontsize=9, fontweight="bold", color="#1B2631")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(crops, fontsize=10, fontweight="semibold")
    ax.set_xlim(0, 110)
    ax.set_xlabel("Prediction Confidence (%)", fontsize=9, labelpad=6)
    ax.set_title("Top Recommended Crops (Random Forest)", fontsize=10.5, fontweight="bold", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.5, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    return fig

