"""Review Box 667, including Ruppel's dated careers and Rushin's disputed sequence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE, BOX, PAGE, P = "2026-12-05", 667, 404, "b1403-box667-"
OUT = ROOT / f"research/evidence-box667-closeout_batch-1403_{DATE}.json"
REVIEWER = "Before OSS: Box 667 press, Treasury and military records"
U, F, H, PROB, X = "unresolved", "confirmed", "high_confidence", "probable", "conflicting"
CONFLICT, EMP, OCC, ID = "conflicting_sources", "verified_employer_found", "occupation_only_found", "needs_identity_review"
LAW, LOUIS, RUSCIO, RUSCITTI, RUSDAL, RUSHIN, RUSS, ARTHUR, DE, DW = (6,7,8,9,10,11,13,15,17,18)

LOUIS_ID=("The unusually named CBS and Crowell-Collier employee is reported as leaving for the Marines at first lieutenant "
          "grade in January 1943, consistent with the index. A later trade notice confirms actual Marine service at the later "
          "grade of captain, and two earlier trade notices join the newspaper, federal and network careers.")
RUSHIN_ID=("The wartime NARA personnel recommendation names Major Robert F. Rushin and his insurance role, directly corroborating "
           "the filing. Later reporting identifies a company and a return after the war, but the newspapers differ about its name "
           "and do not provide a dated pre-service personnel record.")
RUSHIN_TIMING=("A 2000 report links Rushin to The Home Insurance Company and describes a return after the war. "
               "Contemporary postwar notices use incompatible company names. Exact pre-service title, employer, start and end "
               "dates, and any intervening Army assignment are not established.")
RUSDAL_ID=("The exact unshared Army field and name date entry to November 1942. The wartime OSS recommendation names Tom Rusdal; "
           "the earlier-work account and his obituary corroborate the forestry occupation without naming a firm.")
RUSCITTI_ID=("A cemetery transcription matches Peter J. Ruscitti, Army branch and first sergeant rank. The comparison-only "
             "padded Army record’s apparent birth cohort is inconsistent with the burial record, so the match across those two "
             "sources, the reported intake date and the civilian code are not accepted.")

ROWS={
    4:("Elena V Ruperto","",ARCHIVE,3,U,ID,"A single literal Army candidate has no matching identifier or second marker from this ungraded filing. No prior employer is attributable.","Request the signed OSS application and an independent dated identity marker.",()),
    5:("Elva E Ruppel","CAF-4",ARCHIVE,3,U,ARCHIVE,"No literal Army match or corroborated earlier employer for this CAF filing. The other Ruppel entries do not establish a relationship.","Inspect separately signed application and civilian service record.",()),
    LAW:("Lawrence V Ruppel","PVT",ARCHIVE,3,F,TEMPORAL,"The exact unshared field and agreeing initialized name date Army entry to March 1941. The driver category names no employer.","Request the original work history and Army posting orders before OSS.",("code174",)),
    LOUIS:("Louis Ruppel","1ST LT",EMP,3,H,EMP,LOUIS_ID,"Locate the Marine commission, first reporting order and OSS jacket; do not infer that any expected Marine assignment actually occurred.",("bc39","bc42","bc43","heinl43","bc53","treas33","register34","time49","heinl49")),
    RUSCIO:("Andrew L Ruscio","PFC",ARCHIVE,3,F,ARCHIVE,"The exact unshared Army field and name identify a record dated October 1946, after OSS was dissolved. Its civilian field cannot establish pre-OSS employment.","Find the earlier service record and civilian history separately; no prewar occupation is inferred.",()),
    RUSCITTI:("Peter J Ruscitti","1ST SG",ARCHIVE,3,PROB,ID,RUSCITTI_ID,"Compare the original Army service record and OSS jacket; verify the dated assignment and the earlier civilian occupation on the original card.",("ruscitti",)),
    RUSDAL:("Tom Rusdal","SGT",OCC,3,F,OCC,RUSDAL_ID,"Find an identified employer and first Army posting; the civilian code is not substituted for the documented tree-topping work.",("nara-rusdal","bolland","rusdal-obit")),
    RUSHIN:("Robert F Rushin","MAJ",EMP,3,F,CONFLICT,RUSHIN_ID,"Request the OSS jacket and the Library of Congress biographical photograph file; seek a dated pre-service corporate directory or payroll record with the exact employer.",("nara-rushin","la-times","summit63","summit70","loc-photo")),
    12:("Andrew J Ruska","CAPT",ARCHIVE,5,U,ARCHIVE,"No eligible enlisted-field comparison and no literal Army result provide the captain’s branch or prior appointment. Modern directory hits do not establish wartime identity.","Find commission and dates, not contemporary people-search results.",()),
    RUSS:("Arthur J Russ Jr.","CPL",ARCHIVE,3,F,TEMPORAL,"The exact unshared field and initialized name with suffix support July 1942 Army intake and a general office clerk category. The nearby Major Russell has a separate spelling, grade and field.","Find the named civilian office and independent wartime transfer record; do not merge the two filings.",("code171",)),
    14:("Aimee G Russell","CAF-5",ARCHIVE,3,U,ARCHIVE,"No exact identity bridge supports a named pre-OSS employer in the bounded nominal search.","Request a signed preferred name and civilian work history.",()),
    ARTHUR:("Arthur J Russell Jr.","MAJ",ARCHIVE,3,U,ID,"One literal Army candidate does not share the printed field. The neighboring Arthur J. Russ Jr. has an independently matched Army card and a different spelling and grade.","Inspect the original commission and personnel file separately from the corporal.",()),
    16:("Calvin J Russell","",ARCHIVE,3,U,ID,"Three literal Army candidates lack a comparable field or sufficiently specific evidence from the ungraded file.","Find a signed full name, locality at service and dated civilian work.",()),
    DE:("Donald E Russell","CPL",CONFLICT,3,X,CONFLICT,"The exact Army field has a different name; thirteen literal results do not bridge the index to a different card.","Look for independent identifying details in the original Army and OSS records.",()),
    DW:("Donald W Russell","PVT",CONFLICT,3,X,CONFLICT,"The exact Army field agrees in given name and surname but differs on middle initial. Eleven literal results do not resolve which candidate belongs to the filing.","Compare the original middle name and earlier service before assigning a civilian code.",()),
    19:("Harry E Russell","1ST LT",ARCHIVE,3,U,ID,"The shorter comparison field misses. Six literal name hits cannot establish an officer’s pre-OSS assignment without additional identifiers.","Find a signed commission with complete name and branch.",()),
    20:("Hattie W Russell","",ARCHIVE,3,U,ARCHIVE,"The literal Army check does not disambiguate the ungraded identity or identify earlier work.","Use the signed appointment, occupational statement and dates rather than attaching a namesake.",()),
    21:("James W Russell","1ST LT",ARCHIVE,3,U,ID,"The shorter comparison field misses and thirty literal rows demonstrate substantial ambiguity. No commission or earlier employer is attached.","Seek two independent markers in the personnel file before comparing namesake military histories.",()),
    22:("Janet Russell","",ARCHIVE,3,U,ARCHIVE,"No literal Army result or corroborated earlier employment could be attached to this common ungraded name.","Find a signed middle name, posting and work history.",()),
    25:("John A Russell","STM1C",ARCHIVE,3,U,ID,"The shorter comparison misses. Twenty-six literal Army hits are not evidence of an assignment for this naval-grade filing.","Locate Navy muster and original personnel jacket; do not impute Army occupations.",()),
}
CARDS={
    LAW: ("name_agrees","220341","736",ENTRY,"18","91"),
    RUSCIO: ("name_agrees","211046","350",ENTRY,"21","23"),
    RUSCITTI: ("name_agrees","130938","569",ENTRY,"55","J6"),
    RUSDAL: ("name_agrees","251142","993",ENTRY,"11","M4"),
    RUSS: ("name_agrees","140742","105",ENTRY,"21","32"),
    DE: ("name_conflict","011242","717",ENTRY,"23","62"),
    DW: ("middle_disagreement","260343","242",ENTRY,"24","13"),
}
MISSES={19,21,25}
SHORT=MISSES|{RUSCITTI}
LITERAL={4:1,LAW:1,RUSCIO:1,RUSCITTI:1,RUSDAL:1,RUSS:2,ARTHUR:1,16:3,DE:13,DW:11,19:6,21:30,25:26}


def verify(db,archive):
    observed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
          FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert observed==[(r,*v[:2],"","230/86/39/07") for r,v in ROWS.items()]
    assert db.execute("""SELECT source_row_number,box_number FROM source_records WHERE source_page=? AND source_row_number IN (23,24)
          ORDER BY 1""",(PAGE,)).fetchall()==[(23,668),(24,668)]
    assert db.execute("""SELECT a.serial_number_normalized<>b.serial_number_normalized FROM source_records a,source_records b
          WHERE a.source_page=? AND a.source_row_number=? AND b.source_page=? AND b.source_row_number=?""",(PAGE,RUSS,PAGE,ARTHUR)).fetchone()==(1,)
    index,review=plan(db,PAGE,PAGE,True)
    selected={k:v for k,v in review.items() if v["row"] in ROWS}
    assert {v["row"] for v in selected.values()}==set(CARDS)|MISSES
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}==SHORT
    assert not any(v["shared_identifier"] for v in selected.values())
    found={}
    for card in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        if (v:=selected.get((card.source_record_id,card.person_id))) is not None:
            r=v["row"]
            assert r not in found
            found[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.birth_year_code,card.nativity_code)
    assert found==CARDS
    probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
        for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
           serial_number_normalized FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX))}
    hits=scan_name_leads(archive,probes)
    assert {int(k):len(v) for k,v in hits.items() if v}==LITERAL


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 404, rows 4–22 and 25; Box 667"),
          dict(army,key=P+"army",locator="Exact fields, shorter comparison leads and literal names; protected identifiers withheld"),
          dict(tech,key=P+"tech",locator="Physical images 45–46: Army entry and occupational classification fields")]
    for page,label in ((171,"general office clerks"),(174,"chauffeurs and professional drivers")):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"Physical image {page}: {label}"))
    for k,url,title,by,publisher,date,locator,quality in (
        ("bc39","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1939/1939-01-01-BC.pdf#page=15","Broadcasting: New CBS Publicity Chief",None,"Broadcasting / World Radio History","1939-01-01","Printed p. 15: December 28 appointment announcement and earlier papers",C),
        ("bc42","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-09-07-BC.pdf#page=11","Broadcasting: Stanton Named CBS Vice-President; Ruppel Leaves for Post With Crowell",None,"Broadcasting / World Radio History","1942-09-07","Printed p. 11: employment sequence; CBS departure, Crowell appointment",C),
        ("bc43","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-01-11-BC.pdf#page=31","Broadcasting: Ruppel to Marines",None,"Broadcasting / World Radio History","1943-01-11","Printed p. 31: employment attested; proposed mid-January move to Marines",C),
        ("heinl43","https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1943-01.pdf#page=7","Heinl Radio Business Letter: Louis Ruppel Going into Marines",None,"Heinl Radio Business Letter / World Radio History","1943-01","PDF image 7: announced first lieutenant grade, not the original military order",C),
        ("bc53","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1953/BC-1953-10-19-BC.pdf#page=100","Broadcasting, October 19, 1953",None,"Broadcasting / World Radio History","1953-10-19","PDF image 100: retrospective confirmation of his Marine service and captain's grade",C),
        ("treas33","https://fraser.stlouisfed.org/files/docs/publications/treasar/AR_TREASURY_1933.pdf#page=17","Annual Report of the Secretary of the Treasury, 1933","U.S. Treasury Department","Government Printing Office / FRASER","1933","PDF image 17, Treasury officers roster: Bureau of Narcotics",A),
        ("register34","https://www.govinfo.gov/content/pkg/GOVPUB-CS1-f544444744bcea292a5cb0d9dc952d39/pdf/GOVPUB-CS1-f544444744bcea292a5cb0d9dc952d39.pdf#page=33","Official Register of the United States, 1934","U.S. Civil Service Commission","Government Printing Office / GovInfo","1934","Printed p. 21: Louis Ruppel, deputy commissioner, Bureau of Narcotics",A),
        ("time49","https://content.time.com/time/subscriber/article/0%2C33009%2C800005%2C00.html","The Press: Change at Collier's",None,"Time","1949-04-04","Prior Chicago and New York newspaper work, Crowell-Collier and Marines; do not backdate later editor role",C),
        ("heinl49","https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1949-03.pdf#page=73","Heinl Radio-Television News Service: Believed Ruppel Will Prove Fighting Editor for Collier's",None,"Heinl / World Radio History","1949-03-30","PDF image 73: Who's Who reprint names the New York American and New York Journal with dates",C),
        ("ruscitti","https://www.interment.net/united-states/district-of-columbia/united-states-soldiers-and-airmens-home-national-cemetery/transcription/815.php?alpha=R&sort=za","Soldiers’ and Airmen’s Home National Cemetery transcription",None,"Interment.net / Office of Army Cemeteries",None,"Peter J. Ruscitti, first sergeant, Army; supports candidate, not pre-OSS dates","D_correlative_or_secondary"),
        ("rusdal-obit","https://www.spokesman.com/stories/1997/jun/11/obituaries/","Obituaries: Tom Rusdal",None,"The Spokesman-Review","1997-06-11","Tom Rusdal entry: Norwegian birth, U.S. wartime Army service and logging occupation",C),
        ("bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/","Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War",None,"Casemate Publishers",None,"Printed p. 117, chapter 13; prior West Coast tree-topping, employer not named",C),
        ("nara-rusdal","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=168","OSS wartime personnel awards recommendation: Tom Rusdal","Office of Strategic Services","National Archives and Records Administration",None,"NARA 104-10165-10120, PDF image 168: name and wartime OSS grade context only",A),
        ("nara-rushin","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=108","OSS wartime personnel awards recommendation: Robert F. Rushin","Office of Strategic Services","National Archives and Records Administration",None,"NARA 104-10165-10120, PDF image 108, printed p. 81: identity and grade",A),
        ("la-times","https://www.latimes.com/archives/la-xpm-2000-sep-22-mn-25118-story.html","The Secret (Insurance) Agent Men",None,"Los Angeles Times","2000-09-22","Career paragraphs: Home Insurance Co. executive and return after war, with no dated pre-OSS contract",C),
        ("summit63","https://www.digifind-it.com/summit/DATA/newspapers/herald/1963/1963-01-24.pdf#page=5","The Summit Herald: Elected Director",None,"The Summit Herald / digitized newspaper archive","1963-01-24","Printed p. 8: company called Home Life Insurance; reports a 1930 start",C),
        ("summit70","https://www.digifind-it.com/Summit/data/newspapers/herald/1970/1970-05-28.pdf#page=20","The Summit Herald: Vice-President",None,"The Summit Herald / digitized newspaper archive","1970-05-28","PDF image 20: The Home Insurance Company, postwar senior vice presidency",C),
        ("loc-photo","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1972","New York World-Telegram and the Sun Newspaper Photograph Collection, Biographical File, M to Z",None,"Library of Congress, Prints and Photographs Division",None,"PDF image 1972: Rushin, Robert F., Maj.; finding-aid pointer, not the original photograph or caption",B),
    ):
        docs.append(source(P+k,url,title,by,publisher,date,locator,quality))
    return docs


def roles(r):
    if r in {LAW,RUSDAL,RUSS}:
        date=historical_entry_date(CARDS[r][1])
        basis=EARLY if r==LAW else OPEN
        out=[result("army","U.S. Army","Army entry; first unit unknown","military_assignment","high",A,"Exact-match Army entry date",basis,
                    f"The exact unshared Army field and agreeing name date entry to {date}.",
                    "This is not an OSS transfer order or evidence of the first posting.",("army","tech"),start=date)]
        if r!=RUSDAL:
            code,loc,title=(("736","code174","Chauffeurs and bus, taxi, truck or tractor drivers category") if r==LAW else
                            ("105","code171","General office clerk category"))
            out.append(result(None,None,title,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
                      f"The Army card lists civilian category {code}: {title}.",
                      "The grouping names no civilian employer, workplace or specific job.",("army",loc)))
        return out
    if r!=LOUIS:
        return []
    return [
        result("nydn","New York Daily News","Political reporter","employment","high",C,"1929–1933; dates reported retrospectively in 1942",EARLY,
            "The 1942 trade notice identifies Ruppel as a New York Daily News political reporter from 1929 to 1933.",
            "The earlier 1939 announcement independently names the paper, but does not give exact dates.",("bc42","bc39"),field="named",
            start="1929",end="1933",location=("New York","New York","United States")),
        result("narcotics","Bureau of Narcotics","Deputy Commissioner of Narcotics","government_assignment","confirmed",A,
            "Documented on the 1933 and 1934 federal registers; exact appointment dates unknown",EARLY,
            "Treasury and Civil Service Commission records name Louis Ruppel as deputy commissioner of narcotics in 1933 and 1934.",
            "This is a government appointment in a historical Treasury bureau, not the modern successor agency or his last civilian employer.",
            ("treas33","register34"),("bc42",),start="1933",end="1934",location=("Washington","District of Columbia","United States")),
        result("chicago","Chicago Times","Managing editor","employment","high",C,"1935 to December 1938; exact contract dates unknown",EARLY,
            "Contemporary trade notices place Ruppel at the Chicago Times as managing editor before his move to CBS.",
            "The 1942 notice dates the beginning to 1935, and the 1939 notice dates the CBS move to December 28, 1938.",
            ("bc39","bc42"),("time49",),start="1935",end="1938-12",field="named",location=("Chicago","Illinois","United States")),
        result("cbs","CBS","Director of publicity","employment","high",C,"Joined December 28, 1938; September 1, 1942 resignation reported",EARLY,
            "Broadcasting reports Ruppel’s appointment as CBS publicity director in December 1938 and resignation in September 1942.",
            "Crowell-Collier is a subsequent employer; CBS is not the final civilian employer.",
            ("bc39","bc42"),start="1938-12-28",end="1942-09-01",field="named",location=("New York","New York","United States")),
        result("nyamerican","New York American","Reporter","employment","medium",C,"1924–1927, reported by a 1949 biographical reprint",EARLY,
            "The Heinl trade letter reproduced a biographical entry identifying earlier reporting work for the New York American.",
            "No individual appointment or byline from the period has been checked. The title is not the similarly named New York Journal.",
            ("heinl49",),start="1924",end="1927",field="named",location=("New York","New York","United States")),
        result("nyjournal","New York Journal","Reporter","employment","medium",C,"1928–1929, reported by a 1949 biographical reprint",EARLY,
            "The Heinl trade letter reproduced a biographical entry identifying earlier reporting work for the New York Journal.",
            "No exact dates or individual payroll record verified. Do not substitute the combined post-merger title.",
            ("heinl49",),start="1928",end="1929",field="named",location=("New York","New York","United States")),
    ]


def claim(key,r,pid,statement,refs,grade,status,kind="identity",*,affiliation=None,temporal=None,quality=A):
    return dict(key=key,person_id=pid,claim_type=kind,affiliation_key=affiliation,claim_text=statement,evidence_paraphrase=statement,
        identity_match_assessment=ROWS[r][6],match_notes=ROWS[r][7],temporal_assessment=temporal or
        "No earlier employer or OSS transfer date is inferred from this candidate.",
        source_quality=quality,claim_confidence=grade,publication_status=status,
        sources=[dict(source_key=P+"index",locator_override=f"Printed p. 404, row {r}")]+[dict(source_key=P+k) for k in refs])


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    known={"army":ARMY_ID,"cbs":"8ca1ac9d-d2bb-52be-8317-b871153e531f","nydn":"1addb063-9e18-55d7-aee8-b94bcaeef052",
           "narcotics":"d84eaf5d-9387-50dc-9f2b-29506097711d","chicago":"65769ebf-479d-5caa-96a9-65826d4aec6a"}
    for k,akey in (("crowell","louis-ruppel-crowell-collier-b828"),("marines","louis-ruppel-usmc-b828"),
                   ("home","robert-rushin-home-insurance-b828")):
        known[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),)).fetchone()
    orgs=[existing_org(db,P+k,id_) for k,id_ in known.items()]
    for k,name in (("nyamerican","New York American"),("nyjournal","New York Journal")):
        known_name=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchall()
        if known_name:
            assert len(known_name)==1
            orgs.append(existing_org(db,P+k,known_name[0][0]))
        else:
            orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type="newspaper",sector="journalism_and_media",
              city="New York",state_or_region="New York",country="United States",
              normalization_notes="Keep the historically distinct title printed in Ruppel’s career biography."))
    cases={r:(name,BOX,old,n,identity,status,None,match,"Box 667: "+follow,("army",*refs),roles(r))
           for r,(name,_,old,n,identity,status,match,follow,refs) in ROWS.items()}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    rejected={4,RUSCIO,RUSCITTI,RUSHIN,RUSS,ARTHUR,16,DE,DW,19,21,25}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1]); ids[r]=a["person_id"]
        a.update(query_variant_type="box667_documentary_review",query_text=f"{cases[r][0]}: exact and comparison-only Army fields, literal names, earlier work; "+"; ".join(cases[r][9]),
                 candidate_sources_rejected=int(r in rejected),rejection_reasons=ROWS[r][6])
    revise(db,b,"louis-ruppel-crowell-collier-b828","last-civilian-louis-ruppel-b828","crowell",LOUIS_ID,
        "The September 1942 trade notice announces Ruppel’s October move to Crowell-Collier. Two January 1943 reports identify this role before his Marine entry.",
        "October 1 was the announced start; the January report gives a planned mid-month departure, not a payroll date.",
        ("bc42","bc43","heinl43"),prefix=P,start_date="1942-10",end_date=None,date_precision="October 1942 announced start; January 1943 departure reported")
    revise(db,b,"louis-ruppel-usmc-b828","probable-immediate-louis-ruppel-b828","marines",LOUIS_ID,
        "Two contemporary reports identify the Marine move after Crowell-Collier; the Heinl report specifies first lieutenant. A later notice corroborates actual Marine service.",
        "The exact Marine start, posting and transition into OSS are not verified. The role is a probable immediate affiliation, not an employment claim.",
        ("bc43","heinl43","bc53"),prefix=P,role_title="Marine officer; first lieutenant at announced appointment")
    revise(db,b,"robert-rushin-home-insurance-b828","immediate-robert-rushin-b828","home",RUSHIN_ID,
        "The Los Angeles Times reported that Rushin was an executive at The Home Insurance Company and returned to it after the war.",
        RUSHIN_TIMING,("la-times",),("summit70","summit63","nara-rushin"),prefix=P,immediate_pre_oss=False,last_civilian_pre_service=False,
        end_date=None,start_date=None,date_precision="Earlier role reported retrospectively; employer and dates require reconciliation",
        pre_oss_temporal_basis=OPEN,claim_confidence="medium",publication_status="publish_qualified")
    for r,key,refs in ((DE,"conflict-donald-e-russell-b828",("army",)),(DW,"conflict-donald-w-russell-b828",("army",))):
        b["claims"].append(claim(key,r,ids[r],ROWS[r][6],refs,"conflicting","conflicting"))
    b["claims"].append(claim("last-civilian-robert-rushin-b828",RUSHIN,ids[RUSHIN],
        "Sources disagree on the employer’s name. A 1963 Summit Herald notice says Home Life Insurance and reports a 1930 start. "
        "The same paper in 1970 and the Los Angeles Times in 2000 identify The Home Insurance Company.",
        ("summit63","summit70","la-times"),"conflicting","conflicting","last_civilian_pre_service",
        affiliation="robert-rushin-home-insurance-b828",temporal=RUSHIN_TIMING,quality=C))
    rusdal_key="tom-rusdal-tree-topper-b828"
    cur=db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",rusdal_key),))
    rusdal=dict(zip((c[0] for c in cur.description),cur.fetchone(),strict=True))
    assert rusdal["organization_id"] is None, "Occupational evidence must not introduce an employer."
    for col in ("affiliation_id","organization_id","created_at","updated_at"):
        rusdal.pop(col)
    b["affiliations"].append(dict(rusdal,key=rusdal_key))
    b["claims"].append(claim("occupation-tom-rusdal-b828",RUSDAL,ids[RUSDAL],
        "Bolland’s account describes prewar tree-topping on the West Coast; the later obituary independently describes Rusdal as a logger.",
        ("bolland","rusdal-obit"),"high","published","occupation",affiliation=rusdal_key,
        temporal="Neither account names the employer or dates a last civilian job.",quality=C))
    b["claims"].append(claim(P+"ruscitti-identity",RUSCITTI,ids[RUSCITTI],RUSCITTI_ID,("army","ruscitti"),
        "medium","publish_qualified",quality="D_correlative_or_secondary"))
    for r in (4,RUSCIO,ARTHUR,16,19,21,25):
        b["claims"].append(claim(P+f"unaccepted-timing-or-name-{r}",r,ids[r],ROWS[r][6],("army",),"low","withheld_low_confidence"))
    for u in b["person_updates"]:
        if u["person_id"] in {ids[r] for r in (RUSHIN,DE,DW)}:
            u.update(archival_review_priority="critical")
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
