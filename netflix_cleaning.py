# netflix_cleaning.py
"""
Netflix Movies & TV Shows Dataset Cleaning
Author: PRASANNA
Date: 2025-11-13
Saves: netflix_cleaned.csv
"""

import pandas as pd
import os

INPUT_FILE = "netflix_titles.csv"
OUTPUT_FILE = "netflix_cleaned.csv"

def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")
    return pd.read_csv(path)

def basic_info(df):
    print("Initial shape:", df.shape)
    print("\nColumns:", list(df.columns))
    print("\nSample rows:\n", df.head(3))

def handle_missing(df):
    # Show missing counts
    print("\nMissing values before cleaning:\n", df.isnull().sum())

    # Strategy:
    # - Fill some textual columns with 'Unknown'
    # - Drop rows where date_added is missing (we need dates)
    df['country'] = df['country'].fillna('Unknown')
    df['director'] = df['director'].fillna('Unknown')
    df['rating'] = df['rating'].fillna('Not Rated')

    df_before = df.shape[0]
    df = df.dropna(subset=['date_added'])  # drop rows with null date_added
    dropped = df_before - df.shape[0]
    print(f"\nDropped {dropped} rows with null date_added")
    return df

def deduplicate(df):
    before = df.shape[0]
    df = df.drop_duplicates()
    after = df.shape[0]
    print(f"Dropped {before-after} duplicate rows")
    return df

def standardize_text(df):
    # Strip whitespace and unify case for some columns
    if 'type' in df.columns:
        df['type'] = df['type'].astype(str).str.strip().str.title()
    if 'country' in df.columns:
        df['country'] = df['country'].astype(str).str.strip().str.title()
    if 'listed_in' in df.columns:
        # replace comma separators with semicolons for consistency
        df['listed_in'] = df['listed_in'].astype(str).str.replace(',', ';')
    return df

def convert_dates_and_types(df):
    # Convert date_added to datetime and then to dd-mm-yyyy
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    # If any coercion produced NaT, drop those
    df = df.dropna(subset=['date_added'])
    df['date_added'] = df['date_added'].dt.strftime('%d-%m-%Y')

    # release_year to int (safe conversion)
    df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce').fillna(0).astype(int)
    return df

def rename_columns(df):
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    return df

def main():
    print("Loading data...")
    df = load_data(INPUT_FILE)
    basic_info(df)
    df = handle_missing(df)
    df = deduplicate(df)
    df = standardize_text(df)
    df = convert_dates_and_types(df)
    df = rename_columns(df)

    # Save cleaned file
    df.to_csv(OUTPUT_FILE, index=False)
    print("\nAfter cleaning:")
    print("Shape:", df.shape)
    print("\nMissing values after cleaning:\n", df.isnull().sum())
    print(f"\n✅ Cleaned dataset saved as: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
