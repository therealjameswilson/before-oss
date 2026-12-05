"""Build a replayable review of Box 654 without changing its printed rows."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN

DATE, BOX, PAGE, P = "2026-12-05", 654, 397, "b1390-box654-"
OUT = ROOT / f"research/evidence-box654-closeout_batch-1390_{DATE}.json"
REVIEWER = "Before OSS: Box 654 documentary review"
U,H,F = "unresolved","high_confidence","confirmed"
DOC, IDENTITY, VERIFIED = "documented_prewar_employer_found","needs_identity_review","verified_employer_found"
RODITI, SELDEN, DAVID, RODRIGO, PIERRE, ALFONSO = 20,22,23,26,29,30

RODITI_MATCH = ("The rare indexed initialized name is also printed in a contemporary professional list and a signed "
                "1948 byline. UCLA's finding aid and the 2024 scholarly biography identify the same writer and "
                "government broadcaster. No Box 654 appointment, payroll record, or personnel transfer was read.")
DAVID_MATCH = ("The exact distinctive name, anthropology career and dated federal assignments agree across the "
               "NPS histories and the scholarly studies. A separate study identifies the same anthropologist as a "
               "former OSS employee. His P-4 is printed in the middle-initial column, not a given-name initial.")
RODRIGO_MATCH = ("The May 1943 Farm Credit publication identifies Lieutenant Colonel Joseph Rodrigo, formerly "
                 "of the Berkeley Federal Intermediate Credit Bank. Name, compatible rank and wartime context align "
                 "with the indexed colonel, who is independently identified in wartime OSS scholarship.")
PIERRE_LEAD = ("An OSS finding aid names Pierre Rodrigues, a newspaper reporter and former cabinet attaché, "
               "as a 1942 source of information. It does not give middle initial P., link Entry A1-224, or identify "
               "an OSS appointment. A source of information is not necessarily an employee.")

CARDS = {
    13:("290643","736","RODGERS GEORGE E","Chauffeurs and drivers, bus, taxi, truck and tractor"),
    28:("060141","770","RODRIGUES MANUEL","Firemen, other than process firemen"),
}
NO_HIT = {16,SELDEN,25,27,ALFONSO}
SHORT = {16,27,ALFONSO}
# Name, printed grade, prior status/attempts, reviewed identity/status, outcome and next action, source checks.
ROWS = {
    11:("Dorothy M Rodgers","Caf-2",ARCHIVE,2,U,ARCHIVE,"Same-name candidates do not tie this CAF-2 entry to a dated earlier workplace.","Verify signed full name and personnel appointment.",()),
    12:("Esther A Rodgers","P-2",ARCHIVE,2,U,ARCHIVE,"The initialized spelling and P-2 alone cannot resolve an employer or establish a professional specialty.","Find signed name and a dated pre-OSS work statement.",()),
    13:("George E Rodgers","Pfc",ARCHIVE,2,F,TEMPORAL,"Exact protected field matches the June 1943 Army entry and a combined chauffeur/driver category. It does not distinguish vehicle, employer or OSS entry date.","Find a dated employer and dated initial OSS orders.",()),
    14:("Gloria Rodgers","Caf-5",ARCHIVE,2,U,ARCHIVE,"Modern public figures and a common name without a dated appointment fail the identity check.","Find signed federal appointment and a dated earlier job.",()),
    15:("Helen P Rodgers","",ARCHIVE,2,U,ARCHIVE,"The unranked name has no additional identifier bridging an earlier occupation to this person.","Check signed file and independently dated locality or institution.",()),
    16:("James E Rodgers","Capt",ARCHIVE,2,U,ARCHIVE,"The comparison-only padded officer field did not match the Army enlistment corpus. Same-name officers do not establish the indexed captain's branch or predecessor.","Check signed commission and earliest duties in the appropriate branch.",()),
    17:("John B Rodgers Jr.","Capt",ARCHIVE,2,U,ARCHIVE,"A common initialized name and suffix do not prove which similarly named officer belongs to the filing.","Seek a signed commission and second identifying detail.",()),
    18:("Herbert R Rodiger","",ARCHIVE,2,U,ARCHIVE,"Exact-name checks did not produce a securely matching pre-OSS employment record. The similar surname cannot be silently corrected.","Find signed name and a person-linked pre-OSS work record.",()),
    19:("Charles A Rodit","",ARCHIVE,2,U,ARCHIVE,"Neither a similar surname nor the adjacent Roditi filing links this person to that writer's career.","Confirm whether a variant spelling occurs in signed records.",()),
    RODITI:("Edouard H Roditi","",ARCHIVE,2,H,DOC,RODITI_MATCH,"Confirm the payroll name for the reported 1941 start, the later OWI service dates, and any independent OSS appointment.",("roditi-ucla","roditi-1944","roditi-byline","roditi-biography","roditi-interview","owi-order")),
    21:("Joseph Rodman Jr.","",ARCHIVE,2,U,ARCHIVE,"The surname and suffix do not link him to Selden's positions. No attributable earlier employer was found.","Identify a signed full name and independent dated employer.",()),
    SELDEN:("Selden Rodman Jr.","M/Sgt","completed",2,F,"completed","The Library of Congress chronology corroborates the 1932–1943 Common Sense editorship and 1943–1945 OSS service. The negative Army bulk comparison does not displace the Yale archive or establish a different branch.","Seek the actual enlistment and transfer orders for the initial battalion and OSS.",("selden-loc","selden-yale")),
    DAVID:("David Rodnick","",ARCHIVE,2,H,TEMPORAL,DAVID_MATCH,"Find the exact BIA appointment, date of departure from NPS, and dated OSS assignment. Do not assume the St. Louis posting directly preceded OSS.",("rodnick-bia","rodnick-1938","rodnick-ccc","rodnick-nps","rodnick-oss")),
    24:("Elizabeth A Rodnick","P-1",ARCHIVE,2,U,ARCHIVE,"There are same-name notices but no dated match connecting one to the P-1 filing. David Rodnick's employer is not hers by association.","Find signed full name and prior-employment or appointment record.",()),
    25:("Hellmuth P Rodrian","Pfc",ARCHIVE,2,U,IDENTITY,"The exact Army bulk comparison is negative. Later service transcriptions and earlier prints have no person-level bridge tying a pre-OSS affiliation to the protected field.","Resolve the original duty and signed name and independently verify the candidate's dated employment.",()),
    RODRIGO:("Joseph Rodrigo","Col",VERIFIED,2,H,VERIFIED,RODRIGO_MATCH,"Check the exact bank separation, date and command of the Army tour assignment, and entry into OSS.",("rodrigo-farm","rodrigo-oss")),
    27:("George R Rodrigues","RM 3/c",ARCHIVE,2,U,ARCHIVE,"The naval radioman grade is separate from civilian work. A negative padded Army search does not identify or disprove naval service.","Check Navy muster rolls and dated service and civilian records.",()),
    28:("Manuel Rodrigues","Pfc",ARCHIVE,2,F,OCC,"The matching January 1941 Army entry predates OSS. The broad firemen category excludes process firemen but does not identify the workplace or actual duties.","Find a dated workplace and first Army or OSS posting.",()),
    PIERRE:("Pierre P Rodrigues","",ARCHIVE,2,"probable",IDENTITY,PIERRE_LEAD,"Compare the 1942 OSS subject file WN 18953 (1 of 2) with the signed personnel filing before publishing the newspaper or cabinet role.",("pierre-nara",)),
    ALFONSO:("Alfonso Rodriguez","1st Lt",VERIFIED,5,H,TEMPORAL,"Official OSS history establishes Army G-2 as the immediate prior assignment. Nothing in the reviewed evidence identifies a civilian employer; the prior verified-employer status overstated the kind of result. The padded Army bulk comparison was negative.","Identify a signed earlier civilian job, if any, and verify his G-2 posting chronology.",("alfonso-cia",)),
}


def verify(db, army_zip):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
                          FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert [r for r,*_ in printed]==list(range(11,31))
    for r,name,rank,note,location in printed:
        assert (name,rank,note,location)==(*ROWS[r][:2],"","230/86/39/05")
    assert db.execute("""SELECT middle_initial_raw,rank_raw,rank_normalized,visual_review_status
                         FROM source_records WHERE source_page=397 AND source_row_number=23""").fetchone()==(
                             "P-4",None,"P-4","reviewed_corrected")
    keys,records=plan(db,PAGE,PAGE,True)
    target={key:d for key,d in records.items() if d["row"] in ROWS}
    assert {d["row"] for d in target.values()}==set(CARDS)|NO_HIT
    for d in target.values():
        assert not d["shared_identifier"] and d["comparison_basis"]==(
            "seven_digit_zero_padded_lead" if d["row"] in SHORT else "exact_eight_digit")
    hits={}
    for c in _verified_scan(army_zip,keys,ARMY_BULK_SHA256)[0]:
        d=target.get((c.source_record_id,c.person_id))
        if d:
            assert c.alignment=="name_agrees" and c.card_layout==ENTRY and d["row"] not in hits
            hits[d["row"]]=(c.entry_date_code,c.occupation_code,c.army_name)
    assert hits=={r:card[:3] for r,card in CARDS.items()}


def roles(row):
    if row in CARDS:
        date,code,_,category=CARDS[row]
        confidence,basis=("high",EARLY) if row==28 else ("medium",OPEN)
        day=historical_entry_date(date)
        return [
            result("army","U.S. Army","Army entry (unit unknown)","military_assignment",confidence,A,
                   "Entry date on matched Army card",basis,f"The Army card records entry on {day}.",
                   "The card does not give the first posting, last pre-OSS assignment or transfer date.",("army","tech"),start=day),
            result(None,None,category+" (Army civilian category)","unknown",confidence,A,
                   "Civilian category recorded on entry card",basis,f"The checked card carries civilian category {code}: {category}.",
                   "This is a combined category, not a named employer, exact duty or employment date.",("army","codes")),
        ]
    if row == RODITI:
        return [
            result("chicago","University of Chicago","Student","student","high",B,"Late 1930s; degree year differs between accounts",EARLY,
                   "Roditi studied at the University of Chicago before a Berkeley fellowship and a teaching post.",
                   "This is attendance. Exact graduation year is not adopted because the published chronologies differ.",
                   ("roditi-ucla","roditi-biography"),("roditi-1944",)),
            result("berkeley","University of California, Berkeley","Graduate fellow","professional_affiliation","high",B,"Fellowship listed in 1939; precise appointment date unknown",EARLY,
                   "The UCLA finding aid and scholarly account identify a fellowship at Berkeley.",
                   "No Berkeley employment contract or earned Berkeley degree is established.",
                   ("roditi-ucla","roditi-biography")),
            result("kc","University of Kansas City","Instructor (department not verified)","employment","high",B,
                   "Teaching documented in 1940; exact employment boundaries unknown",EARLY,
                   "UCLA's finding aid and scholarly research record Roditi teaching at the University of Kansas City in 1940.",
                   "This is a named earlier employer, not the immediate OSS predecessor or a demonstrated last civilian employer.",
                   ("roditi-ucla","roditi-biography"),("roditi-1944","kc-history"),
                   location=("Kansas City","Missouri","United States"),field="named"),
            result("owi","Office of War Information","French shortwave broadcasting staff","government_assignment","medium",B,
                   "Wartime broadcasting; exact entry and relationship to OSS not established",OPEN,
                   "The UCLA guide and BOMB interview introduction document wartime OWI broadcasting in French.",
                   "The guide places the initial federal work in 1941 under the OWI label. OWI was created on 13 June 1942. "
                   "Do not assign a predecessor agency, an exact date, or a transfer to OSS.",
                   ("roditi-ucla","roditi-interview"),("owi-order","roditi-biography"),location=("New York","New York","United States")),
        ]
    if row==DAVID:
        return [
            result("bia","Applied Anthropology Unit of the Bureau of Indian Affairs","Applied anthropologist","government_assignment","high",C,
                   "Assignment documented in the 1930s; appointment and separation dates unknown",EARLY,
                   "Mindy J. Morgan's archival study identifies David Rodnick as an employee of the Bureau of Indian Affairs' Applied Anthropology Unit.",
                   "The Fort Belknap study corroborates his anthropology work. The Montana Writers' Project commissioned another person's later study.",
                   ("rodnick-bia",),("rodnick-1938","rodnick-oss")),
            result("ccc","CCC SP-19","Senior foreman and historian","government_assignment","high",B,
                   "Arrival dated 28 August 1941 in the NPS history; precise departure not stated",EARLY,
                   "The NPS administrative history places Rodnick at Popes Creek on 28 August 1941 as CCC SP-19 senior foreman and historian.",
                   "This assignment precedes the St. Louis curatorial work described in 1942. It is not the immediate OSS predecessor.",
                   ("rodnick-ccc",),("rodnick-nps",),start="1941-08-28",location=("Popes Creek","Virginia","United States")),
        ]
    if row==RODRIGO:
        return [result("army","U.S. Army","Lieutenant colonel; tour aide","military_assignment","medium",A,
                       "Military tour role documented by May 1943",OPEN,
                       "The May 1943 Farm Credit employee periodical reports Lieutenant Colonel Joseph Rodrigo was aide to General Juan Beigbeder during a U.S. visit.",
                       "The periodical does not name his parent unit, start date, or OSS transfer. The general was the visitor, not Rodrigo's employer.",
                       ("rodrigo-farm",),("rodrigo-oss",),location=("Kansas City","Missouri","United States"))]
    return []


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,11,BOX),locator="Printed p. 397, rows 11–30; Box 654; protected fields withheld"),
          dict(army,key=P+"army",locator="Exact and padded comparison checks; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 45–46; Army intake field definitions"),
          dict(code,key=P+"codes",stable_url=code["stable_url"]+"#page=174",
               locator="Physical image 174, printed XVII; codes 7-36 and 7-70")]
    specs=[
        ("roditi-ucla","https://oac.cdlib.org/findaid/ark:/13030/ft5j49n8ft/","Finding aid: Edouard Roditi papers, 1910–1992",None,"UCLA Library Special Collections / Online Archive of California",None,"Biographical chronology: study, fellowship, 1940 teaching and reported 1941 federal work",B),
        ("roditi-1944","https://cdn.ymaws.com/aesthetics-online.org/resource/resmgr/Historic/1944_Proceedings_1st_Pt_2.pdf#page=19","American Society for Aesthetics proceedings: membership list","American Society for Aesthetics","American Society for Aesthetics","1944","Physical image 19; membership entry including middle initial H.; unrelated street data not reproduced",C),
        ("roditi-byline","https://kenyonreview.org/piece/october-1948-wilde-goodman-and-roditi/","Wilde, Goodman, and Roditi","Edouard H. Roditi and Paul Goodman","The Kenyon Review","1948","Volume X number 4; contemporary signed byline with H.",C),
        ("roditi-biography","https://www.degruyterbrill.com/document/doi/10.1515/9780228023364-013/html","Introduction to Worldwise: Édouard Roditi’s Twentieth Century","Robert Schwartzwald and Sherry Simon, editors","McGill-Queen's University Press","2024","DOI 10.1515/9780228023364-013; university chronology, 1940 teaching and later OWI",C),
        ("roditi-interview","https://bombmagazine.org/articles/1983/11/01/edouard-roditi/","Édouard Roditi","Bradford Morrow, interviewer","BOMB Magazine","1983-11-01","Biographical introduction on wartime French shortwave broadcasts; no OSS date",C),
        ("owi-order","https://www.govinfo.gov/content/pkg/FR-1942-06-16/pdf/FR-1942-06-16.pdf#page=3","Executive Order 9182: Establishing the Office of War Information","Franklin D. Roosevelt","Federal Register","1942-06-16","Physical image 3, printed 4469; signed 13 June 1942; agency creation, not Roditi's appointment",A),
        ("kc-history","https://conservatory.umkc.edu/about-us/conservatory-history.php","Conservatory history",None,"University of Missouri–Kansas City",None,"Early University of Kansas City as private institution; 1963 name and governance change",B),
        ("rodnick-bia","https://www.academia.edu/6308052/This_Piece_of_Authentic_Work_Many_a_Novice_Has_Failed_to_Get_Critiquing_Anthropological_Knowledge_in_the_Montana_Writers_Project","Critiquing Anthropological Knowledge in the Montana Writers’ Project","Mindy J. Morgan","Histories of Anthropology Annual","2008","Printed p. 84; 10.1353/haa.0.0040; BIA Applied Anthropology Unit and separate Federal Writers’ Project",C),
        ("rodnick-1938","https://ehrafworldcultures.yale.edu/cultures/nf04/documents/025","The Fort Belknap Assiniboine of Montana","David Rodnick","Human Relations Area Files at Yale University","1938","Bibliographic record; author, 1935 research and association with the Bureau of Indian Affairs",B),
        ("rodnick-ccc","https://npshistory.com/publications/gewa/adhi.pdf#page=52","George Washington Birthplace National Monument: Administrative History, 1930–2000","Seth C. Bruggeman","National Park Service; NPS History mirror","2006","Printed pp. 50–51, section The Rodnick Report, note 55; CCC SP-19 assignment and 1941 dates",B),
        ("rodnick-nps","https://www.nps.gov/parkhistory/online_books/curatorship/pdf/3.pdf#page=32","Museum Curatorship in the National Park Service: The Museum Division","Ralph H. Lewis","National Park Service",None,"Printed p. 98; Branch of Historic Sites and temporary St. Louis curatorship in early 1942",B),
        ("rodnick-oss","https://www.degruyterbrill.com/document/doi/10.1515/9783111010991-003/pdf?licenseType=open-access#page=1","Artur Axmann (1913–1996): Die Aktivitäten des letzten Reichsjugendführers nach 1945","Kurt Schilde","De Gruyter","2023","Printed p. 35, note 2; identifies David Rodnick as former OSS employee; DOI 10.1515/9783111010991-003",C),
        ("selden-loc","https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2021/ms021016.pdf#page=3","Selden Rodman Correspondence: finding aid","Manuscript Division staff","Library of Congress","2022","Printed p. 3, biographical note; Common Sense 1932–43, OSS 1943–45",B),
        ("selden-yale","https://hdl.handle.net/10079/fa/mssa.ms.0871","Guide to the Selden Rodman Papers",None,"Yale University Library",None,"Biographical and historical note, PDF p. 4; wartime Army and OSS service",B),
        ("rodrigo-farm","https://upload.wikimedia.org/wikipedia/commons/0/08/The_Farm_credit_club_grapevine_%28IA_CAT11083488018%29.pdf#page=6","The Farm Credit Club Grapevine, Vol. 2 No. 18","Farm Credit Club","Farm Credit Administration; USDA digitized copy","1943-05-05","Printed p. 6, note on Lt. Col. Rodrigo, formerly of the FICB and military tour aide",A),
        ("rodrigo-oss","https://znaci.org/00001/294.pdf#page=208","The Secrets War: The Office of Strategic Services in World War II","George C. Chalou, editor","National Archives and Records Administration; facsimile on Znaci","1992","Printed p. 200; Joseph Rodrigo identified in wartime OSS, not date of first assignment",B),
        ("pierre-nara","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=211","Records of the Office of Strategic Services, Entry 210","National Archives","National Archives",None,"Box 503; WN 18953 (1 of 2); 1942 file for Pierre Rodrigues, source contact not appointment",A),
        ("alfonso-cia","https://www.cia.gov/stories/story/the-glorious-amateurs-of-oss/","The Glorious Amateurs of OSS","Central Intelligence Agency","Central Intelligence Agency","2021-12-03","Founding Member of CIA: Alfonso Rodriguez; Army G-2 and recruitment, no earlier civilian employer",B),
    ]
    docs.extend(source(P+k,*fields) for k,*fields in specs)
    return docs


def revise(db,bundle):
    b814=ROOT/"research/evidence-page397-rodefeld-rodnick-review_batch-814_2026-10-15.json"
    b815=ROOT/"research/evidence-page397-rodnick-rogers-review_batch-815_2026-10-15.json"
    for file,key,role_fields,match,note,refs in [
        (b814,"selden-rodman-common-sense-b814",{},
         "The Yale and Library of Congress finding aids corroborate the exact name, Common Sense editorship and later wartime OSS service.",
         "The archival biographies identify Selden Rodman as a co-founder and editor of Common Sense from 1932 to 1943, before Army service. They do not establish a daily cutoff.",
         (("selden-yale","supports"),("selden-loc","supports"))),
        (b814,"david-rodnick-nps-b814",dict(end_date=None,
            date_precision="Additional curatorial work reported in early 1942; assignment boundaries not established"),
         DAVID_MATCH,"The NPS history places Rodnick in the Branch of Historic Sites and reports his St. Louis curatorial assignment in early 1942. It does not specify his appointment or departure date.",
         (("rodnick-nps","supports"),("rodnick-ccc","context_only"),("rodnick-oss","context_only"))),
        (b815,"joseph-rodrigo-ficb-b815",dict(end_date=None,
            date_precision="Former bank staff by 5 May 1943; last work date not documented"),
         RODRIGO_MATCH,"The May 1943 staff periodical records the Berkeley bank as Rodrigo's last identified civilian employer before his documented military role. It does not date his bank separation or specify his job title.",
         (("rodrigo-farm","supports"),("rodrigo-oss","context_only"))),
    ]:
        prior=json.loads(file.read_text(encoding="utf-8"))
        aff=next(a for a in prior["affiliations"] if a["key"]==key)
        claim=next(c for c in prior["claims"] if c.get("affiliation_key")==key)
        oid,=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=? AND person_id=?",
                        (_stable_id("affiliation",key),aff["person_id"])).fetchone()
        bundle["organizations"].append(existing_org(db,aff["organization_key"],oid))
        bundle["affiliations"].append(dict(aff,**role_fields,research_notes=note))
        bundle["claims"].append(dict(claim,claim_text=note,evidence_paraphrase=note,temporal_assessment=note,
            identity_match_assessment=match,match_notes=match,
            sources=[dict(source_key=P+k,support_type=t) for k,t in refs]))


def build(db,army_zip,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,army_zip)
    orgs=[existing_org(db,P+k,id_) for k,id_ in (
        ("army",ARMY_ID),("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        ("berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),("owi","b685a211-98e3-5936-bd79-4f9b9438bff0"),
    )]
    for key,name,kind,sector,city,region,note in (
        ("kc","University of Kansas City","private university","academia_and_research","Kansas City","Missouri",
         "Historical private institution as named in 1940. It joined the University of Missouri System and was renamed in 1963."),
        ("bia","Bureau of Indian Affairs, Applied Anthropology Unit","federal research unit","federal_government",None,None,
         "Separate unit of the Bureau of Indian Affairs, not the Federal Writers’ Project or the National Park Service."),
        ("ccc","Civilian Conservation Corps, Camp SP-19","federal camp","federal_government","Popes Creek","Virginia",
         "Civilian Conservation Corps assignment at George Washington Birthplace National Monument, not an Army unit."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country="United States",normalization_notes=note))
    cases={}
    for row,(name,_,before,count,identity,status,match,action,refs) in ROWS.items():
        variants=None
        if row==RODITI:
            old,=db.execute("""SELECT p.name_variants_json FROM person_entities p JOIN person_source_links USING(person_id)
                               JOIN source_records USING(source_record_id) WHERE source_page=? AND source_row_number=?""",(PAGE,row)).fetchone()
            variants=sorted(set(json.loads(old))|{"Édouard Roditi","Édouard H. Roditi"})
        checked=(*refs,"army") if row in CARDS or row in NO_HIT else refs
        cases[row]=(name,BOX,before,count,identity,status,variants,match,f"Box 654: {action}",checked,roles(row))
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for doc in b["sources"]:
        doc["access_date"]=DATE
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"{ROWS[row][0]}: Box 654 index, "+("; ".join(cases[row][9]) or "existing leads and exact-name documentary searches"),
                 query_variant_type="box654_documentary_review",rejection_reasons=ROWS[row][6],
                 candidate_sources_rejected=int(row in {11,14,16,17,19,21,24,25,27,PIERRE}))
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revise(db,b)
    pierre_id=next(a["person_id"] for a in b["research_attempts"] if a["key"]==P+"attempt-29")
    b["claims"].append(dict(key=P+"pierre-identity-lead",person_id=pierre_id,claim_type="identity",
        claim_text=PIERRE_LEAD,evidence_paraphrase=PIERRE_LEAD,identity_match_assessment=PIERRE_LEAD,
        temporal_assessment="1942 contact; employment sequence relative to OSS not established.",
        match_notes=ROWS[PIERRE][7],claim_confidence="low",publication_status="withheld_low_confidence",
        source_quality=A,sources=[dict(source_key=P+"pierre-nara"),dict(source_key=P+"index",support_type="context_only")]))
    return b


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
