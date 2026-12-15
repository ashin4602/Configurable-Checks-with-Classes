import argparse
import json
import os
from datetime import datetime

import checks
from checks import Check, OK, WARN, FAIL
from config import load_config,DEFAULT_CONFIG_PATH

COLOURS = {OK: "\033[32m", WARN: "\033[33m", FAIL: "\033[31m"}
RESET = "\033[0m"

def build_checks(config):
    built=[]
    for check_class in Check.registry:
        built.extend(check_class.from_config(config))
    return built

def print_result(result):
    colour=COLOURS.get(result["status"], "")
    print(f"{colour}[{result['status']:<4}]{RESET} {result['name']}: {result['detail']}")

def load_history(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data=json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_history(path, results, limit):
    history=load_history(path)
    history.append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "results": results,
    })
    history=history[-int(limit):]
    with open(path,"w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

def write_health_log(results):
    now=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    counts = {s: sum(r["status"] == s for r in results) for s in (OK, WARN, FAIL)}
    with open("health_log.txt", "a", encoding="utf-8") as log:
        log.write(f"{now} | OK: {counts[OK]} | WARN: {counts[WARN]} | FAIL: {counts[FAIL]}\n")

def print_summary(path):
    history = load_history(path)
    if not history:
        print("No history yet. Run `python main.py` first.")
        return
    counts = {}
    for run in history:
        for r in run["results"]:
            entry = counts.setdefault(r["name"], {WARN: 0, FAIL: 0})
            if r["status"] in entry:
                entry[r["status"]] += 1
    print(f"Summary of last {len(history)} run(s):")
    for name, c in counts.items():
        colour = COLOURS[FAIL] if c[FAIL] else (COLOURS[WARN] if c[WARN] else COLOURS[OK])
        print(f"{colour}{name}{RESET}: failed {c[FAIL]} time(s), warned {c[WARN]} time(s)")

def main():
    os.system("")
    parser = argparse.ArgumentParser(description="Small system health monitor")
    parser.add_argument("--summary", action="store_true",
                        help="show failure counts from history.json and exit")
    parser.add_argument("--config", default=DEFAULT_CONFIG_PATH,
                        help="path to a config JSON file")
    args = parser.parse_args()
    config = load_config(args.config)

    if args.summary:
        print_summary(config["history_file"])
        return

    results = []
    for check in build_checks(config):
        result = check.safe_run()
        print_result(result)
        results.append(result)

    save_history(config["history_file"], results, config["history_limit"])
    write_health_log(results)

if __name__ == "__main__":
    main()