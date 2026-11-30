"""Review each page 252 Army field hit not already decided in the opening batch."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1162-p252-army-"
OUT = ROOT / "research/evidence-page252-army_batch-1162_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1162_page252_army.csv"
REVIEWER = "Before OSS evidence review: page 252 dated Army records and prior unit"
NORSO = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=127"
DPL = "https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf#page=491"
HISTORY = "https://armyhistory.org/99th-infantry-battalion-separate/"
RESERVE, ORDINARY = "enlisted_reserve_corps", "enlistment"
ARCHIVE, IDENTITY = "requires_archival_review", "needs_identity_review"

# Names, historical date and category fields, codebook image, card layout,
# count agreeing on the printed initial and total in the Army name census.
ROLES = {
    4: ("Augustus C Kitchen","131142","770",174,"Fireman, other than process fireman",ORDINARY,1,1),
    8: ("Lee E Kizer","151242","720",174,"Petroleum production work",ORDINARY,1,4),
    9: ("Edward E Kjelness","240341","947",174,"Longshoreman or stevedore",ORDINARY,1,1),
    11: ("Carl Klaproth","150642","128",171,"Mail carrier",ORDINARY,0,1),
    12: ("Walter L Klas","161142","992",304,"Student",RESERVE,1,2),
    15: ("Joseph Klatzko","120243","794",175,"Machinist’s apprentice",ORDINARY,0,1),
    19: ("Paul A Klayder","150642","444",173,"Compositor or typesetter",ORDINARY,1,1),
    28: ("Arthur W Klein","290442","022",171,"Lawyer or judge",RESERVE,6,60),
    45: ("Ary M Kline","120643","703",174,"Aircraft-building work, not elsewhere classified",ORDINARY,1,1),
}
# Documentary review can confirm an identity without proving any prior occupation.
POSTWAR = {
    21: ("Stanley F Kleczkowski","061245","590",2,3),
    37: ("Maurice J Kliebert","140346","480",1,1),
}
CONFLICTS = {
    16: ("Otto Klauber","140543","105",0,0),
    17: ("Abraham J Klausner","070343","627",0,0),
    31: ("Jefferson Klein","271042","781",0,0),
    43: ("Ziggy/ie Klimazewski","260446","345",0,0),
}
PADDED = 3


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pinned or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pinned, 252):
        raise ValueError("Use the pinned page 252 comparisons.")
    items = {v["row"]: v for v in comparison["rows"] if v["page"] == 252}
    cases = ROLES.keys() | POSTWAR.keys() | CONFLICTS.keys() | {PADDED}
    if (set(census["counts_by_printed_row"]) != {str(r) for r in range(1,47)} or
            {r for r, item in items.items() if item["matches"]} != cases | {38}):
        raise ValueError("Unaccounted Army field result.")
    index, army, tech, codes = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=252",
             archival_identifier="RG 226, Entry A1-224, Boxes 409–411",
             locator="Printed p. 252; source-row spelling, category and box checked"),
        dict(army, key=P+"army", locator="Dated Army entry fields and separate name comparisons"),
        dict(tech, key=P+"tech", locator="PDF images 44–46; distinguish reserve entry from enlistment"),
        dict(codes, key=P+"codes", locator="PDF images 171, 173–175, and 304; historical occupation categories"),
        dict(source(P+"norso", NORSO, "Wartime OSS records: personnel roster",
                    "Office of Strategic Services", "National Archives and Records Administration", None,
                    "PDF image 127: Edward E. Kjelness, staff sergeant", A),
             archival_identifier="104-10165-10120"),
        source(P+"dpl", DPL, "Members of the 10th Mountain Division",
               None, "Denver Public Library, Western History and Genealogy", None,
               "PDF image 491: listed in Company C, 99th Infantry Battalion", B),
        source(P+"history", HISTORY, "99th Infantry Battalion (Separate)", None,
               "Army Historical Foundation", None,
               "Text on battalion activation and group transfers to the OSS; no individual transfer date", B),
        source(P+"ccar", "https://collections.americanjewisharchives.org/ms/ms4787/ms4787.019.007.0419.pdf#page=6",
               "Central Conference of American Rabbis: lists of new addresses of rabbis",
               "Central Conference of American Rabbis", "American Jewish Archives", "1945",
               "MS-4787, reel 19, box 7, folder 419, image 6; same-name chaplain, no connection to the index field", B),
        source(P+"chaplain", "https://encyclopedia.ushmm.org/content/en/oral-history/abraham-klausner-1",
               "Abraham Klausner describes encountering survivors of the Dachau camp",
               "Abraham Klausner", "United States Holocaust Memorial Museum", None,
               "Oral history and caption: Army chaplain, no stated OSS assignment", B),
    ]
    organs = [dict(supplied_organization(
        db, "unit", "a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff", "United States Army, 99th Infantry Battalion (Separate)"
    ), key=P+"unit")]
    affiliations, claims, updates, attempts, decisions = [], [], [], [], []
    for r in sorted(cases):
        role_data = ROLES.get(r)
        if role_data:
            expected, raw, code, image, role, layout, agree, total = role_data
        else:
            expected, raw, code, agree, total = (POSTWAR | CONFLICTS | {
                PADDED: ("Albert T Kitchen","201145","341",1,7)
            })[r]
            layout = ORDINARY
        src,pid,name,box,status,prior = db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,
                   p.research_attempt_number FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.source_page=252 AND s.source_row_number=?
        """,(r,)).fetchone()
        item = items[r]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(r)]
        if (src,pid,name,box,status,prior,counts.get("middle_agrees",0),sum(counts.values())) != (
            item["source_record_id"],item["person_id"],expected,409 if r<21 else 410 if r<42 else 411,
            "not_started",0,agree,total
        ) or (item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
              hit["civilian_occupation_code"],hit["private_card_context"]["layout"]) != (
            "seven_digit_zero_padded_lead" if r==PADDED else "exact_eight_digit", False,
            "name_conflict" if r in CONFLICTS else "name_agrees",raw,code,layout
        ):
            raise ValueError(f"Recheck row, card and name census at {r}.")
        candidate = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,src,hit["record_ordinal"])).fetchone()
        if (candidate is None) != (r==PADDED):
            raise ValueError(f"Unexpected durable candidate state at {r}.")
        day = historical_entry_date(raw)
        keys = ["index","army","tech"]
        if r==PADDED:
            certainty, status = "ambiguous", IDENTITY
            match = ("Only a bounded zero-padding test produces this Army lead. Its name agrees but it is "
                     "not an exact printed field match; the November 1945 card also postdates OSS dissolution.")
            direction = ("Verify the original field label, full middle name, and whether the earlier Army career "
                         "or enlistment chronology exists in the personnel file.")
            adjudication = "rejected"
        elif r in CONFLICTS:
            certainty, status = "conflicting", IDENTITY
            match = ("The nonshared protected field points to an Army entry whose name disagrees. "
                     "Its occupation and dates are not attributed to the indexed person.")
            direction = "Recheck the original signature and the meaning of the printed field; locate independent work or assignment evidence."
            if r==17:
                keys += ["ccar","chaplain"]
                match += (" An original 1945 rabbinical list and the USHMM interview document a same-name Army "
                          "chaplain but provide no bridge to this conflicting index field.")
                direction = ("Compare the original Box 409 personnel papers with the chaplain's commissioning "
                             "record before assigning the congregation or wartime posting.")
            adjudication = "rejected"
        else:
            certainty, status = ("confirmed" if r==9 else "high_confidence"), ARCHIVE
            match = "The agreeing name and exact nonshared protected field identify the dated Army card."
            adjudication = "accepted"
            if role_data:
                direction = "Find the signed civilian history, named workplace and first OSS appointment or transfer."
            else:
                if day <= "1945-10-01":
                    raise ValueError("Expected an entry after OSS dissolution.")
                match += f" The dated entry ({day}) postdates formal OSS dissolution."
                direction = "Locate an earlier Army card or the signed work history; the later Army entry does not establish a pre-OSS job."
        if candidate is not None:
            decisions.append((candidate[0],adjudication,match))
        if r==37:
            direction += " Compare the separate unnumbered Maurice J. Kleibert filing before any merge."
        if r==9:
            match += " A declassified wartime roster independently gives the same middle initial and staff-sergeant grade."
            direction = "Verify the 99th Battalion posting dates and individual first OSS orders and look for a named waterfront employer."
            # Having a prior-company roster and a later OSS roster does not prove this
            # individual was in the June 1943 draft, or that there was no intervening posting.
            k = P+"9-unit"
            text = "A Denver Public Library roster places Edward E. Kjelness in Company C, 99th Infantry Battalion."
            timing = ("The Army card is from March 1941, and the declassified roster places him in wartime OSS "
                      "service. The individual Company C dates and first OSS orders are not established.")
            affiliations.append(dict(key=k,person_id=pid,organization_key=P+"unit",
                organization_name_as_found="Company C, 99th Infantry Battalion",role_title="Company C soldier",
                relationship_type="military_assignment",date_precision="Wartime; individual Company C dates unknown",
                immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis="probable_immediate",
                identity_confidence=certainty,claim_confidence="medium",source_quality=B,
                publication_status="publish_qualified",research_notes=timing))
            claims.append(dict(key=k+"-claim",person_id=pid,affiliation_key=k,claim_type="other_pre_oss_affiliation",
                claim_text=text,evidence_paraphrase=text,identity_match_assessment=match,match_notes=match,
                temporal_assessment=timing,claim_confidence="medium",source_quality=B,
                publication_status="publish_qualified",sources=[
                    dict(source_key=P+"dpl"),dict(source_key=P+"norso",support_type="context_only"),
                    dict(source_key=P+"history",support_type="context_only")]))
        if role_data:
            status = "occupation_only_found"
            card = "Army Reserve entry" if layout==RESERVE else "Army entry"
            bounded = day < "1942-06-13"
            grade, publication = ("high", "published") if bounded else ("medium", "publish_qualified")
            timing = f"Category recorded at {card} on {day}. "
            timing += ("The card predates formal OSS establishment. " if bounded else
                       "The card follows formal OSS establishment, and the person's first OSS date is unknown. ")
            timing += {
                8: "The industry category does not give an employer, employer type, site, or tenure.",
                9: "The waterfront category gives no particular port, union or employer and no employment dates beyond this observation.",
                12: "No school, degree, or paid employment is recorded.",
                28: "The category does not distinguish law practice from judicial work or show a firm or court.",
            }.get(r,"No employer, job duration, or last civilian role is recorded.")
            if r==9:
                status = ARCHIVE
                keys += ["dpl","norso","history"]
            if r==12:
                direction = "Find the signed work history, the school or program, and the dates of reserve and OSS entry."
            keys += ["codes"]
            k = P+f"{r}-civilian"
            statement = f"The {card} dated {day} records the civilian category: {role.lower()}."
            affiliations.append(dict(key=k,person_id=pid,role_title=role,occupation=role,
                relationship_type="student" if code=="992" else "unknown",date_precision=f"Recorded {day}; duration unknown",
                immediate_pre_oss=False,last_civilian_pre_service=False,
                pre_oss_temporal_basis="documented_prewar" if bounded else "temporal_relation_uncertain",
                identity_confidence=certainty,claim_confidence=grade,source_quality=A,
                publication_status=publication,research_notes=timing))
            claims.append(dict(key=k+"-claim",person_id=pid,affiliation_key=k,claim_type="occupation",
                claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=match,match_notes=match,
                temporal_assessment=timing,claim_confidence=grade,source_quality=A,publication_status=publication,
                sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 252, row {r}, Box {box}"),
                         dict(source_key=P+"army",locator_override=f"Dated {card}, {day}"),
                         dict(source_key=P+"tech",support_type="context_only"),
                         dict(source_key=P+"codes",locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}")]))
        else:
            timing = "No evidence of a prior job is attributable from this Army hit."
        action = f"Box {box}: {direction}"
        updates.append(dict(person_id=pid,identity_status=certainty,identity_evidence=match,
            research_status=status,manual_review_required=True,archival_review_priority="high" if status==IDENTITY else "medium",
            next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 252/{r}, Box {box}: {name}; Army field, name census, entry date and contemporaneous work.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=match+" "+timing,rejection_reasons="No named civilian employer or individual transfer order is established.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(doc,access_date=DATE) for doc in docs],
                organizations=organs,affiliations=affiliations,claims=claims,person_updates=updates,
                research_attempts=attempts), decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                  args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
