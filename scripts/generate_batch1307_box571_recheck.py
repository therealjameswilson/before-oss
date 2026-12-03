"""Replay the Box 571 review across its three printed pages."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box571-recheck_batch-1307_{DATE}.json"
BOX, LOC, PAGES = 571, "230/86/37/07", (348,349,353)
CONFLICT = "conflicting_sources"
PAUL, KARL, DAVID, ROSS, JOHN, DARWIN = 34901,34902,34903,34907,34908,34920
GEORGE, ROY_LEARY, ROY_LERUD, JAMES, NICHOLAS, OUER = 34905,34914,34916,34922,34933,35326
RUTGERS = "https://dbcs.rutgers.edu/all-scholars/8986-oliver-james-henry"
YALE = "https://ead-pdfs.library.yale.edu/2663.pdf#page=15"
AGORA = "https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1882-1942-appendix-iv"
GEORG = "https://www.cia.gov/stories/story/the-glorious-amateurs-of-oss/"
ROY = "https://www.worldradiohistory.com/Archive-Tele-Tech/50s/Electronic-Industries-1959-05.pdf#page=180"

# The disposition of each report is separate from its identity confidence.
# Tuple: printed name/rank, prior status, identity/status after recheck, evidence
# boundary, actionable archival question, ancillary sources.
CASES = {
    34842:("Alys M Okie","Caf-7",OLD,"unresolved",IDENTITY,
           "A 1961 official-directory discovery lead names Alys M. Okie, too late to supply earlier work. The 1941 Loudoun newspaper index suggests a possible surname change but does not independently identify the OSS filing. The two items did not reopen in this review.",
           "Obtain the signed personnel application, full maiden and married names, and earlier employment; no job or identity is inferred from a spouse.",()),
    34843:("John B Okie",None,OLD,"ambiguous",IDENTITY,
           "The one literal Army record is not independently linked to the ungraded filing. The Loudoun newspaper-index lead suggests a WWII-era John B. Okie, but is not a signed appointment or evidence of the person’s occupation and did not reopen.",
           "Check the signed dates and work history before selecting a John B. Okie candidate.",()),
    34844:("Setsuji C Okumoto",None,OLD,"probable",IDENTITY,
           "A 1945 contemporary press item names Setsuji Okumoto at Gila River, and a 1952 item uses Charles Setsuji Okumoto. The latter is a possible C expansion, not an independent OSS bridge or evidence of work. Confinement is not employment.",
           "Compare the signed forename and work history with wartime records before assigning a civilian affiliation.",("okumoto-1945","okumoto-1952")),
    34845:("Prince Olaf",None,ARCHIVE,"unresolved",ARCHIVE,
           "The index puts Prince in the first-name field and Olaf in the last-name field, with the note recomm. The Royal Court documents Norway’s Crown Prince Olav but does not identify this recommendation jacket or a personnel appointment.",
           "Read the original recommendation and determine whether Olaf is a subject, recommender, or another person; do not add an OSS role from a title alone.",("royal",)),
    34846:("Aase Olafsen","Caf-2",OLD,"unresolved",ARCHIVE,
           "Aase/Åse and Olafsen/Olsen variants produce incompatible date ranges and no wartime identifier that bridges this CAF-2 filing to Norway or a named workplace.",
           "Verify signed spelling, nationality only if documented, and prior civilian work.",()),
    PAUL:("Paul N Olafsen","Pfc",OLD,"high_confidence",TEMPORAL,
           "A nonshared exact field and indexed name support the December 23, 1942 Army entry and its retail-managers category. The contemporary namesake searches did not date prior work or identify a store.",
           "Locate the first OSS posting and civilian job history; do not infer a business from the broad code.",("tech","code-171")),
    KARL:("Karl L Olberg","M/Sgt",OLD,"high_confidence",TEMPORAL,
           "The exact nonshared field matches the September 21, 1942 reserve record. Amended Code 30 labels its civilian category students. It supplies no school, certification or named employer.",
           "Find active-duty and transfer dates and identify the school or prior work by signed records.",("tech","code-304")),
    DAVID:("David Oldashi","Pvt",OLD,"high_confidence",TEMPORAL,
           "The exact field and Oldashi spelling match a November 3, 1942 reserve card. The checked code tables do not establish a meaning for its 993 field; it is not evidence of no work, or of a school.",
           "Retrieve activation and first assignment dates, plus civilian work history.",("tech",)),
    34904:("Courtenay Olden","Caf-5",ARCHIVE,"unresolved",ARCHIVE,
           "The original gives Courtenay Olden and one fold. A 1944 Texas Aggie item has Olden K. Courtney, reversing the likely name positions and changing spelling. The item does not establish a variant for this CAF-5 filing.",
           "Interpret the printed routing note from signed documents, and confirm names and any earlier agency without reversing them.",("courtenay",)),
    GEORGE:("George T Olden",None,CONFLICT,"conflicting",CONFLICT,
           "The original unequivocally prints T. The CIA describes OSS artist Georg Olden and reference sources give George Elliott Olden. One T-compatible literal Army record does not identify the unnumbered filing independently. No documented T/E variant was found.",
           "Verify the signed middle name and original OSS personnel record before assigning the designer’s college, WPA work, or other employment.",("georg","georg-name","georg-wpa")),
    34906:("Julian S Older","Caf-7",OLD,"unresolved",ARCHIVE,
           "Neither the literal Army file nor earlier-work searches of Older and similarly spelled names identify a wartime counterpart or CAF-7 duties.",
           "Check the signed full name, prior agency or employer and date of appointment.",()),
    ROSS:("Ross C Oldford",None,OLD,"high_confidence",TEMPORAL,
           "The exact nonshared field and name match the August 26, 1941 Army entry, after COI was created but before OSS. The civilian code concerns mechanical metal-treatment work; the amendment describes stamping. It does not identify a firm.",
           "Obtain earlier work and the initial posting or transfer papers; compare the dated Army entry to any COI assignment without assuming one.",("tech","code-174","code-304","timeline")),
    JOHN:("John G Oldiges","Pfc",OLD,"high_confidence",TEMPORAL,
           "The exact protected field matches an October 27, 1942 Army entry; a Cold Spring veterans list independently gives the uncommon name and October 1942 induction but does not date any OSS transfer. The civilian category is railroad clerks, not a named railroad.",
           "Identify the railroad, exact posting and OSS accession through signed records.",("tech","code-171","oldiges")),
    34910:("David A Olds","Lt",ARCHIVE,"unresolved",ARCHIVE,
           "The short officer field is outside the numeric Army comparison. One A-compatible name cannot link the file to a branch or expand the printed also AS note.",
           "Read the original routing annotation and signed officer appointment before assigning a unit.",()),
    34911:("Gordon L Olds",None,OLD,"unresolved",ARCHIVE,
           "The printed RA-prefixed field is outside the exact or padded enlisted comparison. Two L-compatible literal Army records and foreign-service name searches do not independently date or identify the branch or earlier work.",
           "Obtain the signed reference and branch record without normalizing the prefix away.",()),
    34912:("Betty J Oleary",None,OLD,"ambiguous",IDENTITY,
           "One J-compatible literal Army name without a reference and multiple civilian press candidates do not establish identity or a pre-OSS job.",
           "Verify full signed name, first appointment, and work history before selecting an O’Leary namesake.",()),
    34913:("James M Oleary",None,OLD,"ambiguous",IDENTITY,
           "Eight M-compatible literal Army records and an initial-absent record show the ambiguity; no second identifier establishes which earlier work belongs to this filing.",
           "Compare signed middle name, birth year or service and dated appointment.",()),
    ROY_LEARY:("Roy A Oleary",None,CONFLICT,"ambiguous",CONFLICT,
           "The printed reference is shared with Roy A Olerud. There is no padded Army match and no A-compatible literal Oleary record. Postwar Olerud engineering cannot be attached to this spelling.",
           "Pull both Box 571 jackets independently and compare signed names, references and pre-1946 work; do not merge them yet.",("olerud",)),
    34915:("William H Oleary","Caf-1",OLD,"ambiguous",IDENTITY,
           "Four H-compatible Army records and four with a missing initial cannot anchor a civilian CAF-1 identity. No verified name-and-date employment link.",
           "Obtain the signed civilian application and earlier employer.",()),
    ROY_LERUD:("Roy A Olerud",None,CONFLICT,"probable",CONFLICT,
           "The protected field is shared with the Oleary filing. The literal A-compatible Army name is not enough to bridge the unresolved reference. The trade press documents later work only.",
           "Compare both signed jackets and dated work history before resolving the duplicate group or assigning a technical employer.",("olerud",)),
    34917:("Spartaco Oliva",None,OLD,"unresolved",ARCHIVE,
           "Italian results with a Spartaco formation and a General Oliva mention different named entities, not one person. No literal Army or Italian documentary match establishes a role for this filing.",
           "Verify the signed Italian name and wartime status, then use appropriate unit or civilian records.",()),
    34918:("Vladimir S Olive",None,OLD,"unresolved",ARCHIVE,
           "The print reads Olive, not Oliver. The Russian historical lead for Vladimir Sergeyevich Oliv and the much later West Point Sergei Vladimir Olive do not independently link to this wartime filing.",
           "Confirm signed transliteration, complete middle name and dates before attaching an overseas affiliation.",("olive-ru","olive-us")),
    34919:("Belle T Oliver","Caf-4",OLD,"unresolved",ARCHIVE,
           "No matching Army band or corroborated Belle/Isabel candidate supplies the indexed T and wartime appointment.",
           "Find the signed full name, CAF appointment and earlier civilian role.",()),
    DARWIN:("Darwin G Oliver","M/Sgt",OLD,"high_confidence",TEMPORAL,
           "The exact field and name support October 15, 1940 Army entry, before COI and OSS. Its broad driver category names no employer. The Canadian officer George Darwin Oliver is not the indexed U.S. identity.",
           "Identify the initial Army unit and first OSS assignment, then locate the named driving employer.",("tech","code-174","timeline","darwin-canada")),
    34921:("Helen L Oliver",None,OLD,"unresolved",ARCHIVE,
           "Independent exact-name checks did not distinguish this ungraded filing among common-name candidates; no earlier role is attributable.",
           "Obtain the signed initial, full name and earliest appointment before selecting an employment record.",()),
    JAMES:("James H Oliver","Maj","documented_prewar_employer_found","probable","documented_prewar_employer_found",
           "The classics directory documents James Henry Oliver’s Yale teaching, Agora research and Barnard appointment. Yale's archival inventory and ASCSA publications independently corroborate the scholar’s academic profile, not the military major’s identity. Seventeen H-compatible Army cards do not resolve the short officer field.",
           "Use the signed Box 571 officer and transfer record to verify identity and sequence; preserve previously qualified Barnard evidence.",("rutgers","yale-doc","agora-doc")),
    34923:("Louise L Oliver","Caf-5",OLD,"unresolved",ARCHIVE,
           "A sole literal Army record differs in initial. Common-name city directories offer no corroboration of L and the CAF-5 appointment.",
           "Check the signed full name, appointment and named employer.",()),
    NICHOLAS:("Nicholas V Olos","Cpl",CONFLICT,"conflicting",CONFLICT,
           "The exact field points to an Army card named Olds, not Olos. The original page prints Olos and places this noncontiguous filing in Box 571. No signed record resolved the surname discrepancy.",
           "Pull Box 571, not the surrounding box, and compare signed surname and career documents before using either Army category.",("tech",)),
    OUER:("Oaul Ouer","S/Sgt",ARCHIVE,"unresolved",ARCHIVE,
          "Page 353 visibly prints Oaul Ouer and Box 571 amid Box 579 filings. The earlier next-action note used the surrounding box in error. The padded Army comparison returned no hit and Paul/Oure variants do not bridge the identity.",
          "Pull the original under the printed Box 571 and location; compare signed names and prior work without silently correcting Oaul or Ouer.",()),
}

BANDS = {34843:(1,0,0),34901:(1,0,0),34902:(1,0,0),34903:(1,0,0),34905:(1,0,2),34907:(1,0,0),
         34908:(1,0,0),34910:(1,0,2),34911:(2,0,3),34912:(1,0,1),34913:(8,1,47),34914:(0,0,2),
         34915:(4,4,46),34916:(1,0,0),34920:(1,0,0),34922:(17,30,167),34923:(0,0,1)}
MATCHES = {
    PAUL:("name_agrees","231242","072","enlistment"),
    KARL:("name_agrees","210942","992","enlisted_reserve_corps"),
    DAVID:("name_agrees","031142","993","enlisted_reserve_corps"),
    ROSS:("name_agrees","260841","688","enlistment"),
    JOHN:("name_agrees","271042","111","enlistment"),
    DARWIN:("name_agrees","151040","736","enlistment"),
    NICHOLAS:("name_conflict","040543","022","enlistment"),
}
SHARED = {ROY_LEARY,ROY_LERUD}
PADDED = SHARED | {OUER}
NOTES = {34845:"recomm",34904:"one fold",34910:"also AS"}

SOURCES = (
    ("okumoto-1945","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.021_%2311_Sep_15_1945.pdf#page=7",
     "Pacific Citizen, September 15, 1945",None,"Pacific Citizen","1945-09-15","Page 7; name at Gila River, no work documented",C),
    ("okumoto-1952","https://downloads.densho.org/ddr-pc-24/ddr-pc-24-28-master-d5ff46b535.pdf#page=7",
     "Pacific Citizen, July 12, 1952",None,"Densho Digital Repository","1952-07-12","Page 7; Charles Setsuji Okumoto, later name context only",C),
    ("royal","https://www.royalcourt.no/history/the-royal-house-after-1905/king-olav-v/biography",
     "The biography of King Olav V",None,"The Royal House of Norway",None,"World War II section; does not identify the index recommendation",A),
    ("courtenay","https://newspaper.library.tamu.edu/lccn/sn84009780/1944-09-22/ed-1/seq-2/",
     "The Texas Aggie, September 22, 1944",None,"Texas A&M Newspaper Collection","1944-09-22","Image 2; Olden K. Courtney not a verified variant",C),
    ("georg",GEORG,"The Glorious Amateurs of OSS",None,"Central Intelligence Agency",None,
     "Graphic Designer: Georg Olden; OSS evidence for the designer, not the T filing",A),
    ("georg-name","https://www.encyclopedia.com/education/news-wires-white-papers-and-books/olden-george-1920-1975",
     "Olden, Georg(e) 1920–1975",None,"Encyclopedia.com",None,"Gives George Elliott Olden, unlike the middle initial in the index",C),
    ("georg-wpa","https://wacclearinghouse.org/docs/books/liminality/chapter11.pdf#page=57",
     "Not Favors, but Fair Play",None,"The WAC Clearinghouse",None,"Image 57, table entry for George Elliott Olden and Works Progress Administration; not linked to the T filing",C),
    ("oldiges","https://www.usgenwebsites.org/KYCampbell/highlandvets.htm","Highland Veterans roster",None,"Campbell County KYGenWeb",None,
     "John Oldiges; October 1942 induction, corroborative context only",C),
    ("olerud",ROY,"Electronic Industries, May 1959",None,"World Radio History","1959-05",
     "Image 180; later ITT appointment, no link to wartime filing",C),
    ("olive-ru","https://redbow.ru/f/genealogiya_1.pdf#page=123","Genealogy, Oliv family",None,"Redbow digitization",None,
     "Image 123, Vladimir Sergeyevich Oliv; discovery context only, no WWII bridge","E_discovery_only"),
    ("olive-us","https://www.usma1961.org/Class%20Memorial%20Pages/G-1%20Serge%20Olive.pdf",
     "Sergei Vladimir Olive, USMA Class of 1961",None,"USMA Class of 1961 Memorial Pages",None,
     "Different name order and later military chronology; not used for a civilian role",B),
    ("darwin-canada","https://www.veterans.gc.ca/en/remembrance/memorials/canadian-virtual-war-memorial/658178",
     "George Darwin Oliver",None,"Veterans Affairs Canada",None,"Canadian Virtual War Memorial; Canadian officer namesake",A),
    ("rutgers",RUTGERS,"Oliver, James Henry",None,"Database of Classical Scholars, Rutgers University",None,
     "Professional Experience: Yale instructor, Agora Excavations epigraphist, Barnard assistant professor",B),
    ("yale-doc",YALE,"Guide to the Yale College Records of Classes",None,"Yale University Library",None,
     "Box 96, folder 147; certificates for the scholar, not proof of the teaching appointment",B),
    ("agora-doc",AGORA,"History of the American School, 1882–1942, appendix IV",None,"American School of Classical Studies at Athens",None,
     "1941 epigraphic publication by James H. Oliver; corroborates the scholar's field, not OSS service",B),
)


def validate_baseline(db, archive):
    q=audit_dispositions(db,limit=500,single_attempt=True)["people"]
    if {r["source_page"]*100+r["source_row_number"] for r in q if r["box_number"]==BOX} != {r for r,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck the Box 571 single-log cohort.")
    rows=list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
           rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows} != set(CASES)|{34909} or len(rows)!=30:
        raise ValueError("Recheck contiguous and noncontiguous Box 571 membership.")
    selected=[r for r in rows if r[0] in CASES]
    if any((r[4],r[5],r[6] or "") != (CASES[r[0]][1],LOC,NOTES.get(r[0],"")) for r in selected):
        raise ValueError("Recheck printed rank, archival note, or location.")
    if db.execute("SELECT count(*) FROM source_records WHERE box_number=? AND source_page=349 AND source_row_number=11 AND serial_number_normalized LIKE 'RA%'",(BOX,)).fetchone()!=(1,):
        raise ValueError("Recheck Gordon Olds's printed prefix.")
    report=compare(db,archive,min(PAGES),max(PAGES),True,True)["rows"]
    found={r["page"]*100+r["row"]:r for r in report if r["page"]*100+r["row"] in CASES}
    if set(found)!=set(MATCHES)|PADDED:
        raise ValueError("Recheck eligible protected comparisons.")
    for k,r in found.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in r["matches"]]
        if r["shared_identifier"]!=(k in SHARED) or r["comparison_basis"]!=basis or matches!=([MATCHES[k]] if k in MATCHES else []):
            raise ValueError(f"Recheck protected comparison at {k}.")
    # Validate the linkage between these two differently spelled source rows,
    # not merely that each protected value is duplicated somewhere.
    n,distinct=db.execute("""SELECT count(*),count(DISTINCT serial_number_normalized)
        FROM source_records WHERE box_number=? AND source_page=349 AND source_row_number IN (14,16)""",(BOX,)).fetchone()
    if (n,distinct)!=(2,1):
        raise ValueError("Recheck the two Roy source records.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in selected],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck Army name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck Army name counts at {k}.")


def findings(k):
    if k==JAMES:
        return [
            result("yale","Yale","Instructor in classics","employment","medium",B,"Years in the scholarly directory","documented_prewar",
                   "The scholar James Henry Oliver is recorded as teaching classics at Yale from 1930 to 1932.",
                   "The Yale archival certificates independently corroborate the scholar, not the exact teaching appointment or his match to the OSS major.",
                   ("rutgers",),("yale-doc",),start="1930",end="1932",field="named"),
            result("agora","Agora Excavations","Excavator and epigraphist","professional_affiliation","medium",B,
                   "Years in the scholarly directory","documented_prewar",
                   "The directory documents James Henry Oliver's excavation and epigraphy at the Athenian Agora in 1932–1936.",
                   "The project and activity are documented for the scholar. No salaried appointment or direct link to the OSS major is proved.",
                   ("rutgers",),("agora-doc",),start="1932",end="1936",location=("Athens",None,"Greece")),
        ]
    if k not in set(MATCHES)-{NICHOLAS}:
        return []
    _,date_code,code,layout=MATCHES[k]
    day=historical_entry_date(date_code)
    before=k in {ROSS,DARWIN}
    reserve=layout=="enlisted_reserve_corps"
    org="Enlisted Reserve Corps" if reserve else "U.S. Army"
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    roles=[result("army-org",org,"Army reserve entry (activation unknown)" if reserve else "Army entry (unit unknown)",
                  "military_assignment","high" if before else "medium",A,f"Entry recorded {day}",basis,
                  f"The exact matched Army card records {org} entry on {day}.",
                  "No earlier unit, activation date beyond what the card records, or direct transfer to OSS is inferred.",
                  ("army",),("tech","timeline") if before else ("tech","oldiges") if k==JOHN else ("tech",),start=day)]
    if k!=DAVID:
        label,img={
            PAUL:("Retail managers",171),KARL:("Students",304),ROSS:("Mechanical treatment of metals (amended listing: stamping occupations)",304),
            JOHN:("Railroad clerks, not elsewhere classified",171),DARWIN:("Chauffeurs and drivers, including bus, taxi, truck and tractor",174),
        }[k]
        refs=("tech","code-174") if k==ROSS else ("tech",)
        roles.append(result(None,None,label+" (Army civilian category)","student" if k==KARL else "unknown","medium",A,
                            f"Civilian category recorded at entry on {day}","temporal_relation_uncertain" if not before else basis,
                            f"Civilian category {code} on the matched Army card denotes {label.lower()}.",
                            "The classification names no employer or school and does not date the start or end of earlier work or education.",
                            ("army",f"code-{img}"),refs))
    return roles


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    out=dict(bundle_version="b1307-box571-v1",reviewer="Before OSS: Box 571 documentary recheck",sources=[],organizations=[],
             affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in PAGES:
        prefix=f"b1307-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        refs={s for v in local.values() for s in v[-1]}
        docs=[
            dict(index_doc(idx,prefix,page,min(local)%100,BOX),locator=f"Printed p. {page}; selected Box {BOX} rows; {LOC}"),
            dict(army,key=prefix+"army",locator="Pinned Army snapshot; literal name counts and exact or padded comparison where eligible"),
            source(prefix+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
                   "Collection locator only; no individual jacket consulted",A),
        ]
        if "tech" in refs:
            docs.append(dict(tech,key=prefix+"tech",locator="Army entry fields, including regular and reserve card layouts"))
        for im in (171,174,304):
            if f"code-{im}" in refs:
                docs.append(dict(codes,key=prefix+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                                 locator=f"PDF image {im}; visually verified category, including amended entries on image 304"))
        if "timeline" in refs:
            docs.append(source(prefix+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                               "COI and OSS creation dates",A))
        docs.extend(source(prefix+k,url,title,creator,repo,date,loc,quality)
                    for k,url,title,creator,repo,date,loc,quality in SOURCES if k in refs)
        orgs=[]
        if page==349:
            orgs.extend([existing_org(db,prefix+"army-org",ARMY_ID),
                         existing_org(db,prefix+"yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
                         dict(key=prefix+"agora",canonical_name="Athenian Agora Excavations",historical_name="Agora Excavations",
                              organization_type="archaeological project",sector="academia_and_research",city="Athens",country="Greece",
                              parent_organization_id="29abce5d-fe96-5ed8-beb4-93560d4604cb",
                              normalization_notes="An excavation project, not a claim that the parent institution paid the scholar.")])
        cases={k%100:(v[0],BOX,v[2],2,v[3],v[4],None,v[5],f"Box {BOX}, {LOC}: {v[6]}",
                      ("army","hq",*v[-1]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=prefix,reviewer=out["reviewer"])
        for src in part["sources"]:
            src["access_date"]=DATE
        for a in part["research_attempts"]:
            k=page*100+int(a["key"].rsplit("-",1)[-1])
            good,absent,wrong=BANDS.get(k,(0,0,0))
            a.update(query_text=f"{local[k][0]}: original index, eligible protected Army comparison, literal or variant names, historical institution and prior-work searches.",
                     query_variant_type="box571_documentary_recheck",rejection_reasons=local[k][5],
                     research_notes=f"Literal Army name band: {good} compatible or initial not required, {absent} missing initial, {wrong} differing initial. Records, not people.")
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"high","critical"}:
                u["archival_review_priority"]=prior
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--database",type=Path,required=True)
    a.add_argument("--army-zip",type=Path,required=True)
    a.add_argument("--started",required=True)
    a.add_argument("--completed",required=True)
    args=a.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
