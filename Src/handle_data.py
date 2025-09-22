import os
import time
import random
import requests
import pandas as pd
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from config_loader import load_config

# Load configuration
config = load_config()

# logs variable
total_number = 0
failed_number_within_file = 0
total_failed = 0
total_time = 0
total_time_for_block = 0


def fetch_in_parallel(pid, retries=config['requests']['retry_attempts']):
    global total_number, failed_number_within_file, total_time, total_failed, total_time_for_block

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }
    url = f"https://api.tiki.vn/product-detail/api/v1/products/{pid}"

    for attempt in range(retries):
        try:
            time.sleep(random.uniform(0.5, 2.0))

            response = requests.get(url=url, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                raw_description = data.get("description", "")
                soup = BeautifulSoup(raw_description, "html.parser")
                cleaner_description = soup.get_text(separator="\n")
                total_number += 1

                return {
                    "id": data.get("id"),
                    "name": data.get("name"),
                    "url_key": data.get("url_key"),
                    "price": data.get("price"),
                    "description": cleaner_description,
                }

            elif response.status_code in [500, 502, 503, 504, 429, 403]:
                wait_time = random.uniform(1, 5) * (attempt + 1)
                print(f"{response.status_code} for {pid}, retrying in {wait_time:.2f}s (attempt {attempt+1}/{retries})")
                time.sleep(wait_time)
                continue

            elif response.status_code in [404, 400, 401]:
                total_number += 1
                failed_number_within_file += 1
                return {"id": pid, "status": f"failed ({response.status_code})"}

            else:
                total_number += 1
                failed_number_within_file += 1
                return {"id": pid, "status": f"failed ({response.status_code})"}

        except requests.exceptions.Timeout:
            wait_time = random.uniform(1, 5) * (attempt + 1)
            print(f"Timeout for {pid}, retrying in {wait_time:.2f}s (attempt {attempt+1}/{retries})")
            time.sleep(wait_time)
            continue

        except requests.exceptions.RequestException as e:
            wait_time = random.uniform(1, 5) * (attempt + 1)
            print(f"Request error for {pid}: {e}, retrying in {wait_time:.2f}s (attempt {attempt+1}/{retries})")
            time.sleep(wait_time)
            continue

    total_number += 1
    failed_number_within_file += 1
    return {"id": pid, "status": "failed (max retries)"}

def process_blocks(df, size_before, size, output_dir, logs_dir):
    global total_number, failed_number_within_file, total_failed, total_time, total_time_for_block

    for i in range(0, size, config['processing']['batch_size']):
        end_point = min(i + config['processing']['batch_size'], size)
        block = df.iloc[i:end_point, 0]

        output_file = f"block_{i}_to_{end_point}.csv"
        start_time = time.time()

        # create dirs if not exists
        os.makedirs(logs_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        # skip if file exists
        if os.path.exists(os.path.join(output_dir, output_file)):
            print(f"{output_file} already exists")
            continue

        # fetch product details in parallel
        results = []
        with ThreadPoolExecutor(max_workers = config['processing']['max_workers']) as executor:
            running_of_pid = {executor.submit(fetch_in_parallel, pid): pid for pid in block}
            for task in as_completed(running_of_pid):
                data = task.result()
                if data:
                    results.append(data)

        # handle successful results
        if results:
            output_path = os.path.join(output_dir, output_file)
            pd.DataFrame(results).to_csv(output_path, index=False, encoding="utf-8-sig")
            end_time = time.time()
            total_time_for_block = round(end_time - start_time, 2)

            total_time += total_time_for_block
            total_failed += failed_number_within_file

            print(f"Saved {len(results)} products to {output_path}")
            print("Total failed case in this file: ", failed_number_within_file)
            print("Total time taken for this block: ", total_time_for_block)
            print("\n")

            # write logs
            with open(os.path.join(logs_dir, "logs.txt"), "a", encoding="utf-8") as log_file:
                log_file.write(f"Processed block: {i} to {end_point}\n")
                log_file.write(f"Total failed in this block: \t{failed_number_within_file} files\n")
                log_file.write(f"Total time taken for this block: {total_time_for_block} seconds\n")
                log_file.write("\n")

    # summary logs
    with open(os.path.join(logs_dir, "logs.txt"), "a", encoding="utf-8") as log_file:
        log_file.write("\n")
        log_file.write("-------------------------------------------------------------------------------------\n")
        log_file.write(f"Number of pid of original input file: {size_before}\n")
        log_file.write(f"Number of pid after getting rid of dups: {size}\n")
        log_file.write(f"Total file handled: {total_number}\n")
        log_file.write(f"Total failed cases: {total_failed}\n")
        log_file.write(f"Total time taken: {total_time}\n")
        log_file.write("-------------------------------------------------------------------------------------\n")

