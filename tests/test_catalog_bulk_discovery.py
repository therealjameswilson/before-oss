import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scripts.discover_oss_catalog_bulk import (Filing, PREFIX, catalog_name, discover, inventory,
                                               isolated_strong_candidates, read_candidates, review_sample)


ETAG = "a"*32


def inventory_xml(rows, truncated="false"):
    items = "".join(f'<Contents><Key>{k}</Key><Size>{size}</Size><ETag>"{ETAG}"</ETag></Contents>' for k,size in rows)
    return (f'<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
            f'<Name>nara-national-archives-catalog</Name><Prefix>{PREFIX}</Prefix>'
            f'<KeyCount>{len(rows)}</KeyCount><IsTruncated>{truncated}</IsTruncated>'
            f'{items}</ListBucketResult>').encode()


def document(naid, title, box="849", obj=False, series=1593270):
    return {"record":{"naId":naid,"levelOfDescription":"fileUnit","title":title,
                      "ancestors":[{"naId":series,"levelOfDescription":"series","distance":1}],
                      "physicalOccurrences":[{"mediaOccurrences":[{"containerId":box}]}],
                      "digitalObjects":[{"objectUrl":"not exported"}] if obj else []}}


def payload(*docs):
    return "\n".join(json.dumps(doc) for doc in docs).encode()


class BulkDiscoveryTests(unittest.TestCase):
    def test_only_complete_audited_official_inventory_accepted(self):
        good = inventory_xml([(PREFIX+"rg_226-1.jsonl",199)])
        self.assertEqual(len(inventory(good)),1)
        with self.assertRaises(ValueError):
            inventory(inventory_xml([(PREFIX+"rg_226-1.jsonl",199)],truncated="true"))
        with self.assertRaises(ValueError):
            inventory(inventory_xml([(PREFIX+"../other.jsonl",199)]))
        with self.assertRaises(ValueError):
            inventory(good,max_bytes=100)

    def test_title_keeps_suffix_but_discards_rank_and_serial_from_name(self):
        self.assertEqual(catalog_name("Fóo, Bar S., Jr., 1st Lt - [Serial Number] O-901742"),
                         ("FOO BAR S JR","O901742"))

    def test_separates_box_conflicts_and_never_exports_serial_or_raw_title(self):
        index = {"FOO BAR S":[Filing("a","b",849,"90817263")]}
        stats, candidates = read_candidates(payload(
            document(17,"Foo, Bar S., Sgt - [Serial Number] 90817263", obj=True),
            document(18,"Foo, Bar S., - [Serial Number] 90817263",box="850"),
            document(19,"Foo, Bar S., - [Serial Number] 90817264"),
            document(20,"Foo, Bar S.,",series=1234567),
            document(21,"Foo, Bar S."),
        ),index)
        self.assertEqual(stats["personnel_file_descriptions"],4)
        self.assertEqual(stats["same_name_same_box_serial_disagreements"],1)
        self.assertEqual([(v["naid"],v["basis"]) for v in candidates],
                         [(17,"name_serial_box"),(18,"name_serial_box_disagreement"),(21,"name_box")])
        self.assertTrue(candidates[0]["has_listed_digital_objects"])
        self.assertFalse(candidates[1]["has_listed_digital_objects"])
        data = json.dumps(candidates)
        self.assertNotIn("90817263",data)
        self.assertNotIn("not exported",data)
        self.assertNotIn("Foo",data)

    def test_bounded_replay_reads_checkpoint_without_fetching(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root/"fixture.sqlite"
            with sqlite3.connect(db) as c:
                c.executescript("""
                    create table source_records (source_record_id, box_number, serial_number_normalized,
                                                 last_name,first_name,middle_name_or_initial,suffix);
                    create table person_source_links (source_record_id,person_id);
                    insert into source_records values ('a',849,'90817263','Foo','Bar','S','');
                    insert into person_source_links values ('a','b');
                """)
            data = payload(document(17,"Foo, Bar S., - [Serial Number] 90817263"))
            listed = root/"inventory.xml"
            listed.write_bytes(inventory_xml([(PREFIX+"rg_226-1.jsonl",len(data))]))
            expected = discover(db,listed,root/"result",fetch_object=lambda _:data,workers=1)
            self.assertEqual(expected["one_to_one_name_serial_box_candidates"],1)
            self.assertEqual(discover(db,listed,root/"result",fetch_object=lambda _:self.fail("resume fetched"),workers=1),expected)

    def test_two_way_uniqueness_excludes_peers_hidden_by_multi_hit_row(self):
        entries = [dict(source_record_id=row,naid=naid,basis="name_serial_box")
                   for row,naid in (("a",1),("a",2),("b",2),("c",3))]
        self.assertEqual(isolated_strong_candidates(entries),[entries[-1]])

    def test_sample_is_repeatable_stratified_and_prioritizes_digital_flags(self):
        types = ("name_serial_box","name_box","name_serial_box_disagreement","name_only")
        entries = [dict(source_record_id=f"{s}-{n}",naid=100*s+n+1,basis=basis,
                        has_listed_digital_objects=n==0)
                   for s,basis in enumerate(types) for n in range(30)]
        sample = review_sample(entries)
        self.assertEqual(len(sample),75)
        self.assertEqual(sample,review_sample(entries[::-1]))
        self.assertEqual(sum(v["has_listed_digital_objects"] for v in sample),4)
        self.assertTrue(all(v["review_status"]=="pending" for v in sample))
