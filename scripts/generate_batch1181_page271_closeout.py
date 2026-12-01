"""Save the remaining page 271 review outcomes without promoting discovery hits."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1181-p271-close-"
OUT = ROOT / "research/evidence-page271-closeout_batch-1181_2026-11-30.json"
REVIEWER = "Before OSS: dated film credit, wartime college directory and individual archive referrals"
I,R = "needs_identity_review","requires_archival_review"
AFI = "https://catalog.afi.com/Catalog/moviedetails/27149"
DA = "https://archive.dartmouthalumnimagazine.com/article/1945/8/1/dartmouth-war-directory"

# Indexed name, box, literal Army name counts and agreeing middles, disposition,
# search families, determination from inspected evidence, next archival question, source keys.
HELD = {
    1: ("Richard H Lee",442,(201,28),I,"Richard H. Lee / Richard Lee; officer and prior civilian records",
        "Twenty-eight of 201 literal Army names agree on H. There is no short-field hit or another independent marker selecting a record. The bare Richard Lee row is separate.",
        "Verify full H., locality and first commission or hiring office; do not select a wartime workplace from name alone.",()),
    2: ("Richard Lee",442,(201,0),I,"Richard Lee; uninitialed Army, Allied and occupational sources",
        "There are 201 literal Army names and no printed middle to distinguish them. The short comparison did not corroborate any candidate; other Richard Lee wartime records provide no second identifier.",
        "Obtain the complete signed name, duty locality and previous-work chronology. Keep the Richard H. row distinct.",()),
    4: ("Shirley Lee",442,(3,0),I,"Shirley Lee; wartime civilian hiring, OSS and period work",
        "Three literal Army names agree at the given-and-family level only. Online film and other same-name results do not corroborate the indexed person or establish a wartime job.",
        "Verify complete name and first duty or hiring office before comparing earlier work or military records.",()),
    5: ("Sylvia S Lee",442,(0,0),R,"Sylvia S. Lee / Sylvia Lee / Sylvia Shorter Lee; dated civilian and institutional records",
        "No literal Army match; that is not a civilian service check. A local historian with a similar name appeared as a lead but could not be linked to the hiring file or used as employment evidence.",
        "Find the full S., occupation at application and work location in the signed dossier.",()),
    7: ("Thomas B Lee",442,(194,5),I,"Thomas B. Lee / Thomas Lee; military or civilian role before OSS",
        "Five of 194 literal Army names agree on B. General roster and period directory matches do not resolve this common name or date earlier employment.",
        "Use the full B., duty locality and a second independent identifier; obtain the signed work statement.",()),
    8: ("Tuck Hip Lee",442,(3,2),I,"Tuck Hip Lee / Tuck H. Lee; wartime records and earlier employment",
        "Two of three literal records match the printed middle's first letter, not necessarily the complete Hip spelling. Bare-name returns do not independently establish an identity, birthplace, or workplace.",
        "Inspect signed name and variant forms, earlier occupation and first assignment. Do not reconstruct an original-script name without evidence.",()),
    9: ("Wilbur E Lee",442,(21,1),I,"Wilbur E. Lee / Wilbur Lee; service chronologies and civilian work",
        "Only one of 21 literal Army names agrees on E. No independently corroborated field or assignment connects it to the printed index; later service and namesake lists are not earlier employment.",
        "Verify full E., first service or civilian office and locality before choosing among the similar dossiers.",()),
    10: ("William M Lee",442,(663,31),I,"William M. Lee / William Lee; wartime and civilian sources",
         "Thirty-one of 663 literal Army names agree on M. Broad wartime and directory results do not provide the required independent markers or a dated employer.",
         "Obtain the full M., first duty and a separate locality or date marker from the original filing.",()),
    11: ("Herbert I Leeds",442,(1,0),I,"Herbert I. Leeds / Herbert Leeds; film trade and Army service records",
         "The AFI catalog records Herbert I. Leeds as director of a January 1942 Twentieth Century-Fox production. The exact initialized name is distinctive, but the literal Army candidate does not agree on the middle information and no independent military link was established. The film credit is shown only as a possible match.",
         "Verify complete I., commission and documentary linkage to film work before treating any studio as an employer.",("leeds-afi",)),
    12: ("Joseph R Leeds",442,(2,0),I,"Joseph R. Leeds / Joseph Leeds; military officer records and dated work",
         "Neither of two literal Army names agrees on R. Commission and military context searches do not identify this lieutenant-colonel’s signed full name or a prior workplace.",
         "Verify full R., commissioning branch, place and effective dates; do not associate other Leeds dossiers.",()),
    14: ("Luther Leeger",442,(1,0),I,"Luther Leeger / Luther L. Leeger; Dartmouth, Army wartime directory and earlier study",
         "Dartmouth's August 1945 directory lists Luther L. Leeger in the Army. It is a plausible distinctive-name match, but the index does not give the middle and the directory does not date pre-OSS registration, Army entry, or earlier paid work.",
         "Obtain the signed full name and first service date; compare a dated Dartmouth registrar record instead of treating a class year as proof of pre-OSS attendance.",("leeger-dartmouth",)),
    15: ("Edward J Leestma",442,(0,0),R,"Edward J. Leestma / Edward Leestma; period records and occupation",
         "No literal Army candidate. Much later professional namesake results do not supply an early work history or identify the indexed person.",
         "Confirm signed full J., date cohort and work locality before reviewing a profession or employer.",()),
    16: ("Joseph F Leete",442,(0,0),R,"Joseph F. Leete / Joseph Leete; wartime and earlier civilian searches",
         "No literal Army record. War and directory results for other Leete names do not independently identify the F. or any earlier employer.",
         "Recover full F., wartime hiring or commission dates and the signed prior-work statement.",()),
    17: ("William J Leete",442,(1,1),I,"William J. Leete / William Leete; Army and Navy histories, civilian work",
         "The one literal Army name agrees on J. The published naval and casualty search leads do not independently connect that name to this index dossier. No military assignment or occupation transfers from a bare candidate.",
         "Match the signed J. and protected field to the correct branch, locality and first posting before selecting an earlier work record.",()),
    20: ("Robert J Lefebvre",443,(7,2),I,"Robert J. Lefebvre / LeFebvre / Lefèvre; wartime records and civilian directories",
         "Two of seven literal Army names agree on J. Later commemoration and occupational namesakes do not corroborate this precise wartime identity. Lefedvre is a separate printed name.",
         "Confirm complete J., branch and duty locality; do not borrow the neighboring Lefedvre record or its rejected match.",()),
    22: ("Andre LeFevre",443,(0,0),I,"Andre LeFevre / André Lefèvre / André Le Fèvre; French Allied archive variants",
         "No literal Army candidate. Wartime French surname and archive returns do not establish a distinctive identity, national service or employer for the original indexed spelling.",
         "Verify signed spelling and documented nationality or branch; compare Allied orders and the employment statement.",()),
    23: ("Kate C Lefferts",443,(0,0),I,"Kate C. Lefferts / Kate Lefferts; civilian wartime work and archival correspondents",
         "No literal Army candidate. Later art and museum records cannot identify the middle information and early civilian appointment independently. No institution or salary is attributed from those results.",
         "Check full C., hiring location and previous job in the signed dossier before matching an institutional biography.",()),
    24: ("Bernard S Leffler",443,(1,0),I,"Bernard S. Leffler / Bernard Leffler; Army, civilian and period employment",
         "The exact Army field returned no candidate and the sole literal Army name has different middle information. General location and history results do not corroborate a job.",
         "Verify the fields and full S., first duty and dates before using a historical directory.",()),
    26: ("Herbert P Lefler",443,(1,1),I,"Second Herbert P. Lefler entry; full P., short field and civilian work",
         "The short comparison does not corroborate this original row. Its exact same-name neighbor at row 25 independently matches a different printed field. Its shipping category is not evidence for this dossier.",
         "Compare the signed forms and field types for both Herbert P. Lefler rows in Box 443. Retain them independently unless duplication is proven.",()),
    27: ("Odell C Leftwich",443,(0,0),R,"Odell C. Leftwich / Odell Leftwich; earlier wartime and civilian records",
         "No literal Army record. Wider military and aviation references returned no corroborated match to C. or a dated prior workplace.",
         "Check the signed full name, locality and appointment; request signed civilian or branch history.",()),
    28: ("Louis A Legalvez",443,(0,0),I,"Louis A. Legalvez / Louis A. Lecalvez / Le Calvez; linked original dossiers",
         "The same printed protected field appears with Louis A. Lecalvez at p. 270/4 in Box 440. The short comparison is negative and the original spellings and boxes differ. No independent document establishes the relationship.",
         "Compare signed dossiers in Boxes 440 and 443 before resolving the spelling or transferring a prior role.",("index-270",)),
    29: ("Thomas A Legare",443,(1,1),I,"Thomas A. Legare / Legaré; commission, federalized rosters and work",
         "One literal Army name agrees on A., but the short comparison is negative. Same-surname military, manuscript and regional returns do not establish independent corroboration or earlier work.",
         "Check signed A., branch and protected field type; identify locality before adopting a prewar job or unit.",()),
    33: ("Henry Leger",443,(5,0),I,"Henry Leger / Henri Léger; US and French military or civilian variants",
         "Five literal Army names have no printed middle to distinguish them. French wartime results use a variety of spellings and do not independently identify one as the indexed person.",
         "Obtain official signed spelling, locality and status, and compare a second independent record for earlier work.",()),
    34: ("John R Legg",443,(19,2),I,"John R. Legg / John Legg; prior work and dated military rosters",
         "The exact field comparison is negative, and two of 19 literal Army names agree on R. The New York Guard register does not corroborate the name; no suitable independent earlier-work match was located.",
         "Check original field type, full R. and locality or first assignment with another signed source.",()),
    35: ("Lucien LeGoff",443,(0,0),I,"Lucien LeGoff / Lucien Le Goff; Allied records and earlier French work",
         "No literal Army candidate. French-language wartime archives and name variants do not verify the relevant first appointment or a prior employer for this exact index entry.",
         "Verify the full signed name, country or branch and earlier government or civilian assignment.",()),
    36: ("Elizabeth A Lehman",443,(1,0),I,"Elizabeth A. Lehman / Elizabeth Lehman; historical civilian employment and directories",
         "The single literal Army name does not agree on A. Broader historical and directory results do not connect a dated named employer to the indexed civilian.",
         "Confirm full A., work location and first civilian appointment; do not combine the Lehmann filings.",()),
    38: ("Eleanor M Lehmann",443,(0,0),R,"Eleanor M. Lehmann / Eleanor Lehmann / Eleanor Lehman; civilian and period records",
         "No literal Army candidate. Arts, migration and archive results with other names or spellings do not identify this civilian or her workplace.",
         "Request signed M., spelling, locality and employment dates before selecting an institutional candidate.",()),
    39: ("Hugh S. Lehmann",443,(0,0),R,"Hugh S. Lehmann / Hugh Lehmann / Hugh Lehman; prewar work and wartime history",
         "No literal Army candidate. The printed period on S. is preserved; no indexed work, rank or nationality can be derived from broader surname returns.",
         "Verify full S., identity and first duty in the signed record; obtain a dated prior employer or assignment.",()),
    41: ("Kauno A Lehto",443,(1,1),I,"Kauno A. Lehto / Kauno Lehto; US and Finnish wartime records and employment",
         "The one literal Army name agrees on A., but the short comparison is negative. Untied archival and Finnish wartime references do not establish an exact identity or last workplace.",
         "Compare original spelling, written field type, full A., and first dated locality before assigning service or a civilian role.",()),
    42: ("Leo A Lehtonen",443,(2,1),I,"Leo A. Lehtonen / Leo Lehtonen; Finnish-language and American military or civilian work",
         "One of two literal Army names agrees on A. No second marker ties the Finnish and American variants, naval leads or Army names to the original dossier. No nationality or employer is inferred from the surname.",
         "Verify the full A., signed service locality and earlier employment with separate dated evidence.",()),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,271):
        raise ValueError("Use the pinned page 271 name census and Army comparison.")
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==271}
    for r in (1,2,24,26,28,29,34,41):
        basis="exact_eight_digit" if r in (24,34) else "seven_digit_zero_padded_lead"
        match=rows[r]
        if (match["comparison_basis"],match["shared_identifier"],match["matches"])!=(basis,r==28,[]):
            raise ValueError(f"Recheck negative comparison for 271/{r}.")
    for group, expected in (
        ("p271-herbert-p-lefler-b620",[(271,25,443),(271,26,443)]),
        ("p270-p271-louis-a-lecalvez-legalvez-b619",[(270,4,440),(271,28,443)]),
    ):
        actual=db.execute("""
            SELECT s.source_page,s.source_row_number,s.box_number,l.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY s.source_page,s.source_row_number
        """,(group,)).fetchall()
        if [r[:3] for r in actual]!=expected or len({r[3] for r in actual})!=2:
            raise ValueError(f"Recheck separate original dossiers in {group}.")
    outstanding=dict(db.execute("""
        SELECT s.source_row_number,l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=271 AND p.research_status='in_progress'
    """))
    if outstanding.keys()!=HELD.keys():
        raise ValueError("Recheck the outstanding page 271 profiles.")
    for row,pid in outstanding.items():
        prior=db.execute("""
            SELECT source_adapter,outcome,sources_reviewed FROM research_attempts WHERE person_id=? AND attempt_number=1
        """,(pid,)).fetchall()
        if prior not in [[("loc","candidate_found",0)],[("loc","no_result",0)]] or db.execute(
            "SELECT 1 FROM claims WHERE person_id=? LIMIT 1",(pid,)
        ).fetchone():
            raise ValueError(f"Reconcile prior review rather than overwrite it at 271/{row}.")

    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=271",locator="Printed p. 271, boxes 442–444; protected fields withheld"),
        dict(idx,key=P+"index-270",stable_url=idx["stable_url"]+"#page=270",locator="Printed p. 270, row 4, Box 440; Louis A. Lecalvez"),
        dict(army,key=P+"army",locator="Pinned bounded Army comparisons and literal-name counts"),
        dict(source(P+"leeds-afi",AFI,"Blue, White and Perfect: AFI Catalog entry",None,"American Film Institute",None,
                    "Film 27149; January 9, 1942 release, Herbert I. Leeds director, Twentieth Century-Fox producer",B),
             archival_identifier="AFI Catalog Film 27149"),
        source(P+"leeger-dartmouth",DA,"Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1945-08",
               "Luther L. Leeger, AUS (Army of the United States); directory does not date enrollment or first duty",B),
    ]
    orgs=[dict(supplied_organization(db,"fox","c1d4bd1d-696c-53d8-85e4-fb30e7ef58bf",
                                    "Twentieth Century-Fox Film Corporation"),key=P+"fox")]
    cases={}
    for r,(name,box,expected,status,_,reason,follow,refs) in HELD.items():
        counts=census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=expected:
            raise ValueError(f"Recheck literal name count at 271/{r}.")
        identity="probable" if r in (11,14) else "ambiguous" if status==I else "unresolved"
        cases[r]=(name,box,"in_progress",1,identity,status,None,reason,f"Box {box}: {follow}",("army",*refs),[])
    cases[11][-1].append(result("fox","Twentieth Century-Fox Film Corp.","Director (film credit; possible identity)",
       "professional_affiliation","medium",B,"Film released January 9, 1942; contract and actual work dates not established",
       "documented_prewar",
       "The American Film Institute credits a Herbert I. Leeds as director of a Twentieth Century-Fox film released in January 1942.",
       "The initialized name is distinctive but no military record verifies that the credited director is the indexed person. A film directing credit does not prove a studio staff appointment or last employment.",
       ("leeds-afi",),("army",)))
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=271,reviewer=REVIEWER)
    urls={s["key"][len(P):]:s["stable_url"] for s in docs}
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"Printed p. 271/{row}: {HELD[row][4]}; original index and bounded Army review.",
                 query_variant_type="archival_research_and_disambiguation",rejection_reasons=HELD[row][5])
        if HELD[row][7]:
            a["research_notes"]+=" Reviewed context: "+"; ".join(urls[k] for k in HELD[row][7])+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
