from pathlib import Path
import requests

DATASET_URLS = [
    "https://cdn.jsdelivr.net/gh/PAIshanMadusha/crop-recommendation-model@main/dataset/Crop_recommendation.csv",
    "https://raw.githubusercontent.com/PAIshanMadusha/crop-recommendation-model/main/dataset/Crop_recommendation.csv",
    "https://raw.githubusercontent.com/Sonu0Sharma/CropGuru___ML_based_crop_recommendation_system/main/ml_model/data/Crop_recommendation.csv",
]

TARGET_PATH = Path(__file__).resolve().parent.parent / "data" / "Crop_recommendation.csv"


def download_dataset(target_path=TARGET_PATH):
    target = Path(target_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    for url in DATASET_URLS:
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200 and "N,P,K,temperature,humidity,ph,rainfall,label" in response.text[:120]:
                target.write_bytes(response.content)
                print(f"Downloaded dataset from {url} ({len(response.content)} bytes)")
                return target
        except requests.RequestException as exc:
            print(f"Failed {url}: {exc}")
    raise RuntimeError("Could not download Crop_recommendation.csv from known mirrors.")


if __name__ == "__main__":
    download_dataset()
