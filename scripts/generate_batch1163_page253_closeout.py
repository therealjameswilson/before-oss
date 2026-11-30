"""Save bounded individual source reviews and next actions for the unlinked page 253 rows."""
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

P = "b1163-p253-close-"
OUT = ROOT / "research/evidence-page253-closeout_batch-1163_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Indexed spelling, agreeing initial, overall Army name results, disposition,
# bounded discovery family, evaluated limitation, next physical-file action.
CASES = {
    1: ("Hunnerd V Kline Jr.",0,0,R,"Hunnerd V. Kline Jr., Hunnerd Kline, wartime officer and work discovery",
        "No literal Army result or independent dated employer. The distinctive printed given name and suffix are not corrected to a different name.",
        "Request signed full name and V., commissioning branch, prior duty and civilian work statement."),
    2: ("Oliver J Kline",1,2,I,"Oliver J. Kline and Oliver Kline; original field, wartime name and civilian occupation",
        "No field hit even with bounded zero-padding. One Army name agrees on J.; the filing and that candidate share no independent marker.",
        "Verify the actual field type and complete J., first documented post or prior locality."),
    3: ("Paul W Kline",2,37,I,"Paul W. Kline; Army enumerations and wartime or occupational archives",
        "Two Army names agree with W., among 37 total. No independent source fixes which one belongs to the unnumbered filing.",
        "Obtain complete W., signed job history or locality and first posting."),
    8: ("Arthur J Klingon",1,1,I,"Arthur J. Klingon and Arthur J. Klingon Jr.; dated institutional and military sources",
        "One Army name agrees on J., but the six-character printed field is not matched. Georgia Tech lists a Jr. in 1948; no corroboration links the suffix or pre-OSS work to this filing.",
        "Check the original field and suffix, military branch and any dated work or school records."),
    9: ("Margaret E Klippstein",0,0,R,"Margaret E. Klippstein, Margaret Klippstein and Klipperstein as a search variant; contemporary directories",
        "No literal Army match. Period directory hits give other first names or unrelated Margaret entries; they cannot identify a named workplace.",
        "Get full E., signed spelling and dates and locality of civilian employment."),
    10: ("Burton C Klirtz",0,0,R,"Burton C. Klirtz and Burton Klirtz; official service and period-work searches",
        "No literal Army name result or corroborating civilian role. Different surname spellings remain search leads only.",
        "Read the original signature, resolve the printed spelling and recover the first employer or unit."),
    12: ("Joseph T Kloman",0,0,R,"Joseph T. Kloman and Joseph Kloman; military, wartime archives and prewar work",
        "No exact Army name result. The documented Erasmus Kloman career in a separate filing is not evidence about Joseph.",
        "Check complete T., place and first dated role; keep the two Kloman dossiers separate."),
    17: ("Mitchell S Klubowicz",0,0,I,"Mitchell S. Klubowicz and Mitchell Klubowicz; protected field and civilian or wartime sources",
        "The exact-field comparison was negative. Walter's rare surname and reported service do not document Mitchell’s own identity or employment.",
        "Check the signed Mitchell filing and original field; seek a military or employer document independent of Walter’s."),
    22: ("Arline Knapp",0,1,I,"Arline Knapp and Arlene as a search variant; wartime evidence and period civilian chronology",
        "The Army census has one bare-name result. Later namesake notices and a similarly named northern New York profile do not verify the unnumbered OSS filing.",
        "Get complete signature and locality, and distinguish the original date and nature of earlier employment."),
    23: ("Francis E Knapp Jr.",1,8,I,"Francis E. Knapp Jr. and unsuffixed searches; exact field, war files, civilian chronology",
        "No exact field hit and one Army name agrees on E. It does not establish that the printed Jr. suffix belongs to that particular candidate.",
        "Inspect the original exact field and signed suffix, then trace first Army or civilian role."),
    24: ("Jule D Knapp",0,0,I,"Jule D. Knapp and Jule Knapp; Army comparison and Wisconsin archives",
        "An exact Army field hit was not found. The Wisconsin regents minutes give a same-name university appointment in 1948, not a pre-OSS employment record.",
        "Find original field and prewar or wartime signed job history, and verify whether the 1948 name is the same person."),
    25: ("Julia G Knapp",0,0,R,"Julia G. Knapp, Julia Knapp; wartime and earlier-work discovery",
        "No literal Army result or contemporary organization naming Julia with an independent G. link. Jule D. Knapp is a distinct printed filing.",
        "Find complete G., earlier office, work location and first appointment date."),
    27: ("Larue Knapp Jr.",0,1,I,"Larue Knapp Jr., La Rue Knapp; wartime rosters, original field and earlier work",
        "No hit in the bounded seven-character comparison. The bare-name Army result does not by itself establish the printed Jr., independent location or employment.",
        "Verify field type, full signed name and suffix, then first posting or civilian work."),
    28: ("Robert H Knapp",10,97,I,"Robert H. Knapp and Robert Knapp; Army census, earlier Harvard and wartime institutional work",
        "Ten Army entries agree on H. Harvard rumor-research accounts using Robert Knapp without a corroborating initial or wartime personnel link do not identify this filing.",
        "Identify full H., locality or original office and compare with dated independent records before attributing any scholarship or employer."),
    30: ("Oliver D Knauth",0,0,I,"Oliver D. Knauth and Oliver Knauth; exact names, contemporary agency and federal publications",
        "The 1958 Congressional Record gives a same-name author, but does not establish his previous work or identify the OSS filing. A modern legal author is also a namesake lead only.",
        "Obtain expanded D., age cohort and signed wartime history; compare the bibliographic trail only after corroboration."),
    31: ("Robert H Kneal",0,0,I,"Robert H. Kneal; exact field, wartime sources, banking publications",
        "No exact field or literal Army match. The trade magazine names a banker in the 1950s; it does not establish a bank job before OSS or link the two records.",
        "Get original field and expanded H., then compare locality and dated civilian work or service."),
    34: ("John A Kneipp",0,0,R,"John A. Kneipp and John Kneipp; period records, Forest Service holdings and earlier work",
        "The six-character field is outside the exact Army comparison. Forest Service discovery finds other initialized names; that institution cannot be assigned from surname alone.",
        "Verify original protected field label, full A., work locality and prior duty or agency."),
    35: ("John J Kneist",0,0,R,"John J. Kneist and John Kneist; WWII archives, historical directories and work",
        "No literal Army name result or dated institutional record that corroborates the middle J. and his own civilian work.",
        "Recover original full J., historical locality and dated appointment or employer."),
    40: ("Dean C Knight",1,5,I,"Dean C. Knight; protected field and wartime employer discovery",
        "No bounded padded field hit; one Army name agrees with C. A later census lead lacks an independent link and does not prove his earlier work.",
        "Identify the original field type, full C., first unit and contemporaneous occupation statement."),
    41: ("Hale H Knight",0,1,I,"Hale H. Knight and Hale Knight; lieutenant, civilian work and wartime organizations",
        "The only literal Army name result uses different middle data. The six-character index field does not authorize a padded enlistment match.",
        "Verify the actual field label, complete H., branch, commission and assignment dates."),
    43: ("Harry Knight",0,29,I,"Harry Knight; period archives and civilian occupation discovery",
        "Twenty-nine bare-name Army results and further press namesakes cannot identify the unnumbered filing without a locality, full name or branch.",
        "Find signed complete name and independent locality and employer or unit. Do not copy any Knight neighbor’s career."),
    45: ("Lenore G Knight",0,0,R,"Lenore G. Knight and Lenore Knight; wartime work and earlier institutional records",
        "No literal Army entry. Available surname and first-name leads do not corroborate the G. or a dated role belonging to this filing.",
        "Find the full G., prior employer or school, wartime office and contemporaneous name variants."),
    46: ("Lewis R Knight",1,18,I,"Lewis R. Knight and Lewis Knight; official archives, dated work and namesake disambiguation",
        "One Army name agrees with R.; no independent field, locality or dated duty corroborates that person.",
        "Get full R., locality, branch or earlier firm from the signed personnel history."),
}
NEGATIVE={
    2:"seven_digit_zero_padded_lead",17:"exact_eight_digit",23:"exact_eight_digit",
    24:"exact_eight_digit",27:"seven_digit_zero_padded_lead",31:"exact_eight_digit",40:"seven_digit_zero_padded_lead",
}
EXTRA={8:("gt",),24:("uw",),28:("harvard",),30:("cr",),31:("bank",),34:("forest",)}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,253):
        raise ValueError("Use the pinned page 253 comparisons.")
    items={item["row"]:item for item in comparison["rows"] if item["page"]==253}
    for r,basis in NEGATIVE.items():
        if items[r]["comparison_basis"]!=basis or items[r]["matches"]:
            raise ValueError(f"Recheck the negative comparison for row {r}.")
    rows=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=253 AND p.research_status='not_started' ORDER BY s.source_row_number
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("The unreviewed page 253 cohort changed.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=253",
             archival_identifier="RG 226, Entry A1-224, Boxes 411–412",locator="Printed p. 253; each printed filing retained"),
        dict(army,key=P+"army",locator="Pinned Army name census and negative field-match matrix"),
        source(P+"gt","https://repository.gatech.edu/server/api/core/bitstreams/632b6277-a3c3-4703-85cb-ddac3af6f3ff/content#page=135",
               "The 1948 Blue Print",None,"Georgia Institute of Technology","1948","PDF image 135, Arthur J. Klingon Jr.; no pre-OSS appointment",B),
        source(P+"uw","https://asset.library.wisc.edu/1711.dl/YGST7MYFKFSR68Q/E/file-e347c.pdf?dl=#page=34",
               "Board of Regents meeting minutes",None,"University of Wisconsin Libraries","1948",
               "PDF image 34; names Jule D. Knapp for September 1948, not the earlier period",B),
        source(P+"harvard","https://behavioralscientist.org/loose-lips-the-psychology-of-rumor-during-crisis-coronavirus/",
               "Loose Lips: The Psychology of Rumor During Crisis","Cathy Faye","Behavioral Scientist","2020",
               "Names a Robert Knapp with Harvard, but gives no corroborating indexed identity",C),
        source(P+"cr","https://www.govinfo.gov/content/pkg/GPO-CRECB-1958-pt8/pdf/GPO-CRECB-1958-pt8-1.pdf#page=61",
               "Congressional Record, Senate: How to Break the Disarmament Deadlock",None,"Government Printing Office","1958",
               "Printed p. 9841, PDF image 61, attributed authorship; no pre-OSS role",B),
        source(P+"bank","https://fraser.stlouisfed.org/files/docs/publications/nfr/mcbanker/midcontinentbanker_195703.pdf#page=68",
               "Mid-Continent Banker, volume 53, no. 3",None,"Federal Reserve Bank of St. Louis / FRASER","1957-03",
               "PDF image 68; later same-name banking entry, no earlier career proof",C),
        source(P+"forest","https://www.nps.gov/articles/000/guide-to-the-national-park-service-oral-history-collection.htm",
               "Guide to the National Park Service Oral History Collection",None,"National Park Service",None,
               "Subseries II.A; surname finding lead, no matching John A. career",B),
    ]
    attempts,updates=[],[]
    for r,pid,name,box,prior in rows:
        expected,agree,total,status,query,why,follow=CASES[r]
        counts=census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior,box) != (
            expected,agree,total,0,411 if r<=20 else 412
        ):
            raise ValueError(f"Recheck baseline facts at row {r}.")
        extras=[d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRA.get(r,())}]
        note=why+(" Reviewed sources: "+"; ".join(extras)+"." if extras else "")
        action=f"Box {box}: {follow}"
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"Printed p. 253/{r}: {query}.",
            query_variant_type="army_name_census_and_official_source_discovery",outcome="source_reviewed",sources_reviewed=2+len(extras),
            research_notes=note,rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",identity_evidence=why,
            research_status=status,manual_review_required=True,archival_review_priority="high" if status==I else "medium",next_action=action))
    return dict(bundle_version=P+"v1",reviewer="Before OSS review: page 253 namesake and archival triage",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
