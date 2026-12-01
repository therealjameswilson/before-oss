"""Record 22 remaining page 282 reviews and file-specific next steps."""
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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1192-p282-close-"
OUT = ROOT / "research/evidence-page282-closeout_batch-1192_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
# Printed name, literal and same-initial Army counts, case decision, query clues,
# documented limits, archive action, and positively relevant supplementary sources.
CASES = {
    1: ("Clarence E Long", (70,13), I, "Clarence E. Long; technician, possible notation, local veterans and wartime work",
        "The original expressly says possible. Thirteen of 70 literal Army names agree on E., but the printed field does not retrieve an Army card. A same-name memorial with a 1941 birth cannot be the wartime technician.",
        "Confirm what the possible annotation qualifies. Verify full E., age, unit and earlier occupation before associating any card.", ()),
    2: ("David F Long", (55,3), I, "David F. Long / Dave F. Long; first-lieutenant orders, wartime press, earlier workplace",
        "Three of 55 literal Army names agree on F.; the exact field did not return a card. Officer-register and newspaper discovery did not establish a first-lieutenant appointment tied to this filing. Enlistment coverage excludes many officers.",
        "Request signed first commission, complete F., branch and an independent prewar work source.", ()),
    3: ("Edwin A Long", (25,4), I, "Edwin A. Long; civilian P-5, technical-directory and wartime newspaper leads",
        "Four of 25 literal Army names agree on A. None independently connects to the P-5 filing. The visible Truman Library oral-history lead describes Edwin A. Locke, not Long. No technical specialty or employing organization follows from P-5.",
        "Read signed title, complete A., earliest civilian office and prior work, then check the corresponding institutional directory.", ()),
    4: ("Etta W Long", (0,0), R, "Etta W. Long / Etta Long; wartime civil employee and directory coverage",
        "No literal Army name; period and directory discovery did not identify a person with a signed first assignment. The ungraded filing gives no basis for selecting an occupational namesake.",
        "Retrieve complete W., first locality and earliest appointment; request an earlier job statement and search the matching local directory.", ()),
    5: ("Francis B Long", (43,0), I, "Francis B. Long; private, veteran indexes and earlier work",
        "None of 43 literal Army names agrees on B. and the protected-field check is negative. A postwar municipal name hit and differently initialized Army veterans do not identify the private. A postwar household record is not evidence of a prior job.",
        "Verify full B., signed private grade, unit and prior work from wartime records.", ()),
    6: ("Irene M Long", (1,0), I, "Irene M. Long; CAF-5, federal office and period newspaper discovery",
        "The one literal Army result has a different middle initial. A cemetery search lead with the printed name describes someone born in 1931, too young for an ordinary wartime federal appointment. Neither an appointment nor a role is inferred from CAF-5.",
        "Confirm full M., first locality and dates on the civilian appointment, then match a wartime employer or directory.", ()),
    9: ("John D Long", (431,27), I, "John D. Long; Army lieutenant, officer-register and period press discovery",
        "Twenty-seven of 431 literal Army names agree on D. and the comparison of the printed field is negative. Wartime records abbreviated J. D. and similarly named officers cannot establish the person or his civilian employment.",
        "Verify branch, full D., dates of commission and first duty; require independent corroboration from a prior-work source.", ()),
    11: ("Leonard N Long", (36,0), I, "Leonard N. Long; PFC, veterans records and occupation",
         "None of 36 literal Army names agrees on N.; the exact comparison is negative. Common-name wartime and commemorative records do not tie a unit or earlier workplace to this original.",
         "Obtain signed full N., first unit, and earlier work record.", ()),
    17: ("Ward A Long", (2,1), I, "Ward A. Long; Army roster and wartime employee context",
         "One of two literal Army names agrees on A. The exact protected field did not retrieve a card, so the literal match is not used to infer a work category or assignment.",
         "Check full A., whether the filed service field is complete, and first unit and civilian work in signed documents.", ()),
    18: ("Wilmpje W Long", (0,0), R, "Wilmpje W. Long / Wilmpje Long; CAF-7, press and period civil-service discovery",
         "No literal Army result and no corroborating dated employment source. A same-name genealogy lead lacks evidence linking it to the CAF-7 filing. Similar given names are search variants only.",
         "Obtain exact signed name, complete W., first office and wartime hiring form. Do not change the printed given name.", ()),
    19: ("David R Longacre", (1,0), I, "David R. Longacre; Cornell alumni and Army writing, distinguish Longenecker and Longnecker",
         "The Cornell alumni publications identify an Army officer of the same literal name, with differing class or degree notations. Postwar military work does not place him in OSS. The lone literal Army name has a different initial. The ungraded Longacre filing is distinct from both Longenecker and Longnecker.",
         "Verify full R. and signed OSS appointment against the Cornell candidate before adopting any school or military chronology. Request earliest employment.", ("cornell-old","cornell-later")),
    22: ("Harold B Longfellow", (0,0), I, "Harold B. Longfellow; period papers and veterans’ rosters",
         "No literal Army name or padded candidate. Unrelated Longfellow authors and differently initialized wartime personnel do not identify the signed officer or provide an earlier workplace.",
         "Verify full B., date and branch of commission, signed protected field and work history.", ()),
    23: ("Hazeldene P Longley", (0,0), R, "Hazeldene P. Longley / Hazeldine Longley; exact and alternate spellings, press and archival discovery",
         "There is no literal Army name. Search hits in which Hazeldene is a street or place and Longley is a different name do not corroborate this person. No grade or workplace can be read from the index.",
         "Retrieve signed name including complete P., first station and employment history. Treat Hazeldine only as a query variant.", ()),
    26: ("Frederick J Longo", (1,1), I, "Frederick J. Longo; military rosters, namesake cemetery and prior work",
         "One literal Army entry agrees on J., but its field is not independently tied to the original and the padded comparison is negative. A same-name later burial list does not resolve the listed person's branch, prior work or OSS relationship.",
         "Check full J., date and branch of service and the protected field; corroborate dated civilian work.", ()),
    27: ("Gennaro Longobardi", (0,0), I, "Gennaro Longobardi; WWII Italian and United States records, spelling variants and occupation",
         "No literal Army name or exact field hit. A same-name genealogical lead and much later Italian institutional records do not link the wartime original to a person or workplace. Neither nationality nor Allied status follows from spelling.",
         "Check signed first duty, service jurisdiction and surname before querying the relevant dated national or regional archive.", ()),
    28: ("Robert L Longstreet", (5,0), I, "Robert L. Longstreet; first Army orders and pre-OSS occupation",
         "Authentic Army orders identify a second lieutenant of this name in December 1941. This ungraded, unnumbered OSS original cannot be linked independently to that officer. None of five literal enlistment names agrees on L.; no civilian work or immediate transfer follows from the order.",
         "Check signed full L. and transfer date against the original Army order and seek the dated civilian work statement.", ("order",)),
    35: ("Clark A Loomis", (1,0), I, "Clark A. Loomis; armed forces, war notices, and yearbooks",
         "The one literal Army name has a different initial and the exact protected-field comparison is negative. The other Loomis filings are not evidence for this original's first appointment or earlier work.",
         "Verify full A., signed rank and dated first assignment; corroborate an earlier employer separately.", ()),
    36: ("Jack C Loomis", (4,0), I, "Jack C. Loomis / John C. Loomis; wartime rosters, shipping and employment",
         "None of four literal Army names agrees on C. A lookalike military name and records of other Loomis soldiers do not establish identity. Jack and John are separate until a signed alias or independent identifiers agree.",
         "Check full C., literal first name and signed first assignment; seek workplace records after establishing a location.", ()),
    37: ("Margaret Loomis", (1,0), I, "Margaret Loomis; wartime civilian and military context, institutional records",
         "A single literal Army result remains only a candidate for this uninitialized, ungraded filing. Military and academic search results for similarly named people do not establish a signed appointment or earlier job.",
         "Find complete signed name, first locality and first assignment, then seek a dated independent prior-work source.", ()),
    40: ("Hermine L Loos", (0,0), I, "Hermine L. Loos / Hermine Loos; CAF-5 and German-language records",
         "No literal Army name. A municipal German birth-index lead with additional names and a 1934 birth cannot prove the identity of the CAF-5 filing. Other people named Hermine encountered in Loos family histories do not substantiate prior work.",
         "Confirm exact written names, federal appointment and locality before checking a targeted personnel or work record.", ()),
    41: ("Adele R Lopez", (0,0), R, "Adele R. Lopez / Adèle R. López; wartime civil directories and employment",
         "No literal Army name. Removing accents or expanding initials broadens discovery but does not identify the ungraded original or corroborate a wartime job. No alternate spelling is adopted.",
         "Read the signed full name including R., grade or branch, and first locality. Seek dated employment separately.", ()),
    43: ("Fred R Lopez", (13,1), I, "Fred R. Lopez / Frederick R. Lopez; period press and wartime personnel",
         "One of 13 literal Army names agrees on R., but this ungraded original supplies no matching field. The earlier Fred Lopez radio directory has no R. and no wartime linkage. Neither Fred nor Frederick is expanded on name alone.",
         "Verify full given name, R. and first assignment, then look for an independently dated earlier job.", ()),
}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"]) != (*pin,282):
        raise ValueError("Use the pinned page 282 literal-name census.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin:
        raise ValueError("Use the pinned protected-field comparison.")
    before = db.execute("""
        SELECT s.source_row_number, p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=282 AND p.research_status='not_started'
    """).fetchall()
    if len(before) != len(CASES) or set(before) != {(r,0) for r in CASES}:
        raise ValueError("Review the exact remaining originals before finalizing.")
    for r, (_, (total,mid), *_) in CASES.items():
        c = census["counts_by_printed_row"][str(r)]
        if (sum(c.values()),c.get("middle_agrees",0)) != (total,mid):
            raise ValueError(f"Recheck the literal-name census at p. 282 row {r}.")
    reviewed = {(r["row"], r["comparison_basis"], len(r["matches"])) for r in comparison["rows"]
                if r["page"] == 282 and r["row"] in CASES}
    exact, padded = "exact_eight_digit", "seven_digit_zero_padded_lead"
    if reviewed != ({(r,exact,0) for r in (1,2,5,9,11,17,27,35)} | {(r,padded,0) for r in (22,26)}):
        raise ValueError("Recheck the exact and padded comparisons at p. 282.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=282",
             archival_identifier="RG 226, Entry A1-224, Boxes 460–462",locator="Printed p. 282; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal-name comparisons and exact or padded nonmatches; not an exhaustive personnel roster"),
        source(P+"cornell-old","https://ecommons.cornell.edu/bitstream/1813/27523/1/050_16.pdf#page=24",
               "Cornell Alumni News, vol. 50, no. 16",None,"Cornell University Library",None,
               "Printed p. 436, postwar profile of Major David R. Longacre; 1942 degree annotation, no OSS information",B),
        source(P+"cornell-later","https://ecommons.cornell.edu/bitstream/1813/28108/1/097_06.pdf#page=53",
               "Cornell Alumni News, vol. 97, no. 6",None,"Cornell University Library",None,
               "PDF image 53, class news; Colonel David R. Longacre ’41; independent class notation not a dated record of OSS work",B),
        source(P+"order","https://tankdestroyer.net/images/stories/ArticlePDFs2/626th-Orig_Cadre.pdf#page=2",
               "Special Orders No. 210","United States Army","Tank Destroyer Information Center (digital facsimile)","1941-12-17",
               "PDF image 2, paragraph 1, 71st Field Artillery Brigade entry; not a proven connection to the unnumbered OSS original",C),
    ]
    people = {}
    for row,(name,_,status,_,decision,next_action,refs) in CASES.items():
        box = 460 if row<=9 else 461 if row<=40 else 462
        identity = "unresolved" if status==R else "ambiguous"
        people[row] = (name,box,"not_started",0,identity,status,None,decision,
                       f"Box {box}: {next_action}",("army",*refs),[])
    b = assemble(db,started,completed,docs,[],people,prefix=P,page=282,
                 reviewer="Before OSS: source-specific Army, archival and period-source adjudication")
    for d in b["sources"]:
        d["access_date"] = "2026-12-01"
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"Printed p. 282/{row}: {CASES[row][3]}; index and Army literal checks; exact and variant OSS discovery.",
                 query_variant_type="archival_research_and_disambiguation",rejection_reasons=CASES[row][4])
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","name-census","comparison"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(a.name_census.read_text()),json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
