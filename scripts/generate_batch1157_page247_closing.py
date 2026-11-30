"""Record the last 22 first-pass outcomes from printed page 247."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1157-p247-closing-"
OUT = ROOT / "research/evidence-page247-closing_batch-1157_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
GROSSE = "https://digitize.gp.lib.mi.us/history/newspapers/gpreview/1945-49/45/1945-10-04.pdf#page=3"
CUA = "https://communications.catholic.edu/magazine/old-site-content/_media/docs/fromthevault1.pdf"
TIME = "https://time.com/archive/6605228/the-press-politicians-and-love/"
KERBEY = "https://genindex.cclsys.org/Obituary_Tribune_Index/Obit_Index_1940_44.pdf#page=195"
KESSENS = "https://www.acgsi.org/census40/ke.asp"
MORGANTON = "https://lib.digitalnc.org/record/24919"
COTTAGE = "https://oregonnews.uoregon.edu/lccn/2019260070/1942-12-03/ed-1/seq-6/"

# Source name, box, printed field length, agreeing initials and total census,
# first-review disposition, research, reason for withholding, next action.
CASES = {
    3: ("Alla Kent",400,0,0,0,R,"Alla Kent; wartime archives and historical directory/occupation discovery",
        "No verbatim Army given/surname hit. Archive searches conflated given name Alla with unrelated Kent names or geographic references rather than identifying a wartime workplace.",
        "Get the original signature, alternate spelling if documented, and hiring office in Box 400 before searching local or national records."),
    4: ("Catherine M Kent",400,0,0,0,R,"Catherine M. Kent/Catherine Kent; university, press and wartime occupation discovery",
        "No exact Army given/surname hit, and the index gives no protected field. School and contemporary newspaper discovery did not place this Catherine M. in a dated civilian job.",
        "Use the signed middle name, place or prior-work statement in Box 400 to cross-check prewar institutional or city directories."),
    5: ("Celia Kent",400,7,0,1,I,"Celia Kent; Army technical sergeant, WAAC/WAC discovery; targeted literal A-prefix comparison",
        "The bounded comparison of the literal A-prefixed field found no qualified agreement. One Army given/surname record lacks field corroboration. Neither the printed grade nor a name hit establishes a previous assignment.",
        "Check the original prefix, first unit and transfer date in Box 400; request a previous civilian-work statement separately."),
    6: ("Lawrence Kent",400,0,0,7,I,"Lawrence Kent; wartime archive, occupation and Oregon newspaper discovery",
        "Seven Army given/surname entries are possible on the name alone. Oregon historical-paper discovery yielded a pointer but the item hit was not inspectable in this review; the index does not give locality or middle name.",
        "Request full name and locality in Box 400 before selecting any dated records. Do not treat Kent used as a middle name as this surname."),
    7: ("Nancy B Kent",400,0,0,0,R,"Nancy B. Kent/Nancy Kent; 1935–1945 news and institutional records",
        "No Army name hit or qualifying pre-OSS work document. Same-name records lacking a wartime adult chronology and B. are not evidence about the indexed person.",
        "Check the original full middle name and earlier office or institution in Box 400 before attaching a namesake."),
    11: ("Robert T Kenworthy",400,6,1,10,I,"Robert T. Kenworthy/Robert Kenworthy; Army wartime and period paper review",
        "The printed six-character field is not directly comparable. One Army entry agrees on T. A 1945 Grosse Pointe newspaper notice of an Army Kenworthy does not corroborate T., a protected field, an OSS role or preceding employer.",
        "Read the signed field designation and full middle name in Box 400, then compare prior unit and dates with the Army candidate."),
    13: ("William G Kenyon",400,8,0,19,I,"William G. Kenyon; WWII archival, Army and period employment discovery",
        "The full numeric field has no exact result; eighteen Army given/surname entries carry another initial and one omits it. The source is not a complete service register.",
        "Get branch and prior unit, middle name, or locality from Box 400 before linking any Kenyon service or employer."),
    18: ("Josephine C Kerbey",400,0,0,0,R,"Josephine C. Kerbey/Josephine Kerbey; press, archive and wartime work discovery",
        "No exact Army name hit. The digitized 1940–1944 Johnstown obituary index has other Kerbey given names, not evidence of her identity, relatives or work.",
        "Use the signed full C. and hiring location in Box 400 to choose a period directory or employer archive."),
    19: ("John J Kerchefsky",401,0,1,1,I,"John J. Kerchefsky/John Kerchefsky; Kerchefski as search-only variant; wartime Army and work discovery",
        "The sole Army given/surname hit carries J., but this unnumbered index gives no unit, birth year or field to independently confirm it.",
        "Compare the signed spelling, first duty unit and Army identifier in Box 401 before adopting the Army record or an alternate spelling."),
    22: ("Veronica M Kerin",401,0,0,0,R,"Veronica M. Kerin/Veronica Kerin; period directory, wartime occupation and press/archive discovery",
        "No same-name Army census result. Institutional and newspaper discovery did not supply a dated job or a second marker for the indexed Veronica M.",
        "Find the full M., employer statement and hiring office in Box 401; do not change Kerin to a more common spelling."),
    23: ("David M Kerley",401,7,1,1,I,"David M. Kerley/David Kerley; bounded zero-prefix and historic Morganton city-directory discovery",
        "The shorter printed field yielded no zero-prefix diagnostic hit. One Army name agrees with M. The digitized-directory search pointer could not be verified in context and is not employer evidence.",
        "Check signed field type, birthplace or station and compare the original locality before reviewing a directory or claiming an Army correspondence."),
    27: ("Mary F Kernan",401,0,0,0,R,"Mary F. Kernan/Mary Kernan; city directories, institutional and official archive discovery",
        "No Army given/surname hit; uncorroborated Mary Kernan directory or genealogy leads do not establish the F. or her workplace.",
        "Obtain the complete middle name, locality and prior employer or assignment from the Box 401 original."),
    28: ("William C Kernen",401,6,1,2,I,"William C. Kernen/William Kernen; wartime press and occupation discovery",
        "The shorter field was not treated as an exact Army identifier. Of two Army given/surname records, one agrees on C.; neither has a corroborated link to the printed person.",
        "Find the original field label, full middle name and a dated unit or occupation statement in Box 401."),
    30: ("George M Kernich",401,0,0,0,R,"George M. Kernich/George Kernich; corporate directories and wartime archive discovery",
        "No exact Army given/surname entry and no dated matching work record. Family-name finding tools do not establish his identity or occupation.",
        "Check the original signed name, M. and prior work locality in Box 401 before trying a directory, trade or employer source."),
    32: ("Walter Kerr",401,0,0,24,I,"Walter Kerr; journalist and playwright alternatives; TIME historical archive, Catholic University, official wartime discovery",
        "TIME lists a Moscow correspondent for the New York Herald Tribune. A Catholic University archive caption documents a theatre faculty member of the same name in 1944. These distinct career leads and 24 Army name hits cannot identify the unnumbered OSS record or establish sequence.",
        "Request full name, locality and original OSS hiring office in Box 401. Treat journalism and university teaching as separate alternatives until then."),
    34: ("Mary Kersey",401,0,0,1,I,"Mary Kersey; official archive and historical civilian work discovery",
        "One Army name result with no printed initial or protected field does not establish identity. Newspaper discovery does not show an attributable job before OSS.",
        "Check the full signed name, branch if applicable, and a dated job in Box 401 before choosing any Mary Kersey record."),
    35: ("Martha B Kershaw",401,0,0,0,R,"Martha B. Kershaw/Martha Kershaw; period newspaper and wartime employment discovery",
        "No exact Army name hit. Modern professional records and uninitialized contemporary paper discovery do not identify the wartime filing or a civilian employer.",
        "Use the original middle name and hiring or work location in Box 401 to revisit contemporary records."),
    36: ("Louis F Kervian",401,0,0,0,R,"Louis F. Kervian/Louis Kervian/Le Kervian; French directory, FranceArchives, BnF and military repository discovery",
        "The index’s French note is preserved, not read as a branch or occupation. No exact Army name result and no French government item inspected here establishes the initialized name or a dated workplace.",
        "Check Box 401 for a signed name, liaison agency or place and date of prior work. Use any documented locality to target the appropriate French departmental archive."),
    37: ("Martin M Kerwin",401,0,0,0,R,"Martin M. Kerwin/Martin Kerwin; WWII employer, historical press and library discovery",
        "No exact Army name result. A local-history pointer for Martin Kerwin could not be inspected and does not corroborate M. or the filing’s date.",
        "Request the full signed M., office and work locality in Box 401 to separate historical homonyms."),
    41: ("Lee B Kessens",402,0,0,0,R,"Lee B. Kessens/Lee Kessens; period archive discovery and Allen County 1940 census-name index",
        "No Army given/surname result; the Allen County 1940 census index lists different Kessens given names. Those entries cannot establish kinship, location or a prior workplace for Lee B.",
        "Check the original signature, full B. and hiring or civilian locality in Box 402 before selecting a census or city directory."),
    42: ("Albert J Kessler",402,0,2,16,I,"Albert J. Kessler/Albert Kessler; news, directories and WWII roster discovery",
        "Two Army given/surname entries use J. and six have no initial. City-directory discovery did not supply an inspectable, independent index linkage. Keep the other Kessler filings separate.",
        "Compare a signed full J., branch, birth year or prior unit in Box 402 before choosing any occupational record."),
    46: ("Gertrude A Kesting",402,0,0,0,R,"Gertrude A. Kesting/Gertrude Kesting; wartime employment, school and newspaper discovery",
        "No exact Army given/surname entry. Name and surname leads in education and historical press did not yield an independently corroborated dated job.",
        "Look for signed complete A., prior employment and an identifiable work locality in Box 402 before attaching an institution."),
}
INSPECTED = {11:(GROSSE,), 18:(KERBEY,), 32:(CUA,TIME), 41:(KESSENS,)}
DISCOVERY_ONLY = {6:COTTAGE, 23:MORGANTON}


def build(db, census, waac, comparisons, started, completed):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 247)
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != expected or (
        waac["bulk_file_sha256"], waac["bulk_records_scanned"], waac["source_page"]) != expected or (
        comparisons["payload_sha256"], comparisons["source_records_scanned"]) != expected[:2]:
        raise ValueError("Use the pinned census and both official Army comparisons.")
    if tuple(waac[key] for key in ("row_start","row_end","eligible_index_rows","waac_printed_prefix_fields_considered",
                                    "waac_printed_prefix_name_agreements","identity_candidates_total")) != (5,5,1,1,0,0):
        raise ValueError("The literal-prefix diagnostic needs to be re-adjudicated.")
    fields = {r["row"]:r for r in comparisons["rows"] if r["page"] == 247}
    if any(fields[row]["matches"] or fields[row]["comparison_basis"] != basis for row,basis in (
        (13,"exact_eight_digit"), (23,"seven_digit_zero_padded_lead")
    )):
        raise ValueError("Previously uncorroborated fields changed.")
    indexed = db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,length(coalesce(r.serial_number_normalized,'')),
               r.rank_raw,coalesce(r.notes_raw,'')
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=247 AND p.research_status='not_started'
        ORDER BY r.source_row_number
    """).fetchall()
    if {r[0] for r in indexed} != set(CASES):
        raise ValueError("The outstanding page 247 cohort changed.")
    index, army, _, _ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=247",locator="Printed p. 247, Boxes 400–402"),
        dict(army,key=P+"army",locator="Pinned Army name census, exact comparisons and separately scoped diagnostics"),
        source(P+"grosse",GROSSE,"Grosse Pointe Review",None,"Grosse Pointe Public Library","1945-10-04",
               "PDF image 3, Kenworthy service notice; no corroborated linkage",C),
        source(P+"kerbey",KERBEY,"Obituary Index: The Tribune, 1940–1944",None,"Cambria County Library",None,
               "PDF image 195, Kerbey entries; no exact name",B),
        source(P+"cua",CUA,"From the Vault",None,"The Catholic University of America",None,
               "Photograph caption, Walter Kerr theatre faculty in 1944; identity lead only",B),
        source(P+"time",TIME,"The Press: Politicians and Love",None,"Time",None,
               "Article footnote under the archival article, correspondent list; identity lead only",C),
        source(P+"kessens",KESSENS,"1940 Population Schedule of Allen County",None,"Allen County Genealogical Society of Indiana",None,
               "Kessens name entries, index only",C),
    ]
    attempts,updates = [],[]
    for number,pid,display,box,length,rank,raw_note in indexed:
        name,expect_box,expect_length,initials,total,status,queries,detail,action = CASES[number]
        counts = census["counts_by_printed_row"][str(number)]
        if (display,box,length,rank or "",raw_note,counts.get("middle_agrees",0),sum(counts.values())) != (
            name,expect_box,expect_length,"T/Sgt" if number==5 else "","French" if number==36 else "",initials,total
        ):
            raise ValueError(f"Printed values or comparison census changed for {number}.")
        updates.append(dict(person_id=pid, identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=detail, research_status=status, manual_review_required=True,
            archival_review_priority="high" if number in (5,11,13,19,23,28,32,36,42) else "medium", next_action=action))
        seen = " Inspected context: "+"; ".join(INSPECTED[number])+"." if number in INSPECTED else ""
        pointer = " Discovery pointer only: "+DISCOVERY_ONLY[number]+"." if number in DISCOVERY_ONLY else ""
        attempts.append(dict(key=P+f"attempt-{number}", person_id=pid, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=started, completed_at=completed,
            query_text=f"Printed p. 247/{number}, Box {box}: {queries}; pinned Army name census.",
            query_variant_type="first_source_context_work_and_name_search", outcome="source_reviewed",
            sources_reviewed=2+len(INSPECTED.get(number,())), research_notes=detail+seen+pointer,
            rejection_reasons=detail, next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer="Before OSS evidence review: page 247 closeout",
                person_updates=updates, research_attempts=attempts, sources=[dict(d,access_date=DATE) for d in docs])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","name-census","waac-check","comparisons"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.name_census.read_text()),json.loads(args.waac_check.read_text()),
                       json.loads(args.comparisons.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
