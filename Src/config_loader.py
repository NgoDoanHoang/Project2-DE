import os
import yaml

def load_config(config_path=None):
    base_dir = os.path.dirname(os.path.dirname(__file__))
    default_config = os.path.join(base_dir, "configs", "configs.yaml")

    config_path = config_path or default_config
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
