"""
Soil Analysis and Crop Recommendation System
Streamlit Interactive Dashboard (Week 4)
"""

import os
import streamlit as st
import pandas as pd

from src.validator import validate_all, PARAM_CONSTRAINTS
from src.predictor import get_default_predictor
from src.soil_analyzer import analyze_soil
from src.suggestions import generate_recommendations
from src.ai_explainer import AIExplainer, get_api_key
from src.storage import save_analysis_record, load_history, clear_history
from src.visualizer import plot_nutrient_balance, plot_ph_scale, plot_top_predictions

# ---------------------------------------------------------
# Page Configuration & Theming
# ---------------------------------------------------------
st.set_page_config(
    page_title="Soil Analysis & AI Crop Recommendation",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1B4D3E;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #556B2F;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #F0F9F4 0%, #E6F4EA 100%);
        border-radius: 12px;
        padding: 18px;
        border-left: 6px solid #2E7D32;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
    }
    .advisory-card {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #E0E0E0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.04);
        margin-top: 1rem;
    }
    .badge-deficient {
        background-color: #FADBD8;
        color: #922B21;
        padding: 4px 10px;
        border-radius: 15px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-optimal {
        background-color: #D4EFDF;
        color: #196F3D;
        padding: 4px 10px;
        border-radius: 15px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-excess {
        background-color: #E8DAEF;
        color: #6C3483;
        padding: 4px 10px;
        border-radius: 15px;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# Cached Services & Resources
# ---------------------------------------------------------
@st.cache_resource
def load_predictor():
    """Load machine learning model once and cache across user sessions."""
    return get_default_predictor()


@st.cache_resource
def load_explainer():
    """Load AI Explainer engine."""
    return AIExplainer()


predictor = load_predictor()
explainer = load_explainer()


# ---------------------------------------------------------
# Preset Scenarios
# ---------------------------------------------------------
PRESETS = {
    "Custom Values (Manual Entry)": {
        "N": 50.0, "P": 50.0, "K": 50.0, "ph": 6.5,
        "temperature": 25.0, "humidity": 70.0, "rainfall": 100.0
    },
    "Paddy / Rice Conditions (High Rain, Neutral pH)": {
        "N": 80.0, "P": 40.0, "K": 40.0, "ph": 6.5,
        "temperature": 24.0, "humidity": 82.0, "rainfall": 220.0
    },
    "Coffee Plantation (Cool, Acidic, Moderate Rain)": {
        "N": 100.0, "P": 30.0, "K": 30.0, "ph": 6.8,
        "temperature": 26.0, "humidity": 58.0, "rainfall": 160.0
    },
    "Cotton Soil (High Nutrients, Warm Climate)": {
        "N": 120.0, "P": 45.0, "K": 20.0, "ph": 6.9,
        "temperature": 24.0, "humidity": 80.0, "rainfall": 80.0
    },
    "Degraded Acidic Soil (Low NPK, High Acidity)": {
        "N": 20.0, "P": 12.0, "K": 15.0, "ph": 4.8,
        "temperature": 27.0, "humidity": 65.0, "rainfall": 110.0
    },
    "Alkaline Saline Soil (High pH & Potassium)": {
        "N": 65.0, "P": 35.0, "K": 95.0, "ph": 8.4,
        "temperature": 29.0, "humidity": 45.0, "rainfall": 60.0
    }
}


# ---------------------------------------------------------
# Sidebar Navigation & Settings
# ---------------------------------------------------------
st.sidebar.image("https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=400&q=80", use_container_width=True)
st.sidebar.title("🌱 Soil & Crop AI")
st.sidebar.caption("Intelligent Agronomic Decision-Support System")

nav_choice = st.sidebar.radio(
    "Navigation Menu",
    [
        "🚜 Diagnostic Dashboard",
        "📜 Historical Analysis Log",
        "ℹ️ System & Agronomic Guide"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("AI Engine Status")
api_key_found = bool(get_api_key())
if api_key_found:
    st.sidebar.success("🟢 Google Gemini API: Active")
else:
    st.sidebar.info("🟡 Gemini API: Offline Mode (Local Engine Active)")
    st.sidebar.caption("Set `GEMINI_API_KEY` in `.env` to enable live Gemini AI.")

st.sidebar.markdown("---")
st.sidebar.caption("Model: Random Forest (Accuracy: 99.55%)")


# =========================================================
# VIEW 1: DIAGNOSTIC DASHBOARD
# =========================================================
if nav_choice == "🚜 Diagnostic Dashboard":
    st.markdown('<div class="main-header">🌱 Soil Health Analysis & Crop Recommendation</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Enter your soil nutrient values and environmental parameters to predict optimal crops, detect nutrient deficiencies, and receive actionable remediation guidance.</div>', unsafe_allow_html=True)

    # Preset selection
    preset_name = st.selectbox("📂 Load Preset Agricultural Scenario:", list(PRESETS.keys()))
    preset = PRESETS[preset_name]

    col_input, col_results = st.columns([1, 1.25], gap="large")

    with col_input:
        st.subheader("📋 Enter Soil & Climate Parameters")
        
        with st.form("soil_input_form"):
            st.markdown("##### 🧪 Soil Chemical Properties")
            c1, c2 = st.columns(2)
            with c1:
                n_input = st.number_input(
                    "Nitrogen (N) [kg/ha]:",
                    min_value=0.0, max_value=200.0,
                    value=float(preset["N"]), step=1.0,
                    help="Soil available nitrogen (Standard optimal: 50 - 100 kg/ha)"
                )
                p_input = st.number_input(
                    "Phosphorus (P) [kg/ha]:",
                    min_value=0.0, max_value=200.0,
                    value=float(preset["P"]), step=1.0,
                    help="Soil available phosphorus (Standard optimal: 25 - 50 kg/ha)"
                )
            with c2:
                k_input = st.number_input(
                    "Potassium (K) [kg/ha]:",
                    min_value=0.0, max_value=300.0,
                    value=float(preset["K"]), step=1.0,
                    help="Soil available potassium (Standard optimal: 40 - 80 kg/ha)"
                )
                ph_input = st.number_input(
                    "Soil pH (0 - 14):",
                    min_value=0.0, max_value=14.0,
                    value=float(preset["ph"]), step=0.1,
                    help="Acidity/alkalinity scale (Standard optimal: 6.0 - 7.5)"
                )

            st.markdown("##### ⛅ Environmental Conditions")
            c3, c4 = st.columns(2)
            with c3:
                temp_input = st.number_input(
                    "Temperature [°C]:",
                    min_value=-10.0, max_value=60.0,
                    value=float(preset["temperature"]), step=0.5
                )
                hum_input = st.number_input(
                    "Humidity [%]:",
                    min_value=0.0, max_value=100.0,
                    value=float(preset["humidity"]), step=1.0
                )
            with c4:
                rain_input = st.number_input(
                    "Rainfall [mm]:",
                    min_value=0.0, max_value=1000.0,
                    value=float(preset["rainfall"]), step=5.0
                )

            submit_btn = st.form_submit_button("🔬 Run Diagnostic & AI Recommendation", use_container_width=True, type="primary")

    with col_results:
        # Check if form submitted or initial load
        raw_inputs = {
            "N": n_input,
            "P": p_input,
            "K": k_input,
            "ph": ph_input,
            "temperature": temp_input,
            "humidity": hum_input,
            "rainfall": rain_input
        }

        # 1. Validation
        is_valid, cleaned_inputs, errors = validate_all(raw_inputs)

        if not is_valid:
            st.error("⚠️ Input Validation Errors Detected:")
            for err in errors:
                st.write(f"- {err}")
        else:
            # 2. Pipeline Execution
            with st.spinner("Analyzing soil nutrients, running ML prediction, and generating AI guidance..."):
                prediction = predictor.predict(cleaned_inputs)
                analysis = analyze_soil(cleaned_inputs)
                suggestions = generate_recommendations(analysis)
                ai_res = explainer.explain(prediction, analysis, suggestions)

                # Persist to history only on explicit button submit
                if submit_btn:
                    save_analysis_record(cleaned_inputs, prediction, analysis, suggestions)
                    st.toast("✅ Analysis report saved to history log!", icon="💾")

            # 3. Display Hero Summary Card
            crop_name = prediction["recommended_crop"].capitalize()
            confidence = prediction["confidence"] * 100
            score = analysis["fertility_score"]
            grade = analysis["fertility_grade"]

            st.markdown(f"""
            <div class="metric-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; color: #2E7D32; font-weight: bold;">Optimal Recommended Crop</span>
                        <h1 style="margin: 0; color: #1B4D3E; font-size: 2.5rem;">🌾 {crop_name}</h1>
                        <span style="font-size: 0.95rem; color: #4F6D7A;">Prediction Confidence: <b>{confidence:.1f}%</b></span>
                    </div>
                    <div style="text-align: right; border-left: 2px solid #C8E6C9; padding-left: 20px;">
                        <span style="font-size: 0.85rem; color: #555;">Soil Fertility Score</span>
                        <h2 style="margin: 0; color: #2E7D32;">{score} <span style="font-size: 1rem; color: #777;">/ 100</span></h2>
                        <span style="font-weight: bold; color: #1B4D3E;">Grade: {grade}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Results Tabs
            tab_recs, tab_charts, tab_ai = st.tabs([
                "🛠️ Remediation Plan",
                "📊 Visual Diagnostics",
                "🤖 AI Agronomic Advisory"
            ])

            with tab_recs:
                st.subheader("Nutrient & pH Status Breakdown")
                
                # Deficiencies Badges
                if analysis["has_deficiencies"]:
                    st.markdown("**Identified Soil Conditions:**")
                    badges_html = " ".join([f'<span class="badge-deficient">⚠️ {d}</span>' for d in analysis["deficiencies"]])
                    st.markdown(badges_html, unsafe_allow_html=True)
                else:
                    st.markdown('<span class="badge-optimal">✅ All nutrients and pH are within ideal ranges.</span>', unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("##### 📌 Prioritized Action Plan")
                
                for idx, s in enumerate(suggestions, 1):
                    with st.expander(f"**Step {idx}: {s['category']}** — {s['primary_action']}", expanded=(idx <= 2)):
                        st.markdown(f"- **Recommended Field Dosage:** {s.get('recommended_dosage', 'Standard rate')}")
                        st.markdown(f"- **Organic / Sustainable Alternatives:** {s.get('organic_alternatives', 'Compost & manure')}")
                        st.markdown(f"- **Agronomic Rationale:** {s.get('rationale', 'Improves soil health.')}")

            with tab_charts:
                st.subheader("Agronomic Diagnostic Charts")
                st.pyplot(plot_top_predictions(prediction["top_recommendations"]))
                st.pyplot(plot_nutrient_balance(cleaned_inputs))
                st.pyplot(plot_ph_scale(cleaned_inputs["ph"]))

            with tab_ai:
                st.subheader("🤖 AI Agronomic Extension Advisory")
                if ai_res["mode"] == "gemini":
                    st.success(f"✨ Report generated via **Google Gemini ({ai_res['model']})**")
                else:
                    st.info("💡 Report generated via **Local Agronomic Intelligence Engine** (Offline Mode)")
                    if "error_notice" in ai_res:
                        st.caption(ai_res["error_notice"])

                st.markdown(f"""
                <div class="advisory-card">
                    {ai_res["explanation"]}
                </div>
                """, unsafe_allow_html=True)


# =========================================================
# VIEW 2: HISTORICAL LOGS
# =========================================================
elif nav_choice == "📜 Historical Analysis Log":
    st.markdown('<div class="main-header">📜 Historical Soil Diagnostics & Reports</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Review, filter, and export previously generated soil analysis reports.</div>', unsafe_allow_html=True)

    df_history = load_history()

    if df_history.empty:
        st.info("No diagnostic records logged yet. Head to the **Diagnostic Dashboard** to run and save your first analysis!")
    else:
        # Summary KPI Cards
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.metric("Total Analyses", len(df_history))
        with kpi2:
            top_crop = df_history["predicted_crop"].mode().iloc[0] if not df_history.empty else "N/A"
            st.metric("Most Recommended Crop", top_crop.capitalize())
        with kpi3:
            avg_score = df_history["fertility_score"].mean() if "fertility_score" in df_history.columns else 0
            st.metric("Avg Fertility Score", f"{avg_score:.1f} / 100")
        with kpi4:
            csv_data = df_history.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download CSV Report",
                data=csv_data,
                file_name="soil_analysis_history.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.markdown("---")
        st.dataframe(df_history, use_container_width=True, hide_index=True)

        # Clear history button with safety confirmation
        with st.expander("🗑️ Clear Historical Records"):
            st.warning("This action cannot be undone.")
            if st.button("Confirm: Clear All History", type="secondary"):
                if clear_history():
                    st.success("Historical records cleared successfully!")
                    st.rerun()


# =========================================================
# VIEW 3: SYSTEM GUIDE & AGRONOMIC STANDARDS
# =========================================================
elif nav_choice == "ℹ️ System & Agronomic Guide":
    st.markdown('<div class="main-header">ℹ️ System Architecture & Agronomic Standards</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Comprehensive technical documentation and agricultural benchmarks.</div>', unsafe_allow_html=True)

    tab_arch, tab_agro, tab_team = st.tabs([
        "🏗️ System Architecture",
        "🌾 Agronomic Reference Standards",
        "💻 Technology Stack"
    ])

    with tab_arch:
        st.markdown("""
        ### Multi-Tier Modular Architecture
        The application operates through five decoupled core modules:
        1. **Input Validation (`validator.py`):** Sanitizes inputs against biological boundaries and environmental realism.
        2. **Machine Learning Classifier (`predictor.py`):** Random Forest classifier trained on 2,200 agricultural samples, achieving **99.55% accuracy**.
        3. **Soil Health Evaluator (`soil_analyzer.py`):** Calculates composite fertility score (0-100) and detects specific N, P, K, and pH deficits.
        4. **Suggestion Engine (`suggestions.py`):** Recommends scientific remedies (agricultural lime for acidity, gypsum for alkalinity, targeted NPK fertilizers, and organic matter).
        5. **AI Explainer (`ai_explainer.py`):** Context-aware advisory reports synthesized via Google Gemini API with seamless offline fallback.
        """)

    with tab_agro:
        st.markdown(r"""
        ### Standard Soil Nutrient Classification (kg/ha)
        | Nutrient | Low / Deficient | Optimal Range | High / Excess | Typical Remediation |
        | :--- | :--- | :--- | :--- | :--- |
        | **Nitrogen (N)** | < 50 kg/ha | 50 – 100 kg/ha | > 100 kg/ha | Urea, Farmyard Manure (FYM), Legume rotation |
        | **Phosphorus (P)** | < 25 kg/ha | 25 – 50 kg/ha | > 50 kg/ha | Single Superphosphate (SSP), Bone meal |
        | **Potassium (K)** | < 40 kg/ha | 40 – 80 kg/ha | > 80 kg/ha | Muriate of Potash (MOP), Wood ash |

        ### Soil pH Classification
        - **Strongly Acidic (< 5.5):** Apply Agricultural Lime ($CaCO_3$) 2.0 - 3.5 tonnes/ha.
        - **Moderately Acidic (5.5 - 6.5):** Apply light lime 1.0 - 1.5 tonnes/ha.
        - **Optimal Neutral (6.5 - 7.5):** Ideal nutrient availability; maintain organic matter.
        - **Alkaline (> 7.5):** Apply Agricultural Gypsum ($CaSO_4 \cdot 2H_2O$) 1.0 - 2.5 tonnes/ha.
        """)

    with tab_team:
        st.markdown("""
        ### Technology Stack Breakdown
        - **Frontend UI:** Streamlit 1.30+
        - **Machine Learning:** Scikit-learn (Random Forest Classifier)
        - **Data Processing:** Pandas, NumPy
        - **Visualizations:** Matplotlib
        - **Generative AI:** Google Gemini API (`gemini-2.0-flash` via `google-genai`)
        - **Data Persistence:** Flat CSV Storage
        - **Unit Testing:** Pytest
        """)
