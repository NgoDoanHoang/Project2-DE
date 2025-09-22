import pandas as pd
import os

# load input file, handle duplicates id and create a cleaned file as input source
def load_and_clean_input(input_file: str):
    df = pd.read_csv(input_file)
    size_before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")

    # construct path for cleaned file in the same directory as input_file
    input_dir = os.path.dirname(input_file)
    base_name = os.path.basename(input_file).replace(".csv", "-nodups.csv")
    cleaned_file = os.path.join(input_dir, base_name)

    df.to_csv(cleaned_file, index=False, encoding="utf-8-sig")
    df = pd.read_csv(cleaned_file)

    return df, size_before, len(df)
