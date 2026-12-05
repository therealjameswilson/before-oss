"""Box 651: restore the COI interval and reconcile earlier military claims."""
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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, P = "2026-12-05", 651, "b1387-box651-"
OUT = ROOT / f"research/evidence-box651-closeout_batch-1387_{DATE}.json"
REVIEWER = "Before OSS: Box 651 documentary review"
CONFIRMED, U, H = "confirmed", "unresolved", "high_confidence"
CONFLICT, OCC, VERIFIED = "conflicting_sources", "occupation_only_found", "verified_employer_found"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
COI_TIMING = "strongly_date_bounded"
MARCEL, ALBERT, EDWARD, ARTHUR, DAVID, GEROID = 36, 37, 38, 42, 43, 46
PRIOR = {
    ARTHUR: "evidence_economists-and-cartographers_batch-020_2026-07-29.json",
    GEROID: "evidence_economic-and-historical-analysis_batch-021_2026-07-29.json",
    ALBERT: "evidence-page395-robertson-robinson-review_batch-811_2026-10-15.json",
    MARCEL: "evidence-page395-robertson-robinson-review_batch-811_2026-10-15.json",
}
BEFORE = {MARCEL: OCC, ALBERT: OCC, GEROID: VERIFIED}
COUNTS = {ARTHUR: 3, ALBERT: 4, GEROID: 3}
SHORT = {MARCEL, 41}
NEGATIVE = {2, 29, 34, *SHORT}
CARDS = {
    30: ("040341", "760", 174, "Filling-station and parking-lot attendants"),
    39: ("151040", "105", 171, "General office clerks"),
    40: ("140344", "097", 171, "Managers and officials, not elsewhere classified"),
    45: ("020643", "480", 174, "Tinsmiths, coppersmiths and sheet-metal workers"),
}
PRE_FOUNDATION = {30, 39}
OBSERVED = {ALBERT: ("240442", "031"), EDWARD: ("101045", "303"), DAVID: ("101145", "000")}
ALBERT_DATES = ("The exact-name, exact-field Army card records intake on 24 April 1942, whereas Derwin Gregory's "
                "archival study says he entered in 1941. His published obituary describes officer training "
                "between Army induction and OSS. Neither the initial service date nor an immediate unit transfer is settled.")
ROBICH_DATES = ("Herbert A. Friedman's account places Robich in the 34th Bombardment Group at Bolling Field "
                "before OSS. The official history places the group's units elsewhere in the relevant period. "
                "An individual attachment could explain the difference; no transfer or attachment order has been verified.")
ARTHUR_ID = ("Arthur H. Robinson's exact name, indexed rank, map work and named COI/OSS assignments align across the "
             "official institutional history and archival scholarship. The Box 651 jacket has not been examined.")
GEROID_ID = ("The distinctive name, Columbia history position and Soviet research leadership align in Columbia's "
             "1941 annual report, his dated COI correspondence and the Columbia finding aid documenting his OSS division. "
             "The original Box 651 jacket has not been examined.")

# Row 1 and 2 are on printed page 396. All remaining keys are on page 395.
ROWS = {
    28: ("Thomas A Robertson", "Lt Col", U, ARCHIVE, (),
         "The row says possible. A same-name Air Force memorial lacks a matching identifier or appointment link.",
         "Find the original jacket and confirm the literal note, rank, and independent Army or Air Forces chronology."),
    29: ("Thomas J Robertson", "S/Sgt", U, ARCHIVE, (),
         "The exact protected field did not match an Army entry. It cannot be borrowed from the adjacent possible lieutenant colonel.",
         "Verify the original identifier and dated assignments, then seek civilian work."),
    30: ("William D Robertson", "T-4", CONFIRMED, OCC, (),
         "Exact name and protected-field agreement confirm the March 1941 Army entry and filling-station/parking-lot category. No station, lot, or employer is named.",
         "Find a named pre-service business and the first dated OSS orders."),
    31: ("William R Robertson", "", U, ARCHIVE, (),
         "The unranked filing has no independent employer bridge; it cannot inherit William D. Robertson's result.",
         "Check signed full name, locality and work history in the original jacket."),
    32: ("Winifred L Robertson", "Caf-5", U, ARCHIVE, (),
         "A common surname and CAF grade do not identify an employer. Similar named entries with different initials are not adopted.",
         "Find signed civilian appointment and dated employer or institution."),
    33: ("Eunice E Robey", "Caf-2", U, ARCHIVE, (),
         "The civilian grade cannot be expanded into a specific occupation. No employer is reliably tied to this filing.",
         "Inspect original work statement, signed name and appointment chronology."),
    34: ("Gerald W Robey", "Sgt", U, ARCHIVE, (),
         "The exact field did not yield an Army card. Other Robey wartime records do not tie this sergeant to a prior unit.",
         "Compare the original number, branch and personal orders."),
    35: ("Hubert G Robey", "", U, ARCHIVE, (),
         "No independently anchored career matches the ungraded filing. Nearby Robey entries do not establish family or institutional identity.",
         "Obtain signed full name and dated work history."),
    MARCEL: ("Marcel Robich", "2nd Lt", H, CONFLICT, ("friedman-cornflakes-b811", "airforce-group"),
         ROBICH_DATES, "Request the original first assignment and temporary-duty orders. Keep reported civilian business work unnamed."),
    ALBERT: ("Albert Robichaud", "S/Sgt", CONFIRMED, CONFLICT, ("gregory-soe-b811", "albert-obit", "albert-registry"),
         ALBERT_DATES, "Get first induction/training and OSS orders. Request the 1940 Maine registration image through its repository to verify the school."),
    EDWARD: ("Edward F Robichaud", "T-4", CONFIRMED, TEMPORAL, (),
         "The exact record dates 10 October 1945, after OSS dissolution. It supports identity but supplies no earlier unit or occupation.",
         "Find a wartime record or first appointment; do not move a later occupation backward."),
    39: ("Louis E Robichaud", "T/Sgt", CONFIRMED, OCC, (),
         "The matching October 1940 Army card records a general-office-clerks category without identifying an office. It does not establish the last pre-OSS assignment.",
         "Find the named prior office and the Army-to-OSS personnel orders."),
    40: ("Darrell S Robins", "Pfc", CONFIRMED, TEMPORAL, (),
         "The exact March 1944 record gives a broad managers-and-officials classification, not a company or exact job.",
         "Find his original appointment and independently identify the managerial workplace, if documented."),
    41: ("William E Robins", "1st Lt", U, ARCHIVE, (),
         "The comparison-only padding was negative. Robins and Robbins are not treated as interchangeable without a paper trail.",
         "Verify full signed name, original service number, branch and commission."),
    ARTHUR: ("Arthur H Robinson", "Capt", H, OCC, ("arthur-cia", "arthur-crampton", "coi-order"),
         ARTHUR_ID, "Locate any Ohio State or Peattie payroll records and original orders; do not infer an employment contract from the map credit."),
    DAVID: ("David W Robinson", "T-4", CONFIRMED, TEMPORAL, (),
         "The exact November 1945 Army record is later than the OSS. It supplies identity corroboration only.",
         "Find original dated wartime records and any civilian work, independently of the post-OSS card."),
    44: ("George W Robinson", "P-3", U, ARCHIVE, (),
         "The literal grade does not establish a specific profession. Same-name candidates lack a matching civilian appointment.",
         "Find the signed application and a corroborating dated employer or city."),
    45: ("Gerald B Robinson", "T-5", CONFIRMED, TEMPORAL, (),
         "The exact June 1943 Army card records the combined tinsmith/coppersmith/sheet-metal category. No shop or factory is specified.",
         "Find a dated employer or trade listing linked to the original personnel jacket."),
    GEROID: ("Geroid T Robinson", "P-8", H, VERIFIED, ("columbia-report", "columbia-aid", "geroid-letter", "coi-order", "contributors", "freeman-trade"),
         GEROID_ID, "Check signed COI and OSS orders to narrow individual transition dates and seek exact editorial appointment terms."),
    1: ("Grace D Robinson", "Caf-4", U, ARCHIVE, ("grace-directory",),
        "The apparent 1942 Rochester directory lead belongs to the Turner family-name section, not an entry for this Grace D. Robinson.",
        "Find the signed civilian appointment, full name and earlier work instead of transferring the directory's other Grace D."),
    2: ("Harvey A Robinson", "Pvt", U, ARCHIVE, (),
        "The exact Army field comparison returned no card. A common name and private rank do not identify a posting.",
        "Read the original identifier and personnel history before applying any other Robinson Army observation."),
}


def verify(db, army_zip):
    rows=db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),
               coalesce(s.notes_raw,''),s.archive_location,l.person_id,e.research_status,e.research_attempt_number
          FROM source_records s JOIN person_source_links l USING(source_record_id)
          JOIN person_entities e USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    assert len(rows)==len({v[6] for v in rows})==21
    assert {v[1] for v in rows}==set(ROWS)
    for page,r,name,rank,note,location,_,status,attempts in rows:
        assert (page,name,rank,note,location,status,attempts)==(
            395 if r>=28 else 396,*ROWS[r][:2],"possible" if r==28 else "",
            "230/86/39/04",BEFORE.get(r, ARCHIVE),COUNTS.get(r,2)),r
    actual={v["row"]:v for v in compare(db,army_zip,395,396,True,True)["rows"]
            if (v["page"]==395 and v["row"]>=28) or (v["page"]==396 and v["row"] in (1,2))}
    expected={**OBSERVED,**{r:v[:2] for r,v in CARDS.items()}}
    assert set(actual)==set(expected)|NEGATIVE
    for r,v in actual.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
               m["private_card_context"]["layout"]) for m in v["matches"]]
        assert (v["comparison_basis"],v["shared_identifier"],hits)==(
            "seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit",
            False,[("name_agrees",*expected[r],"enlistment")] if r in expected else []),r


def roles(r):
    if r==ARTHUR:
        return [
            result("coi","Coordinator of Information","Map consultant; later chief of the Cartography Section",
                   "government_assignment","high",B,"First COI duty dated; later section chief by February 1942",
                   COI_TIMING,"Arthur H. Robinson began cartographic work at COI on 16 October 1941 and headed its Cartography Section by February 1942.",
                   "The predecessor's geographic and cartographic work continued under OSS. The October 1941 appointment was to COI, not OSS.",
                   ("arthur-cia","arthur-crampton"),("coi-order",),start="1941-10-16",immediate=True),
            result(None,None,"Map and chart work for Roderick Peattie","professional_affiliation","medium",C,
                   "Documented during the earlier Ohio State graduate period",EARLY,
                   "Cartographic historian Jeremy Crampton describes Robinson drawing maps and charts for Roderick Peattie's book before his 1941 COI recruitment.",
                   "This is work on a documented project, not evidence that Peattie or Ohio State paid him or supplied his first federal appointment.",
                   ("arthur-crampton",)),
        ]
    if r==GEROID:
        return [
            result("coi","Office of the Coordinator of Information","Chief of the Russian / East-European Section",
                   "government_assignment","high",A,"Documented in 1941; exact first duty day not available",
                   COI_TIMING,"Columbia's 1941 report and a December 1941 letter identify Robinson as a COI section chief before his related wartime OSS work.",
                   "The contemporaneous titles vary, and the institutional transition is dated separately from Robinson's own personnel orders.",
                   ("columbia-report","geroid-letter","columbia-aid"),("coi-order",),start="1941",immediate=True),
            result("dial","The Dial","Editorial board member","employment","high",C,
                   "Before the 1922 contributor notice; individual appointment dates unknown",EARLY,
                   "A 1922 contributor notice and Columbia's finding aid document Geroid Tanquary Robinson's earlier service on The Dial's editorial staff.",
                   "The collective 1919–24 date range for the two magazines does not specify individual start and end dates or compensation.",
                   ("contributors","columbia-aid"),field="named"),
            result("freeman","The Freeman","Associate editor","employment","high",C,
                   "Documented November 1922; no start or end date established",EARLY,
                   "A contemporary trade report names Geroid Robinson as associate editor of The Freeman; the 1922 contributor notice identifies him by full name.",
                   "This is the New York periodical of 1920–24, not a modern publication or his final civilian employer.",
                   ("freeman-trade","contributors","columbia-aid"),field="named",location=("New York","New York","United States")),
            result("air-service","American Air Service","First lieutenant (adjutant)","military_assignment","medium",C,
                   "World War I; original commission and individual dates not verified",EARLY,
                   "A biographical notice published in 1922 describes Robinson's earlier World War I Air Service work as a first lieutenant and adjutant.",
                   "The notice reports a duration, not dated commission orders. It does not describe his 1940s assignment.",
                   ("contributors",)),
        ]
    if r not in CARDS:
        return []
    raw,code,img,label=CARDS[r]
    date=historical_entry_date(raw)
    grade,basis=("high",EARLY) if r in PRE_FOUNDATION else ("medium",OPEN)
    return [
        result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment",grade,A,
               "Recorded Army date",basis,f"The exact-name, protected-field-matching Army record dates enlistment to {date}.",
               "The card does not identify a unit or establish when OSS duty began.",("army","tech"),start=date),
        result(None,None,label+" (Army civilian category)","unknown",grade,A,"Coded category at Army entry",basis,
               f"The Army record gives civilian occupation category {code}: {label}.",
               "This combined category does not name a particular job or employer.",("army",f"code{img}")),
    ]


def documents():
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,P,395,28,BOX),locator="Printed p. 395, rows 28–46; Box 651; protected fields withheld"),
        dict(index_doc(idx,P,396,1,BOX),key=P+"index396",locator="Printed p. 396, rows 1–2; Box 651; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 651 protected-field comparisons; no identifiers or card images retained in the public ledger"),
        dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake and civilian-occupation fields"),
        *[dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
               locator=f"Physical image {i}; original civilian occupational categories") for i in (171,174)],
    ]
    specs=(
        ("arthur-cia","https://www.cia.gov/stories/story/the-mapmakers-craft-a-history-of-cartography-at-cia/",
         "The Mapmaker's Craft: A History of Cartography at CIA","Central Intelligence Agency","Central Intelligence Agency",
         None,"Origins section; COI start on October 16, 1941 and leadership documented by February 1942",B),
        ("arthur-crampton","https://icaci.org/files/documents/ICC_proceedings/ICC2011/Oral%20Presentations%20PDF/B4-Maps%2C%20GIS%2C%20security%20and%20planning/CO-174.pdf#page=1",
         "Arthur Robinson and the Creation of America's First Spy Agency","Jeremy Crampton","International Cartographic Association",
         "2011","Conference paper CO-174, p. 1; Ohio State study, Peattie map and chart work, COI recruitment",C),
        ("coi-order","https://www.govinfo.gov/content/pkg/SERIALSET-10836_00_00-003-0019-0000/pdf/SERIALSET-10836_00_00-003-0019-0000.pdf#page=46",
         "Congressional listing of presidential military and executive orders","United States Congress","U.S. Government Publishing Office",
         None,"Physical image 46; June 13, 1942 redesignation, exclusive of foreign information transferred to OWI",A),
        ("columbia-report","https://upload.wikimedia.org/wikipedia/commons/0/0a/Annual_report_%28IA_annualreport1941colu%29.pdf#page=17",
         "Annual Report of the President of Columbia University, 1941","Columbia University","Columbia University; Internet Archive facsimile",
         "1941","Printed p. 9; History Department professor appointed Chief of the Russian Section, COI",A),
        ("columbia-aid","https://www.columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs/38_REI-RU_11.pdf#page=2",
         "Geroid T. Robinson Papers: A Biographical Sketch and List of the Collection","Columbia University Libraries",
         "Columbia University Libraries",None,"Physical image 2; journalism, Columbia teaching, and USSR Division leadership",B),
        ("geroid-letter","https://www.bu.edu/library/wp-assets/finding-aids/Seroff-Victor-1707.pdf#page=12",
         "Victor Seroff papers: correspondence finding aid","Howard Gotlieb Archival Research Center","Boston University",
         None,"Physical image 12, folder 41(a); signed letter from the COI East-European Section chief, 24 December 1941",B),
        ("contributors","https://www.gutenberg.org/files/68385/68385-h/68385-h.htm",
         "Civilization in the United States: An Inquiry by Thirty Americans","Harold E. Stearns, editor",
         "Harcourt, Brace and Company; Project Gutenberg transcription","1922",
         "Notes on the Contributors; full name, editorial positions, Columbia lectures and World War I Air Service",C),
        ("freeman-trade","https://upload.wikimedia.org/wikipedia/commons/a/a9/Editor_and_Publisher_1922-11-25-_Vol_55_Iss_26_%28IA_sim_editor-publisher_1922-11-25_55_26%29.pdf#page=26",
         "Editor & Publisher: journalism fraternity convention report",None,"Editor & Publisher; Internet Archive facsimile",
         "1922-11-25","Vol. 55, no. 26, physical image 26; Geroid Robinson listed as an associate editor of The Freeman",C),
        ("airforce-group","https://www.dafhistory.af.mil/Portals/16/documents/Studies/51-100/AFD-090601-110.pdf#page=106",
         "Combat Squadrons of the Air Force, World War II","Maurer Maurer, editor","Office of Air Force History",
         None,"Physical image 106 and image 34; units of the 34th Bombardment Group stationed in western states in 1942–43",A),
        ("albert-obit","https://obits.dallasnews.com/us/obituaries/dallasmorningnews/name/albert-robichaud-obituary?id=7730674",
         "Albert Robichaud obituary",None,"The Dallas Morning News; Legacy.com",
         "2003-11","Memorial describes school teaching in Lewiston, wartime Army induction, and officer training before OSS",C),
        ("albert-registry","https://digitalmaine.com/alien_docs/21497/",
         "Alien Registration: Albert Robichaud, Lewiston, Androscoggin County","Maine State Archives",
         "DigitalMaine", "1940","Registration 21497; cataloged item 28542; metadata only; PDF access refused and fields not inspected",A),
        ("grace-directory","https://www.libraryweb.org/rochcitydir/images/1942/1942t-z.pdf#page=26",
         "Rochester City Directory, 1942",None,"Central Library of Rochester and Monroe County",
         "1942","Printed p. 883, physical image 26; the apparent OCR lead is under Turner, not Robinson",C),
    )
    docs+= [source(P+k,*fields) for k,*fields in specs]
    return docs


def revise(bundle):
    originals={r:json.loads((ROOT/"research"/filename).read_text()) for r,filename in PRIOR.items()}
    def update(r,key,aff_fields,claim_fields,refs):
        prior=originals[r]
        old=next(a for a in prior["affiliations"] if a["key"]==key)
        c=next(c for c in prior["claims"] if c.get("affiliation_key")==key)
        bundle["affiliations"].append(dict(old,**aff_fields))
        bundle["claims"].append(dict(c,**claim_fields,
            sources=c["sources"]+[dict(source_key=P+k,support_type=t) for k,t in refs]))

    note="Robinson was studying geography at Ohio State when COI recruited him in October 1941; his doctoral studies later resumed. Ohio State is not the immediate predecessor to OSS or a documented employer."
    update(ARTHUR,"arthur-robinson-ohio-state-student",
           dict(end_date=None,date_precision="Observed in 1941; end of degree not inferred",immediate_pre_oss=False,
                pre_oss_temporal_basis=EARLY,research_notes=note),
           dict(claim_type="other_pre_oss_affiliation",claim_text=note,evidence_paraphrase=note,temporal_assessment=note,match_notes=ARTHUR_ID),
           [("arthur-cia","supports"),("arthur-crampton","supports")])
    note="Robinson taught history at Columbia University before his 1941 federal COI assignment. Columbia remains the last documented civilian employer before federal service, not the immediate predecessor to OSS."
    update(GEROID,"geroid-robinson-columbia-history-faculty",
           dict(start_date=None,date_precision="History teaching observed in a 1922 contributor notice and the 1941 university report",
                immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,research_notes=note),
           dict(claim_text=note,evidence_paraphrase=note,temporal_assessment=note,match_notes=GEROID_ID),
           [("columbia-report","supports"),("contributors","supports"),("geroid-letter","context_only")])
    update(ALBERT,"albert-robichaud-us-army-b811",
           dict(start_date=None,immediate_pre_oss=False,date_precision="Sources report 1941 and 24 April 1942; not reconciled",
                pre_oss_temporal_basis=OPEN,claim_confidence="conflicting",publication_status="conflicting",research_notes=ALBERT_DATES),
           dict(claim_type="other_pre_oss_affiliation",claim_text=ALBERT_DATES,evidence_paraphrase=ALBERT_DATES,
                temporal_assessment=ALBERT_DATES,claim_confidence="conflicting",publication_status="conflicting"),
           [("army","supports"),("albert-obit","context_only")])
    note="Biographical sources describe Albert Robichaud as a pre-service teacher of French literature and Latin, in Lewiston according to his obituary. The Army card's combined secondary teacher/principal category is consistent but does not distinguish the jobs or identify a school."
    update(ALBERT,"albert-robichaud-schoolmaster-b811",
           dict(city="Lewiston",state_or_region="Maine",country="United States",
                date_precision="Documented before Army service; exact term and school unknown",research_notes=note),
           dict(claim_text=note,evidence_paraphrase=note,temporal_assessment="Earlier than wartime service; individual dates are not known."),
           [("albert-obit","supports"),("army","context_only"),("code171","context_only"),("albert-registry","context_only")])
    update(MARCEL,"marcel-robich-34th-bomb-group-b811",
           dict(start_date=None,end_date=None,city=None,state_or_region=None,immediate_pre_oss=False,
                date_precision="Unit/location combination disputed; no individual orders verified",pre_oss_temporal_basis=OPEN,
                claim_confidence="conflicting",publication_status="conflicting",research_notes=ROBICH_DATES),
           dict(claim_type="other_pre_oss_affiliation",claim_text=ROBICH_DATES,evidence_paraphrase=ROBICH_DATES,
                temporal_assessment=ROBICH_DATES,claim_confidence="conflicting",publication_status="conflicting"),
           [("airforce-group","contradicts")])
    keys={a["organization_key"] for a in bundle["affiliations"] if a.get("organization_key")}
    links={src["source_key"] for c in bundle["claims"] for src in c["sources"]}
    have_org={d["key"] for d in bundle["organizations"]}
    have_src={d["key"] for d in bundle["sources"]}
    for orig in originals.values():
        for d in orig["organizations"]:
            if d["key"] in keys-have_org:
                bundle["organizations"].append(d)
                have_org.add(d["key"])
        for d in orig["sources"]:
            if d["key"] in links-have_src:
                bundle["sources"].append(d)
                have_src.add(d["key"])
    assert links<=have_src and keys<=have_org


def build(db,army_zip,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,army_zip)
    cases={}
    for r,(name,_,identity,status,refs,notes,follow) in ROWS.items():
        extras=("army",) if r in set(CARDS)|set(OBSERVED)|NEGATIVE else ()
        cases[r]=(name,BOX,BEFORE.get(r,ARCHIVE),COUNTS.get(r,2),identity,status,None,notes,
                  "Box 651: "+follow,(*refs,*extras),roles(r))
    docs=[dict(x,access_date=DATE) for x in documents()]
    orgs=[
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),
        dict(key=P+"dial",canonical_name="The Dial",historical_name="The Dial",
             organization_type="literary periodical",sector="journalism_and_media",country="United States",
             normalization_notes="The early-twentieth-century literary and political review, not the nineteenth-century namesake."),
        dict(key=P+"freeman",canonical_name="The Freeman (1920–1924)",historical_name="The Freeman",
             organization_type="weekly periodical",sector="journalism_and_media",city="New York",state_or_region="New York",
             country="United States",normalization_notes="The Nock/Neilson periodical, distinct from later titles using the same name."),
        dict(key=P+"air-service",canonical_name="U.S. Army Air Service",historical_name="American Air Service",
             organization_type="Army aviation service",sector="military",country="United States",
             normalization_notes="Historical World War I service, not the World War II Air Service Command."),
    ]
    bundle=assemble(db,started,completed,docs,orgs,{r:d for r,d in cases.items() if r>=28},
                    prefix=P,reviewer=REVIEWER,page=395)
    tail=assemble(db,started,completed,[],[],{r:d for r,d in cases.items() if r<=2},
                  prefix=P,reviewer=REVIEWER,page=396)
    for k in ("affiliations","claims","person_updates","research_attempts"):
        bundle[k]+=tail[k]
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f'Box 651 documentary review: "{ROWS[r][0]}"; '+("; ".join(cases[r][8]) or "printed index and prior candidate assessment"),
                 query_variant_type="box651_documentary_review",rejection_reasons=ROWS[r][5],
                 candidate_sources_rejected=int(r in {28,29,32,34,38,41,43,1,2}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revise(bundle)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
