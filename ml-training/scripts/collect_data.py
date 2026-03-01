"""
Script to collect and prepare phishing email datasets.
Supports downloading from public sources and combining multiple datasets.
"""
import os
import pandas as pd
import requests
from pathlib import Path


def download_dataset(url: str, output_path: str) -> None:
    """Download dataset from URL."""
    print(f"Downloading from {url}...")
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(response.content)

    print(f"Downloaded to {output_path}")


def combine_datasets(file_paths: list, output_path: str) -> pd.DataFrame:
    """Combine multiple CSV datasets into one."""
    dfs = []
    for path in file_paths:
        if os.path.exists(path):
            df = pd.read_csv(path)
            dfs.append(df)
            print(f"Loaded {len(df)} rows from {path}")
        else:
            print(f"Warning: {path} not found, skipping.")

    if not dfs:
        print("No datasets found!")
        return pd.DataFrame()

    combined = pd.concat(dfs, ignore_index=True)

    # Remove duplicates
    initial_count = len(combined)
    combined = combined.drop_duplicates(subset=["text"], keep="first")
    removed = initial_count - len(combined)
    if removed > 0:
        print(f"Removed {removed} duplicate entries")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    combined.to_csv(output_path, index=False)
    print(f"Combined dataset ({len(combined)} rows) saved to {output_path}")

    return combined


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and preprocess the dataset."""
    # Drop rows with missing text
    df = df.dropna(subset=["text"])

    # Ensure label column is integer
    if "label" in df.columns:
        df["label"] = df["label"].astype(int)

    # Remove very short texts (likely noise)
    df = df[df["text"].str.len() > 10]

    # Reset index
    df = df.reset_index(drop=True)

    print(f"Preprocessed dataset: {len(df)} rows")
    print(f"  Phishing: {(df['label'] == 1).sum()}")
    print(f"  Legitimate: {(df['label'] == 0).sum()}")

    return df


def main():
    """Main data collection and preparation pipeline."""
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(data_dir, exist_ok=True)

    output_path = os.path.join(data_dir, "phishing_emails.csv")

    if os.path.exists(output_path):
        print(f"Dataset already exists at {output_path}")
        df = pd.read_csv(output_path)
        print(f"  Total rows: {len(df)}")
        return

    # Public dataset URLs (add your own)
    # Note: You may need to download manually from Kaggle
    print("Dataset sources:")
    print("  1. https://www.kaggle.com/datasets/shravankoninti/phishing-emails-dataset")
    print("  2. https://www.kaggle.com/datasets/subhajournal/phishingemails")
    print()
    print("Download datasets manually and place in the 'data' directory.")
    print("Expected format: CSV with 'text' and 'label' columns")
    print("  label=0: legitimate, label=1: phishing")
    print()
    print("Alternatively, run train_phishing_model.py to generate synthetic data.")


if __name__ == "__main__":
    main()
