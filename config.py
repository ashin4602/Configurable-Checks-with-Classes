import json 
import os
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG_PATH=os.path.join(BASE_DIR,"config.json")

DEFAULTS={
    "disk_path":os.path.abspath(os.sep),
    "warn_free_percent":20,
    "min_free_percent":10,
    "folders":[os.path.expanduser("~")],
    "warn_folder_mb":500,
    "max_folder_mb":2000,
    "large_file_mb":100,
    "max_file_mb":1000,
    "top_files":5,
    "warn_file_count":20000,
    "max_file_count":100000,
    "backup_folders":[],
    "backup_max_age_days":7,
    "history_file":"history.json",
    "history_limit":50,
}
NUMBER_KEYS = [
    "warn_free_percent", "min_free_percent", "warn_folder_mb", "max_folder_mb",
    "large_file_mb", "max_file_mb", "top_files",
    "warn_file_count", "max_file_count", "backup_max_age_days", "history_limit"
]

def load_config(path=DEFAULT_CONFIG_PATH):
    config=dict(DEFAULTS)
    try:
        with open(path,"r",encoding="utf-8") as f:
            config.update(json.load(f))
    except FileNotFoundError:
        raise SystemExit(f"Config file not found: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path} is not valid JSON: {exc}")

    for key in NUMBER_KEYS:
        if not isinstance(config[key],(int,float)) or isinstance(config[key],bool):
            raise SystemExit(f"Config value '{key} must be a number, got {config[key]!r}")
    for key in ("folders","backup_folders"):
        if not isinstance(config[key],list):
            raise SystemExit(f"Config value '{key} must be a list of folder paths")
    config["folders"]=[os.path.expanduser(p) for p in config["folders"]]
    config["backup_folders"]=[os.path.expanduser(p) for p in config["backup_folders"]]

    if not os.path.isabs(config["history_file"]):
        config["history_file"]=os.path.join(BASE_DIR, config["history_file"])
    return config    