"""Finish the Box 579 recheck and reopen selected Box 580 chronology cases."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1298_box562_recheck import RESERVE_ID
from scripts.generate_batch1314_boxes578_579_recheck import CASES as PREVIOUS

DATE, LOC = "2026-12-03", "230/86/38/01"
OUT = ROOT / f"research/evidence-box579-closeout_batch-1315_{DATE}.json"
BASE_EVIDENCE = ROOT / "research/evidence_research-and-analysis-predecessor-pathways_batch-023_2026-07-29.json"
PADOVER, PAECHTER, PAGE, PACHOWICZ = 35429,35431,35436,35420
H,U,AMB,CF = "high_confidence","unresolved","ambiguous","conflicting"
CS = "conflicting_sources"
INTERIOR, INTERIOR_CLAIM = "saul-padover-interior","employment-saul-padover-interior"
ALBANY_PADOVER = "https://archives.albany.edu/static/pdf/ger010.pdf#page=3"
ALBANY_PAECHTER = "https://archives.albany.edu/description/catalog/ger071"
CIA_PAGE = "https://www.cia.gov/stories/story/eloise-page/"

# Printed index name and grade, prior status/counter, reviewed identity and outcome.
# A candidate mentioned in an assessment is not an accepted name variant.
CASES = {
    35319:("Barbara G Ottinger",None,ARCHIVE,2,U,ARCHIVE,
           "The leaf prints 'folder se'. No literal Army candidate or independent wartime record resolves the folder note or permits a civilian employment attribution.",
           "Recover the original note or crossfile and the signed appointment.",()),
    35320:("Frank F Otto",None,ARCHIVE,2,AMB,IDENTITY,
           "The PDF puts Frank F entirely in the given-name cell. The 1942 Rochester directory contains a same-name entry but does not supply an OSS connection or enough identifying details. The compound source field was not converted into an exact split-field match.",
           "Verify the signed given name, middle initial and first civilian or military posting.",("rochester-otto",)),
    35321:("Heinz J Otto","Pfc",ARCHIVE,2,U,ARCHIVE,
           "No exact protected Army match, and the known literal candidate has a different initial. Records using Otto as a given name are not matches.",
           "Check signed service reference, name and branch before attributing a work or service history.",()),
    35322:("Henry S Otto","Lt Col",ARCHIVE,2,AMB,IDENTITY,
           "The 1937 hand-stamp patent documents a same-initial inventor. It does not corroborate the officer's service or establish that the inventor and lieutenant colonel are the same person; the literal Army name band has multiple candidates.",
           "Use signed commission, place and date identifiers to distinguish the patent candidate and earlier work.",("otto-patent",)),
    35324:("Betty N Otwell","Caf-4",ARCHIVE,2,U,ARCHIVE,
           "The printed 'aka Pall' supplies a search clue, not a documented expansion, spouse relationship or separate signed identity.",
           "Check the Pall cross-reference and both names on civilian appointment records.",()),
    35327:("Mildred B Oulahan","Caf-7",ARCHIVE,2,U,ARCHIVE,
           "No literal Army candidate; the Hoover Library's Oulahan collection is filed under Richard V. Oulahan and does not corroborate the indexed person's signature or grade.",
           "Seek original civilian appointment papers; do not infer an employer from another Oulahan's career.",("oulahan-aid",)),
    35328:("Jerome H Ourada",None,ARCHIVE,2,AMB,IDENTITY,
           "The exact Army and literal-name comparisons are empty. A Sheboygan school list names Jerome Ourada in 1936 without an initial or wartime connection; it does not verify the indexed person's school or an employer.",
           "Compare wartime service, school records and the signed protected reference before selecting the candidate.",("ourada-school",)),
    35330:("Adrien Outellett","T-5",ARCHIVE,4,U,ARCHIVE,
           "The page prints Outellett, not Ouellet or Ouellette. Neither an exact Army match nor a reliable source verifies a corrected spelling or earlier assignment.",
           "Read the signed name and branch before substituting a French spelling or matching a roster.",()),
    35334:("Nellie J Overhulser","P-1",ARCHIVE,2,AMB,IDENTITY,
           "The earlier teacher lead remains unlinked. The federal educational directory's different-initial Overhulser entry in Watertown is not corroboration of this P-1 filing.",
           "Check civil service history and original middle name before attributing a classroom or last civilian job.",("teacher-dir",)),
    35336:("Catherine H Overton","Caf-4",ARCHIVE,2,U,ARCHIVE,
           "No literal Army candidate or matching signed CAF-4 appointment; the nearby Overton filings do not establish family, work or identity links.",
           "Check full name, grade and former civilian department.",()),
    35337:("George W Overton","Lt",ARCHIVE,2,AMB,IDENTITY,
           "Six literal initial-compatible Army names lack an independent link to the indexed lieutenant. 'files on l' is preserved without assuming how it ends.",
           "Request the referenced file and dated commission before attaching service histories.",()),
    35338:("Jane H Overton",None,ARCHIVE,2,U,ARCHIVE,
           "The literal Army comparison is empty. An adjacent surname match is not evidence of her prior work or appointment.",
           "Recover signed identity and beginning dates of government or civilian appointment.",()),
    35339:("Robert M Overton","WO JG",ARCHIVE,2,AMB,IDENTITY,
           "Four initial-compatible literal Army candidates do not prove a warrant. Records under a different middle initial or rank were not attributed.",
           "Read the signed warrant and earliest assigned unit.",()),
    35340:("Alice M Ovington","Caf-4",ARCHIVE,2,U,ARCHIVE,
           "A same-surname activist biography and an Alice Ovington with another middle name do not identify this wartime civilian filing.",
           "Confirm the exact signed full name and earlier civilian workplace.",()),
    35343:("George H Owen","Capt",ARCHIVE,2,AMB,IDENTITY,
           "The literal Army band has six compatible records but none independently establishes the indexed captain's commission and location.",
           "Distinguish the common exact names using the signed commission and preceding posting.",()),
    35344:("Robert W Owen","Y 1/c",ARCHIVE,2,AMB,IDENTITY,
           "Thirteen compatible names in the Army band are not matches to a naval yeoman absent independent identifiers.",
           "Cross-check original Navy muster and transfer orders rather than select an Army namesake.",()),
    35345:("Barbara L Owens","Caf-2",ARCHIVE,2,U,ARCHIVE,
           "No literal Army candidate or dated civilian appointment tied to the indexed middle initial and CAF-2 grade.",
           "Use signed prior-employer and grade records to disambiguate.",()),
    35346:("David A Owens",None,ARCHIVE,2,AMB,IDENTITY,
           "Four Army names with compatible initials are unlinked to this unnumbered, ungraded filing.",
           "Establish at least two independent identity details before attributing prior work.",()),
    35401:("Emily L Owens","Caf-1",ARCHIVE,2,U,ARCHIVE,
           "The only literal Army candidate carries a different middle initial and does not identify a civilian CAF-1 appointment.",
           "Check original full middle name, first assignment and work statement.",()),
    35402:("Louise Owens","Caf-3",ARCHIVE,2,U,ARCHIVE,
           "The literal Army band is empty. The broad civilian grade alone cannot identify a namesake or employer.",
           "Locate the signed middle name or pre-appointment work history.",()),
    35405:("Sara L Owens","Caf-3",ARCHIVE,2,U,ARCHIVE,
           "The PDF says Sara. Sarah is a search spelling, not a correction; no signed record or dated work is connected.",
           "Verify both spelling and prior employer in original records.",()),
    35406:("George W Owings","Lt",ARCHIVE,2,AMB,IDENTITY,
           "The padded Army field has no match. A plausible same-name officer appears in other material, but the lieutenant filing lacks corroboration beyond name and generic service.",
           "Compare original commission, middle name and dated prior unit before attributing work.",()),
    35409:("Margit R Oxholm","Caf-3",ARCHIVE,2,AMB,IDENTITY,
           "An early Trondheim directory documents a Margit Oxholm clerk without the indexed initial. Neither that directory nor an adjacent Axel Oxholm filing ties the clerk to this wartime CAF-3 entry.",
           "Check a signed full name and appointment; do not borrow the adjacent executive's biography.",("oxholm-directory",)),
    35410:("Francis X Oxley","T-5",ARCHIVE,2,U,ARCHIVE,
           "The exact Army comparison has no match; the literal candidate differs in middle initial. An expansion to Xavier is not documented.",
           "Check complete signed name and branch, then identify earlier assigned unit.",()),
    35411:("George M Oye",None,ARCHIVE,2,AMB,IDENTITY,
           "The Densho and AFSC histories document a George Oye but do not independently match the indexed M or an OSS appointment. The same-name modern contractor is not pre-OSS evidence.",
           "Confirm signed middle name, place and first OSS duty before attributing any of the candidate's biography.",("oye-densho","oye-afsc")),
    35412:("Eston W Oyler","Pvt",ARCHIVE,2,AMB,IDENTITY,
           "The exact and literal Army comparisons are empty. A 1959 library correspondence inventory gives the same initialized name but no independent wartime bridge or earlier employer.",
           "Read the signed branch and dates before linking the correspondence or attributing earlier work.",("oyler-archive",)),
    35417:("Durant L Pace","Pfc",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared Army entry is dated July 1941, before formal OSS establishment. Its code identifies a group of metal-production occupations, not a particular plant.",
           "Find dated orders, employer and exact occupational duties.",()),
    35418:("Joseph A Pacheco","Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card gives May 1942 Army entry and the meatcutter category excluding slaughtering and packing houses. It does not name a shop.",
           "Trace first orders and obtain signed employer details; reject name-only candidates.",()),
    PACHOWICZ:("Henry S Pachowicz",None,CS,2,CF,CS,
              "Two Army rows attach to the same protected field: one name agrees and the other does not, and the entry dates differ. They cannot establish this person's entry or prior study.",
              "Resolve the competing original cards against the signed OSS file before assigning either date or student status.",()),
    35425:("Fred M Padgett",None,ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared match records Reserve Corps entry and the electroplating/galvanizing group. The ledger date is not an active-duty date or a named employer.",
           "Check Reserve-to-active reporting order, first OSS posting and named workplace.",()),
    35426:("Harold E Padgett",None,ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared Army card dates to September 1945, before formal OSS dissolution but too late to infer that it preceded this individual's first OSS posting. Its credit-work category names no firm.",
           "Separate any earlier service from the late Army event; trace the signed civilian work record.",()),
    PADOVER:("Saul K Padover","P-6","verified_employer_found",3,H,TEMPORAL,
             "The 1943 federal register documents Assistant to the Secretary. The Albany and New York archival accounts agree on Interior service but differ in how far they date it; Albany also places 1944 FCC work before documented 1944 OSS activity. A contemporary byline and Albany confirm an earlier California research position; Albany also dates Chicago research to 1932.",
             "Find the dated FCC appointment, personnel transfer and first OSS or Army order before ranking immediate and last civilian affiliations.",("padover-albany","padover-register","padover-nypl","ahr","mercury")),
    35430:("Joseph Padula","T-4",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared match documents October 1942 Army entry and a painting category. A roster places Joseph Padula in later OSS service but does not establish a direct transfer or explain the T-4/T-5 difference.",
           "Seek dated military assignments and earlier employer; do not infer a contractor from the occupation code.",("simcol",)),
    PAECHTER:("Henry M Paechter",None,"documented_prewar_employer_found",2,H,"documented_prewar_employer_found",
              "The archival finding aid identifies Henry M. Pachter as Heinz Maximilian Paechter, names the Berlin school where he lectured, and separately identifies Paris membership in the Universitaire Populaire. Earlier lectures do not establish a salaried appointment. OWI and OSS consultancy dates are not resolved.",
              "Check lecture appointment terms and precisely dated Office of War Information and OSS work.",("paechter-aid","paechter-print")),
    35433:("Joseph M Pagano","T-5",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card documents a September 1942 Army entry and a category covering filling-station and parking-lot attendants. The historical category does not establish work for an oil company.",
           "Find which occupation and workplace applied, together with the first OSS assignment.",()),
    PAGE:("Eloise E Page",None,ARCHIVE,2,AMB,IDENTITY,
          "The indexed middle initial is E. CIA's institutional profile identifies Donovan's secretary as Eloise R. Page. The same given name and surname do not resolve the discrepancy; the Army name band omits a middle initial. No role is transferred from the CIA biography.",
          "Search signed OSS personnel papers or appointment correspondence for full name and a direct cross-reference.",("page-cia","page-artifact")),
    35438:("George K Page","Cpl",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared match records a September 1943 Army entry and a broad construction category, not a named trade or employer.",
           "Find signed work history and first placement to establish sequence.",()),
    35441:("Jimmie Page",None,ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared record is dated November 1945, after OSS dissolution. It supports a later linkage only, not an earlier military posting or civilian category.",
           "Trace the separate wartime orders and signed employment history.",()),
    35442:("Keith A Page","T-3",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared Army card gives March 1943 enlistment and a broad machine-shop category. It supplies neither a company nor a direct OSS sequence.",
           "Find named employer and preceding posting in the original papers.",()),
}

MATCHES = {
    35417:[("name_agrees","140741","491","enlistment")],
    35418:[("name_agrees","110542","558","enlistment")],
    PACHOWICZ:[("name_conflict","250942","992","enlisted_reserve_corps"),("name_agrees","170942","992","enlisted_reserve_corps")],
    35425:[("name_agrees","281142","874","enlisted_reserve_corps")],
    35426:[("name_agrees","190945","085","enlistment")],
    35430:[("name_agrees","241042","727","enlistment")],
    35433:[("name_agrees","080942","760","enlistment")],
    35438:[("name_agrees","090943","732","enlistment")],
    35441:[("name_agrees","231145","499","enlistment")],
    35442:[("name_agrees","020343","478","enlistment")],
}
EXACT, PADDED, INELIGIBLE = {35321,35328,35330,35410,35412}, {35406}, {35320}
BANDS = {
    35321:(0,0,1),35322:(1,1,9),35337:(6,1,8),35339:(4,0,20),35343:(6,2,55),35344:(13,6,119),
    35346:(4,1,36),35401:(0,0,1),35406:(1,1,4),35410:(0,0,1),35417:(1,0,0),35418:(5,9,22),
    PACHOWICZ:(1,0,0),35425:(1,2,5),35426:(1,3,8),35430:(10,0,0),35433:(6,3,25),PAGE:(0,1,0),
    35438:(3,6,76),35441:(5,0,0),35442:(1,0,0),
}
NOTES = {35319:"folder se",35324:"aka Pall",35337:"files on l"}
LABELS = {
    35417:("Smelters, pourers and furnacemen",174),
    35418:("Meatcutters, except in slaughtering and packing houses",174),
    35425:("Electroplating, galvanizing and related processes",173),
    35426:("Credit work",171),
    35430:("Painters, construction and maintenance",174),
    35433:("Attendants, filling stations and parking lots",174),
    35438:("Construction occupations, not elsewhere classified",174),
    35442:("Machine-shop and related occupations, not elsewhere classified",174),
}


def box_of(k):
    return 579 if k<35413 else 580


def validate_baseline(db,archive):
    groups=list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
                              rank_raw,archive_location,notes_raw,box_number
                              FROM source_records WHERE box_number IN (579,580)"""))
    box579={r[0] for r in groups if r[7]==579}
    if len(box579)!=39 or box579-PREVIOUS.keys()!={k for k in CASES if box_of(k)==579}:
        raise ValueError("Recheck the remaining Box 579 cohort against Batch 1314.")
    rows=[r for r in groups if r[0] in CASES]
    if len(rows)!=len(CASES) or any((r[4],r[5],r[6] or "",r[7])!=(CASES[r[0]][1],LOC,NOTES.get(r[0],""),box_of(r[0])) for r in rows):
        raise ValueError("Recheck printed assignments and notes.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,353,354,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EXACT|PADDED:
        raise ValueError("Recheck protected comparison eligibility.")
    for k,r in items.items():
        values=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in r["matches"]]
        if r["shared_identifier"] or r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit") or values!=MATCHES.get(k,[]):
            raise ValueError(f"Recheck Army links at {k}.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in rows],stream)
    if bands.keys()!=CASES.keys()-INELIGIBLE or (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Recheck the pinned Army name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck the literal name band at {k}.")
    existing=db.execute("""SELECT a.organization_id,a.immediate_pre_oss,a.last_civilian_pre_service,c.claim_type
                           FROM affiliations a JOIN claims c USING(affiliation_id)
                           WHERE a.affiliation_id=? AND c.claim_id=?""",
                        (_stable_id("affiliation",INTERIOR),_stable_id("claim",INTERIOR_CLAIM))).fetchone()
    if existing!=("96349132-e4d5-5d1a-a5af-d31945ad6bc6",1,1,"last_civilian_pre_service"):
        raise ValueError("Recheck the prior Interior claim before replacing it in place.")


def findings(k):
    if k==PADOVER:
        return [
            result("interior","Department of the Interior, Office of the Secretary","Assistant to the Secretary",
                   "employment","high",A,"1938–43 for the documented title; broader department chronology may extend into 1944",
                   "documented_prewar",
                   "The 1943 official register identifies Padover as Assistant to the Secretary, his title during dated Interior service.",
                   "The Albany chronology adds a later 1944 FCC posting. Interior employment is documented, but it is no longer an established immediate predecessor or last civilian job.",
                   ("padover-register",),("padover-nypl","padover-albany"),start="1938",end="1943",field="named",
                   location=("Washington","District of Columbia","United States")),
            result("fcc","Federal Communications Commission","Political analyst","government_assignment","medium",B,
                   "London, 1944 according to the finding aid; no individual transfer date","probable_immediate",
                   "The University at Albany biographical history places a London FCC assignment in 1944 before Padover's OSS work.",
                   "The finding aid supplies year-level order only. Original FCC and OSS records are needed to prove there was no intervening role or concurrent service.",
                   ("padover-albany",),("padover-nypl",),start="1944",location=("London",None,"United Kingdom"),immediate=True),
            result("california","University of California","Research associate in history","professional_affiliation","high",C,
                   "1933–36 by archival biography; in post in February 1936","documented_prewar",
                   "A 1936 contributor note identifies Padover as a research associate in history at the University of California since 1933.",
                   "The Albany finding aid supplies the year-level 1933–36 span. The named position is not counted as salaried employment without appointment terms; the campus is not inferred.",
                   ("mercury","ahr","padover-albany"),("padover-nypl",),start="1933",end="1936",
                   location=(None,"California","United States")),
            result("chicago","University of Chicago","History research position","professional_affiliation","high",B,
                   "1932, as dated in the finding aid","documented_prewar",
                   "The archival biography separately reports a University of Chicago research position in 1932.",
                   "The research position is distinct from the same year's degree; appointment terms and exact starting date are unknown.",
                   ("padover-albany",),start="1932",location=("Chicago","Illinois","United States")),
        ]
    if k==PAECHTER:
        return [
            result("berlin","Volks-Hochschule in Berlin","Lecturer","professional_affiliation","high",B,
                   "1930–33, years as reported","documented_prewar",
                   "The University at Albany finding aid names the Berlin Volks-Hochschule where Paechter lectured between 1930 and 1933.",
                   "The finding aid describes lectures and separate freelance work; it does not prove the school paid a salary or establish a specific campus.",
                   ("paechter-aid",),("paechter-print",),start="1930",end="1933",location=("Berlin",None,"Germany")),
            result("paris","Universitaire Populaire, Paris","Member","professional_affiliation","high",B,
                   "During his 1933–40 Paris period; membership dates unknown","documented_prewar",
                   "The archival biography separately identifies Paechter as a member of the Universitaire Populaire while living in Paris.",
                   "Membership is not a teaching job, student enrollment or an immediate predecessor to OSS.",
                   ("paechter-aid",),location=("Paris",None,"France")),
        ]
    if k not in LABELS:
        return []
    _,d,code,layout=MATCHES[k][0]
    day=historical_entry_date(d)
    before=k in {35417,35418}
    reserve=layout=="enlisted_reserve_corps"
    event="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    label,im=LABELS[k]
    return [
        result("reserve" if reserve else "army-org","Enlisted Reserve Corps" if reserve else "U.S. Army",event,
               "military_assignment","high" if before else "medium",A,
               f"Recorded {day}; exact first unit and OSS date not established",basis,
               f"The exact nonshared Army match records {event} on {day}.",
               ("Reserve entry does not date active reporting." if reserve else
                "This Army entry is not evidence of a specific unit or a direct transfer into OSS."),
               ("army",),("tech","timeline"),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded {day}; dates of work unknown",basis,
               f"The matched card records civilian category {code}: {label.lower()}.",
               "The category does not identify the employer, exact duties or how recently the work occurred.",
               ("army",f"code-{im}"),("tech",)),
    ]


def extra_docs(page,p):
    if page==353:
        return [
            source(p+"rochester-otto","https://www.libraryweb.org/rochcitydir/images/1942/1942s.pdf#page=8",
                   "Rochester City Directory, 1942",None,"Central Library of Rochester and Monroe County",
                   "1942","PDF image 8; exact-initial namesake, no wartime service link",C),
            dict(source(p+"otto-patent","https://patents.google.com/patent/US2089549A/en","Hand stamp","Henry S. Otto",
                        "United States Patent Office (digitized copy)","1937-08-10",
                        "Inventor line; not corroboration of the lieutenant colonel",A),archival_identifier="US2089549A"),
            source(p+"oulahan-aid","https://hoover.archives.gov/clone-manuscript-collections",
                   "Manuscript collections: Richard V. Oulahan papers",None,"Herbert Hoover Presidential Library",
                   None,"Oulahan collection listing; not a direct record of Mildred B. Oulahan",A),
            source(p+"ourada-school","https://www.sheboyganhistory.com/names_op.htm","Sheboygan students name index",None,
                   "Sheboygan History",None,"1936 entry; first and last names only, discovery context", "E_discovery_only"),
            source(p+"teacher-dir","https://upload.wikimedia.org/wikipedia/commons/0/04/Educational_Directory_1915-16._Bulletin_1915%2C_No._43_%28IA_educationaldirec00bure_2%29.pdf#page=51",
                   "Educational Directory, 1915–16","United States Bureau of Education","Government Printing Office (digitized copy)",
                   "1915","PDF image 51, Watertown entry; does not establish the indexed candidate",A),
        ]
    prior={d["key"]:d for d in json.loads(BASE_EVIDENCE.read_text(encoding="utf-8"))["sources"]}
    def existing(key,new):
        return dict(prior[key],key=p+new,source_id=_stable_id("source",key))
    return [
        source(p+"oxholm-directory","https://www.tfb.no/db/adresseboktrondheim/1918/3_7_20050411_143817.pdf#page=14",
               "Trondheim address directory, 1918",None,"Trondheim Folkebibliotek","1918",
               "PDF image 14; Margit Oxholm clerk lead, middle initial not documented",C),
        source(p+"oye-densho","https://ddr.densho.org/interviews/ddr-phljacl-1-16-2/?tableft=segments",
               "George Oye interview, segment 2","George Oye","Densho Digital Repository",
               "1994","Interview identification and segment description; no verified link to the indexed M or OSS",B),
        source(p+"oye-afsc","https://peaceworks.afsc.org/kenneth-a-oye/story/492","I am a Relative","Kenneth A. Oye",
               "American Friends Service Committee",None,"Wartime-history account; not a bridge to the specific OSS filing",B),
        source(p+"oyler-archive","https://crdl.usg.edu/records.html?f%5Bprovenance_facet%5D%5B%5D=Hargrett+Library&page=33&per_page=48&search_field=both&sort=yyyy_mm_dd_sort+asc%2C+title_sort+asc&view=list",
               "Lillian Eugenia Smith papers: Eston W. Oyler correspondence",None,"Hargrett Library / Civil Rights Digital Library",
               "1959","Correspondence item listing; postwar identity lead only",B),
        dict(source(p+"padover-albany",ALBANY_PADOVER,"Saul K. Padover Papers","University at Albany",
                    "M.E. Grenander Special Collections & Archives",None,"Biographical history, printed p. 3, early research and 1944 FCC/OSS sequence",B),
             archival_identifier="ger010"),
        existing("govinfo-official-register-1943-padover","padover-register"),
        existing("nypl-saul-k-padover-papers","padover-nypl"),
        source(p+"ahr","https://academic.oup.com/ahr/article-abstract/45/3/639/107662",
               "The Life and Death of Louis XVI: book review",None,"The American Historical Review","1940-04",
               "Vol. 45 no. 3, pp. 639–640; public bibliographic heading names prior University of California position",C),
        source(p+"mercury","https://cdn.mises.org/american_mercury_february_1936_2.pdf#page=138","The American Mercury: contributors' notes",None,
               "The American Mercury (digitized copy)","1936-02","PDF image 138, S. K. Padover; names the position and says it began in 1933",C),
        dict(source(p+"paechter-aid",ALBANY_PAECHTER,"Henry M. Pachter (Heinz Paechter) Papers","University at Albany",
                    "M.E. Grenander Special Collections & Archives",None,"Biographical history and timeline, Berlin and Paris entries",B),
             archival_identifier="ger071"),
        source(p+"paechter-print","https://library.fes.de/gewerkzs/proletarier/1932/pdf/1932-020.pdf#page=4",
               "Der Proletarier, no. 20, 1932",None,"Friedrich-Ebert-Stiftung Library",
               "1932","PDF image 4, contemporaneous notice naming Dr. Heinz Paechter as an author; no school payroll evidence",C),
        source(p+"simcol","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel roster",None,
               "OSS Operational Groups historical roster",None,"Simcol entry for Joseph Padula; later role, not pre-OSS transfer order",C),
        source(p+"page-cia",CIA_PAGE,"The Iron Butterfly: Eloise Page","Central Intelligence Agency",
               "Central Intelligence Agency",None,"Opening paragraph gives middle initial R, differing from the indexed E",A),
        source(p+"page-artifact","https://www.cia.gov/legacy/museum/artifact/eloise-page-id/","Eloise Page ID","Central Intelligence Agency",
               "CIA Museum",None,"Artifact summary; CIA career record, not proof that the E-initialed filing is the same person",A),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    whole=dict(bundle_version="b1315-box579-closeout-v1",reviewer="Before OSS: Box 579 closeout and selected Box 580 review",
               **{k:[] for k in fields})
    for page in (353,354):
        p=f"b1315-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs=[
            dict(index_doc(idx,p,page,min(local)%100,579),locator=f"Printed p. {page}, reviewed Box 579 and selected Box 580 lines; protected fields withheld"),
            dict(army,key=p+"army",locator="Pinned bulk file; exact and padded protected comparisons and literal name survey"),
            dict(tech,key=p+"tech",locator="Army entry dates, civilian categories and reserve field context"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives",None,"Finding aid only; no original personnel jacket examined",A),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "OSS formal establishment in June 1942 and dissolution effective October 1945",A),
            *extra_docs(page,p),
        ]
        for im in sorted({v[1] for k,v in LABELS.items() if k in local}):
            docs.append(dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                             locator=f"Army civilian occupation groups, Code No. 30, PDF image {im}"))
        orgs=[] if page==353 else [
            existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"reserve",RESERVE_ID),
            existing_org(db,p+"interior","96349132-e4d5-5d1a-a5af-d31945ad6bc6"),
            existing_org(db,p+"fcc","8c75b082-4118-5740-8eaf-02769a5a1b16"),
            existing_org(db,p+"california","82f6cd17-583f-5b8e-b07f-9ba46642b2f3"),
            existing_org(db,p+"chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
            dict(key=p+"berlin",canonical_name="Volks-Hochschule in Berlin (as named)",
                 historical_name="Volks-Hochschule in Berlin",organization_type="adult education institution",
                 sector="academia_and_research",city="Berlin",country="Germany",
                 normalization_notes="Name as given in the archival biography. No campus, payroll status or successor institution is asserted."),
            dict(key=p+"paris",canonical_name="Universitaire Populaire (Paris)",
                 historical_name="Universitaire Populaire",organization_type="educational association",
                 sector="academia_and_research",city="Paris",country="France",
                 normalization_notes="Archival spelling preserved; membership, not a teaching appointment or payroll employment."),
        ]
        cases={k%100:(v[0],box_of(k),v[2],v[3],v[4],v[5],None,v[6],f"Box {box_of(k)}, {LOC}: {v[7]}",
                      ("army","hq",*v[8]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=whole["reviewer"])
        if page==354:
            for a in part["affiliations"]:
                if a["key"]==p+"29-1":
                    a["key"]=INTERIOR
            for c in part["claims"]:
                if c["affiliation_key"]==p+"29-1":
                    c.update(key=INTERIOR_CLAIM,affiliation_key=INTERIOR)
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            yes,missing,other=BANDS.get(k,(0,0,0))
            note=("Combined forename field excluded from the literal name band rather than split without evidence." if k in INELIGIBLE else
                  f"Literal Army name band: {yes} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
            attempt.update(query_text=f"{CASES[k][0]}: printed routing, eligible Army fields and name band, earlier assessments and selected documentary leads.",
                           query_variant_type="box579_closeout",research_notes=note,rejection_reasons=CASES[k][6])
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"high","critical"}:
                u["archival_review_priority"]=prior
        for key in fields:
            whole[key].extend(part[key])
    return whole


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
