"""Save individual page 270 findings and referrals; do not turn namesakes into employers."""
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

P = "b1180-p270-close-"
OUT = ROOT / "research/evidence-page270-closeout_batch-1180_2026-11-30.json"
REVIEWER = "Before OSS: New Jersey Guard roster, Allied sources, exact index spellings and individual archival referrals"
I,R,T = "needs_identity_review","requires_archival_review","needs_temporal_review"

# Name, box, census of literal Army names and agreeing middles, disposition, search context,
# evidence assessment, next archival question and consulted documentary sources (if applicable).
HELD = {
    1: ("Dorothy J Lebourgeois",440,(0,0),R,"Dorothy J. Lebourgeois / Le Bourgeois; civilian WWII work and regional records",
        "No literal Army name; it is not a civilian employment register. Bare-name regional indexes and cemetery returns did not connect the J. or the civilian grade with a dated job.",
        "Confirm full J., wartime locality and signed prior employment, without borrowing a same-surname officer's biography.",()),
    2: ("Bayard Leboyriec",440,(0,0),R,"Bayard Leboyriec / Le Boyriec; commissioned service and wartime occupational records",
        "The literal Army census is empty. French and US variant searches yielded no identified officer with a documented work or commission history. The name spelling is preserved as printed.",
        "Obtain the signed surname and first commission; use the documented military or civilian locality for variant searches.",()),
    4: ("Louis A Lecalvez",440,(0,0),I,"Louis A. Lecalvez / Le Calvez / Legalvez; officer chronology and neighboring dossiers",
        "The same printed protected field appears for Louis A. Legalvez on p. 271, Box 443. The original surnames and boxes differ, and the short comparison cannot corroborate either dossier. A French POW surname result does not identify this officer.",
        "Compare signed documents in Boxes 440 and 443 and retain both original rows until the relationship is established.",("nearby-index",)),
    5: ("Maurice W Lecalvez",440,(0,0),I,"Maurice W. Lecalvez / Maurice Le Calvez; French and US wartime service",
        "The short comparison is negative and the literal Army census empty. Surname-only French registers do not identify this initialized officer or link him to Louis.",
        "Verify the full W., first commission and earlier employer or posting; do not assume kinship from proximity.",()),
    6: ("Margaret E Lecher",440,(0,0),R,"Margaret E. Lecher / Margaret Lecher or Lecher spelling variants; civilian WWII offices",
        "The Army census is empty and the wartime search did not identify a signed appointment or a dated employer. Broader naval personnel results contain unrelated names and are not evidence of Navy service.",
        "Find the full E., hiring locality and dated civilian work statement in the original file.",()),
    9: ("Nelson A Lecklikner",440,(1,1),I,"Nelson A. Lecklikner / N. A. Lecklikner; NJ Guard, radio and Army officer records",
        "The 1940 New Jersey National Guard roster and photo legend identify Nelson A. Lecklikner in the same unit. The rare complete initialized name and military setting make a plausible link to the later second lieutenant, but the short officer field did not match the enlisted comparison and no commission linkage was inspected.",
        "Compare the Guard enrollment and officer commission with the signed Box 440 dossier; find the documented last posting and any civilian employer.",("nj-guard",)),
    10: ("George Leclerq",440,(0,0),I,"George Leclerq / Georges Leclercq; Allied military and French-language records",
         "There is no literal Army candidate. The CegeSoma biography documents a Georges Leclercq in the Belgian resistance with a different spelling; neither it nor same-name French records links the candidate to this particular Allied filing.",
         "Verify the signed surname, service nationality or branch and exact first OSS duty before choosing an Allied namesake.",("leclercq-belgium",)),
    11: ("Madge C Lecompte",440,(0,0),R,"Madge C. Lecompte / Le Compte; civilian appointments and early professional directories",
         "No literal Army entry. The indexed CAF grade alone does not name a workplace, and the broader period queries did not substantiate an exact hiring record.",
         "Recover the full C., duty location and signed civilian employment dates.",()),
    12: ("Yves Lecrom-Huber",440,(0,0),R,"Yves Lecrom-Huber / Le Crom-Huber / Le Crom Huber; French wartime archive spellings",
         "No literal Army entry. French archive and aviation discovery results did not link this distinctive compound surname to a named civilian employer or earlier military appointment.",
         "Check the original signed compound spelling, commission and documentary country before broadening the variant search.",()),
    13: ("Iva Ledbetter",440,(0,0),R,"Iva Ledbetter / Iva Ledbetter wartime office and period civilian search",
         "No literal Army candidate. Local period-paper hits did not establish this person's archived employment; no middle name or position can be supplied from them.",
         "Find the complete name, status, hiring location and signed former-work declaration.",()),
    14: ("Raymond G Leddy",440,(1,0),I,"Raymond G. Leddy / Raymond Gregory Leddy; Army, FBI legal attaché and Foreign Service",
         "One Army literal first and last name has a different middle portion. A published biography places a Raymond Leddy in wartime FBI work in Havana; a Foreign Service Journal notice dates Raymond G. Leddy's diplomatic entry to 1948. Neither resolves the indexed commission or establishes that the attaché was the indexed officer.",
         "Verify the signed full G., commission, dates and duty location; only then compare the FBI and Foreign Service files for earlier work.",("leddy-afsa","leddy-morley")),
    15: ("Norris V/Y Ledermand",440,(0,0),I,"Norris V. / Y. Ledermand; Lederman variant, Army and prior employment",
         "The original V/Y notation leaves two readings. The seven-character comparison and literal name census did not corroborate a single identity. Results for other Lederman spellings supply no employment evidence.",
         "Recover the full written middle name, field type and complete surname; compare duty locality before choosing an external record.",()),
    17: ("Jacques E Ledure",440,(0,0),I,"Jacques E. Ledure / Jacques Édouard Ledure; aviation, US patent and wartime archives",
         "The RAF Museum provenance history names a Jacques Ledure as an ex-pilot who acquired an aircraft in 1937. A US patent names Jacques E. Ledure, but does not connect the inventor or the aviator to this civilian filing. Neither record identifies employment in aviation.",
         "Check the signed full E., civilian work, relevant dates and locality; compare a passport or personnel chronology before attaching aviation service.",("ledure-raf","ledure-patent")),
    18: ("Arsene Ledy",440,(0,0),I,"Arsène Ledy / Arsene Ledy; French service and regional wartime name variants",
         "No literal Army source. Regional records and historical indexes for Ledy do not establish that any wartime namesake belongs to the indexed Allied dossier or document a predecessor assignment.",
         "Confirm full spelling and national service from Box 440; compare the original Allied docket with regional archives before publication.",()),
    19: ("Arnold R Lee",440,(15,1),I,"Arnold R. Lee / Arnold Lee; Army enlisted and occupation chronology",
         "One of fifteen literal names agrees on R., but the exact field returned no candidate. Bare-name wartime rosters and directory returns do not choose this indexed person.",
         "Verify the original Army field, full R., and independent locality or unit before using a civilian record.",()),
    20: ("Augustus W Lee",440,(1,0),I,"Augustus W. Lee / Augustus Lee; military and period employment searches",
         "The short comparison is negative, and the one literal Army name has different middle information. Bare-name records cannot establish status, unit, or earlier work.",
         "Check the full W., printed grade, and first dated wartime appointment or workplace.",()),
    25: ("Derek A Lee",441,(0,0),T,"Derek A. Lee / LCDR Derek Lee; RNVR, OSS and archived 1945 service records",
         "The Army history cites two wartime reports naming Derek or Derek A. Lee and identifies his Royal Naval Volunteer Reserve affiliation. That supports the exact wartime identity. It does not date his earliest Reserve appointment, separate prior posting, or a civilian employer.",
         "Compare the British Navy List and first mobilization and attachment orders with Box 441; do not mark the later RNVR label as a dated pre-OSS posting.",("derek-army",)),
    26: ("Dudley P Lee",441,(6,0),I,"Dudley P. Lee / Dudley Lee; Army commission and occupations",
         "No one in the six literal Army names agrees on P. and wartime or related directory searches do not furnish a service date for this officer. The data do not establish a profession.",
         "Recover full P., commissioning branch and dated previous assignment or civilian work history.",()),
    28: ("Edmund W Lee",441,(11,1),I,"Edmund W. Lee / Edmund Lee; first lieutenant and early employment",
         "One of eleven literal Army names agrees on W. but the short field comparison is negative. A directory or later namesake listing cannot replace a dated link to this officer.",
         "Request the signed W., commission, earliest duty and employment statement; corroborate with an independent location.",()),
    31: ("Georgine I Lee",441,(0,0),R,"Georgine I. Lee / Georgine Lee; wartime civilian grades and directories",
         "No literal Army name. The period searches did not corroborate a signed civilian appointment for the I. or identify a prior employing office.",
         "Check the full I., local appointment records and dated former employer before attributing a job.",()),
    32: ("Hamilton D Lee",441,(3,0),I,"Hamilton D. Lee / Hamilton Lee; historical law, journalism and wartime sources",
         "All three literal Army records disagree on the middle portion. Results for other Maryland lawyers or broader historical occupations do not identify this dossier.",
         "Find a signed full D. and wartime locality; check grade and dated work before assigning a profession.",()),
    33: ("Harold A Lee",441,(149,9),I,"Harold A. Lee / Harold Lee; wartime records and historical directory variants",
         "Nine of 149 literal Army names agree on A. A same-initial biography or directory cannot separate the many namesakes, and no two independent identifying markers were found for this filing.",
         "Recover full A., date and location or another independent identifying marker before evaluating a candidate job.",()),
    34: ("Harrison Lee",441,(8,0),I,"Harrison Lee; Army commission and similarly spelled occupational records",
         "Eight literal Army names provide no way to test a middle portion absent from the index. The Federal Judicial Center biography of Harrison Lee Winter lists Lee as a middle name; it is not a career for this indexed person.",
         "Verify full name, first commission and locality; exclude records where Lee is not the family name.",("winter-fjc",)),
    36: ("Isabel T Lee",441,(0,0),R,"Isabel T. Lee / Isabel Lee / Isabelle Lee; civilian wartime work and directory spellings",
         "No literal Army candidate. Historical directory returns with other middle names or spellings do not connect this civilian filing to a documented employer.",
         "Check full T., signed hiring location and date, then inspect a pre-appointment employment record.",()),
    40: ("Joseph F Lee",441,(175,7),I,"Joseph F. Lee / Joseph Lee; Army exact field and prewar employment",
         "Seven of 175 literal Army names agree on F., but the exact field returned no hit. The directory and military search returns cannot identify this common name without additional evidence.",
         "Verify original field, full F., locality and duty or signed earlier employment.",()),
    43: ("Marion E Lee",442,(34,3),I,"Marion E. Lee / Marion Lee; wartime service and historical civilian work",
         "Three of 34 literal names agree on E. Period directory and family-history hits do not substantiate the indexed identity or date or name earlier work.",
         "Confirm full E., classification, signed locality and occupation before selecting a name candidate.",()),
    44: ("Mary N Lee",442,(14,0),I,"Mary N. Lee / Mary Lee; civilian appointment and wartime directories",
         "None of fourteen literal Army names agrees on N. Multiple local directories and common-name search returns do not connect this CAF record to a period employer.",
         "Find full N., signing location and first employer dates in Box 442, not the adjacent Box 441.",()),
    45: ("Moon S Lee",442,(1,0),I,"Moon S. Lee / Moon Lee; romanized-name and wartime Korea-related search variants",
         "The one literal Army candidate does not agree on the middle portion. Later scholarly and biographical hits cannot supply wartime affiliation, nationality, employer, or a reconstructed Korean name.",
         "Use the signed name, any documented original-script spelling and dates; verify earlier work independently.",()),
    46: ("Nellie Lee",442,(1,0),I,"Nellie Lee / Nell Lee; civilian wartime and namesake archives",
         "One literal Army name agrees only at the bare-name level. Period directories and much later obituary records do not identify the uninitialized civilian filing or a workplace.",
         "Verify full given and middle names, work location and first civilian appointment in Box 442.",()),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,270):
        raise ValueError("Use the pinned Army comparison and the literal name census.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==270}
    for r in (4,5,9,15,19,20,28,40):
        basis = "exact_eight_digit" if r in (19,40) else "seven_digit_zero_padded_lead"
        item = rows[r]
        if (item["comparison_basis"],item["matches"],item["shared_identifier"])!=(basis,[],r==4):
            raise ValueError(f"Recheck the recorded no-hit evidence at 270/{r}.")
    neighbors = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,s.box_number,p.possible_duplicate_group,p.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE (s.source_page=270 AND s.source_row_number=4) OR (s.source_page=271 AND s.source_row_number=28)
        ORDER BY s.source_page
    """).fetchall()
    if [r[:4] for r in neighbors]!=[(270,4,"Louis A Lecalvez",440),(271,28,"Louis A Legalvez",443)] or (
        not neighbors[0][4] or neighbors[0][4]!=neighbors[1][4] or neighbors[0][5]==neighbors[1][5]
    ):
        raise ValueError("Recheck both distinct Lecalvez/Legalvez dossiers.")
    outstanding = db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=270 AND p.research_status='not_started'
    """).fetchall()
    if {r for r, in outstanding}!=HELD.keys():
        raise ValueError("Recheck the outstanding page 270 profiles.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=270",locator="Printed p. 270; protected fields withheld"),
        dict(idx,key=P+"nearby-index",stable_url=idx["stable_url"]+"#page=271",
             archival_identifier="RG 226, Entry A1-224, Box 443",locator="Printed p. 271, row 28; Louis A. Legalvez"),
        dict(army,key=P+"army",locator="Pinned bounded dated-field and literal-name comparisons"),
        source(P+"nj-guard","https://www.nj.gov/military/museum/NJ%20National%20Guard%201940.pdf#page=188",
               "Historical and Pictorial Review: National Guard of the State of New Jersey",None,
               "National Guard Militia Museum of New Jersey","1940",
               "PDF image 188, Headquarters Battery and Combat Train, Second Battalion, 157th Field Artillery; roster and photo caption",A),
        source(P+"leclercq-belgium","https://www.belgiumwwii.be/belgique-en-guerre/personnes/leclercq-georges.html",
               "Leclercq Georges",None,"CegeSoma / Belgian State Archives, Belgium WWII",None,
               "Biographical entry; documented Belgian namesake context, not an OSS identity",B),
        source(P+"leddy-afsa","https://afsa.org/sites/default/files/fsj-1976-04-april_0.pdf#page=42",
               "The Foreign Service Journal, April 1976: Raymond G. Leddy notice",None,
               "American Foreign Service Association","1976-04","PDF image 42, notice dates diplomatic entry to 1948",B),
        source(P+"leddy-morley","https://labiblioteca.mx/llyfrgell/1703.pdf#page=46",
               "Our Man in Mexico: Winston Scott and the Hidden History of the CIA","Jefferson Morley",
               "University Press of Kansas / reading copy","2008","PDF image 46, names Raymond Leddy as wartime FBI legal attaché in Havana; not an OSS identity match",C),
        source(P+"ledure-raf","https://www.rafmuseum.org.uk/documents/collections/79-AF-496-Hanriot-HD-1.pdf#page=1",
               "Hanriot HD.1: aircraft collection history",None,"Royal Air Force Museum",None,
               "PDF image 1, ex-pilot Jacques Ledure acquired the aircraft in 1937; not proof of a job or OSS filing",B),
        dict(source(P+"ledure-patent","https://patents.google.com/patent/US2456964A/en",
                    "Separable hat rest or the like","Jacques E. Ledure","United States Patent Office / Google Patents",
                    "1948","US 2,456,964, inventor and filing record; no OSS identity or employer inferred",A),
             archival_identifier="US2456964A"),
        dict(source(P+"derek-army","https://arsof-history.org/articles/v5n1_operation_boston_page_1.html",
                    "Operation BOSTON: An OSS Combined Operation in the Indian Ocean","Troy J. Sacquety",
                    "U.S. Army Special Operations Command History Office",None,
                    "Notes 1 and 40 identify the wartime report and RNVR affiliation, not a pre-OSS start date",A),
             archival_identifier="Cited RG 226, E 154, Box 118, Folder 2141; Lambertsen Collection, Box 1"),
        source(P+"winter-fjc","https://www.fjc.gov/history/judges/winter-harrison-lee",
               "Winter, Harrison Lee: Biographical Directory of Article III Federal Judges",None,
               "Federal Judicial Center",None,"Name order identifies Winter as family name; comparison only",A),
    ]
    orgs = [dict(key=P+"nj157",canonical_name="Headquarters Battery and Combat Train, 2nd Battalion, 157th Field Artillery (New Jersey National Guard)",
                 historical_name="Headquarters Battery and Combat Train, Second Battalion, 157th Field Artillery",
                 organization_type="National Guard unit",sector="military",city="Atlantic City",state_or_region="New Jersey",
                 country="United States",normalization_notes="The unit and place in the 1940 roster; not an OSS posting or civilian employer.")]
    cases = {}
    for r,(name,box,expected,status,_,reason,follow,refs) in HELD.items():
        counts=census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=expected:
            raise ValueError(f"Recheck name census for 270/{r}.")
        identity="high_confidence" if r==25 else "probable" if r==9 else "ambiguous" if status==I else "unresolved"
        cases[r]=(name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {follow}",("army",*refs),[])
    cases[9][-1].append(
        result("nj157","Headquarters Battery and Combat Train, Second Battalion, 157th Field Artillery",
               "National Guard member (qualified match)","military_assignment","medium",A,
               "Listed in the 1940 volume; individual entry and separation dates unknown","documented_prewar",
               "The 1940 New Jersey Guard volume lists Nelson A. Lecklikner with Headquarters Battery and Combat Train, Second Battalion, 157th Field Artillery.",
               "Name and military setting agree, but no signed commission or matched protected field confirms the link to the later OSS index entry. This does not establish the last pre-OSS assignment or a civilian employer.",
               ("nj-guard",),("army",),location=("Atlantic City","New Jersey","United States")))
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=270,reviewer=REVIEWER)
    urls={s["key"][len(P):]:s["stable_url"] for s in docs}
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"Printed p. 270/{row}: {HELD[row][4]}; official index and bounded Army comparison.",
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
