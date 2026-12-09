import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATASET_PATH = BASE_DIR / "data" / "Crop_recommendation.csv"
ARTIFACTS_DIR = BASE_DIR / "ml" / "artifacts"
FEATURE_COLUMNS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
TARGET_COLUMN = "label"


def load_and_clean_dataset(dataset_path):
    csv_path = Path(dataset_path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {csv_path}. Place Crop_recommendation.csv in the data directory."
        )

    df = pd.read_csv(csv_path)
    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    df = df[required_columns].copy()
    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(str).str.strip().str.lower()
    df = df[df[TARGET_COLUMN].ne("") & df[TARGET_COLUMN].ne("nan")]

    missing_summary = {col: int(df[col].isna().sum()) for col in FEATURE_COLUMNS}
    return df, missing_summary


def compute_feature_stats(df):
    overall = {}
    for col in FEATURE_COLUMNS:
        overall[col] = {
            "min": round(float(df[col].min()), 2),
            "max": round(float(df[col].max()), 2),
            "mean": round(float(df[col].mean()), 2),
            "median": round(float(df[col].median()), 2),
        }

    by_crop = {}
    grouped = df.groupby(TARGET_COLUMN)
    for crop_name, group in grouped:
        crop_stats = {}
        for col in FEATURE_COLUMNS:
            crop_stats[col] = {
                "min": round(float(group[col].min()), 2),
                "max": round(float(group[col].max()), 2),
                "mean": round(float(group[col].mean()), 2),
            }
        by_crop[str(crop_name)] = crop_stats

    return {"overall": overall, "by_crop": by_crop}


def train_and_save_model(dataset_path=DEFAULT_DATASET_PATH, artifacts_dir=ARTIFACTS_DIR):
    df, missing_summary = load_and_clean_dataset(dataset_path)

    x_data = df[FEATURE_COLUMNS]
    y_raw = df[TARGET_COLUMN]

    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y_raw)

    x_train, x_test, y_train, y_test = train_test_split(
        x_data,
        y_encoded,
        test_size=0.2,
        random_state=42,
        stratify=y_encoded,
    )

    pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    pipeline.fit(x_train, y_train)
    y_pred = pipeline.predict(x_test)

    accuracy = float(accuracy_score(y_test, y_pred))
    precision_weighted = float(
        precision_score(y_test, y_pred, average="weighted", zero_division=0)
    )
    recall_weighted = float(
        recall_score(y_test, y_pred, average="weighted", zero_division=0)
    )
    f1_weighted = float(
        f1_score(y_test, y_pred, average="weighted", zero_division=0)
    )
    precision_macro = float(
        precision_score(y_test, y_pred, average="macro", zero_division=0)
    )
    recall_macro = float(
        recall_score(y_test, y_pred, average="macro", zero_division=0)
    )
    f1_macro = float(
        f1_score(y_test, y_pred, average="macro", zero_division=0)
    )

    report_dict = classification_report(
        y_test,
        y_pred,
        target_names=list(label_encoder.classes_),
        output_dict=True,
        zero_division=0,
    )

    artifacts_path = Path(artifacts_dir)
    artifacts_path.mkdir(parents=True, exist_ok=True)

    model_file = artifacts_path / "crop_model.joblib"
    encoder_file = artifacts_path / "label_encoder.joblib"
    metrics_file = artifacts_path / "metrics.json"
    stats_file = artifacts_path / "feature_stats.json"

    joblib.dump(pipeline, model_file)
    joblib.dump(label_encoder, encoder_file)

    metrics = {
        "model_type": "RandomForestClassifier",
        "n_estimators": 200,
        "dataset_rows": int(len(df)),
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "num_classes": int(len(label_encoder.classes_)),
        "classes": list(label_encoder.classes_),
        "missing_values_before_imputation": missing_summary,
        "accuracy": round(accuracy, 4),
        "precision_weighted": round(precision_weighted, 4),
        "recall_weighted": round(recall_weighted, 4),
        "f1_weighted": round(f1_weighted, 4),
        "precision_macro": round(precision_macro, 4),
        "recall_macro": round(recall_macro, 4),
        "f1_macro": round(f1_macro, 4),
        "classification_report": report_dict,
    }

    with open(metrics_file, "w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2)

    feature_stats = compute_feature_stats(df)
    with open(stats_file, "w", encoding="utf-8") as handle:
        json.dump(feature_stats, handle, indent=2)

    return metrics


if __name__ == "__main__":
    results = train_and_save_model()
    print(f"Dataset rows: {results['dataset_rows']} (train: {results['train_rows']}, test: {results['test_rows']})")
    print(f"Classes: {results['num_classes']}")
    print(f"Missing values before imputation: {results['missing_values_before_imputation']}")
    print(f"Accuracy: {results['accuracy']:.4f}")
    print(f"Precision (weighted): {results['precision_weighted']:.4f}")
    print(f"Recall (weighted): {results['recall_weighted']:.4f}")
    print(f"F1-score (weighted): {results['f1_weighted']:.4f}")
    print(f"Precision (macro): {results['precision_macro']:.4f}")
    print(f"Recall (macro): {results['recall_macro']:.4f}")
    print(f"F1-score (macro): {results['f1_macro']:.4f}")
