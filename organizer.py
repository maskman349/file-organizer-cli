import argparse
from core.sorter import organize_folder
from core.duplicates import report_duplicates, clean_duplicates


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automated File Organizer & Duplicate Finder CLI"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Command 1: organize
    organize_parser = subparsers.add_parser(
        "organize", help="Sort files in a folder into category subfolders"
    )
    organize_parser.add_argument("folder", help="Path to the folder to organize")
    organize_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview file moves without changing anything on disk",
    )

    # Command 2: duplicates
    dup_parser = subparsers.add_parser(
        "duplicates", help="Scan a folder and subfolders for duplicate files"
    )
    dup_parser.add_argument("folder", help="Path to the folder to scan")
    dup_parser.add_argument(
        "--delete",
        action="store_true",
        help="Move duplicate copies to the Recycle Bin while keeping the oldest file",
    )

    args = parser.parse_args()

    if args.command == "organize":
        organize_folder(args.folder, dry_run=args.dry_run)
    elif args.command == "duplicates":
        if args.delete:
            clean_duplicates(args.folder)
        else:
            report_duplicates(args.folder)


if __name__ == "__main__":
    main()