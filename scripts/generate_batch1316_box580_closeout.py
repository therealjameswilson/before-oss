"""Recheck the remainder of Box 580 and selected Box 581 evidence cases."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_SHA256, _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1152_page242_greek import ROSTER_URL
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1315_box579_closeout import CASES as PREVIOUS

DATE, LOC = "2026-12-03", "230/86/38/01"
OUT = ROOT / f"research/evidence-box580-closeout_batch-1316_{DATE}.json"
U,H,AMB,CF,CS = "unresolved","high_confidence","ambiguous","conflicting","conflicting_sources"
PACA,PAGA,PAHULES,PAIDAS,PAINTER,PALEDES = 35414,35434,35506,35508,35511,35516
COMMITTEE = "https://collections.americanjewisharchives.org/ms/ms4787/ms4787.095.033.1983.pdf#page=78"
PAHULES_BIO = "https://www.helleniccomserve.com/gregorypahulesbio.html"
NPS = "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm"
PALEDES_BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331532/full#page=13"
PAINTER_INDEX = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=15"


def box_of(locator):
    return 580 if locator//100==354 else 581


# Printed name, grade, prior status and attempt counter, reviewed identity/status, evidence and next action.
CASES = {
    35413:("* P",None,ARCHIVE,2,U,ARCHIVE,
           "Printed surname field P, asterisk for a forename, and clipped 'no first n' note. The incomplete line is preserved; none of these fields identifies a person.",
           "Check neighboring folder covers and the signed full name.",()),
    PACA:("Andre R Pacatte","Capt","documented_prewar_employer_found",4,H,"documented_prewar_employer_found",
          "December 1940 Cleveland committee letterhead names Andre Pacatte. A rare exact name and the independently reported Cleveland connection support a qualified civic affiliation; the list does not establish a Berlitz branch assignment, payroll or the separate Pagatte linkage.",
          "Verify dated school payroll or appointment, Cleveland and Washington dates, and both signed Box 580 filings.",("committee","time","pacatte-cleveland","pagatte-index")),
    35415:("Eligio P Pacchiodo",None,ARCHIVE,2,U,ARCHIVE,
           "Pacchiodo is clear on the PDF. The literal Army band is empty, and the similar incomplete Pacchiotti filing does not corroborate identity.",
           "Get the original signed surname and first civilian or service appointment.",()),
    35416:("* Pacchiotti",None,ARCHIVE,2,U,ARCHIVE,
           "The given-name column is an asterisk and the note reads 'no first n'. The surname alone does not support an identity link.",
           "Recover the full signed name from the dossier or original folder inventory.",()),
    35419:("Rose F Pachella","Caf-4",ARCHIVE,2,AMB,IDENTITY,
           "An exact-initial 1959 name is not a bridge to wartime CAF-4; the literal Army band yields no candidate.",
           "Identify the correct person from signed wartime appointment and civilian work records.",()),
    35421:("Isabelle H Pack","Caf-4",ARCHIVE,2,AMB,IDENTITY,
           "The Smithsonian lists an Isabelle Pack in a 1958 secretarial context, without the indexed initial or an OSS bridge. No earlier employer is attributed.",
           "Check the signed middle name and dated civilian appointments.",("pack",)),
    35422:("George J Packard Jr.","Maj",CS,2,CF,CS,
           "George, Jr. is printed in the given-name cell, J in the middle column and Maj in the grade column. The protected field is shared with Mary A Hawkins. Five Army candidates have differing middle initials.",
           "Resolve the two signed fields and commission before selecting any earlier assignment.",("hawkins-index",)),
    35423:("Don S Packer","1st Lt",ARCHIVE,2,U,ARCHIVE,
           "The padded comparison is empty and the literal name band's only Army candidate has a different initial. Don has not been expanded to Donald.",
           "Find his signed commission and antecedent posting.",()),
    35424:("Charles H Padden","Caf-5",ARCHIVE,2,AMB,IDENTITY,
           "Two initial-compatible Army names do not corroborate this CAF-5 civilian filing or name an employer for it.",
           "Verify identifying details and dated appointments in the original jacket.",()),
    35427:("Sosteno Padilla","Pfc",ARCHIVE,2,U,ARCHIVE,
           "Neither the exact Army comparison nor the literal name survey returns a match. The original Sosteno remains unaltered.",
           "Seek signed spelling, service and pre-service work history.",()),
    35428:("Vincent A Pado",None,CS,2,CF,CS,
           "The protected field reaches a different surname ending and suffix. The printed Pado is unaltered and neither date nor work category is transferred.",
           "Compare signed name and identifier before citing the Army candidate.",()),
    35432:("Salvatore C Pagand",None,ARCHIVE,2,U,ARCHIVE,
           "The PDF prints Pagand, distinct from Pagano. The eligible padded field and literal name band are empty.",
           "Identify the signed spelling and service before choosing a variant.",()),
    PAGA:("Andre R Pagatte",None,CS,4,CF,CS,
          "This filing and Captain Andre R Pacatte share a protected field. The Cleveland committee roster and Berlitz accounts name Pacatte and are not transferred to this filing.",
          "Request both signed dossiers and verify the spelling and grade separately.",("committee","pacatte-index")),
    35435:("Alicia E Page","Caf-7",ARCHIVE,2,U,ARCHIVE,
           "No literal Army match or independent contemporary evidence connects the indexed CAF-7 employee to a named earlier employer.",
           "Check signed identity and former civilian work.",()),
    35437:("Emma J Page",None,ARCHIVE,2,U,ARCHIVE,
           "The literal Army band is empty. The earlier Pennsylvania namesake did not supply an independent wartime identity match.",
           "Find full signed name, place and prior employment.",()),
    35439:("Henry Page",None,ARCHIVE,2,AMB,IDENTITY,
           "Thirty-two literal Army records cannot distinguish this unnumbered, ungraded filing. None is attributed to the profile.",
           "Obtain a signed middle name, duty and second independent identifier.",()),
    35440:("Jean B Page","P-1",ARCHIVE,2,U,ARCHIVE,
           "The one literal Army record differs in middle initial. The printed civilian grade alone cannot establish a named organization.",
           "Check signed full name, earlier employer and first OSS appointment.",()),
    35443:("Lewis W Page",None,ARCHIVE,2,AMB,IDENTITY,
           "Two compatible literal Army names lack a bridge through the 'aka Silvi' note. Its clipped text remains unexpanded.",
           "Check the complete cross-reference, signature and work statement.",()),
    35444:("Shelby Page",None,ARCHIVE,2,U,ARCHIVE,
           "The exact and literal Army checks are empty. Contemporary-looking or modern namesake results do not prove this wartime filing.",
           "Locate the appointment and signed previous-work details.",()),
    35445:("Walter H Page","Lt",ARCHIVE,2,AMB,IDENTITY,
           "The State Department dates the famous ambassador's death to 1918. His career is not the indexed lieutenant's; other literal names lack corroboration.",
           "Find the signed commission, branch and time of earlier assignment.",("page-state",)),
    35446:("Wellman Page","FM 1/c",ARCHIVE,2,U,ARCHIVE,
           "The padded Army check and literal band are empty. The given name and printed grade remain as indexed, not as a reversed name or a corrected rating.",
           "Verify the service and exact rating using original naval-style muster records.",()),
    35505:("Albert R Pahl","T-4",ARCHIVE,4,H,TEMPORAL,
           "The exact nonshared Army card records November 1942 entry and the broad chauffeur/driver group. It names no transport employer.",
           "Find signed employer history and date the first OSS assignment.",()),
    PAHULES:("Gregory M Pahules","T-5",ARCHIVE,2,"confirmed",TEMPORAL,
            "An official wartime roll corroborates name, grade and protected reference. His author biography places high school before the draft and describes a request for the Greek Battalion before volunteering for OSS; individual assignment particulars still need orders.",
            "Verify school and signed battalion posting and first OSS order.",("pahules-bio","pahules-roll","greek-nps")),
    35507:("Joseph A Paiano","T-3",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card records February 1943 Army entry and a warehouse/materials-handling category. The later Sewanee roster corroborates identity but supplies no prior employer or direct transfer.",
           "Find earlier assignments and signed civilian employer history.",("paiano-roll",)),
    PAIDAS:("Peter G Paidas","S/Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact protected match has the fuller name variation Pete G., consistent with the independent wartime S/Sgt. Pete G. Paidas roster entry. The Army comparison treats that given-name variation as a conflict by default; the dated card does not name a civilian employer. A 1935 civic namesake lacks a middle initial.",
           "Read signed assignment and previous employment records; the civic namesake needs another identifier.",("paidas-roll","paidas-ahepa")),
    PAINTER:("Mary J Painter","T-5",ARCHIVE,2,H,TEMPORAL,
            "The exact printed auxiliary-prefix Army comparison agrees on the initialized name, May 1943 entry and the Students category. The Hoover wartime interview index independently identifies Mary Jane Painter with WAC. The separate Mary S. Painter filing is not assigned these findings.",
            "Locate the signed training and first OSS assignment orders; keep the already documented Albright attendance distinct from a job.",("painter-index",)),
    PALEDES:("Nicholas P Paledes","Capt","verified_employer_found",2,"confirmed","verified_employer_found",
            "The original board interview dates a commission through Infantry Officer Candidate School to September 1942, before the October 1943 OSS assignment. The established earlier grocery self-employment and broad immediate Army role remain separate.",
            "Verify the training location and intervening company or staff orders.",("paledes-board",)),
    35520:("William G Paletti","Cpl",CS,2,CF,CS,
           "The Army name agrees with Paletti but the protected field repeats under William G Plaetti. No enlistment date or civilian category was copied to either filing.",
           "Compare both signed originals before assigning a person or a chronology.",()),
    35521:("Joseph G Palguta","Cpl",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card records September 1942 Army entry and a broad rubber-production category. The printed 'aka Paul' is not expanded, and the work does not identify a specific plant.",
           "Obtain the complete alias, prior employer and chronological orders.",()),
    35523:("George Pallay","Pvt",ARCHIVE,2,H,TEMPORAL,
           "The nonshared match gives September 1942 Army entry. Code 993 supplies no publishable civilian occupation, and the printed 'possibly' does not identify another person.",
           "Check the full cross-reference and original pre-service work statement.",()),
}

MATCHES = {
    35428:("name_conflict","051242","478","enlisted_reserve_corps"),
    35505:("name_agrees","171142","736","enlistment"),
    PAHULES:("name_agrees","030343","546","enlistment"),
    35507:("name_agrees","120243","788","enlistment"),
    PAIDAS:("name_conflict","241142","736","enlistment"),
    35520:("name_agrees","120942","446","enlistment"),
    35521:("name_agrees","100942","657","enlistment"),
    35523:("name_agrees","220942","993","enlistment"),
}
PADDED, EMPTY = {35423,35432,35446,PALEDES}, {35427,35444}
NOTES = {35413:"no first n",35416:"no first n",35443:"aka Silvi",PAHULES:"charged",35521:"aka Paul",35523:"possibly"}
LABELS = {
    35505:("Chauffeurs and drivers, bus, taxi, truck and tractor",174),
    35507:("Warehousing, storekeeping and related materials-handling occupations",175),
    PAIDAS:("Chauffeurs and drivers, bus, taxi, truck and tractor",174),
    35521:("Rubber products production occupations, not elsewhere classified",173),
}


def validate_index_and_army(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw,box_number
                            FROM source_records WHERE box_number IN (580,581)"""))
    box580={r[0] for r in rows if r[4]==580}
    if len(box580)!=34 or box580-PREVIOUS.keys()!={k for k in CASES if box_of(k)==580}:
        raise ValueError("Recheck remaining Box 580 locators.")
    targeted=[r for r in rows if r[0] in CASES]
    if len(targeted)!=len(CASES) or any((r[1],r[2],r[3] or "",r[4])!=(CASES[r[0]][1],LOC,NOTES.get(r[0],""),box_of(r[0])) for r in targeted):
        raise ValueError("Recheck printed routing and notes.")
    for pair in ((35414,35434),(35422,19845)):
        check=db.execute("""SELECT count(DISTINCT r.serial_number_normalized),count(DISTINCT l.person_id)
                            FROM source_records r JOIN person_source_links l USING(source_record_id)
                            WHERE r.source_page*100+r.source_row_number IN (?,?)""",pair).fetchone()
        if check!=(1,2):
            raise ValueError("Recheck separate filings and shared fields.")
    comps={r["page"]*100+r["row"]:r for r in compare(db,archive,354,355,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if comps.keys()!=MATCHES.keys()|PADDED|EMPTY:
        raise ValueError("Recheck protected-field comparison eligibility.")
    for k,r in comps.items():
        values=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in r["matches"]]
        if (r["shared_identifier"]!=(k in {PALEDES,35520}) or
                r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit") or
                values!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck protected Army linkage at {k}.")
    db.row_factory=sqlite3.Row
    try:
        sel,n=_eligible_rows(db,source_page=355,row_start=8,row_end=11,include_waac_prefix=True)
        hits,_,_,_=_verified_scan(archive,sel,ARMY_BULK_SHA256)
        actual={(c.army_name,c.alignment,c.entry_date_code,c.occupation_code,c.shared_identifier,c.comparison_basis)
                for c in hits}
        expected={("PAINTER MARY J","name_agrees","180543","992",False,"waac_prefix_as_printed"),
                  ("PAIDAS PETE G","name_conflict","241142","736",False,"exact_eight_digit")}
        if n!=2 or len(hits)!=2 or actual!=expected:
            raise ValueError("Recheck Painter's printed auxiliary field and the corroborated Pete G. Paidas name variant.")
    finally:
        db.row_factory=None


def findings(k):
    if k==PACA:
        return [result("committee-org","Cleveland Committee to Defend America by Aiding the Allies","Committee member",
                       "professional_affiliation","medium",B,"Listed December 1940; membership duration unknown","documented_prewar",
                       "The Cleveland Committee letterhead includes André Pacatte among its members in December 1940.",
                       "The name and location support the qualified link. The letterhead names no paid role and does not establish when or where he was employed by Berlitz.",
                       ("committee",),("pacatte-cleveland","time"),start="1940-12",location=("Cleveland","Ohio","United States"))]
    if k==PAINTER:
        return [result("waac","Women’s Army Auxiliary Corps","Auxiliary Corps entry",
                       "military_assignment","high",A,"Matched entry, May 18, 1943; active assignment and transfer dates not established",
                       "documented_prewar",
                       "The compatible printed auxiliary-prefix Army match records an Auxiliary Corps entry on May 18, 1943.",
                       "The wartime WAC interview index corroborates the fuller name and branch context, not a direct OSS transfer. Student status is not an employer.",
                       ("army","tech"),("painter-index",),start="1943-05-18")]
    if k==PALEDES:
        return [result("army-org","Infantry Officer Candidate School","Commissioned through Infantry Officer Candidate School",
                       "military_assignment","confirmed",A,"Commissioned September 1942; course and location not independently dated","documented_prewar",
                       "The OSS Board record dates his commission through Infantry Officer Candidate School to September 1942.",
                       "This training preceded the documented October 1943 OSS assignment; it does not replace the immediate Army affiliation or grocery self-employment.",
                       ("paledes-board",),end="1942-09")]
    if k not in LABELS and k not in {PAHULES,35523}:
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    before=k==PAHULES
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    records=[result("army-org","U.S. Army","U.S. Army enlistment","military_assignment","high" if before else "medium",A,
                    f"Army entry {day}; initial unit not established",basis,
                    f"The exact protected Army match records entry on {day}.",
                    ("His biography places draft and Army service before volunteering for OSS; an assigned battalion is not confirmed by a request alone."
                     if before else "The enlistment card alone does not establish his first OSS date, preceding unit or direct transfer."),
                    ("army","pahules-bio") if before else ("army",),
                    ("pahules-roll","tech") if before else ("tech","paidas-roll") if k==PAIDAS else ("tech",),start=day)]
    if before:
        records.append(result(None,None,"High school student; institution not named","student","medium",C,
                              "Before Army induction; school and enrollment dates unknown","documented_prewar",
                              "Pahules’s author biography describes attending high school in the United States before he was drafted.",
                              "The school is not named and neither paid work nor graduation is established.",
                              ("pahules-bio",),("army","pahules-roll")))
    if k in LABELS:
        label,im=LABELS[k]
        records.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                              f"Reported at Army entry {day}; dates of work unknown",basis,
                              f"The matched Army record gives civilian category {code}: {label.lower()}.",
                              "The code names no workplace, precise duties or chronological relationship to the initial OSS assignment.",
                              ("army",f"code-{im}"),("tech",)))
    return records


def page_docs(page,p,idx):
    if page==354:
        return [
            dict(source(p+"committee",COMMITTEE,"Committee to Defend America by Aiding the Allies: Cleveland letterhead",
                        "Cleveland Committee","Jacob Rader Marcus Center of the American Jewish Archives","1940-12-10",
                        "PDF image 78; Cleveland Committee membership list, André Pacatte",A),
                 archival_identifier="MS-4787, reel 95, box 33, folder 1983"),
            source(p+"time","https://time.com/archive/6879435/in-washington-a-pride-of-former-spooks/",
                   "In Washington: A Pride of Former Spooks",None,"Time","1979-11-12",
                   "André Pacatte passage; Washington Berlitz retrospective; not the 1940 civic affiliation",C),
            source(p+"pacatte-cleveland","https://www.uboat.net/italian_submarines/boats/101",
                   "Platino submarine chronology: wartime record commentary",None,"uboat.net",None,
                   "Pacatte paragraph; the Cleveland Berlitz account differs from the branch named in the retrospective",C),
            dict(index_doc(idx,p,354,34,580),key=p+"pagatte-index",locator="Printed p. 354, row 34; separate Pagatte filing"),
            dict(index_doc(idx,p,354,14,580),key=p+"pacatte-index",locator="Printed p. 354, row 14; separate Pacatte filing"),
            dict(index_doc(idx,p,198,45,320),key=p+"hawkins-index",locator="Printed p. 198, row 45; separate Mary A Hawkins filing"),
            source(p+"pack","https://sirismm.si.edu/EADpdfs/AAA.breumarc.pdf#page=45",
                   "Marcel Breuer papers: correspondence inventory","Archives of American Art","Smithsonian Institution",None,
                   "Series 2, PDF image 45; 1958 Isabelle Pack lead, not an earlier employer",B),
            source(p+"page-state","https://history.state.gov/departmenthistory/people/page-walter-hines",
                   "Walter Hines Page","Office of the Historian","U.S. Department of State",None,
                   "Biographical heading; lifespan excludes former ambassador from this OSS filing",A),
        ]
    return [
        source(p+"pahules-bio",PAHULES_BIO,"Gregory M. Pahules, Esq.: author biography",None,"Hellenic Communication Service",None,
               "Biographical paragraph; student status, draft, battalion request and later OSS volunteering",C),
        dict(source(p+"pahules-roll",ROSTER_URL+"#page=16","Roster of Officers and Men Who Entered Greece","Office of Strategic Services",
                    "Hellenic Literary and Historical Archive",None,"PDF image 16; Pahules identity and grade, protected field withheld",A),
             archival_identifier="RG 226, Entry 99, Box 45, folder 5 (ELIA file label)"),
        source(p+"greek-nps",NPS,"OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II",
               "National Park Service","2008","Greek Operational Groups; recruitment background, not individual assignment evidence",B),
        source(p+"paiano-roll","https://ossog.info/italy/spokane-sewanee.html","Spokane–Sewanee operational group roster",
               None,"OSS Operational Groups historical roster",None,"Paiano roster entry; wartime identity, not pre-OSS employment",C),
        source(p+"paidas-roll","https://ossog.info/balkans/greek_05.html","Greek Operational Group V personnel roster",None,
               "OSS Operational Groups historical roster",None,"Personnel list; S/Sgt. Pete G. Paidas, variant and wartime identity",C),
        source(p+"paidas-ahepa","https://ahepahistory.org/AHEPA-Magazines/1935-Ahepa-Magazines-Opt.pdf#page=78",
               "The AHEPA Magazine: Sons of Pericles officers",None,"Order of AHEPA","1935",
               "PDF image 78; Peter Paidas civic namesake without middle initial, not attributed",C),
        dict(source(p+"painter-index",PAINTER_INDEX,"OSS Board interview index: Mary Jane Painter","Office of Strategic Services",
                    "Hoover Institution Library & Archives",None,"PDF image 15, entries 405–406; WAC and fuller name, not transfer date",A),
             archival_identifier="Hoover digital media item 331574"),
        dict(source(p+"paledes-board",PALEDES_BOARD,"OSS Board proceedings: Nicholas P. Paledes","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944-05","PDF image 13, item III; Infantry OCS commission date",A),
             archival_identifier="Hoover digital media item 331532"),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_index_and_army(db,archive)
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    whole=dict(bundle_version="b1316-box580-closeout-v1",reviewer="Before OSS: Box 580 closeout and selected Box 581 recheck",
               **{k:[] for k in fields})
    for page in (354,355):
        p=f"b1316-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs=[
            dict(index_doc(idx,p,page,min(local)%100,box_of(min(local))),locator=f"Printed p. {page}, reviewed lines; protected fields withheld"),
            dict(army,key=p+"army",locator="Pinned Army bulk file; exact, padded and printed auxiliary-prefix comparisons as applicable"),
            dict(tech,key=p+"tech",locator="Army card dates, civilian categories and auxiliary card layout"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives",None,"Finding aid only; no original personnel dossier consulted",A),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "Establishment and dissolution; individual transfer date must be separately supported",A),
            *page_docs(page,p,idx),
        ]
        if page==354:
            orgs=[dict(key=p+"committee-org",canonical_name="Committee to Defend America by Aiding the Allies, Cleveland",
                       historical_name="Cleveland Committee to Defend America by Aiding the Allies",
                       organization_type="local civic committee",sector="labor_nonprofit_and_religion",
                       city="Cleveland",state_or_region="Ohio",country="United States",
                       normalization_notes="Local committee listed on the letterhead; not merged with its national parent or a paid employer.")]
        else:
            for im in sorted({v[1] for v in LABELS.values()}):
                docs.append(dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                                 locator=f"Army civilian occupation groups, Code No. 30, PDF image {im}"))
            orgs=[existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"waac","a642cfb3-fa83-5058-b079-67368b4dde93")]
        variants={PAIDAS:["Pete G. Paidas"],PAINTER:["Mary Jane Painter"]}
        cases={k%100:(v[0],box_of(k),v[2],v[3],v[4],v[5],variants.get(k),v[6],
                      f"Box {box_of(k)}, {LOC}: {v[7]}",("army","hq",*v[8]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=whole["reviewer"])
        for doc in part["sources"]:
            doc["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            attempt.update(query_text=f"{CASES[k][0]}: printed routing, protected field comparisons, earlier name-band outcomes, and applicable documentary checks.",
                           query_variant_type="box580_closeout",research_notes=CASES[k][6],rejection_reasons=CASES[k][6])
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
