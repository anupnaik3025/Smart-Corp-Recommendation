from pathlib import Path
import pandas as pd
from ml.predict import clear_artifact_cache, get_model_metrics, predict
from ml.train_model import FEATURE_COLUMNS, load_and_clean_dataset, train_and_save_model


def test_dataset_columns_and_metrics():
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "data" / "Crop_recommendation.csv"
    df, missing_summary = load_and_clean_dataset(dataset_path)
    assert len(df) >= 2000
    for col in FEATURE_COLUMNS:
        assert col in df.columns
        assert col in missing_summary

    metrics = get_model_metrics()
    assert metrics is not None
    assert metrics["accuracy"] >= 0.90
    assert metrics["num_classes"] == 22


def test_predict_returns_top_three_with_probabilities():
    clear_artifact_cache()
    result = predict(
        n=90,
        p=42,
        k=43,
        temperature=20.9,
        humidity=82.0,
        ph=6.5,
        rainfall=202.9,
    )
    assert result["prediction_source"] == "ML prediction"
    assert len(result["top_predictions"]) == 3
    probs = [item["probability"] for item in result["top_predictions"]]
    assert probs == sorted(probs, reverse=True)
    assert all(0.0 <= prob <= 1.0 for prob in probs)
    assert result["recommended_crop"] == result["top_predictions"][0]["crop"]
    assert result["recommended_crop"] == "rice"


def test_missing_value_imputation_in_training(tmp_path):
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "data" / "Crop_recommendation.csv"
    df = pd.read_csv(dataset_path)
    df.loc[0, "N"] = None
    df.loc[5, "rainfall"] = None
    temp_csv = tmp_path / "Crop_missing.csv"
    df.to_csv(temp_csv, index=False)

    temp_artifacts = tmp_path / "artifacts"
    metrics = train_and_save_model(dataset_path=temp_csv, artifacts_dir=temp_artifacts)
    assert metrics["missing_values_before_imputation"]["N"] >= 1
    assert metrics["missing_values_before_imputation"]["rainfall"] >= 1
    assert metrics["accuracy"] >= 0.90
