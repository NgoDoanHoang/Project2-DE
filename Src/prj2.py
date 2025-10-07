import os
from preprocess_source import load_and_clean_input
from handle_data import ProductFetcher
from config_loader import load_config

def main():
    config = load_config()

    if not (input_file := config['paths']['input_file']):
        raise ValueError("Input file path is not existed")

    if not (output_dir := config['paths']["output_dir"]):
        raise ValueError("Output directory path is not existed")

    if not (logs_dir := config['paths']["logs_dir"]):
        raise ValueError("Logs directory path is not existed")

    product_fetcher = ProductFetcher()

    df, size_before, size = load_and_clean_input(input_file)
    product_fetcher.process_blocks(df, size_before, size, output_dir, logs_dir)


if __name__ == "__main__":
    main()
