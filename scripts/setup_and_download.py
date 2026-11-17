import os
import urllib.request
import pandas as pd

# Define directories
DIRS = [
    "data/raw",
    "data/history",
    "models",
    "src",
    "tests",
    "notebooks"
]

for d in DIRS:
    os.makedirs(d, exist_ok=True)
    print(f"[OK] Directory created/verified: {d}")

DATASET_URLS = [
    "https://raw.githubusercontent.com/Gladiator07/Harvestify/master/Data-processed/crop_recommendation.csv",
    "https://raw.githubusercontent.com/atharvaingle/Crop-Recommendation-Dataset/main/Crop_recommendation.csv",
    "https://raw.githubusercontent.com/anuj-badgujjar/Crop-Recommendation-System/main/Crop_recommendation.csv"
]

destination = os.path.join("data", "raw", "Crop_recommendation.csv")

downloaded = False
for url in DATASET_URLS:
    try:
        print(f"Attempting download from {url} ...")
        urllib.request.urlretrieve(url, destination)
        df = pd.read_csv(destination)
        if len(df) == 2200 and 'label' in df.columns:
            print(f"[SUCCESS] Downloaded dataset successfully: {len(df)} rows, columns: {list(df.columns)}")
            print(f"Crops present ({df['label'].nunique()}): {sorted(df['label'].unique().tolist())}")
            downloaded = True
            break
        else:
            print(f"[WARNING] File downloaded but verification failed ({len(df)} rows).")
    except Exception as e:
        print(f"[ERROR] Failed from {url}: {e}")

if not downloaded:
    print("[ERROR] Could not fetch dataset from any remote URL.")
    exit(1)

