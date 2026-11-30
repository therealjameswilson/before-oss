"""Save individual p. 254 research limits and requests for a physical dossier."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1164-p254-close-"
OUT = ROOT / "research/evidence-page254-closeout_batch-1164_2026-11-30.json"
REVIEWER = "Before OSS source triage: printed page 254, remaining files and namesake handling"
I, R = "needs_identity_review", "requires_archival_review"
KOCH = "https://www.army.mil/article-amp/116038/third_army_g2_predicts_battle_of_the_bulge_9_december_1944"
# Printed name, agreeing initialized and total Army names, decision, bounded online family,
# distinction in evidence checked, and explicit request for each original dossier.
CASES = {
    1: ("Lucille B Knight",0,0,R,"Lucille B. Knight and Lucille Knight; directory and wartime office",
        "The index has no rank or protected field, the Army comparison has no literal name hit, and directory leads do not establish B. and an agency match.",
        "Get the full B., earlier working name, locality and signed employer statement."),
    2: ("Murlyne Knight",0,0,R,"Murlyne Knight, Marlyne as a search variant; 1940–44 employment",
        "The unusual printed given name is visually legible. Variant searches and the Army census did not yield a verified comparable occupation.",
        "Check signed spelling and any earlier surname; recover workplace and first appointment."),
    5: ("Silas B Knight",0,0,R,"Silas B. Knight; wartime files and period occupation",
        "No agreeing literal Army name or dated independent employer tied to an expanded B. Same-surname notices do not identify the file.",
        "Obtain locality, expanded B., role or dated public or military appointment."),
    6: ("William F Knight",16,285,I,"William F. Knight and uninitialized name; agency and Army cross-check, civilian history",
        "Of 285 Army name results, 16 agree on F. The index supplies no independent field or rank to establish which is applicable.",
        "Find full F., a confirming service field or first locality and at least one independent wartime record."),
    7: ("Matt Knippen",0,0,R,"Matt, Matthew Knippen; period Army and employment",
        "Modern Matthew Knippen results are not evidence for the wartime filer. Expanding Matt has no independent source support.",
        "Verify the signed given name and earlier location; seek dated job or first service."),
    8: ("John F Knock",0,0,R,"John F. Knock and John Knock; wartime and Library of Congress name searches",
        "No literal Army hit or contemporary account tying the initialized name to the OSS file; older names without that corroboration cannot establish his work.",
        "Identify full F., separately dated military or civilian record, and wartime office."),
    13: ("Anthony M Knouse",0,0,R,"Anthony M. Knouse, Anthony Knouse; wartime lieutenant and period press",
        "The index prints first lieutenant without a protected field. Historical press discovery did not provide a first-name, initial and rank link with earlier work.",
        "Verify first commission, branch and duty dates, then trace last civilian work."),
    15: ("Lucius J Knowles",0,0,R,"Lucius J. Knowles and Lucius Knowles; textiles and dated employment",
        "Industrial-history matches use the bare name or earlier generations. No dated evidence ties the index’s J. to the textile concern.",
        "Find complete J., working years and locality before testing any textile-company association."),
    16: ("Robert G Knowles",7,58,I,"Robert G. Knowles; wartime institutional references, Army name comparison",
        "Seven Army names among 58 agree on G. The index’s six-character field is not an eight-digit enlistment match.",
        "Check the original field type, find full G. and at least two independent identity markers before attaching a civilian role."),
    21: ("John R Knox",10,116,I,"John R. Knox, exact wartime name and Army name census",
        "Ten of 116 Army names agree on R.; the nine-character original was not coerced into a match. John J. Knox and Bernard M. Knox are not evidence for this profile.",
        "Check full R., original field type, branch and signed dated assignment or prior job."),
    24: ("Paul W Knur",0,0,R,"Paul W. Knur and Paul Knur; period directories, employer and wartime",
        "No literal Army result. Surname-only directories and modern ancestry results do not establish the indexed W. or employment.",
        "Find expanded W. and contemporaneous spelling, earlier workplace or military branch."),
    25: ("Joa Knute",0,0,R,"Joa Knute, J. Knute and inverted-order discovery; historical employment and Norwegian sources",
        "The image prints Joa, not an initial. Norwegian given-name and genealogical hits do not show this exact person; no nationality or reorder is assigned.",
        "Ask for signed name and jurisdiction, then the original organization and earlier official role."),
    26: ("Gerald R Knutson",1,3,I,"Gerald R. Knutson and Gerald Knutson; contemporary Army and civilian work",
        "One Army name agrees on R., but the protected field is nine characters and no independent tie or verified earlier job was located.",
        "Identify recorded field type, full R. and wartime service and earlier workplace."),
    29: ("Fred T Kobayashi",0,1,I,"Fred T. Kobayashi and Fred Kobayashi; Army census, veterans’ roster, period press",
        "The Army name census has one differently initialized result. The consulted Japanese American service leads do not tie the indexed T. to a particular Army account.",
        "Verify the original full T., name in Japanese if present, wartime duty and any civilian employment."),
    31: ("Paul Kobell",0,0,R,"Paul Kobell and transliteration variants; period press and agency names",
        "No Army match by literal names and no dated connection between surname-only discovery and this filing. An alternate spelling is not adopted.",
        "Check the complete signed name and any bilingual spelling, earlier location and civilian or government affiliation."),
    32: ("Ann F Kober",0,0,R,"Ann F. Kober, Ann Kober and Anne as a variant; directories and obituary",
        "Later Anne Kober obituary evidence does not show the indexed F., the first OSS assignment or 1940s employment for this woman.",
        "Find complete F., earlier surname if documented, office date and signed work history."),
    34: ("Mitchell E Kobialka",0,0,I,"Mitchell E. Kobialka and Mitchell Kobialka; exact Army comparison and period workplace",
        "The alphanumeric protected field is outside the Army numeric comparison, and there is no literal Army name hit. A possible employer honor-roll result could not be inspected; no claim is made from it.",
        "Check the original field and E., work locality and payroll or service entry; do not assign a manufacturer from names alone."),
    35: ("Stafine M Kobilsek",0,0,R,"Stafine M. Kobilsek and search variants Stefanie and Kobilšek; agency and wartime employment",
        "The image prints Stafine. The variant search finds no demonstrable identity and dated employer; no correction or nationality is assumed.",
        "Recover signed spelling and any accent/current-at-the-time surname, locality and office history."),
    36: ("Katherine L Kobler",0,0,R,"Katherine L. Kobler and uninitialized form; school and wartime directory discovery",
        "Directory and genealogy leads give no two corroborating identifiers, and spelling or different middle letters do not identify her earlier employment.",
        "Get full L., archival name variants, dating and proof of previous civilian job or enrollment."),
    38: ("Kenneth C Koch",0,21,I,"Kenneth C. Koch and Kenneth Koch; agency and Army versions",
        "Twenty-one literal Army surname-and-given-name results have a different middle initial. The index gives no independent field. The poet’s bare name is not a corroborated match.",
        "Verify C., first wartime office and age cohort before searching his signed pre-OSS record."),
    40: ("Oscar W Koch",0,5,I,"Oscar W. and Oscar William Koch; official Army history and published career",
        "The official Army history identifies a Third Army staff officer in 1944 but not a transfer to OSS or the specific five-character index field. Other exact first/last names in the Army census have different or absent middle data.",
        "Check the protected field’s type, original appointment and signature against the officer’s register before assigning the Army career."),
    43: ("Eugene Kocherga",0,1,I,"Eugene Kocherga, Gene Kocherga; Army name matrix and period sources",
        "One Army record agrees on given name/surname without independent index corroboration. Gene L. is a neighboring distinct filing, not automatically a short form for this dossier.",
        "Request both folders and compare full signed names, any middle initial, locality and dates before linking the Army entry."),
    44: ("Gene L Kocherga",0,0,I,"Gene L. Kocherga; Eugene and alternate surname spellings for discovery only",
        "No Army name hit for the literal Gene. Shared surname, similar given names and box proximity do not alone identify Eugene as the same person.",
        "Obtain L., signed original names and earliest affiliation and compare with the separate Eugene folder."),
}
EXTRA = {29: ("mis",), 40: ("koch",)}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"]) != (
        ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 254
    ) or (comparison["payload_sha256"],comparison["source_records_scanned"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned Army census and field comparison.")
    field_rows = {v["row"]: v for v in comparison["rows"] if v["page"]==254}
    field_is_alphanumeric, = db.execute("""
        SELECT serial_number_normalized GLOB '*[^0-9]*' FROM source_records
        WHERE source_page=254 AND source_row_number=34
    """).fetchone()
    if 34 in field_rows or not field_is_alphanumeric:
        raise ValueError("Verify the Kobialka field comparison.")
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=254 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("The remaining page 254 cohort changed.")
    idx,army,*_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=254",
             archival_identifier="RG 226, Entry A1-224, Boxes 413–414", locator="Visually inspected printed p. 254"),
        dict(army, key=P+"army", locator="Literal-name census and protected field comparisons, not a named-workplace source"),
        source(P+"mis","https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=76",
               "Military Intelligence Service (MIS) Registry Merged",None,"Japanese American Veterans Association",None,
               "PDF image 76, surname cohort; no matched Fred T. filing",B),
        source(P+"koch",KOCH,"Third Army G2 Predicts Battle of the Bulge, 9 December 1944",
               None,"U.S. Army",None,"Staff account of Oscar Koch in 1944; no link to the printed OSS field",B),
    ]
    updates, attempts = [], []
    for r,pid,name,box,prior in rows:
        expected,agree,total,status,queries,why,follow = CASES[r]
        counts = census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior,box) != (
            expected,agree,total,0,413 if r<=26 else 414
        ):
            raise ValueError(f"Recheck the index and census at row {r}.")
        extras = [d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRA.get(r,())}]
        note = why + (" Source pointer: "+"; ".join(extras)+"." if extras else "")
        action = f"Box {box}: {follow}"
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",identity_evidence=note,
            research_status=status,manual_review_required=True,archival_review_priority="high" if status==I else "medium",next_action=action,
            possible_duplicate_group="b1164-kocherga-verify" if r in (43,44) else None))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 254/{r}, Box {box}; original index, pinned Army name census; discovery: {queries}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",
            sources_reviewed=2+len(extras),research_notes=note,rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for s in ("database","comparison","name-census"):
        parser.add_argument("--"+s,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.name_census.read_text()),json.loads(args.comparison.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
