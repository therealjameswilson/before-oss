"""Review page 279 Army candidates, including concordant Lipton Reserve cards."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_ARCHIVE_SHA256, ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, _file_sha256,
)
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1189-p279-army-"
OUT = ROOT / "research/evidence-page279-army_batch-1189_2026-12-01.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-12-01_batch1189_page279_army.csv"
REVIEWER = "Before OSS: original page 279 names, military records, and privacy-preserving comparison"
CASES = {
    1: Case("Richard D Linsenmann",455,"130143","894",occupation="Metal-product fabrication, not elsewhere classified",image=174,
            extra="The combined historical group names no company, metal product or job title."),
    6: Case("Paige K Linton",455,"121242","736",layout=RESERVE,alignment="name_conflict"),
    9: Case("Lester H Linville",456,"231042","033",occupation="Trained nurse (Army civilian category)",image=171,
            extra="The occupational entry does not name an employer, title, facility or employment dates."),
    14: Case("Louis A Lipkin",456,"020343","992",alignment="surname_given_only",
             extra="The Army card omits A.; it names no school and the identity is not adopted."),
    16: Case("Richard E Lippincott",456,"110843","097",occupation="Manager or official, not elsewhere classified",image=171,
             extra="The residual occupation does not identify duties or a company."),
    23: Case("Harold A Lipton",456,"080742","022",layout=RESERVE,occupation="Lawyer or judge (combined category)",image=171,
             extra="Two Reserve cards agree on the initialized name, exact field, entry date and occupation. Differences in a grade column and outer record metadata do not resolve grade. Only one category is used; no legal appointment or employer is asserted."),
    24: Case("Tony Lisandrelli",456,"021242","597",occupation="Foreman in services or amusements (combined category)",image=175,
             extra="The code does not specify a theatre, amusement business or work assignment."),
    26: Case("Joseph J Liseno",456,"221042","661",alignment="name_conflict"),
    30: Case("Arne N Listeid",456,"070842","387",occupation="Fishing or oyster-harvesting worker (combined category)",image=172,
             extra="No employer, vessel, body of water or exact type of work is recorded."),
    31: Case("Charles R Lister",456,"271041","649",occupation="Printing and publishing work, not elsewhere classified",image=173,
             extra="One of eight literal names agrees on R., and the exact field matches. No specific paper, printer or client is named."),
    32: Case("John F Lister",456,"180341","134",alignment="name_conflict",
             extra="Both the given name and surname differ substantively; the other person's career is not transferred."),
    34: Case("Marcizus J Litivinos",457,"081041","849",shared_field=True,alignment="name_conflict",
             extra="The printed protected field is shared across separately preserved variants. The source does not establish a particular spelling or person's work."),
    35: Case("Sidney Litman",457,"090443","170",occupation="Sales clerk",image=171,
             extra="The check found one literal name, but neither a retailer nor a type of product is named."),
    38: Case("Earl G Little",457,"010842","836"),
    42: Case("Robert T Little",457,"060843","125"),
    44: Case("Stuart W Little",457,"190343","002",occupation="Actor (Army civilian category)",image=170,
             extra="The occupational grouping is Actors and actresses. It does not identify a production or employer."),
    45: Case("William A Little",457,"180843","992",layout=RESERVE),
}
HOLDS = {
    6: ("LINTON PAGE K",(0,0),
        "The card spells the given name Page, whereas this original prints Paige. Separate Page and Paige originals already exist in Box 455. The exact field is a plausible spelling lead, not sufficient to choose a person or an occupation.",
        "Compare all three signed dossiers and chronology; do not transfer the driving category or merge the entries."),
    26: ("ISENO JOSEPH J",(0,0),
         "The initialized Army name agrees except that the surname begins Iseno instead of Liseno. The protected field supports a possible transcription or spelling variation, not verified identity or work.",
         "Read the signed initial letter and verify a separate dated unit or workplace before using the code."),
    38: ("LITTLE EARL G",(24,1),
         "One of twenty-four literal Army names agrees on G. The exact field is one strong marker, but the namesake group is not independently narrowed by a wartime locality or unit.",
         "Verify complete G., first unit and a separate dated workplace or locality before adopting the code."),
    42: ("LITTLE ROBERT T",(185,7),
         "Seven of 185 literal Army names agree on T. One exact field is not sufficient to choose an early occupation for this common name without a second independent marker.",
         "Compare full T., initial posting and locality with an independently dated record."),
    45: ("LITTLE WILLIAM A TRD",(195,23),
         "Twenty-three of 195 literal Army names agree on A. The card has additional trailing information not in the index. No student status or suffix is accepted without corroboration.",
         "Verify complete signed A., any documented suffix and the person's first school or posting."),
}


def paired_lipton(archive,item):
    hits = sorted(item["matches"],key=lambda hit: hit["record_ordinal"])
    if item["shared_identifier"] or len(hits)!=2 or len({hit["record_ordinal"] for hit in hits})!=2 or not all(
        (hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"],
         hit["private_card_context"]["layout"]) == ("name_agrees","080742","022",RESERVE) for hit in hits
    ):
        raise ValueError("Re-review the two compatible Lipton cards before recording one category.")
    with archive.open("rb") as handle:
        if _file_sha256(handle)!=ARMY_BULK_ARCHIVE_SHA256:
            raise ValueError("Use the exact pinned Army ZIP.")
        handle.seek(0)
        with ZipFile(handle) as zipped, zipped.open(ARMY_BULK_MEMBER) as f:
            cards = []
            for hit in hits:
                f.seek((hit["record_ordinal"]-1)*ARMY_RECORD_LENGTH)
                cards.append(f.read(ARMY_RECORD_LENGTH))
    a,b = cards
    if any(len(card)!=ARMY_RECORD_LENGTH for card in cards) or [
        i for i,(x,y) in enumerate(zip(a,b,strict=True),1) if x!=y
    ] != [49,84,88]:
        raise ValueError("The two cards no longer agree on the protected field, name, Army date and code.")
    return hits


def build(db,comparison,census,archive,started,completed):
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==279}
    item = rows[23]
    hits = paired_lipton(archive,item)
    one = dict(comparison,rows=[dict(r,matches=[hits[0]]) if r is item else r for r in comparison["rows"]])
    b,decisions = build_exact_page(db,comparison=one,census=census,page=279,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    index_claim, = [c for c in b["claims"] if c["person_id"]==item["person_id"]]
    branch = [s for s in index_claim["sources"] if s["source_key"]==P+"army"]
    branch[0]["locator_override"] = "Two concordant Army Reserve occupation entries, July 8, 1942; separate records"
    second, = db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(item["person_id"],item["source_record_id"],hits[1]["record_ordinal"])).fetchone()
    decisions.append((second,"accepted",
        "Second compatible Reserve card supports the same person, date and occupational category; no second review or claim is counted. The grade and outer record fields differ."))

    for row,(literal,count,reason,action) in HOLDS.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0))!=count:
            raise ValueError(f"Recheck the literal-name scope at 279/{row}.")
        r=rows[row]
        hit,=r["matches"]
        cid,nm=db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(r["person_id"],r["source_record_id"],hit["record_ordinal"])).fetchone()
        if nm!=literal:
            raise ValueError(f"Recheck the literal card at 279/{row}.")
        u,=[u for u in b["person_updates"] if u["person_id"]==r["person_id"]]
        a,=[a for a in b["research_attempts"] if a["person_id"]==r["person_id"]]
        action=f"Box {CASES[row].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions=[(c,"plausible",reason) if c==cid else (c,d,s) for c,d,s in decisions]
    return b,decisions


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census","archive"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  args.archive,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in d)
