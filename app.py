"""
Soil Analysis & AI Crop Recommendation System
Production Deployable Application with Modern Organized Visual Theme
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
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="AgriAI | Soil Analysis & Crop Recommendation",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# Unified Organized Visual Theme (Custom CSS)
# ---------------------------------------------------------
st.markdown("""
<style>
    /* Global Typography & Font adjustments */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Modern Brand Header Banner */
    .hero-banner {
        background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #388E3C 100%);
        border-radius: 16px;
        padding: 24px 30px;
        color: #FFFFFF;
        box-shadow: 0 4px 15px rgba(27, 94, 32, 0.15);
        margin-bottom: 24px;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        margin: 0;
        color: #FFFFFF;
    }
    .hero-subtitle {
        font-size: 1.0rem;
        color: #E8F5E9;
        margin-top: 6px;
        margin-bottom: 12px;
        font-weight: 400;
        line-height: 1.4;
    }
    .hero-tags {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }
    .hero-tag {
        background: rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(4px);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #FFFFFF;
    }

    /* Structured Card Layouts */
    .card-container {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 20px 24px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        margin-bottom: 20px;
    }
    .kpi-metric-box {
        background: #F8FAFC;
        border-radius: 12px;
        padding: 16px;
        border: 1px solid #E2E8F0;
        text-align: center;
    }
    .kpi-metric-val {
        font-size: 1.8rem;
        font-weight: 800;
        color: #1E293B;
        line-height: 1.2;
    }
    .kpi-metric-lbl {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #64748B;
        font-weight: 600;
        margin-top: 4px;
    }

    /* Primary Result Hero Card */
    .result-hero-card {
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        border: 1.5px solid #86EFAC;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 12px rgba(22, 163, 74, 0.08);
        margin-bottom: 20px;
    }
    .crop-badge-pill {
        display: inline-block;
        background-color: #15803D;
        color: #FFFFFF;
        padding: 4px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.8rem;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    /* Deficiency & Alert Badges */
    .pill-deficient {
        background-color: #FEF3C7;
        color: #92400E;
        border: 1px solid #FCD34D;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .pill-optimal {
        background-color: #DCFCE7;
        color: #166534;
        border: 1px solid #86EFAC;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 6px;
        margin-bottom: 6px;
    }

    /* Advisory Report Styling */
    .advisory-wrapper {
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 22px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
        line-height: 1.6;
    }

    /* Streamlit UI Polish */
    div.stButton > button:first-child {
        background-color: #2E7D32;
        color: #FFFFFF;
        font-weight: 700;
        border-radius: 10px;
        padding: 10px 24px;
        border: none;
        transition: all 0.2s ease-in-out;
    }
    div.stButton > button:first-child:hover {
        background-color: #1B5E20;
        color: #FFFFFF;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(46, 125, 50, 0.25);
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# Cached Services & Resources
# ---------------------------------------------------------
@st.cache_resource
def load_predictor():
    return get_default_predictor()


@st.cache_resource
def load_explainer():
    return AIExplainer()


predictor = load_predictor()
explainer = load_explainer()


# ---------------------------------------------------------
# Preset Scenarios
# ---------------------------------------------------------
PRESETS = {
    "🌱 Custom Parameters (User Input)": {
        "N": 50.0, "P": 50.0, "K": 50.0, "ph": 6.5,
        "temperature": 25.0, "humidity": 70.0, "rainfall": 100.0
    },
    "🌾 Paddy / Rice (High Moisture, Neutral Soil)": {
        "N": 80.0, "P": 40.0, "K": 40.0, "ph": 6.5,
        "temperature": 24.0, "humidity": 82.0, "rainfall": 220.0
    },
    "☕ Coffee Plantation (Cool, Acidic, Moderate Rain)": {
        "N": 100.0, "P": 30.0, "K": 30.0, "ph": 6.8,
        "temperature": 26.0, "humidity": 58.0, "rainfall": 160.0
    },
    "🌿 Cotton Soil (High Nutrients, Warm Climate)": {
        "N": 120.0, "P": 45.0, "K": 20.0, "ph": 6.9,
        "temperature": 24.0, "humidity": 80.0, "rainfall": 80.0
    },
    "⚠️ Degraded Acidic Soil (Low NPK, High Acidity)": {
        "N": 20.0, "P": 12.0, "K": 15.0, "ph": 4.8,
        "temperature": 27.0, "humidity": 65.0, "rainfall": 110.0
    },
    "🧂 Alkaline Saline Soil (High pH & Potassium)": {
        "N": 65.0, "P": 35.0, "K": 95.0, "ph": 8.4,
        "temperature": 29.0, "humidity": 45.0, "rainfall": 60.0
    }
}


# ---------------------------------------------------------
# Sidebar Navigation & System Status
# ---------------------------------------------------------
with st.sidebar:
    st.image(
        "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=500&q=80",
        caption="AgriAI Decision Engine",
        use_container_width=True
    )
    
    st.markdown("### 🚜 Navigation")
    nav_choice = st.radio(
        "Select Portal Module:",
        [
            "🌾 Diagnostic & Prediction Studio",
            "📜 Historical Logs & Reports",
            "📖 Agronomic Reference & Docs"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### ⚙️ Engine Diagnostics")
    
    # Check AI Plan Generation Engine status
    api_key_status = bool(get_api_key())
    if api_key_status:
        st.success("🟢 **AI Plan Generation:** Online")
    else:
        st.info("🟡 **AI Plan Generation:** Offline Engine Active")
        st.caption("Provide API key in `.env` or Streamlit secrets for online AI responses.")

    st.markdown("---")
    st.caption("🚀 **Model:** Random Forest (Accuracy: **99.55%**)")
    st.caption("📦 **Production Ready:** Agricultural Intelligence System")


# =========================================================
# MODULE 1: DIAGNOSTIC & PREDICTION STUDIO
# =========================================================
if nav_choice == "🌾 Diagnostic & Prediction Studio":
    # Hero Banner
    st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">🌱 Soil Diagnostic & AI Crop Recommendation Platform</h1>
        <p class="hero-subtitle">
            An intelligent precision agriculture platform that validates soil chemistry, evaluates fertility health indices, 
            predicts ideal crop varieties with 99.55% ML accuracy, and synthesizes expert agronomic advisories.
        </p>
        <div class="hero-tags">
            <span class="hero-tag">🎯 Random Forest ML</span>
            <span class="hero-tag">🧪 Agronomic Benchmarking</span>
            <span class="hero-tag">✨ AI Plan Generation</span>
            <span class="hero-tag">📊 Visual Diagnostics</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Preset selector
    selected_preset_key = st.selectbox("📂 Load Archetypal Scenario (Quick Fill):", list(PRESETS.keys()))
    preset = PRESETS[selected_preset_key]

    # Two-Column Layout
    col_form, col_display = st.columns([1, 1.25], gap="large")

    with col_form:
        st.markdown("### 📋 Agricultural Parameters")
        
        with st.form("agri_input_form"):
            st.markdown("##### 🧪 Soil Chemistry & Nutrients")
            c1, c2 = st.columns(2)
            with c1:
                n_input = st.number_input(
                    "Nitrogen (N) [kg/ha]:",
                    min_value=0.0, max_value=200.0,
                    value=float(preset["N"]), step=1.0,
                    help="Soil available nitrogen (Standard optimal: 50–100 kg/ha)"
                )
                p_input = st.number_input(
                    "Phosphorus (P) [kg/ha]:",
                    min_value=0.0, max_value=200.0,
                    value=float(preset["P"]), step=1.0,
                    help="Soil available phosphorus (Standard optimal: 25–50 kg/ha)"
                )
            with c2:
                k_input = st.number_input(
                    "Potassium (K) [kg/ha]:",
                    min_value=0.0, max_value=300.0,
                    value=float(preset["K"]), step=1.0,
                    help="Soil available potassium (Standard optimal: 40–80 kg/ha)"
                )
                ph_input = st.number_input(
                    "Soil pH (0 - 14):",
                    min_value=0.0, max_value=14.0,
                    value=float(preset["ph"]), step=0.1,
                    help="Acidity/alkalinity scale (Standard optimal: 6.0–7.5)"
                )

            st.markdown("##### ⛅ Environmental & Climate Factors")
            c3, c4 = st.columns(2)
            with c3:
                temp_input = st.number_input(
                    "Temperature [°C]:",
                    min_value=-10.0, max_value=60.0,
                    value=float(preset["temperature"]), step=0.5,
                    help="Ambient temperature"
                )
                hum_input = st.number_input(
                    "Relative Humidity [%]:",
                    min_value=0.0, max_value=100.0,
                    value=float(preset["humidity"]), step=1.0,
                    help="Relative atmospheric humidity"
                )
            with c4:
                rain_input = st.number_input(
                    "Rainfall [mm]:",
                    min_value=0.0, max_value=1000.0,
                    value=float(preset["rainfall"]), step=5.0,
                    help="Seasonal or annual precipitation"
                )

            submit_clicked = st.form_submit_button(
                "🔬 Run Diagnostic & Generate AI Recommendation",
                use_container_width=True
            )

    with col_display:
        raw_inputs = {
            "N": n_input,
            "P": p_input,
            "K": k_input,
            "ph": ph_input,
            "temperature": temp_input,
            "humidity": hum_input,
            "rainfall": rain_input
        }

        # Validate inputs
        is_valid, cleaned_inputs, errors = validate_all(raw_inputs)

        if not is_valid:
            st.error("⚠️ Input Validation Errors:")
            for err in errors:
                st.write(f"- {err}")
        else:
            with st.spinner("Analyzing soil composition and predicting optimal crops..."):
                prediction = predictor.predict(cleaned_inputs)
                analysis = analyze_soil(cleaned_inputs)
                suggestions = generate_recommendations(analysis)
                ai_res = explainer.explain(prediction, analysis, suggestions)

                if submit_clicked:
                    save_analysis_record(cleaned_inputs, prediction, analysis, suggestions)
                    st.toast("💾 Diagnostic analysis saved to historical log!", icon="✅")

            # 1. Result Hero Banner
            crop_name = prediction["recommended_crop"].capitalize()
            confidence = prediction["confidence"] * 100
            score = analysis["fertility_score"]
            grade = analysis["fertility_grade"]

            st.markdown(f"""
            <div class="result-hero-card">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px;">
                    <div>
                        <span class="crop-badge-pill">Optimal Recommended Crop</span>
                        <h1 style="margin: 0; color: #14532D; font-size: 2.6rem; font-weight: 800;">🌾 {crop_name}</h1>
                        <span style="font-size: 1.0rem; color: #166534; font-weight: 600;">Prediction Confidence: <b>{confidence:.1f}%</b></span>
                    </div>
                    <div style="text-align: right; border-left: 2px solid #86EFAC; padding-left: 20px;">
                        <span style="font-size: 0.85rem; color: #475569; font-weight: 600; text-transform: uppercase;">Soil Health Index</span>
                        <h2 style="margin: 0; color: #15803D; font-size: 2.4rem;">{score} <span style="font-size: 1rem; color: #64748B;">/ 100</span></h2>
                        <span style="font-weight: 700; color: #166534; background: #DCFCE7; padding: 2px 10px; border-radius: 12px; font-size: 0.88rem;">Rating: {grade}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # 2. Multi-Tab Deep-Dive View
            tab_plan, tab_visuals, tab_ai_report = st.tabs([
                "🛠️ Remediation & Action Plan",
                "📊 Diagnostic Analytics & Charts",
                "🤖 AI Agronomic Advisory"
            ])

            with tab_plan:
                st.markdown("#### Soil Status & Deficiencies")
                if analysis["has_deficiencies"]:
                    st.markdown("".join([f'<span class="pill-deficient">⚠️ {d}</span>' for d in analysis["deficiencies"]]), unsafe_allow_html=True)
                else:
                    st.markdown('<span class="pill-optimal">✅ Balanced Fertility: All nutrients & pH are within target bounds.</span>', unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("#### 📌 Prioritized Field Action Plan")
                for idx, s in enumerate(suggestions, 1):
                    with st.expander(f"**Step {idx}: {s['category']}** — {s['primary_action']}", expanded=(idx <= 2)):
                        st.markdown(f"**Field Application Rate / Dosage:** {s.get('recommended_dosage', 'Standard rate')}")
                        st.markdown(f"**Sustainable / Organic Alternatives:** {s.get('organic_alternatives', 'Compost & green manure')}")
                        st.markdown(f"**Agronomic Justification:** {s.get('rationale', 'Restores soil equilibrium.')}")

            with tab_visuals:
                st.markdown("#### Visual Diagnostic Reports")
                st.pyplot(plot_top_predictions(prediction["top_recommendations"]))
                st.pyplot(plot_nutrient_balance(cleaned_inputs))
                st.pyplot(plot_ph_scale(cleaned_inputs["ph"]))

            with tab_ai_report:
                st.markdown("#### 🤖 AI Agronomic Advisory Plan")
                if ai_res.get("mode") == "ai_plan_generation":
                    st.success("✨ Synthesized via **AI Plan Generation Engine**")
                else:
                    st.info("💡 Synthesized via **Rule-Based Agronomic Intelligence Engine**")
                    if "error_notice" in ai_res:
                        st.caption(ai_res["error_notice"])

                st.markdown(f"""
                <div class="advisory-wrapper">
                    {ai_res["explanation"]}
                </div>
                """, unsafe_allow_html=True)


# =========================================================
# MODULE 2: HISTORICAL LOGS & REPORTS
# =========================================================
elif nav_choice == "📜 Historical Logs & Reports":
    st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">📜 Historical Soil Diagnostics & Export Center</h1>
        <p class="hero-subtitle">Query, filter, inspect, and export longitudinal soil health and crop prediction records.</p>
    </div>
    """, unsafe_allow_html=True)

    df_history = load_history()

    if df_history.empty:
        st.info("No diagnostic entries logged yet. Visit the **Diagnostic & Prediction Studio** to run and record your first analysis!")
    else:
        # KPI summary boxes
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f"""
            <div class="kpi-metric-box">
                <div class="kpi-metric-val">{len(df_history)}</div>
                <div class="kpi-metric-lbl">Total Analyses</div>
            </div>
            """, unsafe_allow_html=True)
        with k2:
            top_crop = df_history["predicted_crop"].mode().iloc[0] if not df_history.empty else "N/A"
            st.markdown(f"""
            <div class="kpi-metric-box">
                <div class="kpi-metric-val">🌾 {top_crop.capitalize()}</div>
                <div class="kpi-metric-lbl">Top Crop</div>
            </div>
            """, unsafe_allow_html=True)
        with k3:
            avg_score = df_history["fertility_score"].mean() if "fertility_score" in df_history.columns else 0
            st.markdown(f"""
            <div class="kpi-metric-box">
                <div class="kpi-metric-val">{avg_score:.1f}</div>
                <div class="kpi-metric-lbl">Avg Fertility Index</div>
            </div>
            """, unsafe_allow_html=True)
        with k4:
            csv_bytes = df_history.to_csv(index=False).encode("utf-8")
            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            st.download_button(
                "📥 Download CSV Report",
                data=csv_bytes,
                file_name="soil_analysis_history.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.dataframe(df_history, use_container_width=True, hide_index=True)

        with st.expander("🗑️ Clear Historical Database"):
            st.warning("Warning: This operation permanently resets all logged diagnostics.")
            if st.button("Confirm Clear History", type="secondary"):
                if clear_history():
                    st.success("Historical records reset successfully!")
                    st.rerun()


# =========================================================
# MODULE 3: AGRONOMIC REFERENCE & SYSTEM DOCS
# =========================================================
elif nav_choice == "📖 Agronomic Reference & Docs":
    st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">📖 Agronomic Reference Standards & Architecture</h1>
        <p class="hero-subtitle">Technical documentation, scientific benchmarks, and system deployment guidelines.</p>
    </div>
    """, unsafe_allow_html=True)

    t_arch, t_agronomy, t_deploy = st.tabs([
        "🏗️ System Architecture",
        "🌾 Soil Nutrient Standards",
        "🚀 Deployment & Containerization"
    ])

    with t_arch:
        st.markdown("""
        ### Multi-Tier Decoupled Architecture
        - **Data Validation Layer (`src/validator.py`):** Ensures numeric inputs respect biological and environmental boundaries.
        - **Machine Learning Inference (`src/predictor.py`):** Random Forest Classifier achieving **99.55% accuracy** on 22 crop varieties.
        - **Soil Health Assessment (`src/soil_analyzer.py`):** Computes a composite 0–100 fertility index and categorizes deficiency states.
        - **Remediation Suggestion Engine (`src/suggestions.py`):** Rule matrix mapping specific deficiencies to chemical and organic treatments.
        - **AI Explainer Engine (`src/ai_explainer.py`):** Synthesizes farmer-friendly explanations using AI Plan Generation with automatic offline fallback.
        - **Persistence Layer (`src/storage.py`):** Flat CSV logging for portable, zero-infrastructure state preservation.
        """)

    with t_agronomy:
        st.markdown(r"""
        ### Macronutrient Benchmarks (kg/ha)
        | Parameter | Low / Deficient | Balanced / Optimal | High / Excess | Field Treatment |
        | :--- | :--- | :--- | :--- | :--- |
        | **Nitrogen (N)** | < 50 kg/ha | 50 – 100 kg/ha | > 100 kg/ha | Urea, Farmyard Manure (FYM), Legume rotation |
        | **Phosphorus (P)** | < 25 kg/ha | 25 – 50 kg/ha | > 50 kg/ha | Single Superphosphate (SSP), Bone meal |
        | **Potassium (K)** | < 40 kg/ha | 40 – 80 kg/ha | > 80 kg/ha | Muriate of Potash (MOP), Wood ash |

        ### Soil pH Scale Classification
        - **Strongly Acidic (< 5.5):** Apply Agricultural Lime ($CaCO_3$ / dolomite) at $2.0 - 3.5\text{ t/ha}$.
        - **Moderately Acidic (5.5 - 6.5):** Apply light lime at $1.0 - 1.5\text{ t/ha}$.
        - **Optimal Neutral (6.5 - 7.5):** Ideal nutrient availability; maintain organic matter.
        - **Alkaline (> 7.5):** Apply Agricultural Gypsum ($CaSO_4 \cdot 2H_2O$) at $1.0 - 2.5\text{ t/ha}$.
        """)

    with t_deploy:
        st.markdown("""
        ### Production Deployment Options
        
        #### Option 1: Streamlit Community Cloud
        1. Push repository to GitHub.
        2. Visit [share.streamlit.io](https://share.streamlit.io).
        3. Connect repository and specify `app.py` as entry point.
        4. In the app settings under **Secrets**, add `GEMINI_API_KEY = "your_key"`.

        #### Option 2: Docker Container
        ```bash
        # Build image
        docker build -t agri-soil-ai .

        # Run container
        docker run -p 8501:8501 -e GEMINI_API_KEY="your_key" agri-soil-ai
        ```

        #### Option 3: Heroku / Railway / Render
        - A `Procfile` is pre-configured: `web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
        """)
