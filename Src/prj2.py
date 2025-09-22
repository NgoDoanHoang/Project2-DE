import os
from preprocess_source import load_and_clean_input
from handle_data import process_blocks
from config_loader import load_config

def main():
    config = load_config()

    input_file = config['paths']['input_file']
    output_dir = config['paths']["output_dir"]
    logs_dir = config['paths']["logs_dir"]

    df, size_before, size = load_and_clean_input(input_file)
    process_blocks(df, size_before, size, output_dir, logs_dir)


if __name__ == "__main__":
    main()
