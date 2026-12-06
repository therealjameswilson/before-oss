"""Read-only Pages verification against an immutable, local Git commit.

Fetches public assets only; never reads credentials or the research database.
Response bytes are checked in memory, not saved as a replacement source of truth.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import subprocess
from time import sleep
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "data/public_build_manifest.json"
CORE_ROUTES = (
    "", "people/", "oil-companies/", "organizations/", "analysis/",
    "methodology/", "sources/", "downloads/",
)
SOURCE_PAGE_SIZE = 150
TRANSIENT_HTTP = {408, 429, 500, 502, 503, 504}
REDIRECTS_BLOB = "site/src/data/generated/person-redirects.json"


def _retry_delay(value: str | None, attempt: int) -> float:
    fallback = float(2**attempt)
    if not value:
        return fallback
    if value.strip().isascii() and value.strip().isdigit():
        return max(fallback, float(value))
    try:
        deadline = parsedate_to_datetime(value)
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        return max(fallback, (deadline - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return fallback


def fetch_public(base_url: str, path: str) -> bytes:
    """Retry transient HTTP failures only; verification checks remain strict."""
    request = Request(base_url.rstrip("/") + "/" + path,
                      headers={"User-Agent": "Before-OSS-release-verification", "Accept-Encoding": "identity"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=45) as response:
                if response.status != 200:
                    raise ValueError(f"Public route did not return HTTP 200: {path}")
                return response.read()
        except HTTPError as error:
            error.close()
            if attempt == 2 or error.code not in TRANSIENT_HTTP:
                raise ValueError(f"Public route returned HTTP {error.code}: {path}") from error
            delay = _retry_delay(error.headers.get("Retry-After") if error.headers else None, attempt)
            if delay > 10:
                raise ValueError(f"Public route requests a longer retry delay: {path}") from error
            sleep(delay)
    raise AssertionError("Unreachable retry state")


def source_register_routes(source_count: int) -> tuple[str, ...]:
    """Return all paginated register routes after the first Sources page."""
    if source_count < 0:
        raise ValueError("Source count must not be negative")
    page_count = max(1, (source_count + SOURCE_PAGE_SIZE - 1) // SOURCE_PAGE_SIZE)
    return tuple(f"sources/page/{page}/" for page in range(2, page_count + 1))


def validate_path(path: str) -> str:
    decoded = unquote(path)
    parts = PurePosixPath(decoded).parts
    if not path or decoded.startswith("/") or ".." in parts or any(c in decoded for c in "\\?#:"):
        raise ValueError("Manifest contains a non-relative public asset path")
    return path


def verify_assets(expected: bytes, fetch, workers: int = 4) -> dict:
    """Verify the exact manifest, each unique relative asset, and its byte hash."""
    if not 1 <= workers <= 4:
        raise ValueError("Verification concurrency must be between one and four")
    actual = fetch(MANIFEST)
    if actual != expected:
        raise ValueError("Live manifest does not match the selected Git commit")
    records = json.loads(expected)["files"]
    paths = [validate_path(record["path"]) for record in records]
    if len(paths) != len(set(paths)) or not records:
        raise ValueError("Manifest must contain unique public assets")

    def check(record):
        body = fetch(record["path"])
        if len(body) != record["size_bytes"]:
            raise ValueError(f"Asset size mismatch: {record['path']}")
        if hashlib.sha256(body).hexdigest() != record["sha256"]:
            raise ValueError(f"Asset hash mismatch: {record['path']}")
        return len(body)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        sizes = list(pool.map(check, records))
    return {"assets_verified": len(sizes), "bytes_verified": sum(sizes),
            "manifest_sha256": hashlib.sha256(actual).hexdigest()}


def verify_local_tree(public_root: Path, workers: int = 4) -> dict:
    """Verify that a checked-out public tree agrees with its own manifest."""
    public_root = public_root.resolve()
    expected = (public_root / MANIFEST).read_bytes()

    def fetch(path: str) -> bytes:
        safe_path = validate_path(path)
        candidate = (public_root / safe_path).resolve()
        if public_root not in candidate.parents:
            raise ValueError("Manifest asset resolves outside the public tree")
        return candidate.read_bytes()

    return verify_assets(expected, fetch, workers=workers)


def bundle_person_ids(paths, load_blob) -> tuple[str, ...]:
    """Read the selected commit's reviewed batches and verify each identity once."""
    people = set()
    for path in dict.fromkeys(paths):
        bundle = json.loads(load_blob(validate_path(path)))
        for update in bundle["person_updates"]:
            person_id = update["person_id"]
            try:
                canonical = str(UUID(person_id))
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError("Noncanonical person UUID in evidence bundle") from exc
            if canonical != person_id:
                raise ValueError("Noncanonical person UUID in evidence bundle")
            people.add(person_id)
    return tuple(sorted(people))


def indexed_page_profiles(expected: bytes, pages: list[int], load_public_blob) -> tuple[set[str], dict[int, int]]:
    """Find every printed row on selected pages, even for profiles unchanged in a batch."""
    requested = set(pages)
    if any(page < 1 for page in requested):
        raise ValueError("Printed source pages must be positive")
    rows: dict[int, set[str]] = {page: set() for page in sorted(requested)}
    people = set()
    seen_rows = set()
    for asset in json.loads(expected)["files"]:
        path = PurePosixPath(validate_path(asset["path"]))
        if path.parent != PurePosixPath("data/people") or path.suffix != ".json":
            continue
        for profile in json.loads(load_public_blob(path.as_posix())):
            for source in profile["source_records"]:
                page = source["pdf_page"]
                if page not in requested:
                    continue
                person_id = profile["person_id"]
                if str(UUID(person_id)) != person_id:
                    raise ValueError("Noncanonical person UUID in projected source page")
                source_id = source["source_record_id"]
                if source_id in seen_rows:
                    raise ValueError("A projected source row occurs more than once")
                seen_rows.add(source_id)
                rows[page].add(source_id)
                people.add(person_id)
    counts = {page: len(ids) for page, ids in rows.items()}
    if any(count == 0 for count in counts.values()):
        raise ValueError("A requested source page has no projected rows")
    return people, counts


class ProfileRedirect(HTMLParser):
    """Read the explicit Astro static redirect, not text mentioning its target."""

    def __init__(self):
        super().__init__()
        self.refresh = []
        self.links = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "meta" and (fields.get("http-equiv") or "").lower() == "refresh":
            self.refresh.append(fields.get("content"))
        if tag == "a" and "href" in fields:
            self.links.add(fields["href"])


def verify_profile_routes(people: set[str], redirects: dict[str, str], base_path: str, fetch) -> dict:
    """Check direct routes and the explicit legacy map from the selected commit."""
    for person_id in people | set(redirects) | set(redirects.values()):
        try:
            if str(UUID(person_id)) == person_id:
                continue
        except (ValueError, TypeError, AttributeError):
            pass
        raise ValueError("Noncanonical profile or redirect identifier")
    if set(redirects) & set(redirects.values()):
        raise ValueError("Legacy profile redirects must point directly to canonical profiles")
    direct = (people - set(redirects)) | set(redirects.values())

    def check_profile(person_id):
        body = fetch(f"people/{person_id}/")
        if b"<main" not in body or person_id.encode() not in body:
            raise ValueError(f"Direct profile did not render its identifier: {person_id}")

    def check_redirect(former_id):
        target = f"{base_path.rstrip('/')}/people/{redirects[former_id]}/"
        parser = ProfileRedirect()
        parser.feed(fetch(f"people/{former_id}/").decode("utf-8", errors="strict"))
        parser.close()
        if parser.refresh != [f"0;url={target}"] or target not in parser.links:
            raise ValueError(f"Legacy profile did not redirect to its committed target: {former_id}")

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check_profile, sorted(direct)))
        list(pool.map(check_redirect, sorted(redirects)))
    return {"direct_profiles_verified": len(direct), "legacy_profile_redirects_verified": len(redirects)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ref", help="Local Git commit or ref to verify, not the mutable working tree")
    mode.add_argument(
        "--local-public-root",
        type=Path,
        help="Check a local public tree against its manifest without network access",
    )
    parser.add_argument("--base-url", default="https://therealjameswilson.github.io/before-oss/")
    parser.add_argument("--evidence-bundle", action="append", default=[],
                        help="Repository-relative reviewed bundle at the selected commit; repeat to verify multiple cohorts in one pass")
    parser.add_argument("--source-page", action="append", default=[], type=int,
                        help="Verify every projected direct profile on a printed source page; repeat for multiple pages")
    args = parser.parse_args()
    if args.local_public_root:
        if args.evidence_bundle or args.source_page:
            parser.error("--evidence-bundle and --source-page apply only to deployed --ref verification")
        report = verify_local_tree(args.local_public_root)
        report.update(public_root=str(args.local_public_root.resolve()))
        print(json.dumps(report, indent=2))
        return
    base = urlsplit(args.base_url)
    if base.scheme != "https" or not base.netloc or base.username or base.password or base.query or base.fragment:
        parser.error("Use a public HTTPS base URL without credentials, query or fragment")
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", args.ref + "^{commit}"], cwd=ROOT, text=True
    ).strip()

    def blob(path):
        return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)

    def fetch(path):
        return fetch_public(args.base_url, path)

    expected = blob("site/public/" + MANIFEST)
    report = verify_assets(expected, fetch)
    for route in CORE_ROUTES:
        if b"<main" not in fetch(route):
            raise ValueError(f"Core page is missing its main content: {route}")
    paginated_template = subprocess.run(
        ["git", "cat-file", "-e", f"{commit}:site/src/pages/sources/page/[page].astro"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    ).returncode == 0
    source_routes = ()
    if paginated_template:
        source_count = len(json.loads(blob("site/src/data/generated/sources.json")))
        source_routes = source_register_routes(source_count)
        for route in source_routes:
            if b"<main" not in fetch(route):
                raise ValueError(f"Source register page is missing its main content: {route}")
    people = set(bundle_person_ids(args.evidence_bundle, blob))
    if args.source_page:
        page_people, page_counts = indexed_page_profiles(expected, args.source_page, lambda path: blob("site/public/" + path))
        people.update(page_people)
        report["source_page_rows_verified"] = page_counts

    has_redirects = subprocess.run(
        ["git", "cat-file", "-e", f"{commit}:{REDIRECTS_BLOB}"],
        cwd=ROOT, capture_output=True, check=False,
    ).returncode == 0
    redirects = json.loads(blob(REDIRECTS_BLOB)) if has_redirects else {}
    if not isinstance(redirects, dict) or any(not isinstance(target, str) for target in redirects.values()):
        raise ValueError("Invalid committed legacy profile map")
    report.update(verify_profile_routes(people, redirects, base.path, fetch))
    report.update(commit=commit, core_routes_verified=len(CORE_ROUTES),
                  source_register_pages_verified=1 + len(source_routes),
                  base_url=args.base_url)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
