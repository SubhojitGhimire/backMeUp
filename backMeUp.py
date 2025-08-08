import gzip
import shutil
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import logging
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

DEFAULT_COMPRESS_THRESHOLD_BYTES = 1024 * 1024 # 1 MB

def transfer_file(source_path: Path, target_path: Path, compress: bool) -> None:
    # Transfers a single file, either by copying or compressing.
    try:
        # Ensure the parent directory exists
        target_path.parent.mkdir(parents=True, exist_ok=True)

        if compress:
            # Use .with_suffix to correctly append .gz
            target_gz_path = target_path.with_suffix(target_path.suffix + '.gz')
            with open(source_path, 'rb') as f_in, gzip.open(target_gz_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
            logging.info(f"COMPRESSED: {source_path} -> {target_gz_path}")
        else:
            shutil.copy2(source_path, target_path)
            logging.info(f"COPIED: {source_path} -> {target_path}")

    except Exception as e:
        logging.error(f"Failed to transfer {source_path}: {e}")


def should_update(source_path: Path, target_path: Path) -> bool:
    # Determine if a file needs to be updated in the backup.
    # Check for both the plain file and its compressed version
    target_gz_path = target_path.with_suffix(target_path.suffix + '.gz')
    
    if not target_path.exists() and not target_gz_path.exists():
        return True

    try:
        source_mtime = source_path.stat().st_mtime
        # Get the mtime of whichever target exists
        target_mtime = 0
        if target_path.exists():
            target_mtime = target_path.stat().st_mtime
        elif target_gz_path.exists():
            target_mtime = target_gz_path.stat().st_mtime
        
        # Update if the source file is more than 1 second newer.
        # This tolerance handles filesystem timestamp precision differences.
        return source_mtime - target_mtime > 1

    except FileNotFoundError:
        return True # Should be caught by the first check, but as a fallback.


def sync_directory(source_root: Path, target_root: Path, compress_threshold: int, executor: ThreadPoolExecutor):
    # Walks a source directory and schedules files for backup.
    logging.info(f"Scanning source directory: {source_root}")
    
    for source_path in source_root.rglob('*'):
        if source_path.is_file():
            # Recreate the relative path in the target directory
            relative_path = source_path.relative_to(source_root)
            target_path = target_root / relative_path

            if should_update(source_path, target_path):
                file_size = source_path.stat().st_size
                compress = file_size > compress_threshold
                executor.submit(transfer_file, source_path, target_path, compress)
            else:
                logging.debug(f"SKIPPED (up-to-date): {source_path}")


def get_args():
    parser = argparse.ArgumentParser(
        description="SyncBuddy: A modern, concurrent file backup utility.",
        epilog="Example: python sync_buddy.py -s ./project_a ./project_b -t ./backups"
    )
    parser.add_argument(
        '-s', '--source',
        nargs='+',
        required=True,
        type=Path,
        help="One or more source directories to back up."
    )
    parser.add_argument(
        '-t', '--target',
        required=True,
        type=Path,
        help="The destination directory for the backup."
    )
    parser.add_argument(
        '-c', '--compress',
        type=int,
        default=DEFAULT_COMPRESS_THRESHOLD_BYTES,
        help=f"Gzip files larger than this size in bytes. Default is {DEFAULT_COMPRESS_THRESHOLD_BYTES} (1MB)."
    )
    parser.add_argument(
        '-w', '--workers',
        type=int,
        default=None, # Let ThreadPoolExecutor decide
        help="Number of concurrent worker threads. Default is managed by Python."
    )
    return parser.parse_args()


def main():
    args = get_args()

    print("Backup-Sync Utility")
    print("-" * 35)
    print(f"Source(s): {[str(s) for s in args.source]}")
    print(f"Target:    {args.target}")
    print(f"Compress > {args.compress / 1024:.0f} KB")
    print(f"Workers:   {args.workers or 'Default'}")
    print("-" * 35)

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            for source_dir in args.source:
                if source_dir.is_dir():
                    sync_directory(source_dir, args.target / source_dir.name, args.compress, executor)
                else:
                    logging.warning(f"Source '{source_dir}' is not a directory. Skipping.")
        
        logging.info("All tasks scheduled. Waiting for completion...")
    
    except Exception as e:
        logging.critical(f"A critical error occurred: {e}")
    
    finally:
        print("-" * 35)
        print("Backup process finished!")


if __name__ == '__main__':
    main()