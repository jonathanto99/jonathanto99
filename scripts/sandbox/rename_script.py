#! /usr/bin/env python3

'''
A simple script to rename files and folders in a directory to snake_case, remove unwanted characters, and optionally delete empty directories.
'''

import re
from pathlib import Path


def to_snake_case(text: str) -> str:
    # Split camelCase or PascalCase boundaries (e.g., "CostAnalysis" -> "Cost_Analysis")
    s1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
    # Split acronyms followed by capitalized words (e.g., "APIResponse" -> "API_Response")
    s2 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s1)
    # Replace anything outside ASCII letters, digits, and underscores with "_"
    s3 = re.sub(r"[^A-Za-z0-9_]+", "_", s2)
    # Split camelCase boundaries again to catch any new patterns introduced by previous substitutions
    s4 = re.sub(r"([a-z])([A-Z])", r"\1_\2", s3)
    # Collapse repeated underscores, strip edges, and force lowercase
    cleaned = re.sub(r"_+", "_", s4).strip("_").lower()
    # Final guard to ensure only [a-z0-9_] remain
    return re.sub(r"[^a-z0-9_]", "", cleaned)


def _rename_entry(entry: Path, new_name: str, dry_run: bool) -> Path:
    new_path = entry.with_name(new_name)

    if new_path == entry:
        return entry

    if new_path.exists():
        print(f"Conflict skipped: '{entry}' -> '{new_name}' (target already exists)")
        return entry

    if dry_run:
        print(f"[DRY RUN] Rename '{entry}' -> '{new_name}'")
        return entry

    entry.rename(new_path)
    print(f"Renamed: '{entry}' -> '{new_name}'")
    return new_path


def _is_dir_empty(folder: Path) -> bool:
    return not any(folder.iterdir())


def _is_hidden(entry: Path, root: Path) -> bool:
    return any(part.startswith(".") for part in entry.relative_to(root).parts)


def _new_file_name(entry: Path) -> str | None:
    stem = to_snake_case(entry.stem)
    if not stem:
        return None

    suffix = re.sub(r"[^a-z0-9.]", "", entry.suffix.lower())
    return f"{stem}{suffix}"


def rename_and_clean_empty_dirs(
    directory: str | Path,
    dry_run: bool = True,
    recursive: bool = True,
    rename_dirs: bool = True,
    delete_empty_dirs: bool = True,
) -> None:
    target_dir = Path(directory).resolve()

    if not target_dir.is_dir():
        raise NotADirectoryError(f"Directory does not exist: {target_dir}")

    entries = list(target_dir.rglob("*") if recursive else target_dir.iterdir())
    sorted_entries = sorted(
        entries,
        key=lambda entry: len(entry.relative_to(target_dir).parts),
        reverse=True,
    )

    # Rename files before folders so their original paths are still valid.
    for entry in sorted_entries:
        if not entry.is_file() or _is_hidden(entry, target_dir):
            continue

        new_name = _new_file_name(entry)
        if new_name is None:
            print(f"Skipping '{entry}': stem became empty after sanitization.")
            continue

        _rename_entry(entry, new_name, dry_run=dry_run)

    # Process folders bottom-up so children are handled before their parents.
    if rename_dirs or delete_empty_dirs:
        for folder in sorted_entries:
            if not folder.is_dir() or _is_hidden(folder, target_dir):
                continue

            current_folder = folder

            # Rename the folder if requested
            if rename_dirs:
                dir_snake = to_snake_case(current_folder.name)
                if dir_snake:
                    current_folder = _rename_entry(current_folder, dir_snake, dry_run=dry_run)
                else:
                    print(f"Skipping folder '{current_folder}': name became empty.")

            # Delete the folder if requested and it's empty
            if delete_empty_dirs and current_folder.exists() and _is_dir_empty(current_folder):
                if dry_run:
                    print(f"[DRY RUN] Delete empty folder '{current_folder}'")
                else:
                    current_folder.rmdir()
                    print(f"Deleted empty folder: '{current_folder}'")


if __name__ == "__main__":
    script_dir = Path(__file__).resolve().parent
    # Set dry_run=False once you verify the printed output
    rename_and_clean_empty_dirs(
        script_dir,
        dry_run=False,
        recursive=True,
        rename_dirs=True,
        delete_empty_dirs=True,
    )
