"""Box 630: refugee relief, wartime records, and bounded Army comparisons."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1365_box629_closeout import RADA_NOTE

DATE, BOX, LOC = "2026-12-05", 630, "230/86/39/01"
PREFIX = "b1366-box630-"
OUT = ROOT / f"research/evidence-box630-closeout_batch-1366_{DATE}.json"
OLD = ROOT / "research/evidence-page382-raddatz-ragan-review_batch-785_2026-10-13.json"
REVIEWER = "Before OSS: Box 630 documentary review"
JOHN, EDWIN, CLARENCE, RADIC, ALAN, EMMY = 38224,38225,38227,38229,38234,38235
EUGENE, RAEMER, NATHAN, RAFFA, RAFTELL, RAGO = 38237,38238,38239,38240,38244,38301
H,U,PROB,CONFLICT = "high_confidence","unresolved","probable","conflicting"
EMP,CONFLICT_STATUS = "documented_prewar_employer_found","conflicting_sources"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
SRF = "https://www.srf.ch/kultur/gesellschaft-religion/in-geheimer-mission-codename-isolde-eine-schweizerin-stand-am-anfang-des-cia"
GENEVA = "https://hets.hesge.ch/sites/hets/files/inline-files/liste_des_tds_1919-1985v1%20%281%29.pdf#page=15"
ROLLS = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=41"
NYHS = "https://findingaids.library.nyu.edu/nyhs/ms111_childrens_aid_society/contents/aspace_ref12_qhd/"
COLUMBIA = "https://www.library-archives.cumc.columbia.edu/sites/default/files/finding-aids/M-0020_Bernard%20finding%20aid%20complete%20web%20version_2.pdf#page=51"
EMMY_WARTIME = "https://www.ifz-muenchen.de/heftarchiv/1992_4_4_heideking.pdf#page=14"
RAFFA_THESIS = "https://www.academia.edu/107545275/Questioning_the_Past_The_Fragebogen_and_Everyday_Denazification_in_Occupied_Germany"
RAFFA_MEMO = "https://webdoc.sub.gwdg.de/ebook/p/2005/CMH_2/www.army.mil/cmh-pg/books/wwii/civaff/ch14.htm"
RAFFA_POSTWAR = "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/AB7AB9CCCBD084070A3539DAED9467C4/S0003055400286954a.pdf/appointments_and_staff_changes.pdf#page=5"
RAFFA_CATALOGUES = "https://library.georgetown.edu/special-collections/search/archives"
E_MATCH = ("The distinctive Emmy Radó name appears in an official OSS director's roll and a scholarly wartime study; "
           "the Geneva inventory files refugee research under Emmy Crissler-Rado. The Columbia finding aid gives "
           "Emmy Krissler Rado. These records support the identification independently of anyone else's career. "
           "The initial C is retained as indexed, not expanded as a settled fact.")
E_TIMING = ("Swiss public radio places the paid committee role before recruitment. Its 1941 wording is earlier than "
            "the formal establishment of OSS on 13 June 1942; neither the individual transition date nor an appointment "
            "to a specific predecessor organization is established.")
RAFFA_TIMING = ("Archive-based scholarship identifies Raffa as a former Georgetown instructor and describes his OSS recruitment. "
                "A signed military memo anchors Major Raffa's wartime service by November 1943, not the university dates or the exact sequence of appointments. "
                "The 1952 American University notice is later and is not pre-OSS evidence.")

CASES = {
    JOHN: ("John M Radaszewski","Sgt",11,H,IDENTITY,("army-data",),
        RADA_NOTE+" This is the already reviewed person's second filing, not a new person or a separate Army record.",
        "Read the original files in Boxes 629 and 630 together. Verify the Army surname before assigning a military date."),
    EDWIN: ("Edwin R Raddatz","Cpl",3,PROB,IDENTITY,("army-data","tech"),
        "The exact protected field and given names align, but the Army reserve card reads Raddarz. The surname discrepancy is not corrected or turned into a pre-OSS chronology.",
        "Compare the original Army card and signed OSS name and period of duty."),
    38226: ("Leo A Radell","",3,U,ARCHIVE,(),
        "No contemporary employer was independently linked to this unranked name; similar directory and congressional text hits do not supply a wartime identity bridge.",
        "Find the full middle name, locality and signed work chronology."),
    CLARENCE: ("Clarence T Rader","Sgt",3,H,TEMPORAL,("army-data","code-175"),
        "The exact Army card gives December 1942 entry and a broad mechanics and repairers classification. No employer or first OSS order is named.",
        "Check the dated assignment orders and civilian work statement for an identifiable shop or company."),
    38228: ("William J Rader","SP(P)1c",3,U,ARCHIVE,("army-data",),
        "The short-field Army comparison returned no match. The specialized grade remains literal; it does not select among naval namesakes or independently establish a photographer's work.",
        "Find the original naval or personnel rating, full name and first service orders."),
    RADIC: ("Vjekoslav Radic","Pvt",3,H,TEMPORAL,("army-data","code-304"),
        "The exact Army card gives March 1944 entry and a broad code for ship captains, mates, pilots and engineers. None of the checked maritime leads independently identifies a vessel, specific rank, company or nationality.",
        "Seek original service orders, merchant ship articles or port records corroborated by full name and wartime chronology."),
    38230: ("Harold L Radies","",3,U,ARCHIVE,(),
        "Near-name and regional directory leads do not connect a signed identity or pre-OSS employer to the unranked filing.",
        "Use signed locality and full name to identify dated pre-service work."),
    38231: ("Michael Radigan","CPC-4",3,U,ARCHIVE,(),
        "The common name and civilian grade do not identify any workplace. Military and substantially later namesakes were not linked.",
        "Locate the signed appointment, work chronology and distinct identifying details."),
    38232: ("Robert Radke","",3,U,ARCHIVE,(),
        "Army and civilian namesakes are not linked to this unranked, initial-free row.",
        "Find signed name, locality, and employers or units before evaluating the candidates."),
    38233: ("Edward Z Radlo","Capt",3,U,ARCHIVE,(),
        "The name and captain grade do not independently link accessible professional or military leads to this filing. Later references do not date a pre-OSS occupation.",
        "Check commission, corps and signed earlier work before relying on a professional directory."),
    ALAN: ("Alan R Rado","M/Sgt",5,H,TEMPORAL,("army-data","code-171"),
        "The exact Army card records August 1942 entry and an insurance-sales category. The category does not identify an insurer or establish a link to the other Rado filing.",
        "Find the policy agency or employer in the application and date his earliest OSS duty."),
    EMMY: ("Emmy C Rado","",3,H,EMP,("emmy-roll","emmy-ifs","emmy-srf","emmy-geneva","emmy-columbia","emmy-committee","timeline"),
        E_MATCH+" "+E_TIMING,
        "Request the original jacket, OSS director's roll 32 file 105 and the committee's 1940 correspondence at NYHS. Check the signed name, employer dates and earliest appointment."),
    38236: ("Joseph A Radsivilovky","",3,U,ARCHIVE,(),
        "The visually verified surname is Radsivilovky. Alternative transliterations and slightly different spellings do not document a signed match.",
        "Start with the exact rendering, full name and any original language in the personnel file."),
    EUGENE: ("Eugene Radzikowski","Pfc",3,CONFLICT,CONFLICT_STATUS,("army-data","tech"),
        "The exact private field yields an agreeing Army name and three substantive name conflicts with incompatible date fields. No one of those records is selected.",
        "Check the original Army card images and OSS field, including whether the same number was reused or a card was corrupted."),
    RAEMER: ("Harold R Raemer","Pvt",3,H,TEMPORAL,("army-data","code-304","raemer"),
        "The exact Army reserve card gives November 1942 entry and student status, not a school or activation. An academic faculty page does not establish attendance dates or pre-OSS employment.",
        "Find the actual enrollment record, activation and first OSS orders."),
    NATHAN: ("Nathan Raenoff","Pfc",3,CONFLICT,CONFLICT_STATUS,("army-data",),
        "The single exact private-field Army match has materially different names. No enlistment date, occupation or identity is assigned from that card.",
        "Compare signed original Army and OSS records and confirm that the protected field was transcribed correctly."),
    RAFFA: ("Aldo L Raffa","",3,H,EMP,("raffa-thesis","raffa-memo","raffa-college","raffa-later"),
        RAFFA_TIMING+" The clipped Docume remains literal.",
        "Consult RG 331, SHAEF G-5 Information Branch Historical Section, Entry 47, Box 119, Doc. 5601/620; Box 630 personnel jacket; and Georgetown University Catalogues and Prospectuses."),
    38241: ("Everett M Raffel","CAF-5",3,U,ARCHIVE,(),
        "Later commercial and directory name leads establish no date or independent link to the indexed employee.",
        "Find a signed CAF appointment and identifiable pre-service employment statement."),
    38242: ("Donald J Rafferty","T/5",3,U,ARCHIVE,(),
        "The note reads file retai and is not expanded. Similar-name military evidence does not identify the filing or supply a dated earlier workplace.",
        "Locate the complete archival note, original assignment and prior-work record."),
    38243: ("Louis L Rafferty","Maj",3,U,ARCHIVE,(),
        "Name and grade alone do not identify the officer among several Rafferty leads or establish an earlier employer.",
        "Request commission, first duty and signed work chronology to compare against the namesakes."),
    RAFTELL: ("Charles C Raftell","T/5",3,H,TEMPORAL,("army-data","code-171"),
        "The exact Army match gives May 1943 entry with the sales-clerks category, not a store, company or dated first OSS order.",
        "Find the earlier store or other employing organization and first OSS assignment."),
    38245: ("Anna F Ragan","CAF-5",3,U,ARCHIVE,(),
        "The literal French note and CAF-5 grade are separate index facts. Neither confirms nationality, an organization or an external same-name candidate.",
        "Seek original posting and name in the appropriate language and a dated prior employer statement."),
    38246: ("Philip E Ragan","WAE",3,U,ARCHIVE,(),
        "The printed WAE status does not name the employing organization or prove a regular wartime appointment.",
        "Find signed temporary or intermittent appointment papers and earlier employment record."),
    RAGO: ("Peter Rago","Cpl",3,H,TEMPORAL,("army-data","code-173","rago-namesake"),
        "The exact Army match gives May 1943 entry and a leather-manufacturing category. A later Peter Thomas Rago obituary has incompatible age context and is excluded.",
        "Find the relevant leather manufacturer and first wartime orders in the original file."),
}
NOTES={JOHN:"Extract fr",RAFFA:"Docume",38242:"file retai",38245:"French"}
ENTRY,RESERVE="enlistment","enlisted_reserve_corps"
M,X="name_agrees","name_conflict"
MATCH={
    JOHN:[(X,"090441","999",ENTRY)],EDWIN:[(X,"220742","126",RESERVE)],CLARENCE:[(M,"011242","583",ENTRY)],
    RADIC:[(M,"200344","088",ENTRY)],ALAN:[(M,"240842","157",ENTRY)],
    EUGENE:[(M,"010740","799",ENTRY),(X,"220642","783",ENTRY),(X,"220642","783",ENTRY),(X,"020046","400",ENTRY)],
    RAEMER:[(M,"201142","992",RESERVE)],NATHAN:[(X,"150343","999",ENTRY)],RAFTELL:[(M,"050543","170",ENTRY)],
    RAGO:[(M,"240543","659",ENTRY)],
}
ARMY={
    CLARENCE:("1942-12-01","Mechanics and repairers, not elsewhere classified",175),
    RADIC:("1944-03-20","Ship captains, mates, pilots, and engineers",304),
    ALAN:("1942-08-24","Insurance salespersons",171),RAEMER:("1942-11-20","Students",304),
    RAFTELL:("1943-05-05","Sales clerks",171),RAGO:("1943-05-24","Leather manufacturing occupations",173),
}
OLD_STATUS={JOHN:IDENTITY,RAFFA:EMP,EUGENE:CONFLICT_STATUS,NATHAN:CONFLICT_STATUS}


def verify_inputs(db,archive):
    actual=db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,'')
                         FROM source_records WHERE box_number=? AND archive_location=? ORDER BY 1,2""",(BOX,LOC)).fetchall()
    if actual!=[(k//100,k%100,c[0],c[1],NOTES.get(k,"")) for k,c in CASES.items()]:
        raise ValueError("Recheck Box 630 boundaries, rank and clipped notes.")
    linked=db.execute("""SELECT s.box_number,l.person_id,s.serial_number_normalized
                         FROM source_records s JOIN person_source_links l USING(source_record_id)
                         WHERE s.source_page=382 AND s.source_row_number IN (23,24) ORDER BY s.source_row_number""").fetchall()
    if len(linked)!=2 or [r[0] for r in linked]!=[629,630] or linked[0][1:]!=linked[1][1:]:
        raise ValueError("Recheck the two existing cross-box source links.")
    compared={v["page"]*100+v["row"]:v for v in compare(db,archive,382,383,True,True)["rows"]
              if v["page"]*100+v["row"] in CASES}
    if set(compared)!=set(MATCH)|{38228}:
        raise ValueError("Recheck which printed fields are eligible for the scoped Army comparison.")
    for k,v in compared.items():
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in v["matches"]]
        basis="seven_digit_zero_padded_lead" if k==38228 else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"],matches)!=(basis,False,MATCH.get(k,[])):
            raise ValueError(f"Recheck the bounded Army comparison at {k}.")


def roles(k):
    if k==EMMY:
        return [
            result("committee","U.S. Committee for care of European Children","Refugee researcher","employment","medium",C,
                   "Before intelligence recruitment; exact dates not established","probable_immediate",
                   "Swiss public radio reports that Emmy Radó worked for the U.S. Committee for the Care of European Children on refugee research before U.S. intelligence recruited her.",
                   E_TIMING,("emmy-srf",),("emmy-geneva","emmy-committee","timeline"),last=True,field="named",
                   location=("New York","New York","United States")),
            result("geneva-school","School for social work in Geneva","Social work student","student","medium",C,
                   "Before relocation to the United States; attendance dates unknown",EARLY,
                   "Swiss public radio reports social-work study in Geneva. The school archive lists a 1945 refugee-study diploma work by Emmy Crissler-Rado.",
                   "The diploma-work date is not her first or last attendance date. This is education, not employment.",
                   ("emmy-srf",),("emmy-geneva",),location=("Geneva",None,"Switzerland")),
            result(None,None,"Assistant to the director of an orphanage","employment","medium",C,
                   "Before relocation to the United States; dates not stated",EARLY,
                   "Swiss public radio reports that Radó worked as an assistant to the director of an orphanage in Brussels earlier in her career.",
                   "The account does not identify the institution or give precise employment dates.",("emmy-srf",),field="unnamed",
                   location=("Brussels",None,"Belgium")),
        ]
    if k not in ARMY:
        return []
    day,label,image=ARMY[k]
    code=MATCH[k][0][2]
    reserve=k==RAEMER
    org="Enlisted Reserve Corps" if reserve else "U.S. Army"
    return [
        result("reserve" if reserve else "army",org,"Army reserve entry (activation unknown)" if reserve else "Army enlistment (unit unknown)",
               "military_assignment","medium",A,"Exact date recorded on Army card",OPEN,
               f"The matched Army record gives {org} entry on {day}.",
               "The card does not give the first OSS order, original unit, or a direct transfer; a reserve record is not an activation order.",
               ("army-data","tech"),start=day),
        result(None,None,label+" (Army civilian category)","student" if reserve else "unknown","medium",A,
               "Category at Army intake; other dates unknown",OPEN,
               f"The matched card records civilian category {code}: {label}.",
               "The code does not name an employer, precise task, vessel or school.",("army-data",f"code-{image}")),
    ]


def documents(page):
    p=f"{PREFIX}{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,24 if page==382 else 1,BOX),locator="Printed p. 382, rows 24–46" if page==382 else "Printed p. 383, row 1"),
        dict(army,key=p+"army-data",locator=f"Box 630 field comparison, p. {page}; protected fields withheld"),
        dict(tech,key=p+"tech",locator="PDF images 44–46, enlistment and reserve layouts"),
    ]
    for image in (171,175,304) if page==382 else (173,):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    if page==382:
        specs=[
            ("emmy-srf",SRF,"Codename Isolde: Eine Schweizerin stand am Anfang des CIA",None,"Schweizer Radio und Fernsehen","2017-01-11",
             "Sections on Geneva, the Brussels orphanage, and the refugee committee before recruitment",C),
            ("emmy-geneva",GENEVA,"École d'études sociales: Liste des travaux de diplôme 1919–1985",None,"Haute École de travail social de Genève Archives",None,
             "Printed p. 15, TDS 188, Emmy Crissler-Rado, refugee work study, 1945",A),
            ("emmy-roll",ROLLS,"OSS Director's Office microfilm roll list",None,"National Archives",None,"Physical image 41, Roll 32, File 105, Emmy Rado",A),
            ("emmy-columbia",COLUMBIA,"The Papers of Viola W. Bernard: finding aid",None,"Columbia University Health Sciences Library Archives & Special Collections",None,
             "Physical image 51, Emmy Krissler Rado obituary folder; original obituary not inspected",B),
            ("emmy-committee",NYHS,"Children's Aid Society records, Series XII",None,"New-York Historical Society / NYU Special Collections",None,
             "Subseries XII.6, U.S. Committee for the Care of European Children, 1940–1947; supports historical name and archive path",B),
            ("emmy-ifs",EMMY_WARTIME,"Das Herman-Dossier","Jürgen Heideking and Christof Mauch","Vierteljahrshefte für Zeitgeschichte","1992",
             "Physical image 14, identifies Emmy Rado as OSS staff; wartime identity context only",C),
            ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"1941 COI and 13 June 1942 OSS formation",A),
            ("raffa-thesis",RAFFA_THESIS,"Questioning the Past: The Fragebogen and Everyday Denazification in Occupied Germany",
             "William Mikkel Dack","University of Calgary (author's posted dissertation)","2016","Printed pp. 126–128, especially n. 24, locates wartime Raffa biographical file",C),
            ("raffa-memo",RAFFA_MEMO,"Civil Affairs: Soldiers Become Governors, Chapter XIV","Harry L. Coles and Albert K. Weinberg",
             "U.S. Army Center of Military History (University of Göttingen mirror)","1964","Reproduces Maj. Raffa's 1 November 1943 AFHQ memo; confirms wartime role",A),
            ("raffa-later",RAFFA_POSTWAR,"Appointments and Staff Changes",None,"American Political Science Review","1952",
             "Printed p. 941, later American University faculty promotion, not a pre-OSS appointment",C),
            ("raffa-college",RAFFA_CATALOGUES,"Guide to the University Archives",None,"Georgetown University Library",None,
             "University Catalogues and Prospectuses section; appointment research pointer only",B),
            ("raemer","https://ece.northeastern.edu/fac-ece/raemer.html","Harold R. Raemer: Professor Emeritus, Electrical Engineering",
             None,"Northeastern University",None,"Later faculty page; no pre-OSS employment date",B),
        ]
    else:
        specs=[
            ("rago-namesake","https://obits.nj.com/us/obituaries/trenton/name/peter-rago-obituary?id=8597771",
             "Peter Thomas Rago obituary",None,"The Times of Trenton","2020","Age context disqualifies this namesake",C),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def revise_raffa(bundle,db,prior):
    p=PREFIX+"382-"
    a=next(v for v in prior["affiliations"] if v["key"]=="aldo-raffa-georgetown-b785")
    pts=db.execute("""SELECT a.immediate_pre_oss,a.last_civilian_pre_service,a.claim_confidence FROM affiliations a
                     WHERE a.person_id=? AND a.organization_name_as_found='Georgetown University'""",(a["person_id"],)).fetchall()
    if pts!=[(0,1,"medium")]:
        raise ValueError("Recheck the current Georgetown affiliation flags.")
    bundle["affiliations"].append(dict(a,research_notes=RAFFA_TIMING))
    bundle["organizations"].extend(o for o in prior["organizations"] if o["key"]==a["organization_key"])
    old=[c for c in prior["claims"] if c["key"] in {"identity-aldo-l-raffa-b785","last-civilian-georgetown-aldo-l-raffa-b785"}]
    if len(old)!=2:
        raise ValueError("Recheck the stable Raffa claim keys.")
    refs={s["source_key"] for c in old for s in c["sources"]}
    bundle["sources"].extend(d for d in prior["sources"] if d["key"] in refs)
    for c in old:
        employment=c["claim_type"]!="identity"
        statement=("Georgetown University is the best-supported earlier civilian employer of Aldo L. Raffa; his teaching dates are not established."
                   if employment else "The Box 630 reference and a contemporary Army memorandum support the identification of Aldo L. Raffa.")
        bundle["claims"].append(dict(c,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=RAFFA_TIMING,
            temporal_assessment=RAFFA_TIMING,sources=[*c["sources"],dict(source_key=p+"raffa-thesis",support_type="supports"),
                dict(source_key=p+"raffa-memo",support_type="context_only" if employment else "supports")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    prev=json.loads(OLD.read_text(encoding="utf-8"))
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (382,383):
        p=f"{PREFIX}{page}-"
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==382:
            orgs.extend([
                existing_org(db,p+"reserve","22e40bd6-d828-55e5-a17b-ea489758709a"),
                dict(key=p+"committee",canonical_name="United States Committee for the Care of European Children",
                     historical_name="United States Committee for the Care of European Children",organization_type="refugee relief nonprofit",
                     sector="labor_nonprofit_and_religion",city="New York",state_or_region="New York",country="United States",
                     normalization_notes="The NYHS committee records supply the formal historical name; radio wording is preserved in the claim."),
                dict(key=p+"geneva-school",canonical_name="École d’études sociales (Geneva)",historical_name="École d’études sociales",
                     organization_type="social work school",sector="academia_and_research",city="Geneva",country="Switzerland",
                     normalization_notes="Historical school name from archive inventory; the modern archive host is not used as the historical institution."),
            ])
        cases={k%100:(name,BOX,OLD_STATUS.get(k,ARCHIVE),n,id_status,status,["Emmy Krissler Rado","Emmy Radó"] if k==EMMY else None,
                      note,"Box 630: "+follow,refs,roles(k))
               for k,(name,_,n,id_status,status,refs,note,follow) in CASES.items() if k//100==page}
        b=assemble(db,started,completed,documents(page),orgs,cases,prefix=p,reviewer=REVIEWER,page=page)
        for item in b["research_attempts"]:
            row=int(item["key"].rsplit("-",1)[1])
            k=page*100+row
            name,_,_,_,_,refs,note,_=CASES[k]
            focus="; ".join(refs) if refs else "index; exact and expanded names; OSS and dated occupation leads"
            item.update(query_text=f'Box 630 documentary review: "{name}"; {focus}',query_variant_type="box630_documentary_review",
                        research_notes=note,rejection_reasons=note,
                        candidate_sources_rejected=3 if k==EUGENE else int(k in {JOHN,EDWIN,NATHAN,RAGO,RADIC,38226,38228,38233,38236}))
            if k==EMMY:
                b["claims"].append(dict(key=p+"emmy-identity",person_id=item["person_id"],claim_type="identity",
                    claim_text="An OSS file locator and independent historical records strongly identify the indexed Emmy C. Rado as Emmy Radó.",
                    evidence_paraphrase=E_MATCH,identity_match_assessment=E_MATCH,match_notes=E_MATCH,temporal_assessment=E_TIMING,
                    source_quality=A,claim_confidence="high",publication_status="published",
                    sources=[dict(source_key=p+s) for s in ("index","emmy-roll","emmy-ifs","emmy-geneva","emmy-columbia")]))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in bundle:
            bundle[k].extend(b[k])
    revise_raffa(bundle,db,prev)
    for doc in bundle["sources"]:
        if doc["key"].startswith(PREFIX):
            doc["access_date"]=DATE
    return dict(bundle_version=PREFIX+"v1",reviewer=REVIEWER,**bundle)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
