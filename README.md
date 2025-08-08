# backMeUp - Auto Backup and Synchronisation Utility

![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A modern, fast, and lightweight backup utility that intelligently backs up your folders by copying only new or modified files. It automatically compresses large files to save space and uses multithreading to perform backups blazingly fast.

---

## Features
- **Incremental Backups:** Only transfers files that have changed since the last backup.
- **Gzip Compression:** Automatically compresses files larger than a specified threshold to save disk space.
- **High Performance:** Uses a thread pool for concurrent file operations, maximizing I/O throughput.
- **Modern & Robust:** Built with modern Python features like `pathlib` and `concurrent.futures`.
- **Zero Dependencies:** Runs everywhere with just the Python standard library. No `pip install` needed!
- **User-Friendly CLI:** Simple and clear command-line interface.

## Usage and Command-Line Arguments

The script is run from your terminal.
```
usage: backMeUp.py [-h] -s SOURCE [SOURCE ...] -t TARGET [-c COMPRESS] [-w WORKERS]


options:
  -h, --help            show this help message and exit
  -s SOURCE [SOURCE ...], --source SOURCE [SOURCE ...]
                        One or more source directories to back up.
  -t TARGET, --target TARGET
                        The destination directory for the backup.
  -c COMPRESS, --compress COMPRESS
                        Gzip files larger than this size in bytes. Default is 1048576 (1MB).
  -w WORKERS, --workers WORKERS
                        Number of concurrent worker threads. Default is managed by Python.

Example: python backMeUp.py -s ./project_a ./project_b -t ./backups
```

### Examples

#### Basic Backup

Back up the `./Work/Projects` folder into a folder named `./BackupDrive`. The original folder (`Projects`) will be created inside `BackupDrive`.

```bash
python backMeUp.py --source ./Work/Projects --target ./BackupDrive
```

#### Backing Up Multiple Sources

Back up both `./Documents` and `./Photos` into the `./ExternalHD/My_Backup` folder.

```bash
python backMeUp.py -s ./Documents ./Photos -t ./ExternalHD/My_Backup
```

#### Custom Compression Threshold

Back up your `Dataset` folder, but only compress files that are larger than 50MB (50,000,000 bytes).

```bash
python backMeUp.py -s ./Dataset -t ./Backup -c 50000000
```

<h1></h1>

**This README.md file has been improved for overall readability (grammar, sentence structure, and organization) using AI tools.*
