"""Box 646: corroborate the Rioch transition and separate early roles from immediate ones."""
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

DATE, BOX, PAGE = "2026-12-05", 646, 393
P = "b1382-box646-"
OUT = ROOT / f"research/evidence-box646-closeout_batch-1382_{DATE}.json"
PRIOR = ROOT / "research/evidence-page393-riley-risdon-review_batch-806_2026-10-15.json"
REVIEWER = "Before OSS: Box 646 documentary review"
H, U, CONFIRMED = "high_confidence", "unresolved", "confirmed"
EMP, OCC = "verified_employer_found", "occupation_only_found"
EARLY, OPEN, BOUNDED = "documented_prewar", "temporal_relation_uncertain", "strongly_date_bounded"
RINALDI, RIOCH, RIPLEY, RIPLOW = 4, 12, 17, 18
NOTES = {7:"Record",10:"possible",17:"Record"}
NO_HIT = {2:"seven_digit_zero_padded_lead",5:"seven_digit_zero_padded_lead",
          7:"exact_eight_digit",16:"seven_digit_zero_padded_lead",18:"exact_eight_digit"}
ARMY = {11:("280441","794"),14:("230342","007"),15:("170842","999")}
OLD = {8:OCC,RIOCH:EMP,RIPLEY:EMP,RIPLOW:"completed"}
RIOCH_ID = ("The Rochester staff and alumni registers identify Janet McKenzie Rioch, M.D., with the same Columbia "
            "association. Presbyterian Hospital names Dr. Janet Rioch and her departure for federal research in "
            "Washington. The OSS assessment staff’s own history names Dr. Janet Rioch on the Washington staff in "
            "1944. These sources bridge the rare doctor-designated index filing without supplying an effective appointment day.")
RINALDI_ID = ("A veteran-compiled roster gives first lieutenant Leonard L. Rinaldi, exactly matching the name and rank. "
              "Carlo Romeo separately identifies the lieutenant and exact name in the titles of OSS archival reports. "
              "The files refer to an OSS assignment, not his first Army posting or his civilian occupation.")
RIPLEY_ID = ("The historical Smithsonian biography and Yale finding aid identify the distinctive full name, "
             "suffix, ornithology career and OSS connection. The dated expedition archive independently fixes his research role. "
             "One Smithsonian oral-history finding aid reverses the institutions for his two degrees; Yale’s own record "
             "and the Smithsonian historical biography support the Yale undergraduate degree.")
RIPLOW_ID = ("The CIA Museum identifies the exact uncommon name, Army technical-sergeant grade and 1944 "
             "OSS detail. It calls the tank destroyer unit his initial Army assignment, not necessarily the "
             "assignment immediately preceding that detail. No exact Army bulk match was found; the museum evidence stands independently.")

ROWS = {
    1:("Thomas R Riley","2nd Lt",U,ARCHIVE,(),
       "The common name and rank do not secure a match to a dated employer or unit.",
       "Check signed full name and second identifier in commission or prior assignment papers."),
    2:("Thomas M Riley Jr.","1st Lt",U,ARCHIVE,(),
       "The printed suffix is retained. The shortened-field Army check did not identify a card; same-name wartime matches remain unassigned.",
       "Verify original protected field and at least one separately dated posting."),
    3:("Wilma M Riley","SP-8",U,ARCHIVE,(),
       "The exact civilian grade is retained. Unverified name expansions are not adopted and no earlier position is established.",
       "Find the signed appointment with locality or earlier institution. Do not expand the grade into a profession."),
    4:("Leonard L Rinaldi","1st Lt",H,ARCHIVE,("romeo","roster"),
       RINALDI_ID+" A different-middle-name Army lieutenant in a later obituary is not this match.",
       "Request the earlier commission, Army transfers and civilian employment statement, using the named OSS report as a file lead."),
    5:("Louis Rinaldi","T-5",U,ARCHIVE,(),
       "The shortened-field Army search was negative; the nearby surname does not link Louis to Leonard.",
       "Verify original identifier and earlier dated assignment or employer."),
    6:("Grace L Ring","Caf-4",U,ARCHIVE,(),
       "Multiple unrelated name matches neither establish the civilian filing’s identity nor support a named job.",
       "Find a signed appointment, locality and dated career statement."),
    7:("Harry P Ring","Sgt",U,ARCHIVE,(),
       "The exact-field Army comparison found no entry. The literal Record note is a file clue, not proof of an assignment.",
       "Inspect the indexed Record item and the original protected field."),
    8:("Peter Ringland","Caf-9",H,OCC,("ringland",),
       "The rare name and the obituary’s Army intelligence and successor-agency career strongly support identity. "
       "St. John’s College was study, not employment. The obituary does not date a direct OSS transfer or explain the indexed civilian grade.",
       "Find college enrollment records, the 1943 Army intake and a signed OSS or successor-agency appointment."),
    9:("Ralph E Ringwald","T-3",U,ARCHIVE,("ringwald-nps","ringwald-roll"),
       "The NPS roster gives a different middle initial; the local roll names a same-initial candidate but gives 1945–47 service without an OSS or grade bridge. Neither is assigned.",
       "Compare the original jacket and verify a second identifier outside the surname and initials."),
    10:("Lyman E Rinker","Capt",U,ARCHIVE,("rinker-radio","patent"),
        "A 1936 radio byline and a postwar patent are consistent with a technical career. No officers’ roster or personnel file connects that career to the index’s captain, and the byline does not identify a payroll employer.",
        "Resolve the printed possible note using original signed commission or civilian application; seek a dated earlier company record."),
    11:("Andrew Rinko","Pvt",H,TEMPORAL,(),
        "The exact Army card corroborates the indexed name, 1941 intake and machinist apprenticeship category. It does not name a shop or identify the initial wartime or OSS posting.",
        "Find the apprenticeship agreement or named shop and first Army orders."),
    12:("Janet (Dr.) Rioch","",H,EMP,("rochester","rochester-alumni","presby","assessment","white"),
        RIOCH_ID,"Seek the dated appointment and payroll authority; do not equate her earlier Columbia institutional listing or institute co-founding with the hospital job."),
    13:("Margaret M Riordan","Caf-5",U,ARCHIVE,(),
        "No dated appointment connects the civilian filing to earlier directory or obituary candidates.",
        "Check surname, given name and locality against the signed appointment and earlier employment."),
    14:("Norbert J Rioux","Sgt",H,TEMPORAL,(),
        "The same-name exact Army card dates March 1942 intake. The earlier unit and civilian workplace are unknown; the uninspected overseas-file lead is not a final source.",
        "Locate the actual service orders and signed work chronology; do not decode an uncorroborated occupation code."),
    15:("Raymond J Ripkowski","S/Sgt",H,TEMPORAL,("baytown",),
        "The same-name exact card dates August 1942 Army intake. The 1982 Baytown directory documents a same-name Exxon role decades later, not employment before OSS or a job at a historical predecessor.",
        "Find an employment or employee roster dated before service and the initial OSS assignment. Do not add the postwar oil-company lead to employer analytics."),
    16:("William T Ripley","Capt",U,ARCHIVE,(),
        "The shortened-field Army search did not substantiate a match and the adjacent ornithologist is a separate filing.",
        "Verify branch, commission and earlier assignment against a second identifier."),
    17:("Sidney (Dr.) D Ripley II","",CONFIRMED,EMP,("smithsonian","yale-archive","oral-history","anb","expedition","avian"),
        RIPLEY_ID,"Check the indexed Record item and original dates of appointment and departure. Neither earlier expedition work nor university study is presented as paid employment."),
    18:("Robert H Riplow","T-Sgt",CONFIRMED,TEMPORAL,("riplow",),
        RIPLOW_ID,"Find complete Army orders between initial service and the 1944 OSS detail; seek the last civilian employer before 1939."),
    19:("Mildred G Ripman","Caf-7",U,ARCHIVE,(),
        "Postwar family notices neither identify the index filing nor document a prewar job.",
        "Find originals showing previous employment, signed name and corroborating locality."),
}


def verify(db,file):
    actual = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert actual == [(PAGE,r,*v[:2],NOTES.get(r,""),"230/86/39/04") for r,v in ROWS.items()]
    assert db.execute("""SELECT count(distinct person_id) FROM source_records JOIN person_source_links USING(source_record_id)
                         WHERE box_number=?""",(BOX,)).fetchone()==(19,)
    cards = {a["row"]:a for a in compare(db,file,PAGE,PAGE,True,True)["rows"] if a["row"] in ROWS}
    assert set(cards)==set(ARMY)|set(NO_HIT)
    for r,a in cards.items():
        hits = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                 m["private_card_context"]["layout"]) for m in a["matches"]]
        assert (a["comparison_basis"],a["shared_identifier"],hits)==(
            NO_HIT.get(r,"exact_eight_digit"),False,[("name_agrees",*ARMY[r],"enlistment")] if r in ARMY else []),r


def roles(r):
    if r==RIOCH:
        return [
            result("strong","Strong Memorial Hospital and University of Rochester School of Medicine and Dentistry",
                   "Medical and surgical intern; assistant in surgery and surgical research",
                   "professional_affiliation","high",B,"Listed in the 1930–32 staff chronology",EARLY,
                   "The 1936 Rochester directory records Rioch’s clinical internships and surgical assistant and research roles.",
                   "The institutional directory groups hospital and medical-school roles. It does not specify the formal employer or compensation for each appointment.",
                   ("rochester",),("rochester-alumni",),start="1930",end="1932",location=("Rochester","New York","United States")),
            result("columbia","Columbia University","Departmental affiliation (job title not stated)",
                   "professional_affiliation","high",B,"Listed in the 1936 directory; term unverified",EARLY,
                   "The staff and alumni registers link Dr. Janet Rioch to a Columbia department abbreviated Dept. of Psyc.",
                   "The register does not expand the abbreviation or specify rank, pay, or dates of hire and departure.",
                   ("rochester","rochester-alumni"),location=("New York","New York","United States")),
            result("presby","Presbyterian Hospital","Acting director, pediatric psychiatric clinic","employment","high",B,
                   "Resignation reported in the 1944 annual report; Washington OSS staff documented in 1944",BOUNDED,
                   "Presbyterian Hospital reports that Rioch left its pediatric psychiatric clinic for federally sponsored research in Washington. The OSS assessment staff names her on the Washington team in 1944.",
                   "The combined independent records strongly bound the sequence without proving an effective date or using the hospital’s federal-research reference as an express OSS appointment.",
                   ("presby","assessment"),("white",),end="1944",location=("New York","New York","United States"),
                   immediate=True,last=True,field="named"),
        ]
    if r==RIPLEY:
        return [
            result("yale","Yale University","Undergraduate biology student","student","high",B,
                   "Bachelor’s degree awarded in 1936; earlier dates not established here",EARLY,
                   "Yale’s archives and the Smithsonian institutional biography report a Yale bachelor’s degree in 1936.",
                   "The Smithsonian oral-history finding aid swaps the undergraduate and doctoral institutions. Yale’s archive and independent biography support Yale for the bachelor’s degree. This is not his postwar faculty job.",
                   ("yale-archive","smithsonian","anb"),("oral-history",),end="1936",location=("New Haven","Connecticut","United States")),
            result("columbia","Columbia University","Graduate zoology study","student","high",B,
                   "After Yale graduation in 1936 and before the 1937 expedition; duration unverified",EARLY,
                   "The Smithsonian’s history and Henson’s biography place Ripley in zoology study at Columbia before his Pacific fieldwork.",
                   "No degree, assistantship, or employment is established by this enrollment history.",
                   ("smithsonian","anb"),location=("New York","New York","United States")),
            result("denison","Denison-Crockett South Pacific Expedition","Field ornithologist and specimen collector",
                   "professional_affiliation","high",B,"1937–38 expedition; independently documented in March 1938",EARLY,
                   "The Smithsonian archive identifies Ripley as an ornithological collector with the expedition. A museum specimen study independently dates one of his collections to March 1938.",
                   "This establishes fieldwork on the expedition, but neither modern specimen custody nor the collection record alone identifies a salary or contract.",
                   ("expedition","avian"),("anb",)),
        ]
    if r==RIPLOW:
        return [result("army","a tank destroyer unit","Army service in an unnamed tank destroyer unit",
                       "military_assignment",CONFIRMED,A,"Initial wartime Army assignment; dates and next posting unverified",
                       EARLY,"The CIA Museum identifies an unnamed tank destroyer unit as Riplow’s first Army assignment and separately dates his OSS detail to 1944.",
                       "The account does not give the unit designation, a transfer directly from that unit, or its end date. Do not infer a civilian employer.",
                       ("riplow",),location=(None,None,"United States"))]
    if r not in ARMY:
        return []
    raw,code = ARMY[r]
    date = historical_entry_date(raw)
    early = r!=15
    observations = [
        result("army","U.S. Army","Army intake (unit unknown)","military_assignment","high" if early else "medium",
               A,"Exact recorded date",EARLY if early else OPEN,
               f"The exact-field, same-name Army record dates intake to {date}.",
               "Intake names no unit assignment and does not date the first OSS posting.",
               ("army","tech"),start=date),
    ]
    if r==11:
        observations.append(result(None,None,"Machinists’ apprentices (Army civilian category)","unknown","medium",
                           A,"Historical occupation category on the intake record",EARLY,
                           f"The Army card records civilian category {code}, machinists’ apprentices.",
                           "The official table describes a category, not a named shop or proof of a specific apprenticeship term.",
                           ("army","code175")))
    return observations


def documents(old):
    idx,army,tech,codebook = official()
    docs = [dict(index_doc(idx,P,PAGE,1,BOX),locator="Printed p. 393, rows 1–19; Box 646; protected fields withheld"),
            dict(army,key=P+"army",locator="Box 646 filing comparison; protected fields withheld"),
            dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake layout"),
            dict(codebook,key=P+"code175",stable_url=codebook["stable_url"]+"#page=175",
                 locator="Physical image 175; apprentices and trades categories")]
    source_keys = {"presby":"presbyterian-rioch-b806","white":"wawhite-rioch-b806","ringland":"washpost-ringland-b806",
                   "smithsonian":"smithsonian-ripley-b806","riplow":"cia-riplow-b806"}
    old_sources = {d["key"]:d for d in old["sources"]}
    docs.extend(dict(old_sources[k],key=P+alias) for alias,k in source_keys.items())
    specs = (
        ("rochester","https://www.sas.rochester.edu/his/sites/campus-history/MC/1936FirstDecade.pdf#page=187",
         "The First Decade, 1926–1936: School of Medicine and Dentistry and Strong Memorial Hospital",None,
         "University of Rochester","1936","Printed p. 168, physical image 187, staff and fellows; Janet Rioch, 1930–32",B),
        ("rochester-alumni","https://www.sas.rochester.edu/his/sites/campus-history/MC/1936FirstDecade.pdf#page=198",
         "The First Decade, 1926–1936: School of Medicine and Dentistry and Strong Memorial Hospital",None,
         "University of Rochester","1936","Printed p. 179, physical image 198; 1930 alumni listing with Columbia affiliation",B),
        ("assessment","https://wellcomecollection.org/works/z9va5p3c",
         "Assessment of Men: Selection of Personnel for the Office of Strategic Services","OSS Assessment Staff",
         "Rinehart; Wellcome Collection digital copy","1948","Introduction, printed p. 5: Rioch named on Washington assessment staff in 1944",A),
        ("romeo","https://heyjoe.fbk.eu/index.php/artrsc/article/download/698/698#page=3",
         "Missioni O.S.S. nella zona di operazioni della Prealpi (1944–1945)","Carlo Romeo",
         "Archivio trentino di storia contemporanea; Fondazione Bruno Kessler digital copy","1993",
         "Vol. 42, no. 2, printed p. 47 (PDF image 3), documentary sources box; lists exact name and lieutenant grade",C),
        ("roster","https://ossog.info/italy/spokane-sewanee.html",
         "Spokane/Sewanee personnel roster (veteran-compiled account)","Caesar Civitella, from Arnold Lorbeer’s report",
         "OSS Operational Groups historical archive",None,"Personnel list, Sewanee; exact name and first lieutenant grade",C),
        ("ringwald-nps","https://www.nps.gov/wapa/learn/historyculture/guam-armed-forces-casualties.htm",
         "U.S. Armed Forces Casualties - Battle of Guam",None,"National Park Service",None,
         "Roster, Ringwald; different middle initial, rejected for this filing",A),
        ("ringwald-roll","https://www.acgsi.org/20thvet/ri.asp","20th Century Allen County Veterans Honor Roll",
         None,"Allen County Genealogical Society of Indiana",None,"Ralph E. Ringwald Sr.; stated 1945–47 service does not prove identity",C),
        ("rinker-radio","https://www.worldradiohistory.com/Archive-Radio/30s/Radio-1936-10.pdf#page=56",
         "Radio, October 1936: An A.C. Operated Remote Control Unit","Lyman E. Rinker",
         "Radio; World Radio History digital copy","1936-10","Printed pp. 56–57; byline only, no proven link to the indexed captain",C),
        ("patent","https://patents.google.com/patent/US2870640A/en","U.S. patent 2870640","Lyman E. Rinker and Harold G. Lee",
         "U.S. Patent Office; Google Patents facsimile","1959","First page; names inventors and postwar assignment only",A),
        ("baytown","https://texashistory.unt.edu/ark:/67531/metapth1582432/m1/180/",
         "Johnson’s January 1982 City Directory for Baytown, Texas Including Crosby and Highlands","Johnson Publishing Company",
         "Portal to Texas History, University of North Texas","1982-01",
         "Digital image 180, exact-name postwar directory entry; not evidence of earlier employment",C),
        ("yale-archive","https://ead-pdfs.library.yale.edu/4372.pdf#page=4","S. Dillon Ripley Papers, MS 1066",None,
         "Manuscripts and Archives, Yale University Library",None,"PDF image 4, biographical note: 1936 Yale degree",B),
        ("oral-history","https://sirismm.si.edu/EADpdfs/SIA.FARU9591.pdf#page=3","S. Dillon Ripley Oral History Interviews: finding aid",None,
         "Smithsonian Institution Archives",None,"Record Unit 9591; biographical note reverses universities relative to Yale and Smithsonian biography",B),
        ("anb","https://academic.oup.com/american-national-biography/reference/63042/reference-article-abstract/570543281",
         "Ripley, S. Dillon","Pamela M. Henson","American National Biography; Oxford University Press","2015-10",
         "Biographical extract; Yale graduation, Columbia study and field expeditions",C),
        ("expedition","https://siarchives.si.edu/collections/siris_sic_10680","S. Dillon Ripley in New Guinea",None,
         "Smithsonian Institution Archives","1938","ID 84-8121; RU 7008, accession 93-105, box 28, description of collector role",A),
        ("avian","https://www.avespress.com/uploads/downloads/178/file/AS_1_1_PDFA.pdf#page=18",
         "Avian Systematics 1(1): specimen examination","A. Elliott, N. J. Collar, M. D. Bruce and G. M. Kirwan",
         "Avian Systematics","2022-11-11","Printed p. 18, section 75.3.3; specimen ANSP 132327 and 22 March 1938 collection",C),
    )
    return docs+[source(P+k,*fields) for k,*fields in specs]


def organizations(db):
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("presby","8afc1b57-83b6-53a7-b1ec-cb5f2fc0901f"),("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
        ("columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"))]
    orgs.extend((
        dict(key=P+"strong",canonical_name="Strong Memorial Hospital and University of Rochester School of Medicine and Dentistry",
             historical_name="University of Rochester School of Medicine and Dentistry and Strong Memorial Hospital",
             organization_type="joint teaching hospital and medical school listing",sector="medicine_and_public_health",
             city="Rochester",state_or_region="New York",country="United States",
             normalization_notes="Combined institutional roster as found; not a claim that the medical school and hospital were a single employer."),
        dict(key=P+"denison",canonical_name="Denison-Crockett South Pacific Expedition",
             historical_name="Denison-Crockett South Pacific Expedition",organization_type="scientific expedition",
             sector="academia_and_research",active_dates="1937–1938",
             normalization_notes="An expedition affiliation; specimen repository is not inferred to have hired the collector."),
    ))
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    old = json.loads(PRIOR.read_text(encoding="utf-8"))
    cases = {}
    for r,(name,_,ident,status,refs,notes,action) in ROWS.items():
        checked = (*refs,"army") if r in ARMY or r in NO_HIT else refs
        cases[r]=(name,BOX,OLD.get(r,ARCHIVE),2 if r in (RIOCH,RIPLEY,RIPLOW) else 1,ident,status,None,
                  notes,"Box 646: "+action,checked,roles(r))
    bundle = assemble(db,started,completed,documents(old),organizations(db),cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,_,notes,_=ROWS[r]
        consulted=cases[r][8]
        a.update(query_text=f'Box 646 documentary review: "{name}"; '+("; ".join(consulted) if consulted else
                 "printed index and prior candidate assessment"),query_variant_type="box646_documentary_review",
                 rejection_reasons=notes,candidate_sources_rejected=int(r in {4,6,9,10,13,14,15,16,17,18,19}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    for r,i,aff_key,claim_key,kind in (
        (RIOCH,3,"janet-rioch-presbyterian-b806","immediate-janet-rioch-presbyterian-b806","immediate_pre_oss_affiliation"),
        (RIPLOW,1,"robert-riplow-army-b806","immediate-robert-riplow-army-b806","other_pre_oss_affiliation"),
    ):
        aff,=[a for a in bundle["affiliations"] if a["key"]==P+f"{r}-{i}"]
        claim,=[c for c in bundle["claims"] if c["affiliation_key"]==aff["key"]]
        aff["key"]=aff_key
        claim.update(key=claim_key,affiliation_key=aff_key,claim_type=kind)
        if r==RIOCH:
            aff["occupation"]="psychiatrist"
            bundle["claims"].append(dict(claim,key="last-civilian-janet-rioch-presbyterian-b806",
                claim_type="last_civilian_pre_service",
                claim_text="Presbyterian Hospital is Rioch’s latest documented civilian employer before her 1944 OSS assessment work.",
                evidence_paraphrase="The hospital’s annual report records the departure for federal research; the assessment staff lists her in Washington in 1944."))
    pid,=[a["person_id"] for a in bundle["research_attempts"] if a["key"]==P+"attempt-4"]
    bundle["claims"].append(dict(key=P+"rinaldi-identity",person_id=pid,claim_type="identity",
        claim_text="An OSS veteran roster and independently cited archival report identify the indexed Leonard L. Rinaldi as a first lieutenant serving with OSS in Italy.",
        evidence_paraphrase="The roster uses the exact name and grade; Romeo’s source list cites an OSS report with the same name and lieutenant grade.",
        identity_match_assessment=RINALDI_ID,match_notes=RINALDI_ID,
        temporal_assessment="The evidence corroborates OSS-era identity, not civilian work or the earlier posting.",
        source_quality=C,claim_confidence="high",publication_status="published",
        sources=[dict(source_key=P+k) for k in ("roster","romeo","index")]))
    for d in bundle["sources"]:
        d["access_date"]=DATE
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
