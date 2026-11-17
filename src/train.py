"""
Model Training and Benchmarking Pipeline
Week 1 - Soil Analysis and Crop Recommendation System
"""

import os
import json
from datetime import datetime
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# Configuration & Paths
DATA_PATH = os.path.join("data", "raw", "Crop_recommendation.csv")
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "crop_rf_model.joblib")
REPORT_PATH = os.path.join(MODEL_DIR, "evaluation_report.json")
CONFUSION_MATRIX_PATH = os.path.join(MODEL_DIR, "confusion_matrix.png")

FEATURE_COLUMNS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
TARGET_COLUMN = 'label'


def load_and_explore_data(path: str) -> pd.DataFrame:
    """Load dataset and perform exploratory data analysis checks."""
    print("=" * 60)
    print("STEP 1: DATA EXPLORATION & INTEGRITY CHECK")
    print("=" * 60)
    
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found at {path}")
    
    df = pd.read_csv(path)
    print(f"Total Records: {df.shape[0]}")
    print(f"Total Features: {df.shape[1]}")
    print(f"Features: {list(df.columns)}")
    
    # Missing values check
    missing = df.isnull().sum().to_dict()
    print(f"Missing Values: {missing}")
    if any(val > 0 for val in missing.values()):
        raise ValueError("Missing values detected in dataset.")
    
    # Class distribution check
    class_counts = df[TARGET_COLUMN].value_counts().to_dict()
    print(f"Total Unique Crops: {len(class_counts)}")
    print(f"Samples per crop: min={min(class_counts.values())}, max={max(class_counts.values())}")
    
    # Feature summary statistics
    print("\nSummary Statistics:")
    print(df[FEATURE_COLUMNS].describe().round(2))
    
    return df


def benchmark_models(X_train, X_test, y_train, y_test):
    """Train and evaluate Decision Tree, SVM, and Random Forest."""
    print("\n" + "=" * 60)
    print("STEP 2: MODEL BENCHMARKING & VALIDATION")
    print("=" * 60)
    
    models = {
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Support Vector Machine": SVC(kernel='rbf', probability=True, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    }
    
    results = {}
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    
    for name, clf in models.items():
        print(f"\nTraining [{name}]...")
        clf.fit(X_train, y_train)
        
        y_pred = clf.predict(X_test)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        # Cross validation
        cv_scores = cross_val_score(clf, X_train, y_train, cv=cv, scoring='accuracy')
        
        results[name] = {
            "model_obj": clf,
            "accuracy": float(acc),
            "precision": float(prec),
            "recall": float(rec),
            "f1_score": float(f1),
            "cv_accuracy_mean": float(cv_scores.mean()),
            "cv_accuracy_std": float(cv_scores.std()),
            "predictions": y_pred
        }
        
        print(f"  Test Accuracy:    {acc * 100:.2f}%")
        print(f"  Weighted F1:      {f1 * 100:.2f}%")
        print(f"  5-Fold CV Mean:   {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)")
    
    return results


def plot_and_save_confusion_matrix(y_true, y_pred, classes, output_path: str):
    """Generate and save confusion matrix visualization."""
    cm = confusion_matrix(y_true, y_pred, labels=classes)
    
    plt.figure(figsize=(14, 12))
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Greens)
    plt.title("Random Forest - Crop Recommendation Confusion Matrix", fontsize=14, fontweight='bold', pad=15)
    plt.colorbar(fraction=0.046, pad=0.04)
    
    tick_marks = np.arange(len(classes))
    plt.xticks(tick_marks, classes, rotation=90, fontsize=9)
    plt.yticks(tick_marks, classes, fontsize=9)
    plt.xlabel("Predicted Crop", fontsize=11, fontweight='bold')
    plt.ylabel("True Crop", fontsize=11, fontweight='bold')
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=200)
    plt.close()
    print(f"[OK] Confusion matrix plot saved to {output_path}")


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # 1. Load Data
    df = load_and_explore_data(DATA_PATH)
    
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    classes = sorted(y.unique().tolist())
    
    # 2. Train-Test Split (80/20 Stratified)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"\nTraining set size: {len(X_train)} samples")
    print(f"Test set size:     {len(X_test)} samples")
    
    # 3. Benchmark Models
    benchmark_results = benchmark_models(X_train, X_test, y_train, y_test)
    
    # 4. Best Model Selection & Detailed Report
    rf_data = benchmark_results["Random Forest"]
    rf_model = rf_data["model_obj"]
    
    print("\n" + "=" * 60)
    print("STEP 3: DETAILED RANDOM FOREST EVALUATION REPORT")
    print("=" * 60)
    clf_report = classification_report(y_test, rf_data["predictions"], output_dict=True)
    print(classification_report(y_test, rf_data["predictions"], digits=4))
    
    # Feature Importances
    importances = dict(zip(FEATURE_COLUMNS, [float(x) for x in rf_model.feature_importances_]))
    sorted_importances = dict(sorted(importances.items(), key=lambda item: item[1], reverse=True))
    print("\nFeature Importances:")
    for feat, imp in sorted_importances.items():
        print(f"  {feat:<12}: {imp * 100:6.2f}%")
        
    # 5. Save Artifacts
    # Save Model Bundle (Model + Metadata)
    model_bundle = {
        "model": rf_model,
        "features": FEATURE_COLUMNS,
        "classes": classes,
        "accuracy": rf_data["accuracy"],
        "f1_score": rf_data["f1_score"],
        "trained_at": datetime.now().isoformat(),
        "feature_importances": sorted_importances
    }
    joblib.dump(model_bundle, MODEL_PATH)
    print(f"\n[OK] Model bundle saved to {MODEL_PATH}")
    
    # Save Confusion Matrix Plot
    plot_and_save_confusion_matrix(y_test, rf_data["predictions"], classes, CONFUSION_MATRIX_PATH)
    
    # Save Evaluation Report JSON
    summary_report = {
        "dataset": {
            "total_samples": len(df),
            "features": FEATURE_COLUMNS,
            "classes_count": len(classes),
            "classes": classes
        },
        "benchmarking": {
            k: {
                "accuracy": v["accuracy"],
                "precision": v["precision"],
                "recall": v["recall"],
                "f1_score": v["f1_score"],
                "cv_accuracy_mean": v["cv_accuracy_mean"],
                "cv_accuracy_std": v["cv_accuracy_std"]
            }
            for k, v in benchmark_results.items()
        },
        "best_model": {
            "name": "Random Forest",
            "accuracy": rf_data["accuracy"],
            "f1_score": rf_data["f1_score"],
            "feature_importances": sorted_importances,
            "classification_report": clf_report
        },
        "timestamp": datetime.now().isoformat()
    }
    
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary_report, f, indent=2)
    print(f"[OK] Evaluation report saved to {REPORT_PATH}")
    print("\n[SUCCESS] WEEK 1 MODEL TRAINING PIPELINE COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()

