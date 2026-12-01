"""Close the remaining page 268 profiles without promoting uncorroborated matches."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P="b1178-p268-close-"
OUT=ROOT / "research/evidence-page268-closeout_batch-1178_2026-11-30.json"
I,R="needs_identity_review","requires_archival_review"
NYROSTER="https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-l"

# Literal given-and-family-name count, then printed middle agreement.
HELD={
    2: ("Dorothy L Laughlin",435,(0,0),I,"Dorothy L. Laughlin, Dorothy Laughlin, census and wartime civilian work",
        "No literal Army candidate. A 1940 Missouri census index yields an uninitialized Dorothy Laughlin, not an independent link to the initialized CAF-5 docket. The nearby Clarence Laughlin file cannot transfer a family relationship, employer, or location.",
        "Recover the signed full L., first workplace and locality before using the census or regional directories.",()),
    3: ("Wayne E Laughman",435,(1,1),I,"Wayne E. Laughman, Wayne Eugene Laughman, Laughman/Laughlin, wartime rosters",
        "The sole literal Army name agrees on E., but the index supplies no protected field. Two modern notices describe different possible cohorts, including a later namesake whose Ohio employment cannot be projected back. No prior work is assigned from a name alone.",
        "Use the original technical-grade folder for birth cohort, complete middle name, branch and signed prior work.",()),
    4: ("Irving F Lauman",435,(0,0),I,"Irving F. Lauman, Laumann, historical radio and dated workplace sources",
        "A 1936 amateur radio call book has the exact initialized name. It records amateur participation, not a professional radio job. A 1949 event listing is later and does not independently establish the OSS civilian or a prior employer.",
        "Recover the original hiring locality and full middle name. Verify the radio identity and civilian job separately.",("lauman-radio",)),
    6: ("Ricardo G Laurel",436,(0,0),R,"Ricardo G. Laurel, Ricardo Laurel, La Urel variants; Philippine and U.S. archives",
        "No literal Army result. Searches of war and Philippine history did not verify an exact initialized identity. People named Laurel in those records do not supply this unnumbered individual’s nationality, official position, or employer.",
        "Verify signed full name and personnel status, then seek the dated prior posting or civilian work in the documented jurisdiction.",()),
    8: ("Ralph F Laurin",436,(0,0),I,"Ralph F. Laurin and Ralph Laurin/Lauren; Navy enlisted muster, civilian trade",
        "The short Army comparison is negative and the literal census is empty. That is not a Navy muster check. Other wartime Laurin or Lauring names and later listings do not corroborate this initialized S2C record.",
        "Obtain the original Navy rating, field type and first ship or shore duty before comparing dated civilian records.",()),
    9: ("Gilbert CSP Laursen",436,(0,0),R,"Gilbert Laursen, Gilbert Larsen, Lāursen; naval grade and displaced field review",
        "The page prints CSP in the middle-name column and a number-like value in the grade column. These fields are not independent proof of a naval grade or a middle name. A naval-paper OCR hit puts Gilbert and Laursen on separate entries.",
        "Check the original docket and muster-roll headings before reclassifying the fields; record an earlier workplace only after confirming identity.",("laursen-navy-paper",)),
    15: ("Vincent E Lavallee",436,(2,0),I,"Vincent E. Lavallee, LaVallee, La Vallée; staff sergeant and wartime rosters",
         "No exact Army field result, and both literal name candidates have different middle portions. A 27th Division record instead names Gerard E. LaVallee. That roster cannot establish Vincent’s military posting or civilian job.",
         "Verify the full E., branch and field in the signed dossier before using military or work records.",("lavallee-ny",)),
    19: ("Albert H Lavigne",436,(8,2),I,"Albert H. Lavigne, Albert H. La Vigne, Army lieutenant and prewar work",
         "Two of eight Army names agree on H., but the padded comparison did not corroborate either. POW and casualty sources name other Lavigne officers. They do not establish this person’s branch, unit or work.",
         "Get the original commission, full H. and field type. Use locality or another corroborating record to distinguish the earlier role.",()),
    20: ("Victor Lavinskas",436,(1,0),I,"Victor Lavinskas; federalized 165th Infantry, lieutenant roster and prior civilian work",
         "An official New York military museum register names Victor Lavinskas in the 165th Infantry. The OSS operational roster lists Lt. V. Lavinskas and the index gives the distinctive full name and lieutenant grade. The Army comparison does not reconcile the shorter index field to the enlisted record or document the intervening commission; the 1940 military assignment is shown as a qualified match.",
         "Verify the original commission and effective OSS transfer and compare both field types; determine whether another posting intervened and obtain a signed civilian-work statement.",("lavinskas-og",)),
    22: ("Elsie I Law",438,(0,0),R,"Elsie I. Law, Elsie Law, civilian applications and prewar directory",
         "No exact literal Army name. Later namesake discoveries are neither an early civilian appointment nor an identity match. The original box is 438, separate from most of the adjacent Law listings.",
         "Request Box 438 for the signed I., hiring locality and dated prior workplace before adopting a directory match.",()),
    23: ("Louis Law",437,(2,0),I,"Louis Law, Lewis Law, Louis K. Law as a search variant; civilian or interpreter context",
         "The two literal names have no printed middle or protected field to test. Wartime occupation searches returned unrelated people or the word law as a field. The civilian grade does not identify an interpreter, lawyer or workplace.",
         "Recover the original full name, hiring date, employer and any documented alternate form; do not infer profession from the surname.",()),
    24: ("Edward J Lawler Jr.",437,(14,5),I,"Edward J. Lawler Jr., Edward J. Lawlor and bare surname variants; lieutenant and Army rosters",
         "Five of 14 Army literal names agree on J. The short field is outside the exact Army comparison. The New York register’s bare Edward Lawler does not independently supply J. and Junior or tie the earlier unit to this lieutenant.",
         "Confirm the full J., suffix, commission and field type from Box 437, then use a second document to corroborate military or civilian work.",("lawler-edward-ny",)),
    25: ("Fay H Lawler",437,(1,0),I,"Fay H. Lawler; wartime interpretation, China–Burma–India and Fay Harland Lawler",
         "The Army medical history identifies an exact initialized civilian interpreter working with the Chinese 10th Engineer Regiment. The indexed civilian lacks an independent first-assignment link or a date allowing the interpretation to be placed before OSS. A separate missionary history names a young Fay Harland Lawler, not an adult employee of his parents’ mission.",
         "Request the signed full name and recruitment dates in Box 437. Compare a dated interpreter appointment and the original OSS file before assigning national service, a paymaster or previous employment.",("lawler-amed","lawler-mission")),
    27: ("Mary M Lawler",437,(1,0),I,"Mary M. Lawler and Lawlor; period civilian offices and historical newspapers",
         "The single literal Army name disagrees on M. A much later same-name reporter and other directory hits do not establish the wartime CAF-7 identity or an early job.",
         "Verify the signed middle name, work location and previous employers before adopting any journalism or civil-service history.",()),
    29: ("Clifford W Lawrence",437,(10,1),I,"Clifford W. Lawrence, Army private, historical employment and casualty sources",
         "One of ten literal Army names agrees on W.; the exact field comparison returned none. Searches returned other Clifford W. names and broad Lawrence military references, not this indexed private’s civilian workplace.",
         "Verify the original field, full W., branch and earlier locality before attaching an enlistment or job.",()),
    30: ("James F Lawrence",437,(203,6),I,"James F. Lawrence, James F. Lawrence Jr.; lieutenant-colonel and early military assignment",
         "Six of 203 literal Army names agree on F. The short field is outside the exact Army comparison. The Marine history identifies James F. Lawrence Jr. in a later conflict; the surname and rank family alone are insufficient to adopt that career.",
         "Verify commission and suffix, determine branch and prior military posting and use at least two independent identifiers for a common name.",("lawrence-marines",)),
    31: ("Kathryn M Lawrence",437,(0,0),R,"Kathryn M. Lawrence, Catherine or Katherine variants; civilian directories and war office papers",
         "The literal Army census is empty. Different Kathryn/Katherine spellings and contemporary civilian records do not independently identify this exact CAF-3 filing. Do not classify an employer from a common surname.",
         "Check the signed spelling and full M., locality and employment start or separation dates.",()),
    32: ("Marjie L Lawrence",437,(0,0),I,"Marjie L. Lawrence, Marjie Lawrence and Marjorie variants; British and U.S. archives",
         "No literal Army entry. The UK finding aid places a Marjie Lawrence in a later dramatic cast, not in a wartime posting. A commonly found later actor biography cannot establish the indexed L. or pre-OSS employment.",
         "Obtain the original full L., birth cohort and wartime hiring office; do not conflate the separate Marjorie E. record.",("lawrence-drama",)),
    33: ("Marjorie E Lawrence",437,(0,0),I,"Marjorie E. Lawrence, Margery and other spelling variants; civilian occupation and directories",
         "No literal Army candidate. Various exact-initial civil names and a prominent same-name performer lack an independent link to this CAF-5 filer. The unnumbered Marjie L. entry does not identify her.",
         "Use original full E., work locality and prior-appointment records; keep namesake histories separate.",()),
    34: ("Paul M Lawrence",437,(49,4),I,"Paul M. Lawrence, Paul Lawrence, second lieutenant; Army and directory history",
         "Four of 49 literal Army names agree on M.; the padded field does not corroborate them. A 1964 local directory names a Paul M. Lawrence but does not establish identity or a job before OSS.",
         "Verify the first commission and complete M. in Box 437; obtain another identifying marker and the signed previous-work statement.",("lawrence-millburn",)),
    35: ("Richard L Lawrence",437,(72,5),I,"Richard L. Lawrence, Navy lieutenant commander and earlier employment; separate Richard A.",
         "Five of 72 Army literal names agree on L., but the five-character field is outside the tested formats. Branch or employment cannot be deduced from Richard A.’s different printed middle or Army comparison. Navy name discoveries did not resolve this case.",
         "Compare the original Richard L. naval commission and earliest duty with other Richard L. officers; leave the Richard A. record separate.",()),
    38: ("Thomas U Lawrence",437,(62,1),I,"Thomas U. Lawrence, Thomas Lawrence, U. spelling variants; first work and wartime records",
         "One of 62 literal names agrees on U. The unnumbered index provides no independent field or location linking that return to OSS. Bare-name historical records are not corroboration.",
         "Recover full U. and dated hiring or branch evidence before evaluating period civilian occupations.",()),
    39: ("Walter S Lawrence",437,(53,2),I,"Walter S. Lawrence, U.S. Navy specialists and historical occupational sources",
         "Two of 53 literal Army names agree on S.; the shortened comparison has no result. A Navy directory contains matching fragments in separate names and does not test the protected field. Printed SP P 1C is not a prior civilian employer or posting.",
         "Confirm the original rate, branch and ship or shore assignment, then inspect the signed civilian-work chronology.",("lawrence-navy-dir",)),
    40: ("Annie S Lawson",437,(2,1),I,"Annie S. Lawson; Women’s Army Auxiliary Corps and WAC, military and civilian work",
         "One of two literal Army names agrees on S.; the bounded literal A-prefix probe found no corroborated candidate. Neither the index grade nor the search result establishes an earlier Auxiliary Corps posting or named employer.",
         "Verify the original prefix and complete S., signed first duty and dated prior workplace rather than using an unlinked name result.",()),
    44: ("Robert W Lawson",437,(145,12),I,"Robert W. Lawson, civilian federal work and named academic or trade candidates",
         "Twelve of 145 literal Army names agree on W. A bibliographic record for a same-name translator and a trade history’s exact-initial namesake do not link to the wartime civilian. Robert G. is a different printed dossier.",
         "Recover the complete W., locality and signed hiring information and do not borrow a prior role from Robert G.",()),
    46: ("William E Lawson",437,(187,24),I,"William E. Lawson, second lieutenant, commission registers and earlier work",
         "Twenty-four of 187 literal names agree on E. The short field was not used for an exact comparison. The different William C. Army candidate and named casualties or later rosters are not independent corroboration.",
         "Verify branch, full E., and dated first duty in the original Box 437 file before selecting an earlier employer or assignment.",()),
}


def build(db,comparison,census,waac,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,268) or (
        waac["bulk_file_sha256"],waac["bulk_records_scanned"],waac["source_page"])!=(*pin,268):
        raise ValueError("Use the pinned page 268 corpus and comparison evidence.")
    if tuple(waac[k] for k in ("row_start","row_end","eligible_index_rows","waac_printed_prefix_fields_considered",
                                "waac_printed_prefix_name_agreements","identity_candidates_total"))!=(40,40,1,1,0,0):
        raise ValueError("Re-adjudicate the bounded row 40 A-prefix comparison.")
    by_row={r["row"]:r for r in comparison["rows"] if r["page"]==268}
    for row in (8,15,19,20,29,34,39):
        item=by_row[row]
        basis="exact_eight_digit" if row in (15,29) else "seven_digit_zero_padded_lead"
        if (item["comparison_basis"],item["shared_identifier"],item["matches"])!=(basis,False,[]):
            raise ValueError(f"Recheck field comparison for 268/{row}.")
    remaining=db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=268 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining}!=set(HELD):
        raise ValueError("Recheck the outstanding page 268 cohort.")
    for group in ("p268-richard-lawrence-b619","p268-robert-lawson-b619","p268-william-lawson-b619"):
        if db.execute("SELECT count(DISTINCT person_id) FROM person_entities WHERE possible_duplicate_group=?",
                      (group,)).fetchone()[0]!=2:
            raise ValueError(f"Recheck separate original dossiers in {group}.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=268",
             archival_identifier="RG 226, Entry A1-224, Boxes 435–438",locator="Printed p. 268; original name, box and grades"),
        dict(army,key=P+"army",locator="Pinned bounded field, A-prefix and literal name comparisons; protected fields withheld"),
        source(P+"lauman-radio","https://leehite.org/callbooks/Spring_1936_Radio_Amateur_Callbook.pdf#page=177",
               "Radio Amateur Call Book Magazine, Spring 1936",None,"Radio Amateur Call Book Magazine / digital reading copy","1936",
               "PDF image 177, exact initialized amateur listing; not an employer record",C),
        source(P+"laursen-navy-paper","https://ufdcimages.uflib.ufl.edu/AA/00/03/12/77/00014/AA00031277_00014.pdf#page=3",
               "The Indian, U.S. Naval Base newspaper",None,"University of Florida Digital Collections",None,
               "Image 3, separate Laursen and Gilbert entries; not independent corroboration",C),
        source(P+"lavallee-ny",NYROSTER,"27th Infantry Division World War Two federalized personnel, L",None,
               "New York State Military Museum and Veterans Research Center",None,
               "Gerard E. LaVallee, a different first name; contextual rejection only",A),
        source(P+"lavinskas-ny",NYROSTER,"27th Infantry Division World War Two federalized personnel, L",None,
               "New York State Military Museum and Veterans Research Center",None,
               "Victor Lavinskas entry, Company G, 165th Infantry; documented dates October 14, 1940 to June 6, 1943",A),
        source(P+"lavinskas-og","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel",
               None,"OSS Operational Groups historical website",None,
               "Greek group roster entry for Lt. V. Lavinskas; corroborates abbreviated wartime name and grade, not Army identifiers",C),
        source(P+"lawler-edward-ny",NYROSTER,"27th Infantry Division World War Two federalized personnel, L",None,
               "New York State Military Museum and Veterans Research Center",None,
               "Edward Lawler entry does not supply the printed middle initial or suffix",A),
        source(P+"lawler-amed","https://achh.army.mil/history/book-wwii-crisisfleeting-booktwo/",
               "Crisis Fleeting: Original Reports on Military Medicine in India and Burma in the Second World War",None,
               "U.S. Army Medical Department Center of History and Heritage",None,
               "Book Two, note 61 and biographical register; Fay H. Lawler, British civilian interpreter with Chinese 10th Engineer Regiment",A),
        source(P+"lawler-mission","https://biblicalstudies.org.uk/pdf/ajps/ajps-14-1_108.pdf#page=21",
               "Asian Journal of Pentecostal Studies, vol. 14, no. 1",None,"Asian Journal of Pentecostal Studies","2011",
               "PDF image 21 and adjacent photograph; Fay Harland Lawler as a child, not adult employment",C),
        source(P+"lawrence-marines","https://www.marines.mil/Portals/1/Publications/Frozen%20Chosin%20US%20Marines%20at%20the%20Changjin%20Reservoir%20%20PCN%2019000410000_6.pdf#page=19",
               "Frozen Chosin: U.S. Marines at the Changjin Reservoir",None,"History and Museums Division, U.S. Marine Corps",None,
               "PDF image 19 identifies a later James F. Lawrence Jr.; not a verified index identity",B),
        source(P+"lawrence-drama","https://discovery.nationalarchives.gov.uk/download/GB%201456%20HAWKESWORTH#page=45",
               "John Hawkesworth papers: finding aid",None,"The National Archives (UK) Discovery",None,
               "PDF image 45, later drama cast; not a wartime position",B),
        source(P+"lawrence-millburn","https://www.digifind-it.com/millburn/data/cd/1964.pdf#page=1094",
               "Millburn area city directory, 1964",None,"Millburn Public Library local history", "1964",
               "PDF image 1094, same-initial namesake decades after OSS",C),
        source(P+"lawrence-navy-dir","https://www.usmcu.edu/Portals/218/HD/Lineal%20Lists/1923.pdf#page=10",
               "Navy Directory, Active List",None,"Marine Corps University / U.S. Navy","1923",
               "PDF image 10; search hit spans different sailor names, not evidence for Walter S. Lawrence",A),
    ]
    orgs=[dict(key=P+"165th-co-g",canonical_name="Company G, 165th Infantry Regiment (U.S. Army)",
               historical_name="Co G, 165th Infantry",organization_type="infantry company",sector="military",
               country="United States",normalization_notes="Use federalized company and regiment as recorded; do not infer a station or later operational group.")]
    cases={}
    for row,(name,box,expected,status,_,reason,action,refs) in HELD.items():
        count=census["counts_by_printed_row"][str(row)]
        if (sum(count.values()),count.get("middle_agrees",0))!=expected:
            raise ValueError(f"Recheck name census for 268/{row}.")
        identity="probable" if row==20 else "ambiguous" if status==I else "unresolved"
        cases[row]=(name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {action}",("army",*refs),[])
    cases[20][-1].append(result("165th-co-g","Co G, 165th Infantry","Federalized enlisted soldier (candidate)",
        "military_assignment","medium",A,
        "Register gives October 14, 1940 and June 6, 1943; no transfer order inspected","documented_prewar",
        "The New York State Military Museum’s register lists a Victor Lavinskas with Company G of the 165th Infantry and gives an October 1940 enlistment.",
        "The dates are the register’s enlistment and separation fields, not independently verified tenure or transfer dates. The abbreviated OSS roster does not establish the corresponding commission or whether this was the last assignment before OSS.",
        ("lavinskas-ny",),("lavinskas-og",),start="1940-10-14",end="1943-06-06"))
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=268,
               reviewer="Before OSS: dated National Guard record, original field layout and individual archival referrals")
    urls={s["key"][len(P):]:s["stable_url"] for s in docs}
    for attempt in b["research_attempts"]:
        row=int(attempt["key"].rsplit("-",1)[1])
        query,reason=HELD[row][4:6]
        attempt.update(query_text=f"Printed p. 268/{row}: {query}; official index and bounded Army context.",
                       query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
        refs=[urls[k] for k in cases[row][9] if k!="army"]
        if refs:
            attempt["research_notes"]+=" Reviewed context: "+"; ".join(refs)+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census","waac-scan"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.waac_scan.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
