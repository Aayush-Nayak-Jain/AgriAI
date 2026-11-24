# 🌱 Soil Analysis and Crop Recommendation System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-green.svg)](https://www.djangoproject.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3%2B-orange.svg)](https://scikit-learn.org/)
[![AI Plan Generation](https://img.shields.io/badge/AI%20Plan%20Generation-Active-brightgreen.svg)]()
[![Tests](https://img.shields.io/badge/Pytest-44%20Passed-brightgreen.svg)](tests/)

An AI-driven agricultural decision-support platform designed to analyze routine soil nutrient parameters, assess soil fertility, predict optimal crops using Machine Learning, detect nutrient deficiencies, suggest targeted chemical and organic soil amendments, and synthesize farmer-friendly guidance using an advanced **AI Plan Generation Engine** with resilient offline fallback capability.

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

4. **AI Plan Generation & Agronomic Advisory:**
   - Generates accessible, encouraging, non-technical advisory plans and field management practices for farmers and students.
   - **Intelligent Offline Fallback:** Guaranteed 100% application uptime; automatically generates structured rule-based advisory plans if offline or unauthenticated.

5. **Modern Django Web Architecture & User-Based Search History:**
   - **User Authentication:** Complete registration, login, and secure session management.
   - **Personalized Search History:** Logged-in users retain their own private diagnostic records, complete with instant keyword search filtering across crops, deficiencies, and remedies.
   - **Preset Agricultural Scenarios:** Instant one-click presets (*Paddy Rice*, *Coffee Plantation*, *Cotton Belt*, *Degraded Acidic Soil*, *Alkaline Saline Soil*).
   - **Responsive Visual Theme:** Professional agricultural green design built with Bootstrap 5, interactive SVG meters, and responsive tables.

---

## 🏗️ System Architecture

```text
                 Farmer / Agronomist
                         │
                         ▼
             Django Web App (soil_project)
             ├── Authentication & Sessions
             └── Diagnostic Views (dashboard)
                         │
                         ▼
            Input Validation (validator.py)
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
 Soil Analyzer (soil_analyzer.py)   ML Predictor (predictor.py)
          │                             │
          ▼                             │
 Suggestion Engine (suggestions.py)     │
          │                             │
          └──────────────┬──────────────┘
                         ▼
             AI Plan Generation Engine
             (ai_explainer.py / Fallback)
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
 Interactive UI Visuals         User-Based Search History
 (Bootstrap 5 & SVG Gauges)     (Django ORM / SQLite)
```

---

## 📂 Project Structure

```text
p:/aashish/
├── manage.py                      # Django management script
├── soil_project/                  # Django project configuration
│   ├── settings.py                # Database, templates, auth config
│   ├── urls.py                    # Root URL router
│   ├── wsgi.py                    # WSGI entry point
│   └── asgi.py                    # ASGI entry point
├── dashboard/                     # Core Django agricultural app
│   ├── models.py                  # DiagnosticRecord model linked to User
│   ├── views.py                   # Diagnostic, history, search, and auth views
│   ├── urls.py                    # Dashboard routes
│   └── admin.py                   # Django admin model registration
├── templates/                     # Bootstrap 5 HTML templates
│   ├── base.html                  # Master navbar, auth controls & footer
│   ├── auth/                      # Login and registration templates
│   │   ├── login.html
│   │   └── register.html
│   └── dashboard/                 # Application feature templates
│       ├── index.html             # Diagnostic studio & AI plan display
│       ├── history.html           # User-based search history & stats
│       └── guide.html             # Agronomic guide & system architecture
├── static/                        # Static assets (CSS, JS, images)
├── app.py                         # Streamlit standalone app
├── run_django.bat                 # One-click Windows Django launcher
├── run_app.bat                    # One-click Windows Streamlit launcher
├── run_tests.bat                  # One-click Windows test runner
├── requirements.txt               # Pinned Python dependencies
├── data/
│   └── raw/                       # Crop_recommendation.csv dataset
├── models/
│   ├── crop_rf_model.joblib       # Serialized Random Forest model bundle
│   ├── evaluation_report.json     # Quantitative benchmark metrics
│   └── confusion_matrix.png       # 22-class confusion matrix plot
├── src/
│   ├── ai_explainer.py            # AI plan generation & fallback engine
│   ├── predictor.py               # Standalone ML inference engine
│   ├── soil_analyzer.py           # Agronomic thresholding & fertility score
│   ├── suggestions.py             # Physical & chemical soil remediation engine
│   ├── validator.py               # Biological bounds validation & sanitization
│   └── visualizer.py              # Visual diagnostics & spectrum plots
└── tests/
    ├── test_django_frontend.py    # Django auth, history & diagnostic tests
    ├── test_ai_explainer.py       # AI plan generation & fallback tests
    ├── test_analyzer.py           # Soil fertility analysis tests
    ├── test_e2e_integration.py    # End-to-end integration tests
    ├── test_predictor.py          # ML inference tests
    ├── test_suggestions.py        # Remediation engine tests
    └── test_validator.py          # Input validation tests
```

---

## 🚀 Installation & Getting Started

### 1. Prerequisites
- **Python:** 3.10, 3.11, 3.12, or 3.13 installed.
- **Git** (optional).

### 2. Environment Setup
Clone or navigate to the repository directory:
```bash
cd p:\aashish
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

### 3. Database Migration
Apply database migrations for authentication and diagnostic records:
```bash
python manage.py migrate
```

### 4. AI Plan Generation Configuration (Optional)
To enable live online AI plan generation:
1. Provide your API key in `.env`:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```
> *Note:* If no API key is provided, the system automatically uses the resilient **Offline Rule-Based AI Engine** with zero downtime.

---

## 💻 Running the Application

### Option A: Django Web Application (Recommended)
Double-click **`run_django.bat`** or run:
```bash
python manage.py runserver 0.0.0.0:8000
```
Open your browser at `http://localhost:8000`.

### Option B: Streamlit Standalone Application
Double-click **`run_app.bat`** or run:
```bash
streamlit run app.py
```

### Option C: CLI Pipeline Demonstration
To run a fast command-line demonstration across three realistic agricultural scenarios:
```bash
python scripts/demo_pipeline.py
```

---

## 🧪 Automated Testing

Run the full automated test suite (44 tests):
```bash
python -m pytest -v
```
Or double-click **`run_tests.bat`**.

All 44 tests validate Django authentication flows, user-based search history isolation, ML inference precision, fertility grading, targeted remediation logic, and AI plan generation fallbacks.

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
