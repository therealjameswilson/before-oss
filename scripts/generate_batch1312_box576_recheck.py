"""Replay the Box 576 recheck without merging variant or shared-field filings."""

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
from scripts.generate_batch1152_page242_greek import ROSTER_URL
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box576-recheck_batch-1312_{DATE}.json"
BOX, PAGES, LOC = 576,(351,352),"230/86/38/01"
CONFLICT = "conflicting_sources"
ORGERON, ORISEK, ORKOULAS, ORLAN, LIBERIO = 35131,35133,35134,35135,35138
ORLICH, ORLOWICZ, JOHN, JOSEPH, JESSE, DAVID = 35141,35142,35143,35144,35145,35146
ORMOS, ORNSTEIN, THERESA, OROS, CLIFFORD = 35202,35205,35206,35207,35208
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
REGENTS = "https://asset.library.wisc.edu/1711.dl/LCP2EVHQBTRO68Z/E/file-4bbed.pdf?dl=#page=27"
WAC = "https://upload.wikimedia.org/wikipedia/commons/1/15/Blackland_Army_Air_Field_Texas_1943_Classbook.pdf#page=66"

# Printed name, grade, previous status and attempt counter, reviewed identity/status, basis and follow-up.
CASES = {
    35129:("Samuel G Oregan","Capt",ARCHIVE,2,"ambiguous",IDENTITY,
           "The United Nations record contains a later exact initialized signature, but no contemporary corroboration of branch, rank or OSS accession links it to the captain. A later posting cannot supply pre-OSS employment.",
           "Check the signed commission, full middle name and dated earlier assignment.",("oregan",)),
    35130:("Marjorie H Oreilly","Caf-4",ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army candidate, and civilian directory and O'Reilly/Oreilly results do not establish a match to the indexed H and CAF-4.",
           "Identify full signed name, civilian duty and earlier work from the original appointment.",()),
    ORGERON:("Julien A Orgeron","Pvt",OLD,2,"high_confidence",TEMPORAL,
             "The exact nonshared card records July 26, 1943 Army entry and the general-farm-hands category. Orgeron family and alternate given-name leads cannot identify a particular farm or job.",
             "Use signed first orders and earlier job schedule to resolve the employer and work dates.",("tech","code-172")),
    35132:("John Oriniak","T-5",ARCHIVE,2,"ambiguous",IDENTITY,
           "The short field has no padded hit. The one literal Army candidate and a later Pennsylvania burial lead do not independently link to this technician or his earlier work.",
           "Check signed service field and first duty before selecting the name-band candidate.",("tech",)),
    ORISEK:("John Orisek","T-4",ARCHIVE,2,"confirmed",ARCHIVE,
            "The official OSS Special Orders match the indexed name, technician grade and protected reference. The assignment in the orders is within OSS and supplies no preceding unit or employer. The exact Army comparison has no hit.",
            "Trace the earlier orders referenced in Special Orders No. 9 and the signed pre-service work record.",("tech","orisek")),
    ORKOULAS:("Alekos X Orkoulas","T-5",ARCHIVE,4,"confirmed",TEMPORAL,
              "A wartime roster provides the exact name and protected reference. A named memorial biography places him in the 122nd Infantry Battalion, and National Park Service history describes the unit-level recruiting path into OSS. 'also AS' remains an unexplained filing note.",
              "Seek dated orders from the 122nd and first OSS roster. A later restaurant ownership reference does not date pre-OSS employment.",("tech","ork-roster","ork-memorial","greek-nps")),
    ORLAN:("Joseph J Orlan","Lt","occupation_only_found",2,"confirmed","occupation_only_found",
           "The federal accounting roll agrees on the exact initialized name, officer rank and protected field. A contemporary Ukrainian Weekly memorial gives earlier Signal Corps service and a 1936 byline supports his amateur radio activity. Neither identifies a civilian employer.",
           "Verify the last military unit between early Signal Corps duty and initial OSS posting. Do not treat hobby radio as paid work.",("orlan-dpaa","orlan-obit","orlan-radio")),
    35136:("John T Orlandi","Capt",ARCHIVE,2,"ambiguous",IDENTITY,
           "The padded short field has no Army match. An initial-compatible enlisted name does not establish the captain's commission or assignment, and the printed given name is unchanged.",
           "Obtain signed officer papers and preceding service; do not borrow an enlisted candidate's employment.",("tech",)),
    35137:("Carmel V Orlando",None,ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army entry. Modern same-name search leads were excluded; they do not establish a reliable 1940s identity or employer.",
           "Use signed forenames and civilian appointment papers; do not attach modern contact details.",()),
    LIBERIO:("Liberio Orlando","T-5",CONFLICT,2,"conflicting",CONFLICT,
             "The exact protected field reaches a Liborio Orlando record. There is no reliable independent link confirming this given-name change, and the printed Liberio is unambiguous.",
             "Compare signed records for Liberio and Liborio before attributing a date or category. Preserve the printed spelling.",("tech",)),
    35139:("Pampeil Orlando","Lt",ARCHIVE,2,"unresolved",ARCHIVE,
           "The original reads Pampeil. Exact and alternate-given-name results do not establish another spelling, a confirmed officer match or earlier work.",
           "Request signed name and commission before searching unit or personnel directories again.",()),
    35140:("Edward M Orler","Caf-2",ARCHIVE,2,"unresolved",ARCHIVE,
           "One initial-compatible Army name does not establish a match to the CAF-2 filing. No signed appointment or independent employment bridge was identified.",
           "Check civilian grade, full name and earlier government or civilian employer.",()),
    ORLICH:("Peter C Orlich","T-5",ARCHIVE,2,"high_confidence",ARCHIVE,
             "The original OSS report names Peter C. Orlich with the same technician grade; the exact Army comparator is empty. Testimony about a possible scholarship and pressure to work does not establish a job, employer or enrollment before OSS.",
             "Find signed military entry and pre-service work documents; the wartime OSS duty is not the preceding job.",("tech","orlich-report","orlich-history")),
    ORLOWICZ:("Zygmunt Orlowicz","Sgt",ARCHIVE,2,"ambiguous",IDENTITY,
              "There is no literal Army hit or independent original link to the Polish teacher found under Orłowicz. The online alternate-name lead is not a verified correction or service identity.",
              "Check signed Polish and U.S. service documentation before attributing any civilian biography.",("polish",)),
    JOHN:("John Orlowsci","Pfc",CONFLICT,2,"conflicting",CONFLICT,
          "The protected field reaches an Orlowski card, but Orlowsci is printed clearly and no independent identifying record resolves that variant. No entry date or civilian group is assigned.",
          "Verify original name and reference, including distinctions from the neighboring Joseph S Orlowski.",("tech",)),
    JOSEPH:("Joseph S Orlowski","Pc",OLD,2,"high_confidence",TEMPORAL,
            "The exact protected match records September 19, 1941 Army entry and the structural or ornamental metalwork category. The OSS index says Pc; no expansion or civilian firm is inferred.",
            "Find the signed grade, earliest duty and employer behind the broad occupation group.",("tech","code-174","timeline")),
    JESSE:("Jesse M Orme","Pvt",OLD,2,"high_confidence",TEMPORAL,
           "The exact match records May 30, 1945 Army entry and a shipping or receiving clerk category. This late wartime record cannot by itself date earlier service or the first OSS posting.",
           "Verify prior service and named employer from the original file rather than treating the late card as an accession sequence.",("tech","code-171")),
    DAVID:("David Ormiston","Cpl",OLD,2,"high_confidence",TEMPORAL,
           "The nonshared exact field matches an Army card naming David K. Ormiston, dated September 25, 1942, with a general-farm-hands category. Three literal uninitialized cards exist; the category does not identify a particular farm.",
           "Confirm the full name in signed OSS records and identify the prior unit and workplace.",("tech","code-172")),
    35201:("Ralph Ormond","Pvt",ARCHIVE,4,"unresolved",ARCHIVE,
           "No exact protected match or literal Army band. Published military results using Ormond as a given name do not disambiguate this filing.",
           "Read the signed reference and full name before comparing alternate surnames.",("tech",)),
    ORMOS:("Laszlo Ormos",None,"occupation_only_found",2,"probable",IDENTITY,
           "Two Budapest newspapers report a László Ormos working for Paramount in 1930, and a later institutional account describes a filmmaker of that exact name. None independently links the filmmaker to the unnumbered OSS index filing.",
           "Check signed full name, occupation and archival accession before promoting the qualified Paramount finding or proposing an immediate predecessor.",("ormos-sep1","ormos-sep22","ormos-apsa")),
    35203:("Dorothy Ormsby","Caf-7",ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army candidate. Same-name directory and OSS searches lack a bridge to the wartime CAF-7 grade and a named earlier employer.",
           "Check signed full name, grade, previous job and date of the first appointment.",()),
    35204:("Ray C Orndorff",None,ARCHIVE,2,"unresolved",ARCHIVE,
           "There is no literal Army candidate. Searches with Orndorff, Orendorf and initial variants produced no independent link to this wartime record.",
           "Obtain signed full identity, branch or first role and previous work.",()),
    ORNSTEIN:("Jacob Ornstein",None,"verified_employer_found",2,"confirmed","verified_employer_found",
              "Wisconsin regents' records verify a paid Spanish and Portuguese assistantship in 1939–40. The unusual name and teaching field align with the 1942 professional listing and federal record of subsequent OSS work. The earlier Wisconsin assistantship does not replace the documented Washington University role.",
              "Verify the first day and total tenure at Wisconsin; retain Washington University separately and confirm whether any other affiliation intervened.",("regents","ornstein-lsa","ornstein-fed")),
    THERESA:("Theresa Orocchi","Cpl",CONFLICT,2,"conflicting",CONFLICT,
             "A 1943 Blackland Army Air Field classbook names Corporal Theresa Orocchi in the 748th WAC Post Headquarters Company. The roster fits this printed name and grade but does not explain the shared reference with Theresa A Orroch of Box 577 or establish the date of first OSS service.",
             "Request both signed files and the WAC transfer orders. Keep the two profiles separate; do not attach the Blackland posting to the other filing.",("theresa-wac","theresa-cross")),
    OROS:("Louis Oros","T-5",OLD,2,"high_confidence",TEMPORAL,
          "The exact nonshared card records Army entry on June 5, 1942, before formal OSS creation. Code 999 does not establish a defined job in the checked documentation.",
          "Find original orders and signed employment history rather than infer a civilian category from 999.",("tech","timeline")),
    CLIFFORD:("Clifford Orourke","Lt",ARCHIVE,4,"confirmed",ARCHIVE,
              "The same OSS board report that dates Clifford H. O'Rourke's Cairo-to-OSS assignment also explicitly dates his initial enlisted Army service to October 1940 and his commission to July 1943. This adds earlier military history without a civilian employer.",
              "Check the dated service record and signed prior-work statement. Keep the documented Cairo immediate predecessor separate from broad Army service.",("tech","hoover")),
}

MATCHES = {
    ORGERON:("name_agrees","260743","316","enlistment"),LIBERIO:("name_conflict","071142","677","enlistment"),
    JOHN:("name_conflict","180642","922","enlistment"),JOSEPH:("name_agrees","190941","484","enlistment"),
    JESSE:("name_agrees","300545","134","enlistment"),DAVID:("name_agrees","250942","316","enlistment"),
    OROS:("name_agrees","050642","999","enlistment"),
}
PADDED={35132,35136,CLIFFORD}
EXACT=set(MATCHES)|{ORISEK,ORKOULAS,ORLICH,35201}
BANDS={ORGERON:(1,0,0),35132:(1,0,0),ORLAN:(1,0,0),35136:(1,0,0),35140:(1,0,0),
       ORLICH:(0,2,0),JOSEPH:(2,1,5),JESSE:(1,0,0),DAVID:(3,0,0),ORNSTEIN:(1,0,0),
       THERESA:(1,0,0),OROS:(1,0,0),CLIFFORD:(3,0,0)}


def validate_baseline(db,archive):
    q=audit_dispositions(db,limit=100,single_attempt=True)["people"]
    if {r["source_page"]*100+r["source_row_number"] for r in q if r["box_number"]==BOX}!={k for k,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck Box 576 single-log cohort.")
    rows=list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
                            rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows}!=CASES.keys() or len(rows)!=26:
        raise ValueError("Recheck Box 576 membership.")
    if any((r[4],r[5],r[6] or "")!=(CASES[r[0]][1],LOC,"also AS" if r[0]==ORKOULAS else "") for r in rows):
        raise ValueError("Recheck printed grades and note.")
    results={r["page"]*100+r["row"]:r for r in compare(db,archive,*PAGES,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if results.keys()!=EXACT|PADDED:
        raise ValueError("Recheck protected comparisons.")
    for k,r in results.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in r["matches"]]
        if (r["shared_identifier"] or r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
                or hits!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck protected comparison at {k}.")
    shared=db.execute("""SELECT count(DISTINCT s.serial_number_normalized),count(DISTINCT l.person_id)
                         FROM source_records s JOIN person_source_links l USING(source_record_id)
                         WHERE s.source_page=352 AND ((s.box_number=576 AND s.source_row_number=6)
                              OR (s.box_number=577 AND s.source_row_number=14))""").fetchone()
    if shared!=(1,2):
        raise ValueError("Recheck the separate Theresa filings and shared field.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck the pinned Army name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck the name-band count at {k}.")


def findings(k):
    if k==ORNSTEIN:
        return [
            result("wisconsin","University of Wisconsin","Graduate assistant in Spanish and Portuguese","employment",
                   "confirmed",A,"Second semester of the 1939–40 academic year; exact appointment dates unknown","documented_prewar",
                   "The University of Wisconsin regents’ minutes list Jacob Ornstein as a salaried graduate assistant in Spanish and Portuguese in the second semester of 1939–40.",
                   "The salary adjustment proves employment rather than attendance alone. The documented Washington University teaching role is separate and later.",
                   ("regents",),("ornstein-lsa","ornstein-fed"),location=("Madison","Wisconsin","United States"),field="named"),
        ]
    if k==CLIFFORD:
        return [
            result("army-org","Army","Enlisted soldier; later commissioned","military_assignment","confirmed",A,
                   "Army entry in October 1940; commissioned July 1943","documented_prewar",
                   "The OSS board report records Clifford H. O’Rourke’s enlisted Army entry in October 1940 and commission in July 1943.",
                   "The earlier Army record is distinct from the specific Cairo replacement center documented immediately before the January 1944 OSS assignment.",
                   ("hoover",),start="1940-10"),
        ]
    if k==ORKOULAS:
        return [
            result("122","122nd Infantry Battalion","Likely preceding Army battalion","military_assignment","medium",B,
                   "Wartime prior unit indicated; individual transfer and accession dates unknown","probable_immediate",
                   "A named memorial biography places Alekos X. Orkoulas in the 122nd Infantry Battalion. The national park history separately describes OSS recruiting from that unit.",
                   "The roster confirms OSS identity but not an individual transfer date. The Army battalion and the later OSS group are separate assignments.",
                   ("ork-memorial","greek-nps"),("ork-roster",),immediate=True),
        ]
    if k==ORMOS:
        return [
            result("paramount","Paramount","Assistant director (probable identity)","employment","medium",C,
                   "September 1930 reporting, work in the Paris studio earlier that year","documented_prewar",
                   "Two Hungarian newspaper accounts name László Ormos as a contracted assistant director on Paramount film productions in 1930.",
                   "The film career is documented for the likely candidate; no direct record proves he is the person in the OSS index or that Paramount was the immediate predecessor.",
                   ("ormos-sep1","ormos-sep22"),("ormos-apsa",),start="1930",location=("Paris",None,"France"),field="named"),
        ]
    if k==THERESA:
        return [
            result("blackland","748th WAC Post Headquarters Company","Corporal at Blackland Army Air Field",
                   "military_assignment","medium",A,"Printed in the 1943 classbook; relation to initial OSS date unknown",
                   "temporal_relation_uncertain",
                   "The Blackland classbook captions Corporal Theresa Orocchi in the 748th WAC Post Headquarters Company.",
                   "The printed name and grade agree with this Box 576 entry. The shared reference in a distinct Box 577 filing remains unresolved. The classbook does not show a transfer to OSS.",
                   ("theresa-wac",),("theresa-cross",),location=("Waco","Texas","United States")),
        ]
    labels={ORGERON:("Farm hands, general farms",172),JOSEPH:("Structural and ornamental metal workers",174),
            JESSE:("Shipping and receiving clerks",171),DAVID:("Farm hands, general farms",172)}
    if k not in labels and k!=OROS:
        return []
    _,d,code,_=MATCHES[k]
    day=historical_entry_date(d)
    before=k in {OROS,JOSEPH}
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    roles=[result("army-org","U.S. Army","Army entry, unit not established","military_assignment",
                  "high" if before else "medium",A,f"Dated entry, {day}",basis,
                  f"The nonshared exact match documents U.S. Army entry on {day}.",
                  "The entry alone does not establish the date of first OSS service or the immediately preceding unit.",
                  ("army",),("tech","timeline") if before else ("tech",),start=day)]
    if k in labels:
        label,im=labels[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                            f"Category recorded {day}; work dates unknown",basis,
                            f"The matched card records civilian category {code}: {label.lower()}.",
                            "The group does not establish the exact job, employment dates, or a named organization.",
                            ("army",f"code-{im}"),("tech",)))
    return roles


def extra_docs(p,page):
    if page==351:
        return [
            source(p+"oregan","https://digitallibrary.un.org/record/629732/files/A_2563-FR.pdf#page=219",
                   "United Nations document A/2563",None,"United Nations Digital Library",None,
                   "PDF image 219, later signature; discovery context only",A),
            source(p+"orisek","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10121.pdf#page=7",
                   "OSS Special Orders No. 9","Office of Strategic Services","National Archives",None,
                   "PDF image 7; technician John Orisek and archival service link, protected field withheld",A),
            dict(source(p+"ork-roster",ROSTER_URL+"#page=16","Roster of Officers and Men Who Entered Greece",
                        "Office of Strategic Services","Hellenic Literary and Historical Archive (ELIA)",None,
                        "Section VIII, PDF image 16; indexed personnel match, protected field withheld",A),
                 archival_identifier="RG 226, Entry 99, Box 45, folder 5 (ELIA file label)"),
            source(p+"ork-memorial","https://www.uswarmemorials.org/html/people_details.php?PeopleID=24766",
                   "Orkoulas, Alekos X.",None,"American War Memorials Overseas",None,
                   "Individual biographical entry; earlier battalion named, restaurant ownership not dated",B),
            source(p+"greek-nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
                   "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",
                   "2008","Greece section, note 238; cohort recruiting context, not individual transfer orders",B),
            source(p+"orlan-dpaa","https://www.dpaa.mil/portals/85/WWIIAccounting/wwii_una_NEW%20YORK_20210702.pdf#page=170",
                   "World War II accounting list: New York",None,"Defense POW/MIA Accounting Agency","2021",
                   "PDF image 170; exact officer-name and field comparison; private reference withheld",A),
            source(p+"orlan-obit","https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1946-10.pdf#page=1",
                   "1st Lt. Joseph Orlan",None,"The Ukrainian Weekly","1946-03-09",
                   "Front page; earlier Signal Corps and OSS service",C),
            source(p+"orlan-radio","https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1936-07.pdf#page=4",
                   "Amateur radio contribution","Joseph J. Orlan","The Ukrainian Weekly","1936-02-15",
                   "Printed p. 4; first-person hobby context, not an employer",C),
            source(p+"orlich-report","https://www.weihsien-paintings.org/NormanCliff/history/DOCUMENTS/NormanCliffDocuments%28WEB%29.pdf#page=63",
                   "OSS report naming Peter C. Orlich","Office of Strategic Services","National Archives reproduction / Norman Cliff collection",
                   "1945","PDF image 63, item 4; exact name and technician grade in OSS, not an earlier appointment",A),
            source(p+"orlich-history","https://weihsien-paintings.org/topica/archives/2001.htm",
                   "Weihsien recollections and correspondence",None,"Weihsien historical archive","2001",
                   "Postwar recollection of an education lead; no confirmed college attendance or employer",C),
            source(p+"polish","https://archiwum.pan.pl/images/wydawnictwa/biuletyn-apan-nr-56.pdf#page=196",
                   "Article on Zygmunt Orłowicz","Katarzyna Słojkowska","Archive of the Polish Academy of Sciences",None,
                   "Image 196, documented Polish candidate unlinked to the OSS filing",B),
        ]
    return [
        source(p+"regents",REGENTS,"Minutes of the University of Wisconsin Board of Regents","Board of Regents",
               "University of Wisconsin Digital Collections","1940-05-11",
               "PDF image 27, Salary and Service Adjustments item 10, salaried graduate assistantship",A),
        source(p+"ornstein-lsa","https://languagelog.ldc.upenn.edu/myl/JoosLSA_Notes1.pdf",
               "1942 Linguistic Society of America membership listing",None,"Linguistic Society of America (reproduction)",
               "1942","Printed p. 137 in the reproduced passage, teaching at Washington University",C),
        source(p+"ornstein-fed","https://www.govinfo.gov/content/pkg/GPO-CRECB-1950-pt12/pdf/GPO-CRECB-1950-pt12-1-2.pdf",
               "Congressional Record: Presidential message on H.R. 1799",None,"U.S. Government Printing Office / GovInfo",
               "1950","Printed p. 15790, civilian OSS service",A),
        source(p+"ormos-sep1","https://epa.oszk.hu/04400/04433/00565/pdf/EPA04433_hetfoi_naplo_1930_35.pdf#page=10",
               "Hétfői Napló: Paramount signs a young Hungarian journalist as director",None,
               "Hétfői Napló / National Széchényi Library, Hungary","1930-09-01",
               "Printed p. 10, article on László Ormos in studio production in Paris",C),
        source(p+"ormos-sep22","https://epa.oszk.hu/04400/04471/00047/pdf/EPA04471_reggeli_ujsag_02_evf_40_sz_1930_szeptember_22.pdf#page=16",
               "Reggeli Újság: film news",None,"Reggeli Újság / National Széchényi Library, Hungary","1930-09-22",
               "Printed p. 16; identifies Ormos as a contracted assistant director for Paramount",C),
        source(p+"ormos-apsa","https://apsa.org/wp-content/uploads/2022/12/Tap-2014-vol48no4.pdf#page=9",
               "Women Psychoanalysts at NYPSI",None,"The American Psychoanalyst","2014",
               "Vol. 48 no. 4, printed p. 9; Hungarian documentary-filmmaker candidate identity",B),
        source(p+"theresa-wac",WAC,"Blackland Army Air Field classbook","Blackland Army Air Field",
               "U.S. Army Air Forces (digitized copy)","1943",
               "PDF image 66, photo caption for the 748th WAC Post Headquarters Company",A),
        dict(index_doc(official()[0],p,352,14,577),key=p+"theresa-cross",
             locator="Printed p. 352, row 14, Box 577; separate filing, protected field withheld"),
        dict(source(p+"hoover",BOARD,"OSS board proceedings","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944-05",
                    "PDF image 47, report p. 48, item XI; enlisted entry, commission and later Cairo-to-OSS assignment",A),
             archival_identifier="Hoover digital media item 331573"),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    whole=dict(bundle_version="b1312-box576-v1",reviewer="Before OSS: Box 576 documentary recheck",sources=[],organizations=[],
               affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in PAGES:
        p=f"b1312-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs=[
            dict(index_doc(idx,p,page,min(local)%100,BOX),locator=f"Printed p. {page}, Box 576; protected fields withheld"),
            dict(army,key=p+"army",locator="Pinned file: exact, padded, and literal-name comparisons"),
            dict(tech,key=p+"tech",locator="Army card date and occupation fields"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives",None,"Finding aid only; no original OSS jacket consulted",A),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI and OSS establishment; does not date individual transfer",A),
            *extra_docs(p,page),
        ]
        if page==351:
            for im in (171,172,174):
                docs.append(dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                                 locator=f"Image {im}; visually checked Army code table"))
        orgs=[existing_org(db,p+"army-org",ARMY_ID)]
        if page==351:
            orgs.append(existing_org(db,p+"122","2405baa3-705e-5fce-9a65-25d343587817"))
        else:
            orgs.extend([existing_org(db,p+"wisconsin","8ee65218-102f-5434-96d1-b015ab60f5b2"),
                         existing_org(db,p+"paramount","95fa3b54-ac96-548a-95a4-f85449c459f4"),
                         dict(key=p+"blackland",canonical_name="748th WAC Post Headquarters Company",
                              historical_name="748th WAC Post Headquarters Company",organization_type="Army company",
                              sector="military",city="Waco",state_or_region="Texas",country="United States",
                              parent_organization_id="6de4acc9-1159-53e0-b9aa-887ba656b902",
                              normalization_notes="Named unit caption in the Blackland classbook; not merged with the field or with OSS.")])
        variants={DAVID:["David K. Ormiston"],ORLAN:["Joseph J. Orlan"],CLIFFORD:["Clifford H. O’Rourke"]}
        cases={k%100:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get(k),v[6],f"Box {BOX}, {LOC}: {v[7]}",
                      ("army","hq",*v[8]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=whole["reviewer"])
        for doc in part["sources"]:
            doc["access_date"]=DATE
        for a in part["research_attempts"]:
            k=page*100+int(a["key"].rsplit("-",1)[-1])
            good,missing,other=BANDS.get(k,(0,0,0))
            a.update(query_text=f"{CASES[k][0]}: index and archival context, eligible Army comparison, name variants, work and institutional chronology.",
                     query_variant_type="box576_documentary_recheck",rejection_reasons=CASES[k][6],
                     research_notes=f"Literal Army survey: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
        for u in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority in {"high","critical"}:
                u["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            whole[key].extend(part[key])
    return whole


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
