"""Export a Pages snapshot from an immutable SQLite file into an empty directory."""

from __future__ import annotations

import argparse
from contextlib import closing
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import sys

if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from oss_research import public
from oss_research.config import get_settings


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True,help="An existing empty staging directory.")
    args=parser.parse_args()
    root=args.directory.resolve()
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError("The snapshot directory must exist and be empty; no existing tree will be overwritten.")
    path=args.database.resolve()
    if not path.is_file() or any(Path(f"{path}{suffix}").exists() for suffix in ("-wal","-journal")):
        raise ValueError("Use a closed, checkpointed SQLite database file.")
    public.PUBLIC_ROOT=root/"site"/"public"
    public.GENERATED_ROOT=root/"site"/"src"/"data"/"generated"
    settings=replace(get_settings(load_local_env=False),research_scope="all_personnel",
                     nara_api_enabled=False,nara_api_key=None,public_base_path="/before-oss")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA temp_store=MEMORY")
        summary=public.build_public_data(db,settings)
    print(json.dumps(summary,indent=2,ensure_ascii=False,sort_keys=True))


if __name__=="__main__":
    main()
