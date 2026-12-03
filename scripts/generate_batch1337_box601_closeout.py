"""Review Box 601 and preserve source-specific differences about earlier service."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 601, "230/86/38/04"
OUT = ROOT / f"research/evidence-box601-closeout_batch-1337_{DATE}.json"
PRIOR = (ROOT / "research/evidence-page366-petron-petty-review_batch-752_2026-10-12.json",
         ROOT / "research/evidence-page367-petty-phaneuf-review_batch-753_2026-10-12.json")
U,H,PR,CF,AM = "unresolved","high_confidence","probable","conflicting","ambiguous"
ID,EMP = "needs_identity_review","documented_prewar_employer_found"
ROBERT,GEORGE,LT,PEYRONEL,LON,PFAFF,HAROLD,OTTO = 36640,36643,36644,36704,36705,36708,36712,36719
BERKELEY = ("https://digicoll.lib.berkeley.edu/nanna/record/175518/files/cubanc_35_1_00257955ta.pdf"
            "?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=34")

CASES = {
    36638:("Charles W Pettit","Pfc",U,"The exact Army comparison is empty. File sent is a literal routing note without a stated destination or earlier employer.",
           "Find where the file was sent and locate the signed wartime record and work history.",()),
    36639:("Paul H Pettit","T/4",H,"The exact nonshared Army card supports November 1942 Enlisted Reserve Corps entry and the documented Jr variant. It supplies no specific civilian occupation.",
           "Verify reserve activation and first duty and obtain his actual pre-service employer statement.",()),
    ROBERT:("Robert L Pettit",None,CF,"The Army card agrees with the Pettit spelling, but the protected field also appears on the separate Robert L Petitt filing. Extract fr does not resolve the two jackets.",
            "Compare signed originals in Boxes 600 and 601 with the Army record before assigning any earlier career.",("petitt-other",)),
    36641:("Willard B Pettit",None,H,"The exact nonshared Army card dates August 1942 reserve entry and a laboratory worker category. The bomber roster lead has not established a date-bounded pre-OSS posting.",
           "Locate a named laboratory and dated reserve activation, Air Forces posting and first OSS orders.",()),
    36642:("Dwight H Petty",None,H,"The exact name and nonshared field date August 1943 Army entry but do not give a specific civilian job.",
           "Find dated assignment records and his original civilian work statement.",()),
    GEORGE:("George R Petty",None,H,"The exact nonshared Army card dates November 1942 entry and a residual managers and officials category. The separately numbered first-lieutenant filing is not assigned this evidence.",
            "Locate the named employer and earlier Army posting for this ungraded filing.",("george-lt",)),
    LT:("George R Petty","1st Lt",U,"The lieutenant's protected field differs from the ungraded George R Petty filing. Namesake searches do not independently link his wartime career or civilian work.",
        "Obtain signed commissioning and appointment orders before resolving the two filings.",("george-ungraded",)),
    36645:("Harold J Petty","T/5",U,"The exact Army comparison is empty; the technician grade alone does not establish branch, specialty or civilian employer.",
           "Find original Army orders, first OSS posting and signed earlier work history.",()),
    36646:("Julian J Petty",None,U,"The name and middle initial lack a second wartime link to any dated earlier job or service history.",
           "Find signed name and identifiers, original appointment and prior employment.",()),
    36701:("Virgil O Petty",None,U,"The printed Extract fr does not identify an underlying dossier. Exact-name results did not provide a dated earlier employer or a reliable posting.",
           "Trace the originating extract, earliest wartime duty and prior occupation.",()),
    36702:("Viola E Pew","CAF-5",U,"The index gives a civilian grade and middle initial but they identify neither her duties nor her preceding employer.",
           "Request the signed civilian appointment and her previous work statement.",()),
    36703:("Bion D Pewitt","1st Lt",U,"The postwar Bion D. Pewitt patent names RCA in 1953, not a prewar employer. Accessible education and exact-name wartime leads do not connect the inventor to this officer with independent identifiers.",
           "Check officer orders and historical college records before attributing schooling or industry employment.",("pewitt-patent",)),
    PEYRONEL:("Eveline Peyronel",None,H,"The distinctive index name and French resistance file agree with the museum biography, which documents teaching and service in Combat and AKAK. No consulted source dates the first OSS association.",
              "Compare her French dossier and OSS jacket to determine the true sequence and whether either resistance organization directly preceded OSS.",("peyronel-shd","peyronel-mur")),
    LON:("Lon Peyton",None,CF,"The seven-digit comparison is empty and the printed protected reference is shared with the separately indexed Gilbert O Backman. No identity or assignment is adopted from that filing.",
         "Compare the original Peyton and Backman jackets and the source of the shared reference.",("backman",)),
    36706:("William H Peyton",None,U,"The padded Army comparison is empty and the common name is not corroborated by a wartime unit or other independent marker.",
           "Find the signed career statement and branch before attributing a job.",()),
    36707:("Ralph A Pezzulo",None,AM,"More than one same-name lead remains possible; spelling variants and postwar records did not independently corroborate this wartime filing.",
           "Find original signed spelling, branch and first wartime posting, then verify prior work.",()),
    PFAFF:("Roger A Pfaff","Lt Col",PR,"The Berkeley archival register records a September 1943 memo about Major Roger A. Pfaff of the Selective Service System. The exact name and adjacent officer grades are compatible; the register does not link the major to this OSS jacket or establish an earlier posting.",
           "Retrieve the indexed memorandum and original OSS orders to compare identifiers and determine when, or whether, Selective Service preceded OSS.",("pfaff-register",)),
    36709:("John B Pfaifer","Cpl",H,"The exact nonshared Army card preserves the documented Jr variant and dates June 1942 Army entry. The civilian group is retail managers, not a named shop.",
           "Identify the employer and confirm the timing of first OSS duty.",()),
    36710:("Jacob Pfanz","Pfc",H,"The exact nonshared Army card preserves the documented Jr variant. Its May 1943 entry records a grouped metal-trade category, not an exact trade or employer.",
           "Find the job, shop or contractor and the dated Army-to-OSS transition.",()),
    36711:("Shirley L Pfaudler","CAF-2",U,"The civilian grade and middle initial do not establish affiliation with any similarly named firm or a dated civilian job.",
           "Locate the signed wartime appointment and previous employment history.",()),
    HAROLD:("Harold M or Pfeifer","T/Sgt",CF,"The printed middle field is literally M or. The protected Army field agrees but the card's middle initial does not; no occupational evidence is adopted.",
            "Retrieve the original signed name and compare it with the Army record.",()),
    36713:("Benjamin K Pfeiffer",None,H,"The exact nonshared Army card dates January 1944 entry and the foremen in services or amusements category. Neither specific industry nor workplace is stated.",
           "Locate the extract's parent file, named job and earlier unit.",()),
    36714:("Louise A Pfeiffer",None,U,"The French note is literal. French variant results do not establish her nationality, a preceding employer or a unique wartime match.",
           "Locate the signed full name, language or nationality documentation, and previous affiliation in the original file.",()),
    36715:("Robert R Pfeiffer","Pfc",H,"The exact nonshared Army record dates May 1942 entry and a metal finishing trade group. It does not name the factory or prove a precise trade.",
           "Find the employer and the chronology before COI or OSS work.",()),
    36716:("Timothy A Pfeiffer","Lt",U,"The unqualified lieutenant grade and exact name do not independently identify a specific wartime branch or prior job.",
           "Obtain the signed appointment and original military chronology before attributing earlier work.",()),
    36717:("John M Pfenninger",None,H,"The exact nonshared Army card dates July 1942 entry and the general office clerks category, not a particular institution.",
           "Find the employer and dated initial orders.",()),
    36718:("James F Pfister","Pfc",H,"The exact Army card dates March 1943 entry but records no specific civilian occupation. It is separate from the adjacent Otto Pfister filing.",
           "Find original work history and first OSS effective date.",()),
    OTTO:("Otto Pfister","Pfc",H,"The exact name, private-first-class grade and OSS connection agree across the Gedenkstätte biography, declassified war diary and archive-based biography. A February selection form calls him a civilian; the documented May induction came after the reported February OSS start.",
          "Find the original selection and effective-date papers and the specific civilian employer, if any, between emigration and recruitment.",("otto-gdw","otto-cia")),
}
M,E,R = "name_agrees","enlistment","enlisted_reserve_corps"
MATCHES = {
    36639:(M,"031142","992",R),ROBERT:(M,"170744","992",E),36641:(M,"110842","050",R),
    36642:(M,"160843","992",E),GEORGE:(M,"301142","097",E),
    36709:(M,"230642","072",E),36710:(M,"150543","480",E),HAROLD:("middle_disagreement","190342","736",E),
    36713:(M,"210144","597",E),36715:(M,"160542","677",E),36717:(M,"160742","105",E),36718:(M,"120343","992",E),
}
PADDED={LON,36706}
EMPTY=PADDED|{36638,36645,OTTO}
SHARED={ROBERT:(366,16,600,"Robert L Petitt"),LON:(17,33,28,"Gilbert O Backman")}
OCCUPATIONS={
    36641:("Laboratory technicians and assistants",171),GEORGE:("Managers and officials not elsewhere classified",171),
    36709:("Retail managers",171),36710:("Tinsmiths, coppersmiths and sheet-metal workers",174),
    36713:("Foremen in services and amusements",175),36715:("Metal filers, grinders, buffers and polishers",174),
    36717:("General office clerks",171),
}
NOTES={36638:"File sent",ROBERT:"Extract fr",36701:"Extract fr",36713:"Extract fr",36714:"French"}
OLD={ROBERT:ID,LON:ID,36707:ID,HAROLD:ID,PEYRONEL:EMP}
NEW={**OLD,**dict.fromkeys(MATCHES.keys()-{ROBERT,HAROLD},TEMPORAL),PFAFF:ID,OTTO:TEMPORAL}


def validate(db,archive):
    actual={100*p+r:(grade,loc,note) for p,r,grade,loc,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if actual!={r:(d[1],LOC,NOTES.get(r)) for r,d in CASES.items()}:
        raise ValueError("Recheck printed Box 601 coverage, notes or grade.")
    for k,ref in SHARED.items():
        twin=db.execute("""SELECT o.source_page,o.source_row_number,o.box_number,p.display_name,l.person_id=x.person_id
          FROM source_records s JOIN person_source_links x ON x.source_record_id=s.source_record_id
          JOIN source_records o ON length(o.serial_number_normalized)>=7
               AND ltrim(o.serial_number_normalized,'0')=ltrim(s.serial_number_normalized,'0') AND o.source_record_id<>s.source_record_id
          JOIN person_source_links l ON l.source_record_id=o.source_record_id JOIN person_entities p ON p.person_id=l.person_id
          WHERE s.source_page=? AND s.source_row_number=?""",divmod(k,100)).fetchall()
        if twin!=[(*ref,0)]:
            raise ValueError("Recheck the separate-name reference.")
    if db.execute("""SELECT a.serial_number_normalized<>b.serial_number_normalized,x.person_id<>y.person_id
       FROM source_records a JOIN person_source_links x ON x.source_record_id=a.source_record_id
       JOIN source_records b ON b.source_page=366 AND b.source_row_number=44
       JOIN person_source_links y ON y.source_record_id=b.source_record_id
       WHERE a.source_page=366 AND a.source_row_number=43""").fetchone()!=(1,1):
        raise ValueError("Recheck the two George R. Petty filings.")
    if db.execute("SELECT middle_initial_raw FROM source_records WHERE source_page=367 AND source_row_number=12").fetchone()!=("M or",):
        raise ValueError("Recheck the literal middle field.")
    items={100*r["page"]+r["row"]:r for r in compare(db,archive,366,367,True,True)["rows"]
           if 100*r["page"]+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Army comparison eligibility for Box 601.")
    for k,row in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in row["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or row["shared_identifier"]!=(k in SHARED) or (
            row["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army card comparison at {k}.")


def findings(k):
    if k==PEYRONEL:
        return [
            result("combat","Combat","Resistance movement participant","volunteer","medium",B,
                   "Documented 1941–1943 alongside teaching; OSS start not dated","temporal_relation_uncertain",
                   "The Castelnau-le-Lez resistance museum describes Peyronel as a Combat member while teaching in Font-Romeu.",
                   "This is a distinct non-employment affiliation. The biography does not identify the date of any OSS association.",
                   ("peyronel-mur",),("peyronel-shd",),start="1941",end="1943",location=(None,None,"France")),
            result("akak","réseau AKAK","French Resistance network member","professional_affiliation","medium",B,
                   "Reported from 1943 into 1944; OSS sequence not established","temporal_relation_uncertain",
                   "The museum records Peyronel's AKAK network work in 1943–44.",
                   "The historical P2 designation does not identify a civilian employer. There is no sourced immediate transfer to OSS.",
                   ("peyronel-mur",),("peyronel-shd",),start="1943",end="1944",location=("Toulouse",None,"France")),
        ]
    if k==OTTO:
        return [result(None,None,"Civilian at OSS selection","unknown","high",C,
                       "February 21, 1944 selection form; reported OSS entry later in February","strongly_date_bounded",
                       "The archive-based biography reproduces an OSS selection entry that identifies Pfister as a civilian on February 21, 1944.",
                       "The biographers report OSS entry in late February and Army induction on May 9. These are separate events; the civilian designation names neither an employer nor unemployment.",
                       ("otto-decision","otto-mission"),("otto-cia","otto-gdw"),start="1944-02-21")]
    if k not in MATCHES or k in (ROBERT,HAROLD):
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    title="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    army=result("army","U.S. Army",title,"military_assignment","medium",A,
                f"Entry recorded {day}; no first duty or transfer date","temporal_relation_uncertain",
                f"The exact nonshared Army card dates {title} to {day}.",
                "Reserve entry is not active-duty activation or an OSS order." if layout==R else "The card does not establish Army-to-OSS sequence.",
                ("army-data","tech"),("timeline",),start=day)
    if k not in OCCUPATIONS:
        return [army]
    label,image=OCCUPATIONS[k]
    return [army,result(None,None,label+" (Army civilian category)","unknown","medium",A,
                f"Recorded {day}; job dates not known","temporal_relation_uncertain",
                f"The Army card gives civilian category {code}: {label.lower()}.",
                "The grouped classification does not name a shop, laboratory, employer or exact last job.",
                ("army-data",f"code-{image}"),("tech",))]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prev={s["key"]:s for path in PRIOR for s in json.loads(path.read_text(encoding="utf-8"))["sources"]}
    idx,army,tech,codes=official()
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (366,367):
        p=f"b1337-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,38 if page==366 else 1,BOX),
                 locator=("Printed p. 366, rows 38–46" if page==366 else "Printed p. 367, rows 1–19")+"; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Exact and comparison-only padded Army field review; protected fields withheld"),
            dict(tech,key=p+"tech",locator="Wartime Army enlistment and reserve layouts and civilian categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI, formal OSS establishment and dissolution",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}")
              for im in sorted({v[1] for k,v in OCCUPATIONS.items() if k//100==page})],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==366:
            docs.extend(dict(index_doc(idx,p,pn,r,b),key=p+k) for pn,r,b,k in (
                (366,16,600,"petitt-other"),(366,43,601,"george-ungraded"),(366,44,601,"george-lt")))
        else:
            docs.extend([
                dict(index_doc(idx,p,17,33,28),key=p+"backman"),
                *[dict(prev[old],key=p+k) for old,k in (
                    ("shd-peyronel-b753","peyronel-shd"),("mur-peyronel-b753","peyronel-mur"),
                    ("gdw-otto-pfister-b753","otto-gdw"))],
                source(p+"pewitt-patent","https://patents.google.com/patent/US2792498A/en","Stabilized two-stage oscillators",
                       "Bion D. Pewitt","United States Patent Office","1957-05-14",
                       "U.S. patent 2,792,498; RCA assignee in 1953 application, not evidence of an earlier employer",A),
                source(p+"pfaff-register",BERKELEY,"War Relocation Authority project files: incoming memorandum register",
                       None,"War Relocation Authority / The Bancroft Library","1943-09-28",
                       "PDF image 34: entry for September 28, 1943 memorandum on a visit by Major Roger A. Pfaff",A),
                source(p+"otto-cia","https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf#page=39",
                       "OSS Secret Intelligence War Diary","Office of Strategic Services","CIA Reading Room",None,
                       "PDF image 39: roster lists Pfc Otto Pfister in OSS wartime context",A),
                source(p+"otto-decision","https://muse.jhu.edu/pub/60/oa_monograph/chapter/2502152",
                       "Eva and Otto, chapter 26: Three Big Decisions in 1943–1944","Tom Pfister, Kathy Pfister, and Peter Pfister",
                       "Purdue University Press / Project MUSE","2019",
                       "PDF image 13, note 27: personnel form dated February 21, 1944 identifies Pfister as civilian",C),
                source(p+"otto-mission","https://muse.jhu.edu/pub/60/oa_monograph/chapter/2502155",
                       "Eva and Otto, chapter 28: Otto’s OSS Mission and Eva and Otto’s Wartime Correspondence",
                       "Tom Pfister, Kathy Pfister, and Peter Pfister","Purdue University Press / Project MUSE","2019",
                       "PDF image 4, opening section: late February OSS entry and May 9 Army induction",C),
            ])
            orgs.extend([
                dict(key=p+"combat",canonical_name="Combat (French Resistance)",historical_name="Combat",
                     organization_type="resistance movement",sector="labor_nonprofit_and_religion",country="France",
                     normalization_notes="The French Resistance movement, not the periodical of the same name or a paid employer."),
                dict(key=p+"akak",canonical_name="AKAK resistance network",historical_name="réseau AKAK",
                     organization_type="resistance network",sector="labor_nonprofit_and_religion",country="France",
                     normalization_notes="Network as named by the resistance museum. No parent organization or employing contract inferred."),
            ])
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            old=OLD.get(k,ARCHIVE)
            cases[k%100]=(name,BOX,old,4 if k==36713 else 2,identity,NEW.get(k,old),None,match,
                          f"Box {BOX}, {LOC}: {follow}",
                          context+(("army-data",) if k in MATCHES or k in EMPTY else ()),findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 601 documentary review")
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=100*page+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box601_documentary_review",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: review the printed filing, eligible Army fields, dated roles and relevant archival sources.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in bundle:
            bundle[key].extend(part[key])
    return dict(bundle_version="b1337-box601-closeout-v1",reviewer="Before OSS: Box 601 documentary review",**bundle)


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
