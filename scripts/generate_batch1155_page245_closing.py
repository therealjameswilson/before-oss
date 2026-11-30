"""Save the remaining individual first outcomes on printed OSS index page 245."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1155-p245-closing-"
OUT = ROOT / "research/evidence-page245-closing_batch-1155_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
RITA = "p245-rita-kelley-kelly-b617"
DONALD = "p244-p245-donald-r-kelley-kelly-b617"
SOURCES = {
    "ny": ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
           "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
           "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k"),
    "44bg": "https://www.b24.net/honorroll.htm",
    "dartmouth": "https://archive.dartmouthalumnimagazine.com/article/1942/8/1/dartmouth-war-directory",
    "rabbi": "https://www.cbaj.org/history.html",
    "ri": "https://www.rijha.org/wp-content/uploads/voiceandherald/volumes-1951/07.06.1951.pdf#page=9",
    "denver": "https://history.denverlibrary.org/sites/history/files/DPL_1940_1944_Death_Index_0_0.pdf#page=298",
    "cia": "https://www.cia.gov/stories/story/the-intrepid-woman-betty-ann-lussier/",
    "canada": "https://cmea-agmc.ca/node/4541",
    "draft": "https://www.truwe.sohs.org/files/wwiidraftlist.html",
    "military-intelligence": "https://asalives.org/ASAONLINE/mistory.htm",
    "ga": "https://dlg.usg.edu/record/dlg_ggpd_y-ga-ba800-b-pa1-b1947-bsuppl-p",
}
UNAVAILABLE = {
    31: "Library of Congress Veterans History Project Robert E. Kelly Collection, afc2001001.31453: https://www.loc.gov/item/afc2001001.31453/ (item inaccessible in this review)",
}
# Exact printed name, counts from the pinned given/surname census (total,
# agreeing initials), review route, what was investigated, disposition and
# concrete archival action. Context links were read, not mistaken for claims.
CASES = {
    1: ("Joseph B Kelley",129,4,I,"Joseph B. Kelley and Lieutenant Joseph B Kelley; official officer and wartime roster discovery",
        "Four Army entries agree with B. The New York 1940 mobilization roll gives Joseph E., and the 44th Bomb Group list gives Lt. Joseph J. Neither establishes this B. lieutenant or his branch.",
        "Request Box 397 and compare the signed B., original officer identifier and branch before attaching any Army or Navy record.",("ny","44bg"),2),
    3: ("Lawrence J Kelley",35,2,I,"Lawrence J. Kelley and exact-name WWII service and prewar employment; mobilization records",
        "Two Army entries agree with J. and five lack a middle initial. Broad veterans and university directories do not tie either Army candidate to the filing, which has no rank or protected identifier.",
        "Check the expanded J. and birth year plus unit or office in Box 397, then review the correct wartime directory.",("dartmouth",),0),
    4: ("Rita J Kelley",1,0,I,"Rita J. Kelley, Rita Kelley, and separate Rita Kelly index entry; wartime press and employment discovery",
        "The one Army result for Rita Kelley has another middle initial. The separate printed Rita Kelly omits an initial, uses a different surname and is in Box 398. Neither row has an independent bridge.",
        "Compare the signed names and duty offices of both files, starting with Box 397; keep both profiles separate.",(),0),
    5: ("Russell P Kelley",18,0,I,"Russell P. Kelley; Army and Navy roster, occupation and contemporary press discovery",
        "All eighteen Army given-name and surname entries carry other initials. Military discovery did not establish a branch or civilian employer for this indexed P.",
        "Read the signed P., correct Kelley spelling and service branch/office in Box 397 before using an institutional list.",(),0),
    6: ("Velma H Kelley",0,0,R,"Velma H. Kelley and Velma Kelley; wartime newspapers, directories and official-source discovery",
        "The Army corpus has no given-name and surname entry. A surname match in an old yearbook index does not place this person in a dated civilian or military job.",
        "Use the original Box 397 name and hiring office, plus locality if given, to select the historical directory.",(),0),
    10: ("Abraham M Kellner",0,0,I,"Abraham M. Kellner, Abraham Kellner and Rabbi Abraham Kellner; congregation and 1951 press",
        "A congregation names Rabbi Abraham Kellner and a 1951 newspaper records that same name and title. Neither gives the index’s M. or an OSS link. There is no Army given-name and surname hit, and the 1951 role cannot establish a pre-OSS employer.",
        "Check original middle name and wartime office or residency in Box 397 before pursuing the rabbi and archives separately.",("rabbi","ri"),0),
    11: ("Edgar R Kellogg",1,0,I,"Edgar R. Kellogg and Lieutenant variants; 1940 mobilization, wartime official-source and occupation discovery",
        "The sole Army given-name and surname hit has a different middle initial. The modern same-name writer and general military search results do not supply dated evidence for this Lieutenant.",
        "Verify R., original service field and branch in Box 397; do not apply the modern biography or earlier different-initial service.",("ny",),0),
    12: ("Francis L Kellogg",3,0,I,"Francis L. Kellogg and Francis Leighton Kellogg; diplomatic, official archival and 1940–1944 employment discovery",
        "The short printed field was not interpreted as an eight-digit Army identifier. All three Army given-name and surname entries have different initials. Later diplomatic biography leads do not establish the filing’s identity or pre-OSS employment.",
        "Verify L. and the short field’s original label in Box 397, then use signed civilian or transfer records.",(),0),
    14: ("Maude D Kellogg",0,0,R,"Maude D. Kellogg and Maude Kellogg; Denver and wartime newspaper discovery",
        "The Denver obituary index includes 1940 entries under Maude Kellogg and Maude E. Kellogg, not the printed D. Neither is used to identify this entry. No Army name hit or independently attributable employment.",
        "Confirm a signed name and dates in Box 397, then narrow the search by location and office rather than reusing the Denver leads.",("denver",),2),
    15: ("Betty A Kelly",1,0,R,"Betty A. Kelly; wartime WAC/WAVES employment, CIA personnel stories and contemporary press",
        "The sole Army given-name and surname hit uses another middle initial. The CIA narrative is about Betty Ann Lussier and uses Kelly in another context. It cannot establish a variant or occupation here.",
        "Find the expanded A., signed surname and office or service branch in Box 397.",("cia",),1),
    16: ("Donald R Kelly",103,5,I,"Donald R. Kelly and Donald R. Kelley; compare page 244 Army-linked candidate and 1940 mobilization roll",
        "Five Army Kelly entries agree with R. The nearby 1940 New York listed soldier is Donald W. Kelly. The separate Donald R. Kelley filing on p. 244 has a protected field that this one lacks; its source cannot automatically be transferred.",
        "Compare the two original Box 397 filings for signed names, unit, birth year and any cross-reference.",("ny",),1),
    17: ("Ernest Kelly",34,0,I,"Ernest Kelly; expanded name variants, wartime government and service discovery; regional draft list",
        "Thirty-four Army entries have the indexed given name and surname. No middle initial or field separates them. The regional draft compilation gives Roy Ernest Kelly, not evidence to identify the bare name.",
        "Request the original middle name or initial and office or unit in Box 397; investigate that record rather than choosing a same-name entry.",("draft",),0),
    18: ("F P Kelly",2,0,R,"F. P. Kelly and variant Francis P. Kelly; official and wartime records and trade/occupational discovery",
        "The index has only initials. The two literal F given-name hits do not agree with P., and an expanded Francis P. or any other full-name form is only a search hypothesis.",
        "Find the full given and middle names and office or service branch in Box 397 before joining any source record.",(),0),
    19: ("Frank J Kelly",132,35,I,"Frank J. Kelly and junior variant; Army mobilization, Navy and wartime occupational discovery",
        "The New York mobilization roster identifies a Frank J. Kelly in the Coast Artillery. Thirty-five Army entries share J.; the index has no field, rank or suffix to select that soldier over other Frank J. Kelly candidates.",
        "Compare suffix, unit and original birth or service field with Box 397. Do not apply the separate Frank Kelley filing or assume Army service.",("ny",),0),
    20: ("Helen V Kelly",1,0,R,"Helen V. Kelly and Helen Kelly; wartime office work, government and newspaper discovery",
        "The sole Army given-name and surname record omits the initial; broad press and official discovery did not give an attributable wartime job. No evidence establishes a name variant.",
        "Find V., original hiring office and any documented alternate surname in Box 397.",(),0),
    21: ("Hugh L Kelly",30,2,I,"Hugh L. Kelly; wartime Army records, employment and officer directory discovery",
        "Two Army records agree with L. and three omit an initial. No branch or service number is printed. Broad military records and directories do not identify a defensible candidate.",
        "Obtain the complete middle name and one service or locality marker in Box 397 before assigning work.",(),0),
    22: ("Jean Kelly",4,0,I,"Jean Kelly; wartime administrative work, institutional histories and Canadian Military Engineers Association interview",
        "The pinned Army list contains four unsuffixed name entries. The Canadian association names a Jean Kelly in an interview about a different person’s wartime service, which does not document Jean’s own military or OSS employment.",
        "Check the signed name, prior employment statement and unit or office in Box 397 before searching institution-specific archives.",("canada",),0),
    25: ("Kathleen W Kelly",4,0,R,"Kathleen W. Kelly; 1940s directory, Army/Navy office and newspaper discovery",
        "All four Army given-name and surname hits have different initials. No inspected item establishes an attributable wartime service or job; modern name matches do not cover the relevant years.",
        "Read the signed W., prior surname when documented, and first duty office from Box 397.",(),0),
    26: ("Mary H Kelly",14,0,R,"Mary H. Kelly; contemporary WAC/WAVES, directory and wartime clerk discovery",
        "The fourteen given-name and surname Army entries carry other initials. Broad discovery includes other Mary Kelly/Kelley variants, none identified with this row or the needed civilian chronology.",
        "Use the signed H., original office and locality in Box 397 to find the correct contemporary directory or payroll series.",(),0),
    28: ("Richard M Kelly",135,6,I,"Richard M. Kelly and Richard Kelly; lieutenant-grade, branch-specific wartime register and trade discovery",
        "Six Army records agree with M. and four omit an initial. The generic lieutenant grade does not select a branch, and ordinary military or radio-trade search hits do not corroborate the full printed identity and employer.",
        "Read the original officer field, commissioned branch and unit from Box 398, then inspect its personnel register.",(),0),
    29: ("Rita Kelly",1,0,I,"Rita Kelly; compare Rita J. Kelley, wartime newspaper and administrative-employment discovery",
        "The lone Army given-name and surname entry gives no way to match this unnumbered filing. The nearby Rita J. Kelley filing differs in spelling, middle initial and box; no original-document link establishes duplication.",
        "Request the original Box 398 and Box 397 files separately; do not assign either chronology to the other.",(),0),
    31: ("Robert E Kelly",432,63,I,"Robert E. Kelly; Library of Congress Veterans History Project, wartime Army sources and employment discovery",
        "Sixty-three Army records agree with E. and twenty-two omit an initial. The same-name Library of Congress item was not accessible in this review and not treated as proof. The unnumbered filing lacks a second marker.",
        "Obtain signed full name, branch and birth year or service date in Box 398; revisit the item only once the identity can be checked.",(),0),
    32: ("Robert I Kelly",432,1,I,"Robert I. Kelly; Army name census, wartime government and employer discovery",
        "There is one I. entry, but twenty-two Army entries lack an initial and the OSS row has no service field. Other Robert Kelly military history is uninitialized or differently initialized; it does not establish I.’s occupation.",
        "Compare signed full name, service branch and unit/date in Box 398 against the candidate before using its work category.",("military-intelligence",),0),
    33: ("Samuel H Kelly",33,2,I,"Samuel H. Kelly and Samuel H. Kelley; wartime unit, industrial and contemporary occupation discovery",
        "Two Army entries agree with H. and four lack a middle initial. Differently spelled or uninitialized records do not establish this person's branch or employment.",
        "Find the original middle name, branch and date of service in Box 398, then search the employer and unit separately.",(),0),
    38: ("Virginia H Kelly",1,0,R,"Virginia H. Kelly; wartime clerk, women's services, official and dated newspaper discovery",
        "The single Army given-name/surname entry has another initial. Later news and directory mentions do not establish the original filing’s identity or a pre-OSS workplace.",
        "Request the expanded H., signed surname and hiring office in Box 398 before using a historical personnel or census record.",(),0),
    40: ("Walter J Kelly",102,22,I,"Walter J. Kelly; wartime Army/Navy service and employment; state auditor’s register",
        "Twenty-two Army entries match J. and seven omit the middle. Georgia’s 1947 audit lists Walter P. Kelly, not J.; it does not identify this person’s employer.",
        "Compare full middle name, service dates, and original civilian work in Box 398 before choosing a same-name record.",("ga",),1),
    44: ("Willie Kelly",36,0,I,"Willie Kelly; WWII enlistment, civilian occupation and regional directory discovery",
        "Thirty-six Army entries match the unsuffixed name. Neither a regional enlistment list nor broader WWII hits separates them for this unnumbered OSS entry. Willie is not expanded to William.",
        "Find a full signed name, original field, birth year or unit in Box 398 to narrow the enlisted and civilian searches.",(),0),
}


def build(db, census):
    if (census["source_page"],census["payload_sha256"],census["army_records_audited"]) != (
        245,ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    ):
        raise ValueError("Use the validated corrected page 245 Army name census.")
    rows=db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,r.rank_raw,
            length(coalesce(r.serial_number_normalized,'')),p.possible_duplicate_group,p.research_status,
            coalesce(a.n,0)
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        LEFT JOIN (SELECT person_id,count(*) n FROM research_attempts WHERE outcome<>'planned' GROUP BY person_id) a
            USING(person_id)
        WHERE r.source_page=245 ORDER BY r.source_row_number
    """).fetchall()
    if len(rows)!=46 or {r[0] for r in rows if r[-2]=="not_started"}!=set(CASES):
        raise ValueError("Page 245 links or research state changed.")
    attempts,updates=[],[]
    for row,pid,display,box,rank,field,group,status,old_attempts in rows:
        if row not in CASES:
            if old_attempts==0:
                raise ValueError(f"Earlier outcome has no saved attempt: row {row}.")
            continue
        name,total,initial,route,query,note,action,docs,rejected=CASES[row]
        if (display,box,rank or "",field,group,old_attempts)!=(
            name,397 if row<28 else 398,"Lt" if row in (1,11,28) else "",6 if row==12 else 0,
            RITA if row in (4,29) else DONALD if row==16 else None,0
        ):
            raise ValueError(f"Printed fields or group changed on row {row}.")
        counts=census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=(total,initial):
            raise ValueError(f"Corrected Army name census changed on row {row}.")
        pointers=tuple(SOURCES[key] for key in docs)
        detail=note+(" Reviewed item pointers: "+"; ".join(pointers)+"." if pointers else "")
        if row in UNAVAILABLE:
            detail+=" Discovery only: "+UNAVAILABLE[row]+"."
        updates.append(dict(person_id=pid,identity_status="ambiguous" if route==I else "unresolved",
                            identity_evidence=note,research_status=route,manual_review_required=True,
                            archival_review_priority="high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:44:05-05:00",completed_at=DATE+"T13:47:00-05:00",
            query_text=f"Printed p. 245/{row}, Box {box}: {name}; {query}. Pinned Army name census, NARA index and CIA/LOC/Catalog domain discovery.",
            query_variant_type="index_official_discovery_career_and_namesake_checks",outcome="source_reviewed",
            sources_reviewed=2+len(pointers),candidate_sources_rejected=rejected,research_notes=detail,
            rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 245 closeout",
                research_attempts=attempts,person_updates=updates)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--name-census",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
