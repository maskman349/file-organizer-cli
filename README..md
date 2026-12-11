# Automated File Organizer & Duplicate Finder CLI

A Python command-line tool that automatically sorts messy folders into customizable category subfolders and safely moves exact duplicate files to the Recycle Bin using SHA-256 cryptographic hashing.

## Features

- **Customizable Category Rules (`config.json`):** Define your own folder names and file extensions without modifying Python code.
- **Safe Dry-Run Preview:** Preview every file move with `--dry-run` before modifying anything on disk.
- **Collision Protection:** Automatically renames incoming files (`file_1.pdf`, `file_2.pdf`) instead of overwriting existing files.
- **Content-Based Duplicate Detection:** Uses chunked SHA-256 hashing (`hashlib`) to find identical files across subfolders even when filenames differ.
- **Recycle Bin Cleanup (`--delete`):** Keeps the oldest original copy and sends duplicates safely to the system Recycle Bin via `send2trash`.

## Installation

```bash
git clone [https://github.com/maskman345/file-organizer-cli.git](https://github.com/maskman345/file-organizer-cli.git)
cd file-organizer-cli
pip install -r requirements.txt