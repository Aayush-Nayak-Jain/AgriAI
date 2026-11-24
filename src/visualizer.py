"""
Data Visualization Module for Soil Parameters and ML Predictions
Week 4/5 - Polished Design & Visual Theme
"""

from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Global visualization style constants
THEME_FONT = "sans-serif"
COLOR_PRIMARY_GREEN = "#2E7D32"
COLOR_LIGHT_GREEN = "#A5D6A7"
COLOR_BG_BAND = "#E8F5E9"
COLOR_DEFICIENT = "#D97706"  # Amber / Warning
COLOR_OPTIMAL = "#16A34A"    # Vibrant emerald
COLOR_EXCESS = "#7C3AED"     # Royal purple
COLOR_TEXT = "#1E293B"       # Slate dark
COLOR_GRID = "#E2E8F0"       # Subtle slate border


def setup_matplotlib_theme():
    """Apply global matplotlib aesthetic adjustments matching Streamlit theme."""
    plt.rcParams["font.family"] = THEME_FONT
    plt.rcParams["figure.facecolor"] = "#FFFFFF"
    plt.rcParams["axes.facecolor"] = "#FFFFFF"
    plt.rcParams["axes.edgecolor"] = COLOR_GRID
    plt.rcParams["text.color"] = COLOR_TEXT
    plt.rcParams["axes.labelcolor"] = COLOR_TEXT
    plt.rcParams["xtick.color"] = "#64748B"
    plt.rcParams["ytick.color"] = "#64748B"


setup_matplotlib_theme()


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

    colors = []
    for val, (low, high) in zip(user_values, ideal_ranges):
        if val < low:
            colors.append(COLOR_DEFICIENT)
        elif low <= val <= high:
            colors.append(COLOR_OPTIMAL)
        else:
            colors.append(COLOR_EXCESS)

    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=130)
    y_pos = np.arange(len(nutrients))
    
    # Draw bars with subtle rounded appearance
    bars = ax.barh(y_pos, user_values, color=colors, height=0.48, zorder=3, edgecolor="none")
    
    # Shade optimal benchmark corridors
    for i, (low, high) in enumerate(ideal_ranges):
        ax.axvspan(low, high, ymin=(i * 0.33) + 0.03, ymax=((i + 1) * 0.33) - 0.03,
                   color=COLOR_BG_BAND, alpha=0.9, zorder=1)
        ax.text(high + 2.5, i, f"Target: {int(low)}–{int(high)} kg/ha",
                va="center", fontsize=8.5, color="#475569", style="italic")

    # Add numeric value tags on bars
    for bar, val in zip(bars, user_values):
        ax.text(val + 2.0, bar.get_y() + bar.get_height() / 2, f"{val:.1f} kg/ha",
                va="center", ha="left", fontsize=9.5, fontweight="bold", color=COLOR_TEXT)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(nutrients, fontsize=10, fontweight="bold")
    ax.set_xlabel("Soil Concentration (kg/ha)", fontsize=9.5, labelpad=8, fontweight="bold")
    ax.set_title("Soil Nutrient Distribution vs. Optimal Agronomic Zones", fontsize=11, fontweight="bold", pad=12, loc="left", color="#0F172A")
    ax.set_xlim(0, max(max(user_values) + 35, 140))
    ax.grid(axis="x", linestyle="--", alpha=0.6, zorder=0, color=COLOR_GRID)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(COLOR_GRID)
    ax.spines["bottom"].set_color(COLOR_GRID)
    fig.tight_layout()

    return fig


def fig_to_base64(fig: plt.Figure) -> str:
    """
    Convert a Matplotlib figure into a base64-encoded PNG data string
    for clean embedding in Django HTML templates without writing to disk.
    """
    import io
    import base64
    
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130)
    buf.seek(0)
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close(fig)
    return encoded


def plot_ph_scale(ph: float) -> plt.Figure:
    """
    Generate clean visual spectrum ribbon for soil pH classification.
    """
    fig, ax = plt.subplots(figsize=(8, 2.0), dpi=130)

    # Color segments
    ax.axvspan(0, 5.5, color="#EF4444", alpha=0.65, label="Acidic (< 5.5)")
    ax.axvspan(5.5, 6.5, color="#F59E0B", alpha=0.60, label="Mod. Acidic (5.5 - 6.5)")
    ax.axvspan(6.5, 7.5, color="#10B981", alpha=0.75, label="Optimal (6.5 - 7.5)")
    ax.axvspan(7.5, 8.5, color="#3B82F6", alpha=0.60, label="Mod. Alkaline (7.5 - 8.5)")
    ax.axvspan(8.5, 14.0, color="#8B5CF6", alpha=0.65, label="Alkaline (> 8.5)")

    clamped_ph = max(0.0, min(14.0, ph))
    ax.axvline(clamped_ph, color="#0F172A", linewidth=2.8, linestyle="-", zorder=4)
    ax.plot(clamped_ph, 0.45, marker="v", markersize=13, color="#0F172A", zorder=5)

    ax.text(clamped_ph, 0.68, f"Measured pH: {ph:.2f}",
            ha="center", va="bottom", fontsize=10, fontweight="bold",
            color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.95))

    ax.set_xlim(0, 14)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(range(0, 15))
    ax.set_yticks([])
    ax.set_xlabel("pH Spectrum (0 = Strongly Acidic, 7 = Neutral, 14 = Strongly Alkaline)", fontsize=9, labelpad=7, fontweight="bold")
    ax.set_title("Soil pH Diagnostic Gauge", fontsize=11, fontweight="bold", pad=10, loc="left", color="#0F172A")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(COLOR_GRID)
    fig.tight_layout()

    return fig


def fig_to_base64(fig: plt.Figure) -> str:
    """
    Convert a Matplotlib figure into a base64-encoded PNG data string
    for clean embedding in Django HTML templates without writing to disk.
    """
    import io
    import base64
    
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130)
    buf.seek(0)
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close(fig)
    return encoded


def plot_top_predictions(top_recs: List[Dict[str, Any]]) -> plt.Figure:
    """
    Generate horizontal bar chart displaying top-ranked crop recommendations.
    """
    if not top_recs:
        top_recs = [{"crop": "N/A", "probability": 1.0}]

    crops = [r["crop"].capitalize() for r in reversed(top_recs)]
    probs = [r["probability"] * 100 for r in reversed(top_recs)]

    fig, ax = plt.subplots(figsize=(6.5, 2.6), dpi=130)
    y_pos = np.arange(len(crops))
    
    # Modern gradient green hues
    bar_colors = ["#86EFAC", "#4ADE80", "#16A34A"][-len(crops):]
    bars = ax.barh(y_pos, probs, color=bar_colors, height=0.48, zorder=3, edgecolor="none")

    for bar, p in zip(bars, probs):
        ax.text(p + 1.8, bar.get_y() + bar.get_height() / 2, f"{p:.1f}%",
                va="center", ha="left", fontsize=9.5, fontweight="bold", color=COLOR_TEXT)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(crops, fontsize=10.5, fontweight="bold")
    ax.set_xlim(0, 115)
    ax.set_xlabel("Model Confidence (%)", fontsize=9.5, labelpad=7, fontweight="bold")
    ax.set_title("Machine Learning Recommendation Ranking", fontsize=11, fontweight="bold", pad=10, loc="left", color="#0F172A")
    ax.grid(axis="x", linestyle="--", alpha=0.6, zorder=0, color=COLOR_GRID)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(COLOR_GRID)
    ax.spines["bottom"].set_color(COLOR_GRID)
    fig.tight_layout()

    return fig


def fig_to_base64(fig: plt.Figure) -> str:
    """
    Convert a Matplotlib figure into a base64-encoded PNG data string
    for clean embedding in Django HTML templates without writing to disk.
    """
    import io
    import base64
    
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130)
    buf.seek(0)
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close(fig)
    return encoded
