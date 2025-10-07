import pandas as pd
import os

# Load input file, check if col exists, remove missing or duplicating value
def load_and_clean_input(input_file: str):
    df = pd.read_csv(input_file)
    size_before = len(df)

    # Check if id column exists
    if "id" not in df.columns:
        raise ValueError("Column id does not exist")

    # Remove rows with missing 'id' values
    df = df[df['id'].notna()]

    # Remove rows with duplicate 'id' values
    df = df.drop_duplicates(subset=["id"], keep="first")

    return df, size_before, len(df)
