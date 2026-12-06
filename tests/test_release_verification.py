import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

spec = importlib.util.spec_from_file_location("verify_deployed_release", Path(__file__).resolve().parents[1] / "scripts/verify_deployed_release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseVerificationTests(unittest.TestCase):
    def test_oil_company_landing_page_is_a_required_public_route(self):
        self.assertIn("oil-companies/", release.CORE_ROUTES)

    def setUp(self):
        self.body = b'{"people": 3}'
        self.record = {"path": "data/stats.json", "size_bytes": len(self.body),
                       "sha256": hashlib.sha256(self.body).hexdigest()}
        self.manifest = json.dumps({"files": [self.record]}).encode()

    def fetch(self, path):
        return self.manifest if path == release.MANIFEST else self.body

    def test_exact_projection(self):
        result = release.verify_assets(self.manifest, self.fetch)
        self.assertEqual(result["assets_verified"], 1)
        self.assertEqual(result["bytes_verified"], len(self.body))

    def test_stale_manifest_is_not_success(self):
        with self.assertRaisesRegex(ValueError, "Live manifest"):
            release.verify_assets(b'{"files": []}', self.fetch)

    def test_transient_fetch_honors_retry_after_and_returns_verified_bytes(self):
        failure = HTTPError("https://example.test/data/stats.json", 503, "busy", {"Retry-After": "3"}, None)
        response = MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.read.return_value = self.body
        with patch.object(release, "urlopen", side_effect=[failure, response]) as requests, patch.object(release, "sleep") as wait:
            self.assertEqual(release.fetch_public("https://example.test/", self.record["path"]), self.body)
        self.assertEqual(requests.call_count, 2)
        wait.assert_called_once_with(3.0)

    def test_missing_route_does_not_retry(self):
        failure = HTTPError("https://example.test/people/", 404, "missing", {}, None)
        with patch.object(release, "urlopen", side_effect=failure) as requests, patch.object(release, "sleep") as wait:
            with self.assertRaisesRegex(ValueError, "HTTP 404: people/"):
                release.fetch_public("https://example.test", "people/")
        self.assertEqual(requests.call_count, 1)
        wait.assert_not_called()

    def test_fetch_stops_after_bounded_retries(self):
        failure = HTTPError("https://example.test/people/", 503, "busy", {}, None)
        with patch.object(release, "urlopen", side_effect=failure) as requests, patch.object(release, "sleep") as wait:
            with self.assertRaisesRegex(ValueError, "HTTP 503: people/"):
                release.fetch_public("https://example.test", "people/")
        self.assertEqual(requests.call_count, 3)
        self.assertEqual([call.args[0] for call in wait.call_args_list], [1.0, 2.0])

    def test_fetch_does_not_shorten_a_long_retry_after(self):
        failure = HTTPError("https://example.test/people/", 429, "busy", {"Retry-After": "30"}, None)
        with patch.object(release, "urlopen", side_effect=failure) as requests, patch.object(release, "sleep") as wait:
            with self.assertRaisesRegex(ValueError, "longer retry delay"):
                release.fetch_public("https://example.test", "people/")
        self.assertEqual(requests.call_count, 1)
        wait.assert_not_called()

    def test_same_size_changed_content_fails(self):
        self.body = b'{"people": 4}'
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            release.verify_assets(self.manifest, self.fetch)

    def test_truncated_content_fails(self):
        self.body = b"x"
        with self.assertRaisesRegex(ValueError, "size mismatch"):
            release.verify_assets(self.manifest, self.fetch)

    def test_unsafe_paths_rejected(self):
        for path in ("../secret", "/absolute", "//other.example/file", "data/%2e%2e/../secret", "https://other.example/file", "data/x?token=x"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                release.validate_path(path)

    def test_duplicates_and_unbounded_concurrency_rejected(self):
        self.manifest = json.dumps({"files": [self.record, self.record]}).encode()
        with self.assertRaisesRegex(ValueError, "unique"):
            release.verify_assets(self.manifest, self.fetch)
        with self.assertRaisesRegex(ValueError, "concurrency"):
            release.verify_assets(self.manifest, self.fetch, workers=5)

    def test_local_tree_must_match_its_manifest(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            public_root = Path(temporary_directory)
            (public_root / "data").mkdir()
            (public_root / "downloads").mkdir()
            asset = public_root / self.record["path"]
            asset.write_bytes(self.body)
            (public_root / release.MANIFEST).write_bytes(self.manifest)

            report = release.verify_local_tree(public_root)
            self.assertEqual(report["assets_verified"], 1)

            asset.write_bytes(b"stale checkout")
            with self.assertRaisesRegex(ValueError, "Asset size mismatch"):
                release.verify_local_tree(public_root)

    def test_paginated_source_routes_cover_every_page_after_index(self):
        self.assertEqual(release.source_register_routes(0), ())
        self.assertEqual(release.source_register_routes(150), ())
        self.assertEqual(release.source_register_routes(151), ("sources/page/2/",))
        self.assertEqual(len(release.source_register_routes(3694)), 24)
        self.assertEqual(release.source_register_routes(3694)[-1], "sources/page/25/")
        with self.assertRaises(ValueError):
            release.source_register_routes(-1)

    def test_multiple_evidence_bundles_verify_every_unique_person(self):
        first = "00000000-0000-4000-8000-000000000001"
        second = "00000000-0000-4000-8000-000000000002"
        seen = []

        def blob(path):
            seen.append(path)
            ids = {"research/open.json": [first], "research/final.json": [second, first]}[path]
            return json.dumps({"person_updates": [{"person_id": pid} for pid in ids]}).encode()

        paths = ["research/open.json", "research/final.json", "research/open.json"]
        self.assertEqual(release.bundle_person_ids(paths, blob), (first, second))
        self.assertEqual(seen, paths[:2])

    def test_evidence_bundle_rejects_malformed_person_routes(self):
        for invalid in ("../downloads", "0" * 32, None):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "Noncanonical"):
                release.bundle_person_ids(["research/bundle.json"], lambda _: json.dumps({
                    "person_updates": [{"person_id": invalid}],
                }).encode())

    def test_former_id_is_verified_against_the_committed_destination(self):
        former = "00000000-0000-4000-8000-000000000001"
        canonical = "00000000-0000-4000-8000-000000000002"
        target = f"/before-oss/people/{canonical}/"
        pages = {
            f"people/{former}/": f'<meta http-equiv="refresh" content="0;url={target}"><a href="{target}">Redirect</a>'.encode(),
            f"people/{canonical}/": f"<main>{canonical}</main>".encode(),
        }
        result = release.verify_profile_routes({former}, {former: canonical}, "/before-oss/", pages.__getitem__)
        self.assertEqual(result, {"direct_profiles_verified": 1, "legacy_profile_redirects_verified": 1})
        pages[f"people/{former}/"] = f'<meta http-equiv="refresh" content="0;url=/other/"><a href="{target}">Redirect</a>'.encode()
        with self.assertRaisesRegex(ValueError, "committed target"):
            release.verify_profile_routes({former}, {former: canonical}, "/before-oss/", pages.__getitem__)

    def test_redirect_chain_is_rejected(self):
        first = "00000000-0000-4000-8000-000000000001"
        second = "00000000-0000-4000-8000-000000000002"
        third = "00000000-0000-4000-8000-000000000003"
        fetch = MagicMock()
        with self.assertRaisesRegex(ValueError, "directly to canonical"):
            release.verify_profile_routes({first}, {first: second, second: third}, "/before-oss/", fetch)
        fetch.assert_not_called()

    def test_source_pages_use_all_shards_and_count_rows_not_just_profiles(self):
        first = "00000000-0000-4000-8000-000000000001"
        second = "00000000-0000-4000-8000-000000000002"
        paths = ["data/people/a.json", "data/people/b.json", "data/people/b.json.gz", "data/stats.json"]
        manifest = json.dumps({"files": [{"path": path} for path in paths]}).encode()
        shards = {
            paths[0]: [{"person_id": first, "source_records": [
                {"source_record_id": "row-a", "pdf_page": 1}, {"source_record_id": "row-b", "pdf_page": 2}
            ]}],
            paths[1]: [{"person_id": second, "source_records": [{"source_record_id": "row-c", "pdf_page": 2}]}],
        }
        loader = lambda path: json.dumps(shards[path]).encode()
        self.assertEqual(release.indexed_page_profiles(manifest, [2, 2], loader), ({first, second}, {2: 2}))
        self.assertEqual(release.indexed_page_profiles(manifest, [1, 2], loader), ({first, second}, {1: 1, 2: 2}))
        with self.assertRaisesRegex(ValueError, "no projected rows"):
            release.indexed_page_profiles(manifest, [3], loader)
        shards[paths[1]][0]["source_records"][0]["source_record_id"] = "row-b"
        with self.assertRaisesRegex(ValueError, "more than once"):
            release.indexed_page_profiles(manifest, [2], loader)
