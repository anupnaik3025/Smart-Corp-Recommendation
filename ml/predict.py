import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = BASE_DIR / "ml" / "artifacts"
DEFAULT_MODEL_PATH = ARTIFACTS_DIR / "crop_model.joblib"
DEFAULT_ENCODER_PATH = ARTIFACTS_DIR / "label_encoder.joblib"
DEFAULT_METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
DEFAULT_STATS_PATH = ARTIFACTS_DIR / "feature_stats.json"
FEATURE_COLUMNS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

_CACHE = {
    "model": None,
    "encoder": None,
    "model_path": None,
    "encoder_path": None,
}


def load_artifacts(model_path=DEFAULT_MODEL_PATH, encoder_path=DEFAULT_ENCODER_PATH):
    resolved_model = Path(model_path)
    resolved_encoder = Path(encoder_path)

    if (
        _CACHE["model"] is not None
        and _CACHE["encoder"] is not None
        and _CACHE["model_path"] == str(resolved_model)
        and _CACHE["encoder_path"] == str(resolved_encoder)
    ):
        return _CACHE["model"], _CACHE["encoder"]

    if not resolved_model.exists():
        raise FileNotFoundError(
            f"Trained model not found at {resolved_model}. Run ml/train_model.py first."
        )
    if not resolved_encoder.exists():
        raise FileNotFoundError(
            f"Label encoder not found at {resolved_encoder}. Run ml/train_model.py first."
        )

    model = joblib.load(resolved_model)
    encoder = joblib.load(resolved_encoder)

    _CACHE["model"] = model
    _CACHE["encoder"] = encoder
    _CACHE["model_path"] = str(resolved_model)
    _CACHE["encoder_path"] = str(resolved_encoder)
    return model, encoder


def clear_artifact_cache():
    _CACHE["model"] = None
    _CACHE["encoder"] = None
    _CACHE["model_path"] = None
    _CACHE["encoder_path"] = None


def predict(
    n,
    p,
    k,
    temperature,
    humidity,
    ph,
    rainfall,
    top_k=3,
    model_path=DEFAULT_MODEL_PATH,
    encoder_path=DEFAULT_ENCODER_PATH,
):
    model, encoder = load_artifacts(model_path=model_path, encoder_path=encoder_path)

    features_df = pd.DataFrame(
        [
            {
                "N": float(n),
                "P": float(p),
                "K": float(k),
                "temperature": float(temperature),
                "humidity": float(humidity),
                "ph": float(ph),
                "rainfall": float(rainfall),
            }
        ],
        columns=FEATURE_COLUMNS,
    )

    probabilities = model.predict_proba(features_df)[0]
    top_count = max(1, min(int(top_k), len(probabilities)))
    top_indices = np.argsort(probabilities)[::-1][:top_count]
    top_crops = encoder.inverse_transform(top_indices)

    top_predictions = []
    for rank, (crop_name, idx) in enumerate(zip(top_crops, top_indices), start=1):
        prob = round(float(probabilities[idx]), 4)
        top_predictions.append(
            {
                "rank": rank,
                "crop": str(crop_name),
                "probability": prob,
                "confidence_percent": round(prob * 100, 2),
            }
        )

    primary = top_predictions[0]
    return {
        "recommended_crop": primary["crop"],
        "confidence": primary["probability"],
        "confidence_percent": primary["confidence_percent"],
        "top_predictions": top_predictions,
        "prediction_source": "ML prediction",
        "model_type": "RandomForestClassifier",
    }


def get_model_metrics(metrics_path=DEFAULT_METRICS_PATH):
    path = Path(metrics_path)
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def get_feature_stats(stats_path=DEFAULT_STATS_PATH):
    path = Path(stats_path)
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)
