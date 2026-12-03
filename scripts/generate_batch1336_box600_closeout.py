"""Review Box 600, including the Gulf Oil evidence and ambiguous transfer histories."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, PAGE, LOC, P = "2026-12-03", 600, 366, "230/86/38/04", "b1336-p366-"
OUT = ROOT / f"research/evidence-box600-closeout_batch-1336_{DATE}.json"
PRIOR = (
    ROOT / "research/evidence-page366-peterson-petroff-review_batch-751_2026-10-12.json",
    ROOT / "research/evidence-page366-petron-petty-review_batch-752_2026-10-12.json",
)
U,H,PR,CF,AM,YES = "unresolved","high_confidence","probable","conflicting","ambiguous","confirmed"
ID, OCC = "needs_identity_review","occupation_only_found"
JOSEPH,PETKOFF,BORIS,PETROU,PETROVICH,PETROW,CHARLES,VINCENZO,KROGER = 15,17,23,26,27,28,31,32,34
HOOVER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
AHEPA = "https://ahepahistory.org/AHEPA-Magazines/"
MUSEUM = "https://collections.penn.museum/collections/archives/findingaid/552879"
SONS_HISTORY = ("https://ahepahistory.org/History-of-the-Order-of-AHEPA-1922-1972-George-Leber/"
                "part-III-chapter-fifteen-the-sons-of-pericles.html")

CASES = {
    5:("Norman H Peterson",None,U,"The seven-digit comparison is empty. The H and E filings differ; the Norman E card is not evidence for this person.",
       "Obtain the original branch, fuller identity and before-service occupation.",("norman-other",)),
    7:("Ross T Peterson","CAF-6",U,"The separate Ross T Petersen Box 599 filing prints Cpl and has a name-and-field Army match. The CAF-6 filing has no shared field or signed linkage to that career.",
       "Request the signed civilian appointment, earlier employment and any cross-reference; keep the two filings separate.",("ross-other",)),
    8:("Roy C Peterson","Capt",U,"The padded Army comparison is empty. Officer and same-name leads do not independently corroborate this individual's branch or earlier job.",
       "Locate original unit and appointment orders, and trace the previous workplace.",()),
    9:("Vivian A Peterson","CAF-5",U,"The civilian grade is printed but does not identify the duties or the previous employer. Exact-name results are unlinked.",
       "Find the signed wartime appointment and the prior employer statement.",()),
    10:("William G Peterson",None,H,"The exact Army record dates June 1945 entry and the routemen group. That code names no employer or delivered product.",
        "Document a named business and determine the order of Army entry and first OSS assignment.",()),
    11:("Ross L Pethtel",None,H,"The exact Army record dates March 1943 entry and the general farm hands group. The printed Extract fr does not identify a source jacket.",
        "Locate the parent file and identify the farm or operating employer; date subsequent service.",()),
    12:("Melvin Petievich","S/Sgt",CF,"The shared protected field belongs to an Army card for Melvin Corvin and is printed on a separate Box 146 filing. No signed linkage joins the two names.",
        "Compare both jackets. Do not assign the card's dates or occupation to Petievich pending that review.",("corvin",)),
    13:("Henri Petit","Lt Col",AM,"The French officer Henri Romans-Petit is a plausible discovery lead with a documented wartime career, but rank and partial name alone do not identify this filing.",
        "Check the signed Box 600 file and French military dossier for a shared posting, alias or official reference.",("romans-petit",)),
    14:("Frank A Petito","Capt",U,"The captain rank and initials do not connect the name leads to a specific branch or a documented earlier employer.",
        "Find signed full name, unit, wartime orders and pre-service employment.",()),
    JOSEPH:("Joseph E Petitpas","1st Sgt",YES,"The wartime OSS board gives the exact name and protected field and agrees on November 1940 Army entry. Its technical sergeant grade records a different dated context from the index's first sergeant label. Its civilian salesman description does not align neatly with the earlier Army machine-shop code.",
        "Identify the sales employer and dates, reconcile the two occupation records and obtain his earlier Army unit orders.",("petitpas-board",)),
    16:("Robert L Petitt","Pfc",CF,"The protected field is shared with a separate Box 601 Robert L Pettit filing; the Army spelling agrees with that other filing. The two careers are not combined.",
        "Compare both signed jackets, including the different spellings, before using the Army card.",("pettit-other",)),
    PETKOFF:("Peter P Petkoff","Pvt",H,"Petkoff's distinctive full name and compatible Army and OSS service are documented in the engineering obituary; the 1942 Michigan engineering degree is retained. The exact-field bulk scan has no hit.",
        "Locate the signed Army entry order and any civilian job between Michigan and first OSS assignment. Later engineering employment is not projected backward.",("petkoff-enr",)),
    18:("Angelo S Petraglia","Pfc",H,"The exact Army record dates October 1942 entry and a broad construction group. Neither a contractor nor a particular trade is identified.",
        "Trace the contractor and first unit in signed work and posting records.",()),
    19:("David Petrie",None,U,"The index lacks a grade and middle name. The senior British intelligence official of the same name is not linked to this protected field or jacket by accessible evidence.",
        "Compare the signed file and branch with candidates; do not infer identity from prominence.",()),
    20:("Albert M Petrilli","2d Lt",U,"The padded comparison is empty and matching rank or similar spelling does not establish the earlier career of this officer.",
        "Find branch and dates from the original officers' orders.",()),
    21:("Nicholas C Petris","1st Lt",H,"The existing Berkeley journalism degree evidence documents study. It does not identify a newspaper employer or prove when his first attachment began.",
        "Find employment, if any, after Berkeley and the original orders documenting earlier Army duties.",("petris-oac",)),
    22:("Edward A Petro",None,H,"The exact Army record dates April 1942 entry and a gardeners and groundskeepers group, not a location or employing institution.",
        "Identify the workplace and locate the initial unit and OSS effective date.",()),
    BORIS:("Boris B Petroff",None,PR,"The institutional account identifies a highway professional with compatible wartime Army service, but it does not link his career directly to the unnumbered OSS filing.",
           "Use the signed Box 600 papers to test the North Carolina highway candidate; keep existing employment qualified.",("petroff-theta",)),
    24:("Gerard Petron",None,U,"English and French spelling leads supply no independent wartime bridge. A modern or differently named Petron cannot identify this person.",
        "Find a signed fuller name and branch, and assign nationality only if directly documented.",()),
    25:("Edward S Petros","Pvt",H,"The exact Army record dates April 1945 entry and the general farmers group. It does not identify a farm, ownership or hired employment.",
        "Find the farm, employing arrangement and evidence of whether Army entry preceded OSS.",()),
    PETROU:("Dimitri Petrou",None,YES,"The wartime OSS letter confirms the person; the dissertation cites an archival file for a transition from Free Voice of Greece. The cited account does not state a job title, salary or contract at the broadcaster.",
            "Obtain the underlying administrative record and verify whether the preceding broadcaster relationship was employment.",("petrou-letter","petrou-kent")),
    PETROVICH:("Michael B Petrovich",None,H,"The Wisconsin faculty memorial and AHA memorial identify Michael Boro Petrovich and document OSS officer service after undergraduate study. The professional obituary names Western Reserve University. Precise degree and appointment dates await institutional records.",
               "Request Western Reserve and Columbia matriculation or commencement records and the dated OSS appointment; do not infer employment.",("petrovich-uw","petrovich-aha")),
    PETROW:("Christ J Petrow",None,H,"The distinctive exact name and overlapping Harvard, Sons of Pericles and contemporary magazine evidence document the same person. The magazine records an unnamed 1936 accounting firm association, editorial board departure and reserve service. The printed Also Luc is not expanded.",
            "Identify the accounting firm and role, and find Navy-to-OSS effective dates; keep magazine and fraternal roles distinct.",("petrow-1944",)),
    29:("Donato A. F. Petrucelli",None,U,"The unusual initials are printed, but the padded Army comparison is empty and spelling variants lack an independent service bridge.",
        "Recover signed given names and employment from the original file.",()),
    30:("Anthony S Petrullo","Pvt",H,"The exact Army record dates October 1942 Enlisted Reserve Corps entry and the musicians and teachers of music group, not a school or employer.",
        "Find actual work, reserve activation, and a dated OSS assignment, without borrowing the careers of other Petrullo filings.",()),
    CHARLES:("Charles E Petrullo","S/Sgt",YES,"The wartime board agrees on exact name, grade and protected field and confirms April 1942 Army entry. Its January 1944 OSS assignment was already effective operationally while transfer from Air Service Command was still pending.",
             "Get the formal transfer order and civilian work statement; hold the truncated Italian Ar note unchanged.",("charles-board",)),
    VINCENZO:("Vincenzo Petrullo",None,YES,"Penn Museum's two related finding aids link the anthropologist to OSS and to dated prewar work: a short 1935 Gulf Oil Company engagement, then WPA work and Mexico research.",
               "Find the original 1935 contract to distinguish legal employing entity, and determine a sponsor and exact date for his last research before OSS.",("vincenzo-penn","vincenzo-expedition")),
    33:("Alex J Petruska",None,U,"The printed Extract fr note is incomplete. Variant-name results did not verify the person's wartime identity or the civilian job.",
        "Locate the originating extract and signed appointment with prior work.",()),
    KROGER:("Kroger Pettengill","1st Lt",H,"Princeton identifies a distinctive name, early economics study, the first-lieutenant rank and both Army 20th Armored Division and OSS service. Its memorial does not date the transfer between the assignments.",
            "Find original 20th Armored Division and OSS orders and verify the order; do not project later banking work backward.",("kroger-princeton",)),
    35:("Donald R Petterson",None,U,"The printed note is Also 369, without identifying the destination by itself. A postwar geography lead does not establish this person's earlier work.",
        "Resolve the printed cross-reference from the underlying file and confirm early career evidence.",()),
    36:("Thomas M Pettey","Maj",U,"The major grade and name do not independently establish earlier service or employment; same-name military leads are insufficient.",
        "Find signed prior posting orders and the civilian occupation statement.",()),
    37:("William J Pettigrew","1st Sgt",U,"The exact-field Army comparison is empty. Other same-name service records do not independently identify his unit or past work.",
        "Locate the signed service file, Army unit history and earlier employer.",()),
}
NOTES = {11:"Extract fr",PETROW:"Also Luc",CHARLES:"Italian Ar",33:"Extract fr",35:"Also 369"}
E,R,M = "enlistment","enlisted_reserve_corps","name_agrees"
MATCHES = {
    10:(M,"180645","535",E),11:(M,"290343","316",E),12:("name_conflict","021042","992",E),
    JOSEPH:(M,"261140","878",E),16:("name_conflict","170744","992",E),
    18:(M,"231042","732",E),22:(M,"130442","340",E),25:(M,"240445","306",E),
    30:(M,"011042","024",R),CHARLES:("surname_given_only","280442","048",E),
}
PADDED={5,8,20,29}
EMPTY=PADDED|{PETKOFF,37}
SHARED={12:(94,2,146,"Melvin Corvin"),16:(366,40,601,"Robert L Pettit")}
OCCUPATIONS={
    10:("Routemen",174),11:("General farm hands",172),
    JOSEPH:("Machine shop and related occupations, not elsewhere classified",174),
    18:("Construction occupations, not elsewhere classified",174),22:("Gardeners and groundskeepers",172),
    25:("General farmers",172),30:("Musicians and teachers of music",171),CHARLES:("Draftsmen",171),
}
OLD={12:ID,13:ID,16:ID,BORIS:ID,PETROU:"verified_employer_found",VINCENZO:"documented_prewar_employer_found"}
NEW={**OLD,**dict.fromkeys((10,11,18,22,25,30,PETROVICH),TEMPORAL),JOSEPH:OCC,PETROU:ARCHIVE}
REVISIONS={
    (PETROU,1):("dimitri-petrou-free-voice-b752","dimitri-petrou-free-voice-claim-b752"),
    (PETROW,1):("christ-petrow-sons-pericles-b752","christ-petrow-sons-pericles-claim-b752"),
    (CHARLES,3):("charles-petrullo-air-service-command-b752","charles-petrullo-air-service-command-claim-b752"),
    (VINCENZO,2):("vincenzo-petrullo-wpa-b752","vincenzo-petrullo-wpa-claim-b752"),
}


def validate(db,archive):
    actual={r:(p,grade,where,note) for p,r,grade,where,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if actual!={r:(PAGE,d[1],LOC,NOTES.get(r)) for r,d in CASES.items()}:
        raise ValueError("Recheck the printed Box 600 row boundaries or fields.")
    for r in SHARED:
        twin=db.execute("""SELECT o.source_page,o.source_row_number,o.box_number,p.display_name,l.person_id=x.person_id
          FROM source_records s JOIN person_source_links x ON x.source_record_id=s.source_record_id
          JOIN source_records o ON o.serial_number_normalized=s.serial_number_normalized AND o.source_record_id<>s.source_record_id
          JOIN person_source_links l ON l.source_record_id=o.source_record_id JOIN person_entities p ON p.person_id=l.person_id
          WHERE s.source_page=? AND s.source_row_number=?""",(PAGE,r)).fetchall()
        if twin!=[(*SHARED[r],0)]:
            raise ValueError("Recheck the separate-name shared protected reference.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck eligible comparison rows.")
    for k,row in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in row["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or row["shared_identifier"]!=(k in SHARED) or (
            row["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def filing_org(db,key,old_affiliation):
    org_id,=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",
                       (_stable_id("affiliation",old_affiliation),)).fetchone()
    return existing_org(db,P+key,org_id)


def army_roles(k):
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    high=k in (JOSEPH,CHARLES)
    basis="documented_prewar" if high else "temporal_relation_uncertain"
    role="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    label,image=OCCUPATIONS[k]
    corroboration=("petitpas-board",) if k==JOSEPH else ("charles-board",) if k==CHARLES else ()
    return [
        result("army","U.S. Army",role,"military_assignment","high" if high else "medium",A,
               f"Army record dated {day}; no prior unit or immediate transfer inferred",basis,
               f"The matched Army card dates {role} to {day}.",
               "The board corroborates the month and year of Army entry." if high else
               "Reserve entry is not active-duty or OSS assignment." if layout==R else "The first OSS effective date has not been fixed.",
               ("army-data",*corroboration),("tech","timeline"),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded at {day} Army entry; actual civilian dates not given",basis,
               f"The matched Army record gives civilian category {code}: {label.lower()}.",
               "The board reports sales work rather than machine-shop work; exact sequence and reason for the difference are unknown."
               if k==JOSEPH else "The coded group does not supply a named employer, specific job or final civilian role.",
               ("army-data",f"code-{image}"),("tech",*corroboration)),
    ]


def findings(k):
    if k==JOSEPH:
        return [*army_roles(k),result(None,None,"Salesman (reported)","unknown","high",A,
            "Earlier civilian work reported in the 1944 interview; precise dates not given","documented_prewar",
            "The wartime personnel board reports that Joseph E. Petitpas previously worked in sales.",
            "The card instead records a machine-shop category. Neither record identifies an employer or proves that the two occupations were simultaneous.",
            ("petitpas-board",),("army-data",))]
    if k==PETKOFF:
        return [result("army","U.S. Army","Army service","military_assignment","medium",C,
            "Wartime enlistment reported after engineering studies; date, unit and order unavailable","documented_prewar",
            "The Engineering News-Record obituary places Petkoff's Army enlistment before his OSS service.",
            "The article dates the 1942 Michigan degree, not the enlistment or transfer. Later engineering work is not pre-OSS evidence.",
            ("petkoff-enr",))]
    if k==PETROU:
        return [result("free-voice","British-sponsored Free Voice of Greece","Broadcaster affiliation; duties unspecified",
            "professional_affiliation","high",C,"Explicit transition; no date or contract in the accessible account","explicit_immediate",
            "An archive-based study reports that Dimitri Petrou came to OSS from Free Voice of Greece.",
            "The wartime letter confirms his OSS work. The cited transition does not by itself establish paid employment at the broadcaster.",
            ("petrou-kent",),("petrou-letter",),immediate=True)]
    if k==PETROVICH:
        return [result("western-reserve","Western Reserve University","Undergraduate (reported)","student","medium",B,
            "Earlier undergraduate work; registrar date not independently fixed","documented_prewar",
            "The AHA memorial names Western Reserve University as Petrovich's undergraduate institution.",
            "The faculty memorial confirms undergraduate work before OSS but does not name the institution. Exact degree dates and the timing of Columbia study are not independently established.",
            ("petrovich-aha",),("petrovich-uw",),location=("Cleveland","Ohio","United States"))]
    if k==PETROW:
        return [
            result("sons","Sons of Pericles","Supreme President","professional_affiliation","high",B,
                "Elected in 1936; re-elected in 1937 and 1938; succeeded in August 1939","documented_prewar",
                "The 1936 convention report records Petrow's election as Supreme President, and the 1939 convention account records his successor.",
                "Contemporary reporting and the detailed archival history support the earlier term and succession rather than the dates on a modern roster. The elected position is not evidence of pay.",
                ("petrow-election","petrow-reelection","sons-history"),("sons-roster",),start="1936",end="1939-08"),
            result("franklin","Benjamin Franklin University","Commercial science student","student","high",B,
                "Bachelor's degree June 1936; master's coursework reported later in 1936","documented_prewar",
                "The 1936 convention report records a Bachelor of Commercial Science in June and further coursework at Benjamin Franklin University.",
                "The source does not establish completion of the master's program or any employment at the school.",
                ("petrow-election",),("franklin-loc",)),
            result("ahepan","The Ahepan","Editorial board member","professional_affiliation","high",B,
                "Listed on the November–December 1941 masthead; departed with the May–June 1942 issue","documented_prewar",
                "The Ahepan records his editorial board membership and reports that he left when he entered military service.",
                "The masthead and editorial notice do not establish compensation or a separate job offer.",
                ("ahepan-masthead","ahepan-editorial"),end="1942-06"),
            result("naval-reserve","U. S. N. R., Amphibious Forces","Ensign, Amphibious Forces","military_assignment","medium",B,
                "Documented by late 1942; first assignment and OSS orders not available","temporal_relation_uncertain",
                "The Ahepan lists Christ J. Petrow as a Naval Reserve ensign serving with the Amphibious Forces.",
                "The listing places him at Galveston, but does not establish a unit number or immediate transfer to OSS.",
                ("ahepan-navy",),("petrow-1944",),location=("Galveston","Texas","United States")),
            result(None,"Unnamed public accounting firm","Accounting firm association (reported)","professional_affiliation","medium",B,
                "Reported in September–October 1936; precise dates and role not stated","documented_prewar",
                "The 1936 convention report associates Petrow with an unnamed public accounting firm in Washington, D.C.",
                "The report does not identify the firm, his title or proof of paid employment.",
                ("petrow-election",),location=("Washington","District of Columbia","United States")),
        ]
    if k==CHARLES:
        return [*army_roles(k),result("air-service","Air Service Command","Army command while OSS transfer was pending",
            "military_assignment","confirmed",A,"OSS duty dated January 7, 1944; formal transfer still pending at the board review",
            "temporal_relation_uncertain",
            "The board identifies Air Service Command as the issuing command for Charles E. Petrullo's OSS duty while his formal transfer was still pending.",
            "Command authority overlapped with active OSS duty, so the OSS assignment day is not asserted to be the end of his prior assignment.",
            ("charles-board",))]
    if k==VINCENZO:
        return [
            result("gulf","Gulf Oil Company","Anthropological fieldwork","employment","high",B,
                "About one month in 1935 before his September 23 return; exact contract dates unknown","documented_prewar",
                "Penn Museum's expedition finding aid records that Petrullo stayed in Venezuela to work for Gulf Oil Company in 1935.",
                "The archive names the oil company and research context but no legal subsidiary or contract title. Later WPA work and Mexico research preclude treating Gulf as the immediate or final civilian affiliation.",
                ("vincenzo-expedition",),("vincenzo-penn",),start="1935",end="1935",location=(None,None,"Venezuela"),field="named"),
            result("wpa","WPA","Archaeological consultant","government_assignment","high",B,
                "1937–1939; research in Mexico followed in 1940","documented_prewar",
                "Penn Museum records that Petrullo worked for the WPA as an archaeological consultant from 1937 to 1939.",
                "This is documented earlier work. The subsequent Mexico study has no identified sponsor, so the WPA is not asserted to be the final civilian affiliation.",
                ("vincenzo-penn","vincenzo-expedition"),start="1937",end="1939"),
            result(None,None,"Research on the Mexican Revolution","unknown","medium",B,
                "Research reported in 1940, before wartime government work","documented_prewar",
                "Penn Museum records that Petrullo studied the socioeconomic history of Mexico's revolution in Mexico in 1940.",
                "The finding aids do not identify a sponsor or say whether the study was paid or self-directed.",
                ("vincenzo-penn","vincenzo-expedition"),start="1940",end="1940",location=(None,None,"Mexico")),
        ]
    if k==KROGER:
        return [result("armored","20th Armored Division","First lieutenant","military_assignment","medium",B,
            "Wartime Army service reported without divisional or transfer dates","temporal_relation_uncertain",
            "Princeton's memorial reports that Kroger Pettengill served as an Army first lieutenant in the 20th Armored Division as well as OSS.",
            "The account does not explicitly sequence the two assignments. This is not a civilian role or proven immediate precursor.",
            ("kroger-princeton",))]
    return army_roles(k) if k in OCCUPATIONS else []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=[json.loads(f.read_text(encoding="utf-8")) for f in PRIOR]
    prev={s["key"]:s for b in prior for s in b["sources"]}
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,5,BOX),locator="Printed p. 366, rows 5 and 7–37; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Army record exact-field and comparison-only padded review; protected fields withheld"),
        dict(tech,key=P+"tech",locator="Army regular and reserve layouts and historical civilian categories"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "COI and formal OSS establishment and dissolution",A),
        *[dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
               locator=f"Army occupation classification, PDF image {img}") for img in (171,172,174)],
        *[dict(index_doc(idx,P,p,r,b),key=P+k) for p,r,b,k in
          ((366,6,599,"norman-other"),(365,36,599,"ross-other"),(94,2,146,"corvin"),(366,40,601,"pettit-other"))],
        *[dict(prev[old],key=P+k) for old,k in (
            ("enr-petkoff-b751","petkoff-enr"),("oac-petris-b751","petris-oac"),("theta-petroff-b751","petroff-theta"),
            ("elia-petrou-b752","petrou-letter"),
            ("uw-petrovich-b752","petrovich-uw"),("ahepa-1944-petrow-b752","petrow-1944"),
            ("penn-petrullo-b752","vincenzo-penn"),("princeton-pettengill-b752","kroger-princeton"))],
        dict(prev["kent-petrou-b752"],key=P+"petrou-kent",
             stable_url="https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=kent1271704826&disposition=inline#page=190",
             archival_identifier="RG 226/190 73/33 (personnel administrative file cited in note 275)"),
        source(P+"romans-petit","https://www.ordredelaliberation.fr/fr/compagnons/henri-romans-petit",
               "Henri Romans-Petit",None,"Ordre de la Libération",None,"Biographical note; possible identity lead only",B),
        dict(prev["hoover-petrullo-b752"],key=P+"charles-board",stable_url=HOOVER+"#page=56",
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9, item LVI",
             locator="PDF image 56, printed p. 57, item LVI; exact reference checked privately"),
        dict(prev["hoover-petrullo-b752"],key=P+"petitpas-board",stable_url=HOOVER+"#page=63",
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9, item IC",
             locator="PDF image 63, printed p. 64, item IC; exact field checked privately"),
        source(P+"petrovich-aha","https://www.historians.org/perspectives-article/obituaries-november-1989/",
               "Obituaries, November 1989: Michael Boro Petrovich",None,"American Historical Association","1989-11",
               "Career and education paragraph of the Michael Boro Petrovich memorial",B),
        source(P+"petrow-election",AHEPA+"1936-Ahepa-Magazines-Opt.pdf#page=216","Sons of Pericles convention report",
               None,"The Ahepa Magazine","1936-09","September–October 1936, printed p. 30; election and education paragraph",B),
        source(P+"petrow-reelection",AHEPA+"1937-Ahepa-Magazines-Opt.pdf#page=247","Sons of Pericles Section",
               None,"The Ahepa Magazine","1937-09","September–October 1937, PDF image 247; re-election and council caption",B),
        source(P+"franklin-loc","https://blogs.loc.gov/inside_adams/2019/01/bfu-inspired-by-ben-franklin/",
               "BFU: Inspired by Ben Franklin",None,"Library of Congress","2019-01",
               "Historical university location and commercial and accounting programs; context only",B),
        source(P+"sons-history",SONS_HISTORY,"AHEPA History: The Sons of Pericles","George Leber","Order of AHEPA","1972",
               "Re-election in 1938 and election of Nick Strike as Petrow's successor in August 1939",B),
        source(P+"sons-roster","https://www.sonsofpericles.org/past-supreme-presidents","Past Supreme Presidents",
               None,"Sons of Pericles",None,"Modern roster entry gives dates that differ from the convention reporting",B),
        source(P+"ahepan-masthead",AHEPA+"1941-Ahepa-Magazines-Opt.pdf#page=100","The Ahepan: masthead",
               None,"Ahepan Publishing Company","1941-11","November–December 1941 masthead, editorial board",B),
        source(P+"ahepan-editorial",AHEPA+"1942-Ahepa-Magazines-Opt.pdf","The Ahepan: editorial notice",
               None,"Ahepan Publishing Company","1942-05","May–June 1942 issue, notice announcing editorial board members' departure for military service",B),
        source(P+"ahepan-navy",AHEPA+"1942-Ahepa-Magazines-Opt.pdf#page=186","The Ahepan: service listing",
               None,"Ahepan Publishing Company","1942","Late 1942 listing of past presidents in military service; Galveston posting",B),
        dict(source(P+"vincenzo-expedition",MUSEUM,"Vincenzo Petrullo Expedition records",None,
                    "Penn Museum Archives",None,"Biographical note, 1935 joint expedition and work for Gulf Oil Company",B),
             archival_identifier="Penn Museum finding aid 552879"),
    ]
    orgs=[
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"western-reserve","f15da6d6-8f21-5bb7-a6be-bbb70d1ec712"),
        existing_org(db,P+"franklin","ef723068-62da-5c0d-a91f-92f57c417263"),
        *[filing_org(db,k,old) for k,old in (
            ("free-voice",REVISIONS[PETROU,1][0]),("sons",REVISIONS[PETROW,1][0]),
            ("air-service",REVISIONS[CHARLES,3][0]),("wpa",REVISIONS[VINCENZO,2][0]))],
    ]
    for k,name,kind,sector,note in (
        ("gulf","Gulf Oil Company","oil and gas company","business_and_industry",
         "Historical name as recorded in the Penn Museum finding aid. No legal subsidiary or equivalence to a corporate parent is asserted."),
        ("ahepan","The Ahepan","periodical","journalism_and_media",
         "The contemporaneous masthead names Ahepan Publishing Company as publisher; editorial membership is not proof of employment."),
        ("naval-reserve","United States Naval Reserve Amphibious Forces","military service command","military",
         "Generic command as recorded in the service listing; no numbered force or unit has been assigned."),
        ("armored","20th Armored Division","military division","military",
         "The Princeton memorial names the division, not a subordinate unit or transfer date."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,normalization_notes=note))
    cases={}
    for r,(name,_,identity,match,follow,context) in CASES.items():
        prior_attempts=5 if r==20 else 4 if r==30 else 3 if r<=23 else 2
        cases[r]=(name,BOX,OLD.get(r,ARCHIVE),prior_attempts,identity,NEW.get(r,ARCHIVE),None,match,
                  f"Box {BOX}, {LOC}: {follow}",context+(("army-data",) if r in MATCHES or r in EMPTY else ()),findings(r))
    payload=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,
                     reviewer="Before OSS: Box 600 documentary review")
    payload["bundle_version"]="b1336-box600-closeout-v1"
    for s in payload["sources"]:
        s["access_date"]=DATE
    for (r,i),(old_aff,old_claim) in REVISIONS.items():
        old_key=f"{P}{r}-{i}"
        aff=next(a for a in payload["affiliations"] if a["key"]==old_key)
        claim=next(c for c in payload["claims"] if c["affiliation_key"]==old_key)
        aff["key"]=old_aff
        claim.update(key=old_claim,affiliation_key=old_aff)
    for attempt in payload["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[r]
        attempt.update(query_variant_type="box600_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: printed index, earlier institutional or military evidence, and exact-field check where eligible.")
    for update in payload["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
        update["archival_review_priority"]="high" if update["research_status"]==OCC else priority
    return payload


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
