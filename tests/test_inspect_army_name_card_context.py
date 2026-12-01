import unittest

from scripts.inspect_army_name_card_context import inspect_context, inspect_group_contexts


def record(name: bytes, reserve: bool = False):
    row=bytearray(b" "*89+b"\r\n")
    row[:8]=b"12345678"
    row[8:8+len(name)]=name
    row[41:47]=b"260641"
    row[47:50]=b"PVT"
    shift=int(reserve)
    row[65+shift:67+shift]=b"17"
    row[69+shift:72+shift]=b"068"
    if reserve:
        row[79:80]=b"3"
    return bytes(row)


class BoundedArmyNameContextTest(unittest.TestCase):
    def test_full_tokens_and_no_serial(self):
        records=[record(b"ERDWURM   GRAHAM"), record(b"ERDWURM   GRAHAMS"), record(b"ERDWURMER GRAHAM")]
        result=inspect_context(records,"Erdwurm","Graham",1)
        self.assertEqual(result["army_records_audited"],3)
        self.assertEqual(result["matches"],[dict(name="ERDWURM GRAHAM",entry_date_code="260641",
            grade="PVT",occupation_code="068",layout="enlistment",birth="17",has_eight_digit_field=True)])
        self.assertNotIn("12345678",str(result))

    def test_reserve_layout_and_bound(self):
        source=record(b"ERDWURM GRAHAM",reserve=True)
        self.assertEqual(inspect_context([source],"Erdwurm","Graham",1)["matches"][0]["layout"],"enlisted_reserve_corps")
        with self.assertRaisesRegex(ValueError,"Too many"):
            inspect_context([source,source],"Erdwurm","Graham",1)

    def test_bad_fixed_width_rejected(self):
        with self.assertRaisesRegex(ValueError,"Malformed"):
            inspect_context([b"bad"],"Erdwurm","Graham",1)

    def test_residence_codes_are_explicit_and_never_expose_serial(self):
        row=bytearray(record(b"FENNER RONSLOW P"))
        row[32:37]=b"22013"
        args=([bytes(row)],"Fenner","Ronslow",1)
        self.assertNotIn("residence_codes",inspect_context(*args)["matches"][0])
        match=inspect_context(*args,residence_codes=True)["matches"][0]
        self.assertEqual(match["residence_codes"],["22","013"])
        self.assertNotIn("12345678",str(match))

    def test_grouped_prefix_retains_both_printed_rows(self):
        rows={35:("Ettinger","Robert"),36:("Ettinger","Robert"),37:("Estes","James")}
        records=iter([record(b"ETTINGER ROBERT N"),record(b"ETTINGER ROBERTSON"),
                      record(b"ESTES JAMES H JR")])
        result=inspect_group_contexts(records,rows,1)
        matches=result["matches_by_printed_row"]
        self.assertEqual(result["army_records_audited"],3)
        self.assertEqual(matches[35],matches[36])
        self.assertIsNot(matches[35],matches[36])
        self.assertEqual([m["name"] for m in matches[35]],["ETTINGER ROBERT N"])
        self.assertEqual([m["name"] for m in matches[37]],["ESTES JAMES H JR"])
        self.assertNotIn("12345678",str(result))

    def test_grouped_bound_per_printed_row(self):
        names={3:("A","B"),4:("Ettinger","Robert")}
        record_b=record(b"ETTINGER ROBERT N")
        with self.assertRaisesRegex(ValueError,"printed row 4"):
            inspect_group_contexts([record(b"A B"),record_b,record_b],names,1)
