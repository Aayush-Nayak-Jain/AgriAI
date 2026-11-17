# 🌱 Soil Analysis and Crop Recommendation System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red.svg)](https://streamlit.io/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3%2B-orange.svg)](https://scikit-learn.org/)
[![Google Gemini API](https://img.shields.io/badge/Google%20Gemini-Flash-green.svg)](https://aistudio.google.com/)
[![Tests](https://img.shields.io/badge/Pytest-36%20Passed-brightgreen.svg)](tests/)

An AI-driven agricultural decision-support platform designed to analyze routine soil nutrient parameters, assess soil fertility, predict optimal crops using Machine Learning, detect nutrient deficiencies, suggest targeted chemical and organic soil amendments, and generate farmer-friendly explanations using Google's Gemini API with resilient offline fallback capability.

---

## 🌟 Key Features

1. **Precision Crop Recommendation (ML):**
   - High-performance Random Forest classifier trained on 2,200 agricultural samples across 22 crop classes.
   - Achieves **99.55% test accuracy** and **99.38% 5-fold cross-validation mean**.
   - Provides confidence scores and ranks top-3 alternative crops.

2. **Soil Health & Deficiency Diagnostic Engine:**
   - Evaluates Macronutrients ($N, P, K$) and soil $pH$ against domain agronomic standards.
   - Computes a composite **0–100 Soil Fertility Score** with rating grades (*Poor/Degraded*, *Moderate*, *Good*, *Excellent*).
   - Generates automated deficiency alerts (e.g., Low Nitrogen, Acidic pH, High Salinity).

3. **Targeted Remediation & Suggestion Engine:**
   - Specific agronomic remedies including agricultural lime ($\text{CaCO}_3$ / dolomite) for acidic soils and gypsum ($\text{CaSO}_4 \cdot 2\text{H}_2\text{O}$ / elemental sulfur) for alkaline soils.
   - Fertilizer prescriptions for Nitrogen (Urea / FYM), Phosphorus (SSP / bone meal), and Potassium (MOP / wood ash).
   - Sustainable organic matter and soil structure conditioning guidelines.

4. **Generative AI Agronomic Advisory (Google Gemini):**
   - Integrates `gemini-2.0-flash` to synthesize accessible, encouraging, non-technical advisory reports for farmers and students.
   - **Intelligent Offline Fallback:** Guaranteed 100% application uptime; automatically generates structured rule-based reports if offline or unauthenticated.

5. **Interactive Streamlit Dashboard & Persistence:**
   - One-click scenario presets (*Paddy Rice*, *Coffee Plantation*, *Cotton Soil*, *Degraded Acidic Soil*, *Alkaline Saline Soil*).
   - Matplotlib diagnostic visualizations (NPK benchmark bands, 0–14 pH spectrum, top-3 crop probabilities).
   - Historical record tracking in flat-file CSV (`data/history/analysis_history.csv`) with in-app data search, filtering, and one-click CSV download.

---

## 🏗️ System Architecture

```text
                 User / Farmer
                       │
                       ▼
            Streamlit Web Interface (app.py)
                       │
                       ▼
           Input Validation (validator.py)
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
Soil Analyzer (soil_analyzer.py)  ML Predictor (predictor.py)
         │                           │
         ▼                           │
Suggestion Engine (suggestions.py)   │
         │                           │
         └─────────────┬─────────────┘
                       ▼
          AI Explainer (ai_explainer.py)
          (Google Gemini API / Fallback)
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
Visualization Dashboard        CSV Storage (storage.py)
(visualizer.py)                (analysis_history.csv)
```

---

## 📂 Project Structure

```text
p:/aashish/
├── app.py                         # Main Streamlit web application
├── requirements.txt               # Pinned Python project dependencies
├── .env.example                   # Template for Gemini API key
├── README.md                      # Comprehensive project guide
├── run_app.bat                    # One-click Windows application launcher
├── run_tests.bat                  # One-click Windows test runner
├── Soil_Analysis_Development_Plan.md # 5-week engineering roadmap
├── Soil_Analysis_Project_Proposal.md # Academic proposal specification
├── data/
│   ├── raw/                       # Original benchmark dataset (Crop_recommendation.csv)
│   └── history/                   # Persisted user analysis logs (analysis_history.csv)
├── models/
│   ├── crop_rf_model.joblib       # Serialized Random Forest model bundle
│   ├── evaluation_report.json     # Quantitative benchmark metrics
│   └── confusion_matrix.png       # 22-class evaluation confusion matrix plot
├── notebooks/
│   └── 01_eda_and_model_training.ipynb # Exploratory data analysis & model training notebook
├── scripts/
│   ├── create_notebook.py         # Notebook generator script
│   ├── demo_pipeline.py           # E2E CLI pipeline demonstration script
│   └── setup_and_download.py      # Dataset acquisition & directory initialization
├── src/
│   ├── __init__.py
│   ├── ai_explainer.py            # Google Gemini API client & offline fallback
│   ├── predictor.py               # Standalone ML inference engine
│   ├── soil_analyzer.py           # Agronomic thresholding & fertility score logic
│   ├── storage.py                 # Historical record persistence & CSV export
│   ├── suggestions.py             # Physical & chemical soil remediation engine
│   ├── validator.py               # Biological bounds validation & sanitization
│   └── visualizer.py              # Matplotlib visual diagnostics & spectrum plots
└── tests/
    ├── test_ai_explainer.py       # Unit tests for AI explainer & fallback
    ├── test_analyzer.py           # Unit tests for soil fertility analysis
    ├── test_e2e_integration.py    # End-to-end integration lifecycle test suite
    ├── test_predictor.py          # Unit tests for ML inference
    ├── test_storage.py            # Unit tests for persistence layer
    ├── test_suggestions.py        # Unit tests for remediation engine
    └── test_validator.py          # Unit tests for input validation
```

---

## 🚀 Installation & Getting Started

### 1. Prerequisites
- **Python:** 3.10, 3.11, 3.12, or 3.13 installed.
- **Git** (optional, for version control).

### 2. Environment Setup
Clone or navigate to the repository directory:
```bash
cd p:\aashish
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

### 3. API Key Configuration (Optional)
To enable live generative explanations powered by Google Gemini:
1. Obtain a free API key at [Google AI Studio](https://aistudio.google.com/).
2. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
3. Insert your key into `.env`:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```
> *Note:* If no key is provided, the application automatically uses the built-in **Local Agronomic Intelligence Engine** with zero downtime.

---

## 💻 Running the Application

### Option A: One-Click Windows Launcher
Double-click **`run_app.bat`** in the project folder.

### Option B: Terminal Command
```bash
streamlit run app.py
```
The application will open in your browser at `http://localhost:8501`.

### Option C: CLI Pipeline Demonstration
To run a fast command-line demonstration across three realistic agricultural scenarios:
```bash
python scripts/demo_pipeline.py
```

### Option D: Retraining the Model
To retrain the benchmarked models and regenerate `crop_rf_model.joblib`:
```bash
python src/train.py
```

---

## 🧪 Automated Testing

To run the complete test suite (36 tests):
```bash
python -m pytest -v
```
Or double-click **`run_tests.bat`**.

All 36 tests validate input boundaries, nutrient classifications, ML predictions, suggestion matrices, offline fallback mechanisms, storage operations, and end-to-end integration.

---

## 📊 Machine Learning Model Benchmarks

Trained on an 80/20 stratified split (1,760 train samples, 440 test samples) across 22 crops with 5-fold cross-validation:

| Model Architecture | Test Accuracy | Weighted F1 | 5-Fold CV Mean | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Decision Tree** | 97.95% | 97.94% | 98.52% ($\pm$ 0.68%) | Evaluated |
| **Support Vector Machine (SVM)** | 98.41% | 98.39% | 97.27% ($\pm$ 1.07%) | Evaluated |
| **Random Forest Classifier** | **99.55%** | **99.55%** | **99.38% ($\pm$ 0.61%)** | **Selected & Deployed** |

### Random Forest Feature Importances
1. **Rainfall:** 23.02%
2. **Humidity:** 22.42%
3. **Potassium (K):** 17.54%
4. **Phosphorus (P):** 15.08%
5. **Nitrogen (N):** 9.64%
6. **Temperature:** 7.24%
7. **Soil pH:** 5.06%

---

## 🌾 Agronomic Reference Standards

### Soil Nutrient Benchmarks (kg/ha)
- **Nitrogen (N):** Low ($< 50$), Balanced / Optimal ($50 - 100$), High ($> 100$)
- **Phosphorus (P):** Low ($< 25$), Balanced / Optimal ($25 - 50$), High ($> 50$)
- **Potassium (K):** Low ($< 40$), Balanced / Optimal ($40 - 80$), High ($> 80$)

### pH Brackets & Field Remedies
- **Strongly Acidic ($< 5.5$):** Incorporate Agricultural Lime ($\text{CaCO}_3$ / dolomite) at $2.0 - 3.5\text{ t/ha}$.
- **Moderately Acidic ($5.5 - 6.5$):** Light liming at $1.0 - 1.5\text{ t/ha}$.
- **Neutral / Optimal ($6.5 - 7.5$):** Ideal nutrient availability; maintain organic matter.
- **Alkaline ($> 7.5$):** Incorporate Agricultural Gypsum ($\text{CaSO}_4 \cdot 2\text{H}_2\text{O}$ / elemental sulfur) at $1.0 - 2.5\text{ t/ha}$.

---

## 📄 License & Credits
Developed as an applied precision agriculture AI application following the [Soil_Analysis_Project_Proposal.md](Soil_Analysis_Project_Proposal.md).

