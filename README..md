# Automated File Organizer & Duplicate Finder CLI

A lightweight Python command-line tool that automatically sorts messy folders into categorized subfolders and detects exact duplicate files using SHA-256 cryptographic hashing.

## Features

- **Smart Category Sorting:** Organizes files into `Images`, `Documents`, `Audio`, `Videos`, `Archives`, and `Others` based on file extensions.
- **Safe Dry-Run Preview:** Preview every file move with `--dry-run` before modifying anything on disk.
- **Collision Protection:** Automatically renames incoming files (`file_1.pdf`, `file_2.pdf`) instead of overwriting existing files.
- **Content-Based Duplicate Detection:** Uses chunked SHA-256 hashing (`hashlib`) to find identical files across subfolders even when filenames differ.
- **Zero External Dependencies:** Built purely with Python's standard library (`pathlib`, `shutil`, `hashlib`, `argparse`).

## Project Structure

```text
file-organizer-cli/
├── core/
│   ├── sorter.py       # Category mapping, collision handling, and file moving
│   └── duplicates.py   # Chunked SHA-256 hashing and recursive duplicate scanner
├── organizer.py        # CLI entry point built with argparse
├── .gitignore
└── README.md