# System Health Monitor

A lightweight Python-based system monitoring tool that checks disk space, folder sizes, and large files using configurable thresholds.

This project builds on a beginner Python script by introducing Object-Oriented Programming (OOP), JSON-based configuration, and modular code organisation.

## Features

- **Disk Space Monitoring:** Checks available disk space against a configurable minimum.
- **Folder Size Monitoring:** Checks whether watched folders exceed a configured size limit.
- **Large File Detection:** Identifies files that exceed a configured size threshold.
- **JSON Configuration:** Lets users change monitoring settings without editing Python code.
- **Status Reporting:** Each check returns one of three statuses:
  - `OK` — within the configured limits.
  - `WARN` — a warning threshold has been crossed.
  - `FAIL` — a critical threshold has been crossed.
- **Execution History:** Stores results in `history.json` and keeps the latest 50 runs.
- **Failure Summary:** Reports how many times each check has failed.

## Project Structure

```text
Configurable Checks with Classes/
├── checks.py       # Base Check class and monitoring subclasses
├── config.py       # Loads settings from config.json
├── config.json     # Monitoring thresholds and watched folders
├── main.py         # Runs checks and displays results
├── history.json    # Stores monitoring run history
├── .gitignore      # Files excluded from Git
└── README.md       # Project documentation
```

## Requirements

- Python 3
- Git (only needed to clone or contribute to the repository)

The project uses Python's standard library; no third-party packages are required unless your implementation adds them.

## Configuration

Edit `config.json` to customise the monitoring thresholds and folders. The settings described in the project brief include:

- `min_free_percent` — minimum acceptable free disk-space percentage.
- `max_folder_mb` — maximum permitted folder size in megabytes.
- The folders to watch.
- The large-file size threshold, if configured by your implementation.

The exact JSON keys should match those expected by your `config.py` and check classes.

## Run the Monitor

From the project directory, run:

```bash
python main.py
```

To view the failure summary, run:

```bash
python main.py --summary
```

The summary command is available if the `--summary` option has been implemented in `main.py`.

## Result Format

Each check is designed to return a dictionary with the same three fields:

```python
{
    "name": "Disk Space Check",
    "status": "OK",
    "detail": "Disk space is within acceptable limits."
}
```

The terminal output uses ANSI colour codes to distinguish statuses, if implemented in the project.

## Learning Outcomes

This project explores:

- Python classes, inheritance, and polymorphism.
- A reusable base class and specialised check classes.
- Reading and writing JSON files.
- Organising code into separate modules.
- Threshold-based status reporting.
- Keeping a limited history of monitoring runs.
- Using Git and GitHub for version control.

## Possible Future Improvements

- Add CPU and RAM monitoring.
- Add configurable alerts for critical conditions.
- Create a graphical monitoring dashboard.
- Add a backup-file age check.

## Author

**Ashin Suresh**  
B.Tech Civil Engineering, IIT Madras

---

*Developed as a hands-on Python learning project.*
