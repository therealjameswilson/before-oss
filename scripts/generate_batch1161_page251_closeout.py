"""Record reviewed limitations and archival actions for 25 remaining page 251 entries."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1161-p251-close-"
OUT = ROOT / "research/evidence-page251-closeout_batch-1161_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
KODAK = "https://thompsonmottfuneralhome.com/tribute/details/365/Gladys-Kirton/obituary.html"

# Printed name, same-initial count, bare-name total, status, historical search
# focus, finding/rejection, and specific item to find in the original file.
CASES = {
    1: ("Gordon I Kirby",0,2,I,"Gordon I. Kirby; wartime officer archives and period directory or work discovery",
        "Both bare-name Army results carry a different initial. The six-character field does not support an exact enlistment match.",
        "Check the field type, complete I., branch and dated employer."),
    2: ("Nan A Kirby",0,0,R,"Nan A. Kirby and Nan Kirby; historical census, newspaper and office discovery",
        "No literal Army result. Newspaper and census name fragments did not supply a corroborated A. or employer.",
        "Find the full A., initial wartime office, and prior work locality."),
    3: ("Robert J Kirby",6,86,I,"Robert J. Kirby; Army, wartime directories and the four previously discovered LoC newspaper pages",
        "Six Army entries agree on J. The official 1941 Milford Chronicle OCR names a Robert J. Kirby offering equipment after closing a business, but neither names the business nor links him to the index. The other three newspaper pages use F. or G.",
        "Check full J., original locality and job or unit, then revisit the 1940 Evening Star and 1941 Milford Chronicle leads."),
    4: ("Robert G Kirchmyer",1,1,I,"Robert G. Kirchmyer and Robert Kirchmyer; military rolls, historical occupation and institutional search",
        "One Army name agrees on G., without an independent marker. The six-character field was not coerced; the later RIT thesis discovery under a less specific name does not establish identity or wartime work.",
        "Find the complete G., signed service field, locality and prior work."),
    5: ("George J Kirchner",0,11,I,"George J. Kirchner; exact field, wartime archive and civilian occupation",
        "No exact Army field hit; 10 name candidates use different initials and one lacks an initial. Those leads do not justify attributing an employer.",
        "Check the original field type and full J. and look for an earlier job or dated assignment."),
    6: ("John Kiriakou",0,1,I,"John Kiriakou; wartime Greek-group and archival discovery, earlier occupation",
        "One bare-name Army result is not independently linked. Modern same-name career results are chronologically irrelevant.",
        "Find the original signature, initials where present and first dated wartime posting or job."),
    7: ("Deborah Kirjassoff",0,0,R,"Deborah Kirjassoff and Kirjasoff discovery spelling; archival, institutional and occupational search",
        "No literal Army result. Corresponding period surname references and family notices do not independently link the index filing to a dated workplace.",
        "Check signed name and documented variants, locality and the civilian application."),
    11: ("Helen Kirk",0,4,I,"Helen Kirk; archival OSS, wartime Washington and occupation discovery",
        "Four bare-name Army results and other earlier same-name leads lack a second independent marker. No specific employer is attributable.",
        "Get the full signed name, contemporary variants, wartime office and previous employer."),
    12: ("James W Kirk",5,100,I,"James W. Kirk; lieutenant-colonel rolls, dated occupations and five saved LoC newspaper pointers",
        "Five Army entries agree on W. The six-character field is not treated as an Army serial. The official OCR points to James H. Kirk and James R. Kirkland on the in-period pages. The July 1950 James William Kirk is recorded as 18; the 1871 item is outside the period.",
        "Confirm commission branch, full W. and the pre-OSS posting, then compare the 1940–41 Evening Star pages."),
    13: ("Karl E Kirk",0,3,I,"Karl E. Kirk, Karl Kirk; wartime Army and prior employment",
        "All three bare-name Army results use a different initial. Karl F.'s exact-card student category is not assigned to Karl E.",
        "Verify full E., signed prior work or school, and any claimed original cross-reference."),
    16: ("James Kirkley",0,6,I,"James Kirkley; private, wartime rosters and period occupation",
        "No exact protected-field hit. Six same-name Army leads cannot be distinguished by a common grade alone.",
        "Inspect the original field, full signed name, branch and first dated unit or work."),
    17: ("Betty J Kirkpatrick",0,0,R,"Betty J. Kirkpatrick; historical press, wartime archive and work discovery",
        "No literal Army result. Later educational material and earlier unrelated name components do not establish a pre-OSS employer.",
        "Read the signed full J., original locality, and earliest named civilian position."),
    19: ("Mark Kirkpatrick",0,1,I,"Mark Kirkpatrick; wartime Army, OSS and other government work discovery",
        "One Army name lead lacks an independent corroborating index field. Historical mentions of other Kirkpatricks are not matches.",
        "Find the original full signature, agency or unit and earlier employment chronology."),
    20: ("Nora B Kirkpatrick",0,0,R,"Nora B. Kirkpatrick; WWII institutional, directory and dated office searches",
        "The exact Army name census returned no candidate. Same-surname historical directory or death indexes do not establish work or an alternate name.",
        "Verify full B., historical locality and the signed hiring or prior civilian statement."),
    21: ("Richard H Kirkpatrick",2,15,I,"Richard H. Kirkpatrick; Army, wartime roles and October 1945 Evening Star discovery",
        "No exact field hit; two Army names agree on H. The October 11, 1945 Evening Star OCR identifies Col. Richard J. Kirkpatrick, a differently initialed person, in an issue after OSS dissolution.",
        "Check full H. and original field, then seek a genuinely earlier job or posting."),
    24: ("Patricia A Kirlin",0,0,R,"Patricia A. Kirlin, Patricia Kirlin; wartime directories, archives and clerical occupations",
        "No Army given/surname result. A city directory discovery and name variants did not provide an independent link to this filing.",
        "Locate the signed full A., previous workplace and relevant wartime office."),
    29: ("Regis M Kirsch",0,0,R,"Regis M. Kirsch; military and civilian period directory discovery",
        "No exact field hit and no Army literal given/surname result. Regional census and obituary results did not yield a corroborated M. or employer.",
        "Check the original field format, complete M., branch or employer and city."),
    30: ("Isidore Kirschner",0,2,I,"Isidore Kirschner; wartime rosters, period workforce and archival discovery",
        "The exact Army field did not match and two bare-name candidates remain. Differently spelled or foreign estate and memorial records lack a corroborating bridge.",
        "Verify the original field, signed full name and earlier locality or work."),
    31: ("Jacquette Kirstein",0,0,R,"Jacquette Kirstein; wartime and arts archive discovery, distinguishing given name from surname and publishing term",
        "No literal Army result. Occurrences of Jacquette as another person's surname or as a publishing term do not identify the person in this filing.",
        "Find her signed full name, any independently documented name variants, wartime office and prior role."),
    32: ("Gladys Kirton",0,0,I,"Gladys Kirton; wartime news and records, Ontario employer and obituary discovery",
        "One Ontario death notice names 32 years at Kodak Canada but gives no start date and no corroborating link to the unnumbered filing. No Army literal name record.",
        "Confirm name variants, jurisdiction and wartime service in Box 408 before attributing the Canadian job."),
    34: ("Edna L Kirwan",0,0,R,"Edna L. Kirwan, Edna Kirwan; historical work, wartime offices and directory discovery",
        "No Army given/surname result. Regional notices and namesake leads do not supply a documented L. or earlier role for the filing.",
        "Request the complete L., origin, initial government or military office and signed prior work."),
    36: ("William N Kiser",1,39,I,"William N. Kiser; wartime rosters, earlier work and historical occupations",
        "One of 39 Army given/surname entries agrees with N. The unnumbered filing lacks a unit, date or place to corroborate that candidate.",
        "Find the complete N., documented variant if any, original branch and previous employing organization."),
    38: ("Gerald C Kishbach",0,0,R,"Gerald C. Kishbach; wartime Army and civilian-work discovery",
        "Neither the exact field nor the literal Army name matches. Nearby Kish or Kishbach surname leads do not demonstrate this person's service or work.",
        "Check signed spelling, full C. and identifier type; request the original pre-service statement."),
    41: ("Irene C Kisiel",0,0,R,"Irene C. Kisiel; period employment and wartime archive discovery",
        "No literal Army name result. Other same-surname records in local or professional searches lack an independently matched C. and workplace.",
        "Find the signed full C., earlier city and employer or agency."),
    45: ("Kazumasa Kitagawa",0,0,R,"Kazumasa Kitagawa and Kitagawa Kazumasa; wartime files and period employment",
        "No literal Army name result. Recent academic and other given-name Kitagawa results do not identify the wartime filing or establish its nationality or work.",
        "Check original name form and period script where documented, file type, prior affiliation and dates."),
}
EXACT_MISSES = {5,16,21,29,30,38}
DISCOVERY_PAGES = {3:4,12:5,21:1}
OCR_REVIEWED = {3:4,12:4,21:1}
REJECTED = {3:3,12:5,21:1}


def build(db,census,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pinned,251) or (
        comparison["payload_sha256"],comparison["source_records_scanned"]
    )!=pinned:
        raise ValueError("Use pinned page 251 evidence.")
    items={item["row"]:item for item in comparison["rows"] if item["page"]==251}
    if any(items[row]["comparison_basis"]!="exact_eight_digit" or items[row]["matches"] for row in EXACT_MISSES):
        raise ValueError("Recheck negative exact field comparisons.")
    rows=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=251
        AND p.research_status IN ('in_progress','candidate_found') ORDER BY s.source_row_number
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("The previously discovered cohort changed.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=251",
             archival_identifier="RG 226, Entry A1-224, Boxes 407–409",locator="Printed p. 251; original name, rank and box"),
        dict(army,key=P+"army",locator="Pinned name census and bounded negative field comparisons"),
        source(P+"kodak-lead",KODAK,"Obituary of Gladys Kirton",None,"Thompson Mott Funeral Home",
               "2007-02","Named employer for uncorroborated Ontario candidate only; no OSS-era start date",C),
        source(P+"kirby-ad","https://www.loc.gov/resource/sn87062224/1941-06-06/ed-1/?sp=5",
               "Milford Chronicle, June 6, 1941",None,"Milford Chronicle / Library of Congress",
               "1941-06-06","Image 5, marketplace advertisement; OCR exact name, no link to index or named workplace",C),
    ]
    attempts,updates=[],[]
    for row,pid,name,box,prior in rows:
        expected,agrees,total,status,query,note,action=CASES[row]
        counts=census["counts_by_printed_row"][str(row)]
        if (name,box,prior,counts.get("middle_agrees",0),sum(counts.values()))!=(
            expected,407 if row<=9 else 408 if row<=43 else 409,1,agrees,total
        ):
            raise ValueError(f"Read the original row and census again at {row}.")
        if row in DISCOVERY_PAGES:
            candidates=db.execute("""
              SELECT candidate_url FROM candidate_matches WHERE person_id=?
              AND candidate_type='source' AND candidate_url LIKE '%loc.gov/resource/%' ORDER BY candidate_url
            """,(pid,)).fetchall()
            if len(candidates)!=DISCOVERY_PAGES[row]:
                raise ValueError(f"Earlier LOC leads changed for row {row}.")
            detail=" Official LoC OCR checked where in scope; none confirmed as an attributable earlier role. Prior pointers: "+"; ".join(url for url, in candidates)+"."
        elif row==32:
            detail=" Inspected but unattributed source: "+KODAK+"."
        else:
            detail=""
        next_action=f"Box {box}: {action}"
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=note,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=next_action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior+1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 251/{row}: pinned Army comparison; {query}.",query_variant_type="historical_work_and_disambiguation_review",
            outcome="source_reviewed",sources_reviewed=3 if row==32 else 2+OCR_REVIEWED.get(row,0),
            candidate_sources_rejected=REJECTED.get(row,0),research_notes=note+detail,rejection_reasons=note,
            next_action=next_action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 251 closeout",
        sources=[dict(doc,access_date=DATE) for doc in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()),json.loads(args.comparison.read_text()),
                     args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
