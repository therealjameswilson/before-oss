from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from oss_research.sources import army_name_leads as names
from tests.test_army_bulk import _record


class ArmyNameLeadTests(unittest.TestCase):
    def test_saturation_is_not_a_miss_or_a_truncated_pool(self):
        common = _record("12345678", "SMITH JOHN B")
        distinct = _record("87654321", "SMITH JOAN R")
        probes = {
            "common": names.NameProbe(("SMITH", "JOHN", "B")),
            "distinct": names.NameProbe(("SMITH", "JOAN", "R")),
            "absent": names.NameProbe(("SMITH", "JOSEPH")),
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "archive.zip"
            for occurrences in (40, 41, 42):
                with self.subTest(occurrences=occurrences):
                    payload = common * occurrences + distinct
                    with ZipFile(path, "w") as archive:
                        archive.writestr(names.ARMY_BULK_MEMBER, payload)
                    with patch.object(names, "ARMY_BULK_RECORDS", occurrences+1), patch.object(
                        names, "ARMY_BULK_SHA256", hashlib.sha256(payload).hexdigest()
                    ):
                        result = names.scan_name_leads_bounded(path, probes)
                        self.assertEqual(result["absent"], names.NameProbeResult((), False))
                        self.assertEqual(len(result["distinct"].leads), 1)
                        if occurrences <= 40:
                            self.assertEqual(len(result["common"].leads), 40)
                            self.assertFalse(result["common"].saturated)
                            self.assertEqual(names.scan_name_leads(path, probes)["common"], list(result["common"].leads))
                        else:
                            self.assertEqual(result["common"], names.NameProbeResult((), True))
                            with self.assertRaisesRegex(ValueError, "too many leads"):
                                names.scan_name_leads(path, probes)

    def test_saturated_probe_does_not_disable_payload_verification(self):
        payload = _record("12345678", "SMITH JOHN B") * 41
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "archive.zip"
            with ZipFile(path, "w") as archive:
                archive.writestr(names.ARMY_BULK_MEMBER, payload)
            with patch.object(names, "ARMY_BULK_RECORDS", 41), patch.object(names, "ARMY_BULK_SHA256", "0"*64):
                with self.assertRaisesRegex(ValueError, "provenance failed"):
                    names.scan_name_leads_bounded(path, {"name": names.NameProbe(("SMITH", "JOHN", "B"))})
