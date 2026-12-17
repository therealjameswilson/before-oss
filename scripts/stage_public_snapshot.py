"""Export a Pages snapshot from a closed, read-only SQLite checkpoint."""

from __future__ import annotations

import argparse
from contextlib import closing
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from oss_research import public
from oss_research.config import get_settings
from scripts.verify_deployed_release import verify_local_tree

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATHS = ("site/public", "site/src/data/generated")


def require_clean_generated_checkout(root: Path) -> None:
    """Guard explicit in-place regeneration without touching unrelated changes."""
    status = subprocess.run(
        ["git", "status", "--porcelain=v1", "--untracked-files=all", "--", *OUTPUT_PATHS],
        cwd=root, capture_output=True, text=True, check=True,
    )
    if status.stdout:
        raise ValueError("Generated site directories have changes. Use an empty --directory or save those changes first.")
    for rel in OUTPUT_PATHS:
        directory = root / rel
        if not directory.is_dir() or directory.resolve() != directory:
            raise ValueError("An existing, non-symlink generated directory is required.")
        if any(path.is_symlink() for path in directory.rglob("*")):
            raise ValueError("A generated directory contains a symlink; refusing in-place export.")
    verify_local_tree(root / "site/public")


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--directory",type=Path,help="An existing empty staging directory (recommended).")
    output.add_argument("--update-clean-checkout",action="store_true",
                        help="Low-disk fallback: regenerate the verified, clean checkout's generated site data in place.")
    args=parser.parse_args()
    path=args.database.resolve()
    if not path.is_file() or any(Path(f"{path}{suffix}").exists() for suffix in ("-wal","-journal")):
        raise ValueError("Use a closed, checkpointed SQLite database file.")
    if args.update_clean_checkout:
        root = ROOT
        require_clean_generated_checkout(root)
    else:
        root=args.directory.resolve()
        if not root.is_dir() or any(root.iterdir()):
            raise ValueError("The snapshot directory must exist and be empty; no existing tree will be overwritten.")
    public.PUBLIC_ROOT=root/"site"/"public"
    public.GENERATED_ROOT=root/"site"/"src"/"data"/"generated"
    settings=replace(get_settings(load_local_env=False),research_scope="all_personnel",
                     nara_api_enabled=False,nara_api_key=None,public_base_path="/before-oss")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA temp_store=MEMORY")
        summary=public.build_public_data(db,settings)
    if args.update_clean_checkout:
        summary["manifest_verification"] = verify_local_tree(root / "site/public")
    print(json.dumps(summary,indent=2,ensure_ascii=False,sort_keys=True))


if __name__=="__main__":
    main()
