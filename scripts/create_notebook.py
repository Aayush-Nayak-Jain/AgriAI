import json

cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# Soil Analysis and Crop Recommendation System\n",
            "## Week 1: Exploratory Data Analysis (EDA) & Model Benchmarking\n",
            "\n",
            "This notebook presents the complete machine learning workflow for predicting crop suitability:\n",
            "1. **Exploratory Data Analysis (EDA)**\n",
            "2. **Data Integrity & Distribution Analysis**\n",
            "3. **Model Benchmarking (Decision Tree vs. SVM vs. Random Forest)**\n",
            "4. **Cross-Validation & Hyperparameter Tuning**\n",
            "5. **Feature Importance & Model Serialization**"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import os\n",
            "import pandas as pd\n",
            "import numpy as np\n",
            "import matplotlib.pyplot as plt\n",
            "import joblib\n",
            "\n",
            "from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold\n",
            "from sklearn.tree import DecisionTreeClassifier\n",
            "from sklearn.svm import SVC\n",
            "from sklearn.ensemble import RandomForestClassifier\n",
            "from sklearn.metrics import accuracy_score, classification_report, confusion_matrix\n",
            "\n",
            "# Load Dataset\n",
            "df = pd.read_csv('../data/raw/Crop_recommendation.csv')\n",
            "df.head()"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Dataset Shape & Missing Values\n",
            "print('Dataset shape:', df.shape)\n",
            "print('Missing values:\\n', df.isnull().sum())\n",
            "print('\\nTarget classes (22 crops):\\n', df['label'].unique())"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Summary Statistics\n",
            "df.describe().T"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Train-Test Split\n",
            "features = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']\n",
            "X = df[features]\n",
            "y = df['label']\n",
            "\n",
            "X_train, X_test, y_train, y_test = train_test_split(\n",
            "    X, y, test_size=0.20, random_state=42, stratify=y\n",
            ")\n",
            "print(f'Training: {X_train.shape[0]} | Testing: {X_test.shape[0]}')"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Benchmarking Models\n",
            "models = {\n",
            "    'Decision Tree': DecisionTreeClassifier(random_state=42),\n",
            "    'SVM': SVC(kernel='rbf', random_state=42),\n",
            "    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42)\n",
            "}\n",
            "\n",
            "for name, model in models.items():\n",
            "    model.fit(X_train, y_train)\n",
            "    preds = model.predict(X_test)\n",
            "    acc = accuracy_score(y_test, preds)\n",
            "    print(f'{name} Test Accuracy: {acc * 100:.2f}%')"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Random Forest Feature Importance\n",
            "rf = models['Random Forest']\n",
            "importances = pd.Series(rf.feature_importances_, index=features).sort_values(ascending=False)\n",
            "print('Feature Importances:')\n",
            "print(importances * 100)"
        ]
    }
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.13.5"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

with open("notebooks/01_eda_and_model_training.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=2)

print("[OK] Created notebooks/01_eda_and_model_training.ipynb")

