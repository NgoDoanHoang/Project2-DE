import os
import yaml

def load_config(config_path=None):
    base_dir = os.path.dirname(os.path.dirname(__file__))
    config = os.path.join(base_dir, "configs", "configs.yaml")

    # Set up default config value
    default_config = {
        "batch_size": 1000,
        "max_workers": 30,
        "retry_attempts": 3,
    }

    # If config not exist in path, return default
    if not os.path.exists(config):
        return default_config

    config_path = config_path or config
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
