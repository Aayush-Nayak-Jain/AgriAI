"""
Crop Recommendation Predictor Module
Provides inference services using the trained Random Forest model bundle.
"""

import os
from typing import Dict, Any, List, Tuple
import pandas as pd
import joblib

DEFAULT_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "models",
    "crop_rf_model.joblib"
)

FEATURE_COLUMNS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']


class CropPredictor:
    """Predictor class that wraps the trained machine learning pipeline."""
    
    def __init__(self, model_path: str = DEFAULT_MODEL_PATH):
        self.model_path = model_path
        self.model = None
        self.features = FEATURE_COLUMNS
        self.classes = []
        self.metadata = {}
        self._load_model()
        
    def _load_model(self):
        """Load serialized model bundle from disk."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Model file not found at {self.model_path}. "
                "Please run `python src/train.py` first."
            )
        
        bundle = joblib.load(self.model_path)
        if isinstance(bundle, dict) and "model" in bundle:
            self.model = bundle["model"]
            self.features = bundle.get("features", FEATURE_COLUMNS)
            self.classes = bundle.get("classes", getattr(self.model, "classes_", []))
            self.metadata = {
                "accuracy": bundle.get("accuracy"),
                "f1_score": bundle.get("f1_score"),
                "trained_at": bundle.get("trained_at"),
                "feature_importances": bundle.get("feature_importances", {})
            }
        else:
            # Standalone classifier object
            self.model = bundle
            self.classes = list(getattr(self.model, "classes_", []))
            
    def predict(self, input_data: Dict[str, float]) -> Dict[str, Any]:
        """
        Predict suitable crop for given soil & climate parameters.
        
        Args:
            input_data: Dict containing 'N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall'
            
        Returns:
            Dict containing:
                - recommended_crop: str
                - confidence: float (0.0 to 1.0)
                - top_recommendations: List[Dict[crop, probability]]
        """
        # Validate that all required features exist
        missing = [f for f in self.features if f not in input_data]
        if missing:
            raise ValueError(f"Missing required input features: {missing}")
            
        # Format as single-row DataFrame with correct column order
        df_input = pd.DataFrame([{col: float(input_data[col]) for col in self.features}])
        
        # Predict class
        predicted_crop = self.model.predict(df_input)[0]
        
        # Calculate probabilities if model supports predict_proba
        confidence = 1.0
        top_recs: List[Dict[str, Any]] = []
        
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(df_input)[0]
            classes = self.model.classes_
            
            # Sort crops by probability descending
            ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
            top_recs = [
                {"crop": str(crop), "probability": round(float(prob), 4)}
                for crop, prob in ranked[:3]
            ]
            confidence = round(float(top_recs[0]["probability"]), 4)
        else:
            top_recs = [{"crop": str(predicted_crop), "probability": 1.0}]
            
        return {
            "recommended_crop": str(predicted_crop),
            "confidence": confidence,
            "top_recommendations": top_recs,
            "inputs": {col: float(input_data[col]) for col in self.features}
        }


def get_default_predictor() -> CropPredictor:
    """Helper factory function to get a shared or cached predictor instance."""
    return CropPredictor()


if __name__ == "__main__":
    # Quick CLI test
    predictor = get_default_predictor()
    sample_input = {
        "N": 90,
        "P": 42,
        "K": 43,
        "temperature": 20.87,
        "humidity": 82.00,
        "ph": 6.50,
        "rainfall": 202.93
    }
    result = predictor.predict(sample_input)
    print("Sample Prediction Result:")
    print(f"  Recommended Crop: {result['recommended_crop']}")
    print(f"  Confidence:       {result['confidence'] * 100:.2f}%")
    print(f"  Top 3:            {result['top_recommendations']}")

