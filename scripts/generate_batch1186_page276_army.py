"""Review exact Army candidates and verify Liarakos's separate literal-name card."""
import argparse
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, _card_context,
)
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C

P = "b1186-p276-army-"
OUT = ROOT / "research/evidence-page276-army_batch-1186_2026-12-01.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-12-01_batch1186_page276_army.csv"
REVIEWER = "Before OSS: page 276 exact fields, common-name holds, and Liarakos cross-check"
CASES = {
    2: Case("Edgar S Lewis",450,"211243","992"),
    9: Case("James P Lewis",450,"040542","819"),
    15: Case("Laurence R Lewis",450,"050842","044",occupation="Commercial artist",image=171,
             extra="The Army code does not identify a client, employer or payroll relationship."),
    21: Case("Pete H Lewis",451,"021242","789",occupation="Miscellaneous occupations, not elsewhere classified",image=175,
             extra="This residual code is not a particular trade; do not assign a specific job or employer."),
    23: Case("Raymond J Lewis",451,"180144","992"),
    37: Case("Charles J Liangos",451,"180242","893",occupation="Metal-product fabrication, not elsewhere classified",image=174,
             extra="The combined 8-93 and 8-94 codebook group does not establish an exact specialty or a manufacturer. The separate Charles J. Liarakos filing has a different name."),
    38: Case("Charles J Liarakos",451,"021042","861",alignment="name_conflict"),
    41: Case("Carlo O Liberatore",452,"230846","321",alignment="middle_disagreement",
             extra="The candidate is dated August 1946, after OSS’s dissolution, so even a future match would not date pre-OSS work."),
    44: Case("Robert I Librecht",452,"100443","513",occupation="Manufacture of miscellaneous products",image=174,
             extra="The card does not name the type of product, factory, or company."),
}
HOLDS = {
    2: ((32,1),
        "One of 32 literal Army names agrees on S. The exact nonshared field is meaningful, but two separate Edgar S. Lewis dossiers are printed in Box 450. Neither signed service file was inspected. Do not assign student status or merge the two dossiers on the basis of the card alone.",
        "Compare the signed identification, initial Army unit and earlier occupation in both Edgar S. Lewis files."),
    9: ((867,23),
        "Twenty-three of 867 literal Army names agree on P. The exact field offers one independent marker beyond the name; no signed duty or first locality verifies this common-name identity. Neither the card date nor textile-work category is adopted.",
        "Verify the full P., original field and first station with a separately dated source."),
    23: ((170,18),
         "Eighteen of 170 literal Army names agree on J. The exact protected field is one corroborating marker, but a separate signed identity or earlier school has not been matched. This card is not used for either Raymond Lewis filing.",
         "Check the full J., original field, dated first duty and any earlier school paperwork; keep the uninitialized captain separate."),
}


def verified_lia_card(db, archive):
    """Full pinned scan; identifiers and raw rows stay in process memory."""
    field, = db.execute(
        "SELECT serial_number_normalized FROM source_records WHERE source_page=276 AND source_row_number=38"
    ).fetchone()
    name = re.compile(rb"LIARAKOS[^A-Z0-9]+CHARLES[^A-Z0-9]+J")
    digest, candidates = hashlib.sha256(), []
    with ZipFile(archive) as zipped, zipped.open(ARMY_BULK_MEMBER) as records:
        for ordinal, row in enumerate(records, 1):
            if len(row) != ARMY_RECORD_LENGTH or not row.endswith(b"\r\n"):
                raise ValueError("Invalid pinned card length.")
            digest.update(row)
            if name.fullmatch(row[8:32].strip()):
                candidates.append((row[:8] == field.encode("ascii"), row[41:47], _card_context(row)))
    if (digest.hexdigest(), ordinal) != (ARMY_BULK_SHA256, ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned NARA Army release.")
    if candidates != [(False,b"021042",("enlistment","23","21","517"))]:
        raise ValueError("Re-review the independent Liarakos literal name and earlier category.")


def build(db, comparison, census, archive, started, completed):
    bundle, decisions = build_exact_page(
        db, comparison=comparison, census=census, page=276, prefix=P, cases=CASES, reviewer=REVIEWER,
        access_date="2026-12-01", started=started, completed=completed,
    )
    group = db.execute("""
        SELECT s.source_row_number,l.person_id,p.possible_duplicate_group
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=276 AND s.source_row_number IN (2,3)
        ORDER BY s.source_row_number
    """).fetchall()
    if len({r[1] for r in group}) != 2 or {r[2] for r in group} != {"p276-edgar-s-lewis-b620"}:
        raise ValueError("Recheck the two Edgar source rows.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 276}
    for row,(count,reason,action) in HOLDS.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0)) != count:
            raise ValueError(f"Recheck same-name population 276/{row}.")
        item = rows[row]
        hit, = item["matches"]
        cid, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        update, = [u for u in bundle["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == item["person_id"]]
        action = f"Box {CASES[row].box}: {action}"
        update.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                      archival_review_priority="high",next_action=action)
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(key,"plausible",reason) if key == cid else (key,status,msg) for key,status,msg in decisions]

    verified_lia_card(db, archive)
    obituary = "https://www.legacy.com/us/obituaries/buffalonews/name/charles-liarakos-obituary?id=6486947"
    roster = "https://ossog.info/personnel.html"
    bundle["sources"].extend([
        dict(source(P+"buffalo",obituary,"Charles J. Liarakos obituary",None,"The Buffalo News (Legacy copy)","2014-10-17",
                    "Opening paragraphs; name, 1921 birth year, Maine upbringing and OSS service",C),access_date="2026-12-01"),
        dict(source(P+"og",roster,"Office of Strategic Services Operational Groups: Personnel",None,
                    "OSS Operational Groups historical roster",None,"Entries for C. J. Liarakos and T/5 Charles Liarakos",
                    "D_correlative_or_secondary"),access_date="2026-12-01"),
    ])
    pid = rows[38]["person_id"]
    u, = [u for u in bundle["person_updates"] if u["person_id"] == pid]
    a, = [a for a in bundle["research_attempts"] if a["person_id"] == pid]
    identity = ("The exact field retrieves another person and is rejected. A separate unique literal Charles J. Liarakos "
                "entry agrees with the initialized printed name and the birth year in the Buffalo News account, which "
                "identifies this man’s Maine upbringing and OSS service. The Operational Groups listing separately "
                "corroborates the unusual name and service. The correct signed field is not established.")
    follow = ("Box 451: reconcile the printed field with signed orders. The alternative record is a separate, "
              "qualified lead for earlier work; do not replace the original or read a later insurance position backward.")
    u.update(identity_evidence=identity,next_action=follow)
    a.update(query_text="Printed p. 276/38: exact field conflict, separate literal-name Army scan, and Buffalo News and Operational Groups corroboration.",
             research_notes=identity+" Reviewed context: "+obituary+"; "+roster+".",
             sources_reviewed=6,next_action=follow)
    timing = ("The card dates to October 2, 1942. It names no employer, does not establish the length of work, "
              "and does not date the first OSS appointment. The exact field conflict remains public.")
    key = P+"38-literal-category"
    role = "Skilled pattern or model maker, except paper"
    statement = "A separate name-matched Army card dated October 1942 records the category of skilled pattern or model maker, except paper."
    bundle["affiliations"].append(dict(
        key=key,person_id=pid,role_title=role,occupation=role,relationship_type="unknown",
        date_precision="Recorded 1942-10-02; actual work duration unknown",pre_oss_temporal_basis="temporal_relation_uncertain",
        identity_confidence="probable",claim_confidence="medium",source_quality=A,publication_status="publish_qualified",
        research_notes=timing))
    bundle["claims"].append(dict(
        key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",claim_text=statement,
        evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
        source_quality=A,claim_confidence="medium",publication_status="publish_qualified",sources=[
            dict(source_key=P+"army",locator_override="Separate literal-name Army entry, October 2, 1942"),
            dict(source_key=P+"codes",locator_override="PDF images 173–174; skilled-level key and occupation 5-17"),
            *[dict(source_key=P+k,support_type="context_only") for k in ("index","tech","buffalo","og")],
        ]))
    return bundle,decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census","archive"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                            args.archive,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,REVIEWER,b["bundle_version"]) for cid,state,note in decisions)
