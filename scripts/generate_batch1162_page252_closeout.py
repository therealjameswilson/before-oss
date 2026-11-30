"""Save page 252's individual field-negative and namesake review outcomes."""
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
from scripts.generate_batch1138_page228_army import DATE

P = "b1162-p252-close-"
OUT = ROOT / "research/evidence-page252-closeout_batch-1162_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
KITTREDGE = "https://schistory.org/wp-content/uploads/2015/06/Kittredge-Family-papers-1228.0.pdf#page=3"
KJELSTRUP = "https://www.arkivportalen.no/contributor/517745bf-ac9f-48de-a144-48d7d9dd1890"
NIA = "https://www.nia.no/en/the-saboteurs/"
FED_REG = "https://www.govinfo.gov/content/pkg/FR-1955-12-29/pdf/FR-1955-12-29.pdf#page=69"
GERMAN = "https://api.pageplace.de/preview/DT0400.9783486708615_A21748536/preview-9783486708615_A21748536.pdf#page=173"
JANE = "https://afsa.org/sites/default/files/fsj-1966-12-december_0.pdf#page=4"
ROCH = "https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=14"

# Index name, matching printed initial, total bare-name Army results, status,
# priority, assessed discovery and rejection reason, then a file-specific action.
CASES = {
    1: ("Bill G Kitatas",0,0,R,"medium","Bill G. Kitatas and Bill Kitatas; wartime Army and period-work discovery",
        "No exact Army field hit or literal name result. The printed technician grade gives no earlier employer, and expanded given names are not supported.",
        "Find the original field, complete given and middle names, prior unit and signed work history."),
    2: ("Darwin J Kitch",0,0,R,"medium","Darwin J. Kitch and Darwin Kitch; wartime archives, occupation and historical directories",
        "The printed field has five characters, outside the exact Army test. Kitch and Kitchen are not interchangeable, and no literal Army name result corroborates the variation.",
        "Identify the printed field label, expanded J., and original duty or work location."),
    5: ("Helen A Kitchen",0,0,R,"medium","Helen A. Kitchen and Helen Kitchen; wartime hiring, historical occupation and archives",
        "No Army literal entry. People named Helen Kitchen without a connecting initial or wartime locality do not identify the unnumbered filing.",
        "Recover the full A., original workplace, first wartime assignment, and contemporaneous name variants."),
    6: ("Carola Kittredge",0,0,I,"high","Carola Kittredge and Carola de Peyster Kip or Kipp; wartime archives, dated correspondence and occupation",
        "The South Carolina Historical Society files identify a distinctive Carola in 1942–44 correspondence but give no OSS posting or occupation. The wartime attaché position in those papers belongs to another person.",
        "Compare the Box 409 signature and contemporary name forms with the wartime correspondence, then find her own first appointment or signed civilian work statement."),
    7: ("Ernest Kitziner",0,0,R,"medium","Ernest Kitziner and Kitzner as discovery spelling only; wartime archives and earlier work",
        "No literal Army result or dated work bridge was found; spelling resemblance does not establish the name of this filing.",
        "Check the original signature and surname spelling, any alias, and earliest dated assignment or employment."),
    10: ("Arne Kjelstrup",0,0,I,"high","Arne Kjelstrup; Norway, NARA and Allied archives, 1940 campaign, student and work leads",
         "Norway's Resistance Museum documents the namesake’s 1940 campaign and 1941 entry to Kompani Linge. An August 1940 German report describes a technical student with the same name. Neither explains the printed lieutenant grade and truncated Netherla note or establishes OSS service.",
         "Examine the Box 409 record for the expanded note, affiliation, service date and relationship to OSS. Compare the museum file Kjelstrup-A before attributing the Norway chronology."),
    13: ("George J Klaschen",0,0,I,"high","George J. Klaschen and George Klaschen; Army field, 1940s occupations and war archives",
         "The seven-character padded diagnostic produced no field hit. A regional 1944 name transcription does not provide the index field or an employment bridge.",
         "Read the actual field and signed initials, then verify any regional lead by locality and employer or service."),
    14: ("Peter Klassen",0,0,I,"high","Peter Klassen; wartime name, earlier employer, foreign spelling and northern-European archival search",
         "The research includes longer-name and civilian namesakes, but neither a shared name element nor Klassen as a patronymic links a dated career to this filing. No literal Army first/surname result.",
         "Find the original signature and name structure, archival language, early workplace and first wartime posting."),
    20: ("Alex Klaymen",0,0,I,"medium","Alex Klaymen, Alexander Klaymen and Klayman as discovery only; wartime archives and employers",
         "There is no literal Army comparison or independent marker for an expanded first name. A differently spelled contemporary surname is not sufficient for attribution.",
         "Recover the full signed forename and spelling, location and named work or branch."),
    22: ("Elizabeth M Kleeman",0,0,I,"high","Elizabeth M. Kleeman, Elizabeth Kleeman; period namesakes, public Federal Register and wartime work",
         "The 1955 Federal Register lists Elizabeth M. and Frances A. as separate people. The item establishes neither Elizabeth’s earlier work nor a bridge to her individual OSS filing; do not copy Frances’s work.",
         "Read the individual signature and personnel statement, and seek a work, school or appointment document specific to Elizabeth."),
    24: ("Maurice J Kleibert",0,0,I,"high","Maurice J. Kleibert and Maurice J. Kliebert; statewide and wartime discovery; compare neighboring filing",
         "The unnumbered Kleibert row shares an initialized name with a separate numbered Kliebert spelling. The latter's March 1946 Army card cannot merge the filings or establish this person's pre-OSS history.",
         "Compare both Box 410 folders and signed names, without importing residence, Army data or prior roles from a namesake."),
    25: ("Max Kleibert",0,0,I,"medium","Max Kleibert and Kliebert as alternate discovery; prewar directories and wartime archive searches",
         "The school archive discovery lists a Max Kleibert in an 1891 register, not a corroborated wartime identity. Max Kleiman on this page is a separate filing.",
         "Inspect the original name, affiliation and locality; verify dates before considering a same-name directory."),
    27: ("S J Kleiman",0,0,I,"high","S. J. Kleiman and S J Kleiman; initials-only Army and historical occupation discovery",
         "No literal Army initial entry. No source supports an expansion of S. or J., and neither Max Kleiman nor similarly named people supply it.",
         "Retrieve full signed names or documented alias, location and signed work history."),
    29: ("Bernard J Klein",6,55,I,"high","Bernard J. Klein; exact Army field, technician grade, period military and occupation discovery",
         "The exact field check has no hit, and six Army entries agree on J. The technician grade cannot distinguish them or date a civilian employer.",
         "Confirm original service-field label, full J., first unit and earlier workplace."),
    30: ("Elmer P Klein",0,13,I,"high","Elmer P. Klein; official wartime records, period education and older occupation discovery",
         "Eleven Army entries use different middle data and two omit it. The university wartime alumni search does not corroborate the P. filing.",
         "Recover full P., first wartime posting and original work locality."),
    32: ("Oscar B Klein",0,5,I,"high","Oscar B. Klein, Oscar Klein and sergeant; wartime rosters and period-work discovery",
         "None of the five bare-name Army entries agrees with the printed B. Sergeant alone establishes neither service identity nor an earlier workplace.",
         "Find the full B., military branch and unit, and signed civilian history."),
    33: ("Ralph R Klein",2,23,I,"high","Ralph R. Klein; wartime archives, namesakes and period occupation searches",
         "Two Army name entries agree on R. Neither is connected by a field, birthplace or first duty; generic Klein records do not select a candidate.",
         "Obtain full R., original locality and an independent job or agency marker."),
    34: ("Samuel S Kleinberg",0,0,I,"medium","Samuel S. Kleinberg; OSS and wartime institutional archives, period civilian work",
         "Army name census returns no literal result. Contemporary institutional records with other initials or given names do not identify a workplace for this S. filing.",
         "Recover full S., contemporaneous spelling and earliest original employer or unit evidence."),
    36: ("William H Kleppinger",0,2,I,"high","William H. Kleppinger; archived university and regional papers, exact name and earlier employment",
         "Discovery of a Cornell alumni issue offers a matching-initial wartime lead, but the Army name entries use different middle initials. The source lead does not attach education or Army Air Forces duty to the index.",
         "Verify the full H., wartime branch and locality in Box 410 before comparing university and military records."),
    39: ("Jane Klieforth",0,0,I,"high","Jane Klieforth; Foreign Service Journal, wartime agency and historical occupational discovery",
         "A later Foreign Service notice identifies a same-name woman; the other person's diplomatic and OSS career does not identify Jane's own service or prewar job.",
         "Obtain Jane's signed name and prior occupational statement; do not draw an affiliation from Alexander’s record."),
    40: ("Max H Klieforth",0,0,R,"medium","Max H. Klieforth and Max Klieforth; wartime agency and period-employer discovery",
         "No literal Army finding. Same-surname diplomatic careers and records for Harold H. do not establish an alias or prior work for Max H.",
         "Read full H., earlier locality and first agency or employment on the original document."),
    41: ("Margette H Kliegel",0,0,R,"medium","Margette H. Kliegel; Margette Kliegel; spelling and wartime work discovery",
         "No literal Army result and no signed alternate name; similarly spelled people cannot replace Margette or establish a dated job.",
         "Check original spelling and full H., prior employer, and first wartime office."),
    42: ("Rose H Klima",0,0,I,"medium","Rose H. Klima and Rose Klima; archival documents, earlier occupation and regional press",
         "No literal Army result. A 1940 local newspaper discovery does not corroborate H. or a workplace; Klima mentions with other given names cannot establish a match.",
         "Find the complete H., signed work chronology and locality for the index entry."),
    44: ("William S Klimek",0,6,I,"high","William S. Klimek; exact field, wartime military and civilian occupation discovery",
         "There was no exact Army field hit and all six literal Army results disagree with S. A later burial lead does not establish the earlier career or resolve the field.",
         "Inspect the original field and full S., service branch and signed previous employment."),
    46: ("Dennis H Kline",0,0,I,"medium","Dennis H. Kline and Dennis Kline; wartime institutional and period employment discovery",
         "No literal Army result; later veteran and legal leads refer to different wars or middle names. No relevant dated workplace is attached to H.",
         "Find full H., original birth cohort or locality and pre-OSS employment statement."),
}

NEGATIVE_FIELDS = {1:"exact_eight_digit",13:"seven_digit_zero_padded_lead",29:"exact_eight_digit",44:"exact_eight_digit"}
EXTRA = {6:("kittredge",),10:("kjelstrup","nia","student"),22:("register",),30:("rochester",),39:("jane",)}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,252):
        raise ValueError("Use the pinned page 252 comparisons.")
    items={item["row"]:item for item in comparison["rows"] if item["page"]==252}
    for row,basis in NEGATIVE_FIELDS.items():
        if items[row]["comparison_basis"]!=basis or items[row]["matches"]:
            raise ValueError(f"Recheck field-negative row {row}.")
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=252 AND p.research_status='not_started' ORDER BY s.source_row_number
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("The unreviewed page 252 cohort changed.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=252",
             archival_identifier="RG 226, Entry A1-224, Boxes 408–411",locator="Printed p. 252, preserved names and filing details"),
        dict(army,key=P+"army",locator="Pinned Army name census and reviewed field-negative comparisons"),
        source(P+"kittredge",KITTREDGE,"Kittredge Family papers",None,"South Carolina Historical Society",None,
               "1228.0, PDF image 3; 1942–1944 correspondence locating Carola; another person’s career is not hers",B),
        source(P+"kjelstrup",KJELSTRUP,"Kjelstrup-A — Arne Kjelstrup","Norges Hjemmefrontmuseum",
               "Arkivportalen / Nasjonalarkivet","2024-06-22","Finding aid Kjelstrup-A: 1940 campaign and Kompani Linge from 1941",B),
        source(P+"nia",NIA,"The Heroes of Telemark",None,"Norwegian Industrial Workers Museum",None,
               "Kjelstrup biographical section and wartime grade; no link to the individual OSS personnel file",B),
        source(P+"student",GERMAN,"Meldungen aus Norwegen 1940–1945, vol. 1",
               "Edited by Stein Ugelvik Larsen, Beatrice Sandberg and Volker Dahm",
               "Oldenbourg Wissenschaftsverlag / Institut für Zeitgeschichte","2008",
               "August 1940 report, printed p. 87 (PDF image 173); describes technical student, not an employer",B),
        source(P+"register",FED_REG,"Federal Register, December 29, 1955","Securities and Exchange Commission",
               "Government Printing Office", "1955-12-29","Printed p. 10083, PDF image 69: separate Elizabeth M. and Frances A. entries, not employment",B),
        source(P+"rochester",ROCH,"University of Rochester Alumni Review, December 1943",None,"University of Rochester", "1943-12",
               "Wartime alumni directory, PDF images 13–18: occasional similarly named records, no corroborated Elmer P. entry",B),
        source(P+"jane",JANE,"The Foreign Service Journal, December 1966",None,"American Foreign Service Association","1966-12",
               "PDF image 4, deaths column: Jane Klieforth notice; does not list earlier work",B),
    ]
    attempts,updates=[],[]
    for row,pid,name,box,prior in rows:
        expected,agree,total,status,priority,query,why,follow=CASES[row]
        counts=census["counts_by_printed_row"][str(row)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior)!=(expected,agree,total,0):
            raise ValueError(f"Recheck name and baseline attempt at row {row}.")
        links=[d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRA.get(row,())}]
        audit=" Inspected source references: "+"; ".join(links)+"." if links else ""
        action=f"Box {box}: {follow}"
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 252/{row}, Box {box}: {query}. Index, Army census and bounded site-restricted archival discovery.",
            query_variant_type="index_army_and_historical_discovery_review",outcome="source_reviewed",sources_reviewed=2+len(links),
            research_notes=why+audit,rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=why,research_status=status,manual_review_required=True,
            archival_review_priority=priority,next_action=action))
    return dict(bundle_version=P+"v1",reviewer="Before OSS review: page 252 name census and unresolved cases",
                sources=[dict(doc,access_date=DATE) for doc in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
