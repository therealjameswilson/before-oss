"""Box 647: corroborate wartime identities and distinguish earlier work from postwar leads."""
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

DATE, BOX, PAGE = "2026-12-05",647,393
P = "b1383-box647-"
OUT = ROOT / f"research/evidence-box647-closeout_batch-1383_{DATE}.json"
PRIOR = ROOT / "research/evidence-page393-rise-riveglia-review_batch-807_2026-10-15.json"
REVIEWER = "Before OSS: Box 647 documentary review"
H,U,PROBABLE,CONFIRMED = "high_confidence","unresolved","probable","confirmed"
DONE,IDENTITY,OCC = "completed","needs_identity_review","occupation_only_found"
EARLY,OPEN,EXPLICIT = "documented_prewar","temporal_relation_uncertain","explicit_immediate"
OVE,ELIZ,JACK,HERSCHEL,OSKAR,DOLAN,HAIDEN = 24,29,30,31,32,35,37
NOTES = {21:"Record",22:"photogra",24:"British A",26:"British A",32:"extract fr",35:"photogra",36:"Record"}
OLD = {JACK:DONE,HERSCHEL:IDENTITY,OSKAR:OCC,HAIDEN:DONE}
NO_HIT = {20:"exact_eight_digit",21:"exact_eight_digit",35:"seven_digit_zero_padded_lead",37:"seven_digit_zero_padded_lead"}
CARDS = {HERSCHEL:("name_conflict","270542","760"),OSKAR:("name_agrees","161143","748")}
RISE_ID = ("The original index gives Ove A. Rise and the clipped British A note. An OSS award list identifies "
           "Ove A. B. Rise as a Danish civilian and independently records British Army contact. The rare name and "
           "British context support a high-confidence match; the index notation is not expanded into a commission, "
           "formal employment, or an earlier military posting.")
RISLER_ID = ("The OSS civilian citation names Miss Elizabeth Risler. Mota Zurdo independently identifies Elisabeth "
             "Risler as OSS office secretary in Madrid and cites a report attributed to her. The rare name, compatible "
             "civilian listing and exact organizational link support identity. The French namesake in Vichy "
             "is not attributed to this profile; the Madrid sources do not establish an earlier job.")
DOLAN_ID = ("The U.S. Army Special Operations history names OSS Captain Dolan S. Ritchie, and the Moorefield "
            "Examiner’s historical column independently matches the full name, grade, Ceylon and 1944. "
            "The shortened-field Army comparison found no match. The index's photograph fragment is not a job description.")
OSKAR_ID = ("The exact-name and nonshared protected field agree in the Army bulk card; the 1947 Rhinebeck notice "
            "adds his Army service and NYU graduation. It does not date his degree relative to intake or the first "
            "OSS assignment. Its named bank job is documented in 1947, not before OSS.")
HAIDEN_ID = ("The rare name matches the 1943 Dartmouth War Directory, the 1944 Dartmouth caption and the "
             "institutional memorial naming OSS service. A retrospective obituary places graduation before OSS; "
             "neither it nor the class label proves a 1944 graduation day or a direct transition with no intervening Army posting.")
JACK_ID = ("The Navy citation’s exact name, grade and protected identifier and the Marine Corps historical "
           "article establish the same person. Two later accounts support his Marine instructor role before OSS "
           "recruitment; no exact transfer orders or previous civilian employer are known.")

ROWS = {
    20:("Harold B Ripp","Pfc",U,ARCHIVE,("ripp1953",),
        "The exact-field Army comparison returned no entry. An exact name in a 1953 civic letter is too late and has no military bridge.",
        "Find original signed name, service orders and a dated civilian work statement."),
    21:("Malcolm G Rippeteau","Cpl",U,ARCHIVE,("rippeteau-obit",),
        "The exact-field Army comparison returned no card, and the obituary lacks an OSS role or earlier employer. A different Rippeteau’s architectural study does not belong to this filing.",
        "Read the indexed Record item; verify signed name and contemporary school or work history."),
    22:("Tena L Rips","Caf-5",PROBABLE,ARCHIVE,("rips-reagan","rips-history",),
        "Later institutional records give the distinctive full name Tena Lowe Rips, but do not supply an OSS appointment or earlier employer. The clipped photogra note does not prove an occupation.",
        "Find the signed civilian application and read the complete photo notation."),
    24:("Ove A Rise","",H,ARCHIVE,("rise-award",),
        RISE_ID,"Locate Danish civilian career papers and British or OSS appointment correspondence. Preserve the two given-initial forms."),
    23:("Walter F Risdon","Sgt",U,ARCHIVE,("risdon-naacp",),
        "A same-name entry in a later NAACP finding aid does not give earlier work, a direct OSS link, or a corroborating military field.",
        "Obtain signed identity, original branch and dated earlier employment."),
    25:("Stanley E Rise","",U,ARCHIVE,(),
        "The adjacent Rise name is not identity evidence. The unranked index filing does not substantiate any previous status.",
        "Check the original jacket for signed full name and a dated prior appointment."),
    26:("John C Risher","Maj",U,ARCHIVE,("risher-va","risher-unit",),
        "A Virginia Army major and a same-name officer in a unit yearbook are relevant candidates, but the original protected identifier and British context have not been independently tied to either. No occupation is copied from the yearbook’s adjacent columns.",
        "Match the original appointment and complete British A note before selecting a candidate or branch."),
    27:("Edith F Rising","Caf-5",U,ARCHIVE,(),
        "The civilian grade and Rising surname do not distinguish previous work. This filing remains separate from Sarah L. Rising.",
        "Seek a signed work statement and an independently dated appointment."),
    28:("Sarah L Rising","Caf-5",U,ARCHIVE,(),
        "The shared civilian grade and adjacent surname do not establish a shared identity or employer.",
        "Verify full name and earlier employment using the original jacket and a second source."),
    29:("Elizabeth Risler","",H,ARCHIVE,("risler-award","risler-madrid","risler-vichy",),
        RISLER_ID,"Request RG 226, Entry 210, Box 296, WN12412 and the Box 647 personnel file; seek signed work history before Madrid."),
    30:("Jack R Risler","Sgt",CONFIRMED,DONE,("jack-citation","jack-history","jack-hnet","jack-veterans"),
        JACK_ID,"Find the dated New River posting and first OSS orders; determine civilian employer before Marine Corps entry."),
    31:("Herschel G Rismiller","T/Sgt","ambiguous",IDENTITY,(),
        "A nonshared protected field ties the review to an Army card with matching first and last names but middle initial C, rather than printed G. The exact field strengthens the lead without resolving the middle-name disagreement. No occupation is transferred.",
        "Compare the signed jacket with original enlistment evidence and determine whether the written initial is G or C."),
    32:("Oskar Rismondo","Sgt",H,TEMPORAL,("rismondo-news",),
        OSKAR_ID,"Find a dated NYU registrar entry and signed work history or shipping papers. Do not backdate Bankers Trust."),
    34:("Alexander Ritchie","",U,ARCHIVE,(),
        "Common-name namesakes and other Ritchie filings do not establish branch or a prior employer.",
        "Verify original geographic, branch and full-name clues and at least one dated appointment."),
    35:("Dolan S Ritchie","Capt",H,ARCHIVE,("dolan-army","dolan-paper"),
        DOLAN_ID,"Find his commission and pre-OSS work in the original papers; use the newspaper’s contemporary lineage as a location lead only."),
    36:("Doris N Ritchie","Caf-4",U,ARCHIVE,(),
        "The civilian grade and Record notation do not name a previous workplace, and adjacent Ritchie names do not supply an identity bridge.",
        "Inspect the complete Record item and dated personnel forms."),
    37:("Haiden Ritchie","2nd Lt",H,TEMPORAL,("haiden-sf","haiden-egypt","haiden-directory","haiden-memorial"),
        HAIDEN_ID,"Request wartime and Dartmouth registrar records for degree date, Army entry and first OSS orders; do not backdate the advertising career."),
}
VARIANTS = {OVE:["Rise, Ove A","Ove A. B. Rise"],ELIZ:["Risler, Elizabeth","Elisabeth Risler"]}


def verify(db,file):
    actual=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 2""",(BOX,)).fetchall()
    assert actual==[(PAGE,r,*ROWS[r][:2],NOTES.get(r,""),"230/86/39/04") for r in sorted(ROWS)]
    assert db.execute("""SELECT box_number,display_name FROM source_records
                         WHERE source_page=393 AND source_row_number=33""").fetchone()==(648,"Pauline D Ritchey")
    assert db.execute("""SELECT count(distinct person_id) FROM source_records JOIN person_source_links
                         USING(source_record_id) WHERE box_number=?""",(BOX,)).fetchone()==(17,)
    cards={a["row"]:a for a in compare(db,file,PAGE,PAGE,True,True)["rows"] if a["row"] in ROWS}
    assert set(cards)==set(CARDS)|set(NO_HIT)
    for r,a in cards.items():
        hits=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],
               x["private_card_context"]["layout"]) for x in a["matches"]]
        assert (a["comparison_basis"],a["shared_identifier"],hits)==(
            NO_HIT.get(r,"exact_eight_digit"),False,[(*CARDS[r],"enlistment")] if r in CARDS else []),r


def roles(r):
    if r==JACK:
        return [result("marines","Marine Corps","Parachute instructor at New River","military_assignment","medium",C,
                       "Reported before OSS recruitment in 1943; exact transfer day unverified",EXPLICIT,
                       "The veteran association biography and the historical account place Risler in a Marine instructor role before OSS recruitment.",
                       "The historical account locates the role at New River. Neither source gives an effective transfer or initial enlistment day.",
                       ("jack-veterans","jack-hnet"),("jack-citation","jack-history"),immediate=True,
                       location=(None,"North Carolina","United States"))]
    if r==OSKAR:
        date=historical_entry_date(CARDS[r][1])
        return [
            result("army","U.S. Army","Army intake (unit unknown)","military_assignment","medium",A,
                   "Exact recorded intake date",OPEN,
                   f"The exact-field, same-name Army record dates intake to {date}.",
                   "Neither the intake record nor the contemporary notice identifies the first posting or dates the OSS transfer.",
                   ("army","tech"),("rismondo-news",),start=date),
            result(None,None,"Deckhands and sailors, except U.S. Navy (Army civilian category)","unknown","medium",A,
                   "Historical civilian category on the November 1943 Army card",OPEN,
                   "The Army card records civilian category 748, which the official manual describes as deckhands and sailors outside the U.S. Navy.",
                   "The category establishes neither ship, employer, branch of wartime service, nor dates of a specific engagement.",
                   ("army","code176")),
            result("nyu","New York University","University student and reported graduate","student","medium",C,
                   "Graduation reported in 1947; attendance and award dates unknown",OPEN,
                   "The July 1947 notice describes both NYU graduation and wartime Army service.",
                   "The order of mentions does not date attendance or say that the degree preceded service. Its named employer is explicitly a 1947 observation.",
                   ("rismondo-news",),("army",),location=("New York","New York","United States")),
        ]
    if r==HAIDEN:
        return [
            result("dartmouth","Dartmouth College","Student; campus art editor and theater publicity manager","student","high",B,
                   "Identified with class of 1944; effective graduation date and next assignment unverified",EARLY,
                   "Dartmouth’s memorial names student work on Jack-O-Lantern and with the Dartmouth Players. The San Francisco obituary reports college graduation before OSS.",
                   "The contemporary War Directory already lists him in the Army in August 1943. The 1944 class label is not a graduation date and the available evidence does not establish an immediate transition from college to OSS.",
                   ("haiden-memorial","haiden-sf"),("haiden-egypt","haiden-directory"),
                   location=("Hanover","New Hampshire","United States")),
            result("army","Army of the United States","Wartime Army listing (unit unknown)","military_assignment","medium",B,
                   "Listed as AUS by August 1943; entry date and OSS sequence unverified",OPEN,
                   "Dartmouth’s August 1943 War Directory lists Haiden Ritchie as AUS.",
                   "This documents the Army listing by the issue date, not whether he was already assigned to OSS or the identity of an intervening unit.",
                   ("haiden-directory",),("haiden-memorial","haiden-egypt")),
        ]
    return []


def documents(old):
    idx,army,tech,codebook=official()
    docs=[dict(index_doc(idx,P,PAGE,20,BOX),locator="Printed p. 393, rows 20–37 except row 33; Box 647"),
          dict(army,key=P+"army",locator="Box 647 filing comparison; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake layout"),
          dict(codebook,key=P+"code176",stable_url=codebook["stable_url"]+"#page=176",
               locator="Physical image 176; historical civilian category 7-48")]
    source_keys={"jack-citation":"usmc-silver-star-risler-b807","jack-history":"usmc-fortitudine-risler-b807",
                 "jack-hnet":"historynet-risler-b807","rismondo-news":"hrvh-rismondo-b807","haiden-sf":"sfchronicle-ritchie-b807",
                 "haiden-egypt":"dartmouth-ritchie-b807"}
    by_key={d["key"]:d for d in old["sources"]}
    docs.extend(dict(by_key[k],key=P+alias) for alias,k in source_keys.items())
    specs=(
        ("ripp1953","https://thedocs.worldbank.org/en/doc/796181404402286187-0560011958/original/WorldBankGroupArchivesFolder1769189.pdf#page=121",
         "President Eugene R. Black Papers: Congratulations Correspondence, Volume 6",None,"World Bank Group Archives",
         "1953-09-08","Folder 1769189, image 121, exact-name civic role in later correspondence; not an identity or work bridge",A),
        ("rippeteau-obit","https://www.legacy.com/us/obituaries/chicagotribune/name/malcolm-rippeteau-obituary?id=2310499",
         "Malcolm G. Rippeteau obituary",None,"Chicago Tribune","2002-01-03","Name and later locality only; no prior work described",C),
        ("rips-reagan","https://www.reaganlibrary.gov/sites/default/files/2025-09/40-219-6927380-036-017-2025.pdf#page=26",
         "Reagan Presidential Library correspondence file",None,"Ronald Reagan Presidential Library",None,
         "Image 26, later full-name spelling; unrelated personal details not used",A),
        ("rips-history","https://supremecourthistory.org/wp-content/uploads/2022/03/SCHS-Quarterly-1994-02.pdf#page=8",
         "Supreme Court Historical Society Quarterly: Membership Update",None,"Supreme Court Historical Society","1994",
         "Image 8, membership listing and full spelling only; no employment or wartime detail",B),
        ("risdon-naacp","https://pq-static-content.proquest.com/collateral/media2/documents/9682.pdf#page=76",
         "Papers of the NAACP, Part 28, Series A: guide",None,"University Publications of America / ProQuest",None,
         "Image 76, name index; not inspected correspondence or a prewar chronology",B),
        ("rise-award","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=113",
         "Office of Strategic Services commendations: SO Branch list","Office of Strategic Services",
         "National Archives and Records Administration",None,"104-10165-10120, image 113; Ove A. B. Rise, Danish civilian, British contact",A),
        ("risher-va","https://www.interment.net/united-states/virginia/veterans-burials/records.php?page=1670&sort=za",
         "Veterans Buried in Virginia: burial data",None,"Interment.net (Department of Veterans Affairs data transcription)",None,
         "Page 1670, John C. Risher, Army major; candidate only, no verified bridge to indexed filing",C),
        ("risher-unit","https://files.core.ac.uk/download/pdf/234781152.pdf#page=22",
         "Army unit yearbook, wartime officer portraits",None,"Bangor Public Library digital copy via CORE",None,
         "Image 22, name on officer portrait; neighboring biographical columns are not assumed to apply",C),
        ("risler-award","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=84",
         "Office of Strategic Services citations: civilian list","Office of Strategic Services",
         "National Archives and Records Administration",None,"104-10165-10120, image 84, numbered p. 6; Miss Elizabeth Risler",A),
        ("risler-madrid","https://www.revistaaportes.com/index.php/aportes/article/download/905/485/2509#page=13",
         "El Servicio Vasco de Información y la Office of Strategic Services en la frontera hispanofrancesa","David Mota Zurdo",
         "Aportes, no. 118","2025","PDF image 13, note 26; names Madrid secretary, cites RG 226, Entry 210, Box 296, WN12412, 14 June 1945",C),
        ("risler-vichy","https://yadvashem-france.org/justes_de_france/11878a/",
         "Recognition dossier 11878A: Élisabeth François-Risler",None,"Comité français pour Yad Vashem",None,
         "Biography and Vichy context; no bridge to the Madrid OSS staff member",B),
        ("jack-veterans","https://www.axpow.org/bios/rislertemp.htm","Jack R. Risler: service biography",None,
         "American Ex-Prisoners of War",None,"Early service paragraph; Marine instructor before OSS recruitment, not official transfer orders",C),
        ("dolan-army","https://arsof-history.org/articles/pdf/v5n1_operation_boston.pdf#page=3",
         "Operation BOSTON: An OSS Combined Operation in the Indian Ocean","Troy J. Sacquety",
         "U.S. Army Special Operations Command History Office",None,"Veritas 5(1), image 3, caption names Captain Dolan S. Ritchie",A),
        ("dolan-paper","https://moorefieldexaminer.s3.amazonaws.com/ME_12_18_19.pdf#page=2",
         "Moorefield Examiner: historical notices",None,"Moorefield Examiner","2019-12-18",
         "Printed p. 2, December 1944 retrospective item; exact name, captain grade, Ceylon",C),
        ("haiden-directory","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
         "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-08","Ritchie, Haiden: AUS listing",B),
        ("haiden-memorial","https://archive.dartmouthalumnimagazine.com/article/1998/9/1/deaths",
         "Deaths: Haiden Ritchie",None,"Dartmouth Alumni Magazine","1998-09","Ritchie’s college activities and wartime OSS affiliation",B),
    )
    return docs+[source(P+k,*fields) for k,*fields in specs]


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("nyu","54f70fa3-cf82-5149-84fb-72372b2e348a"),
        ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb"),("marines","48217a0d-8af9-5502-b0ed-f24d49f634f9"))]
    cases={}
    for r in sorted(ROWS):
        name,_,identity,status,refs,notes,action=ROWS[r]
        checked=(*refs,"army") if r in CARDS or r in NO_HIT else refs
        cases[r]=(name,BOX,OLD.get(r,ARCHIVE),1 if r<24 else 3,identity,status,VARIANTS.get(r),notes,
                  "Box 647: "+action,checked,roles(r))
    bundle=assemble(db,started,completed,documents(old),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    ids={}
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        ids[r]=a["person_id"]
        name,_,_,_,_,notes,_=ROWS[r]
        checked=cases[r][8]
        a.update(query_text=f'Box 647 documentary review: "{name}"; '+("; ".join(checked) if checked else
                 "printed index and prior candidate assessment"),query_variant_type="box647_documentary_review",
                 rejection_reasons=notes,candidate_sources_rejected=int(r in {20,21,22,23,26,29,31,32,35,37}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    for r,i,aff_key,claim_key,kind in (
        (JACK,1,"jack-risler-usmc-b807","immediate-jack-risler-usmc-b807","immediate_pre_oss_affiliation"),
        (OSKAR,3,"oskar-rismondo-nyu-b807","prewar-oskar-rismondo-nyu-b807","other_pre_oss_affiliation"),
        (HAIDEN,1,"haiden-ritchie-dartmouth-b807","immediate-haiden-ritchie-dartmouth-b807","other_pre_oss_affiliation"),
    ):
        a,=[a for a in bundle["affiliations"] if a["key"]==P+f"{r}-{i}"]
        c,=[c for c in bundle["claims"] if c["affiliation_key"]==a["key"]]
        a["key"]=aff_key
        c.update(key=claim_key,affiliation_key=aff_key,claim_type=kind)
        if r==JACK:
            a["occupation"]="Marine parachute instructor"
    for r,key,claim,quality,refs in (
        (OVE,P+"rise-identity","An OSS commendation entry supports the indexed Ove A. Rise as the Danish civilian named Ove A. B. Rise.",A,("rise-award","index")),
        (ELIZ,P+"risler-identity","The civilian citation and an archival study identify Elizabeth (Elisabeth) Risler, the OSS office secretary in Madrid.",A,("risler-award","risler-madrid","index")),
        (DOLAN,P+"dolan-identity","The U.S. Army history and the local press identify the indexed Captain Dolan S. Ritchie.",A,("dolan-army","dolan-paper","index")),
        (HAIDEN,"identity-haiden-ritchie-b807","The indexed Haiden Ritchie matches Dartmouth’s class-of-1944 member and wartime OSS officer.",B,
         ("haiden-sf","haiden-memorial","haiden-directory","haiden-egypt","index")),
    ):
        note=ROWS[r][5]
        bundle["claims"].append(dict(key=key,person_id=ids[r],claim_type="identity",claim_text=claim,
            evidence_paraphrase=claim,identity_match_assessment=note,match_notes=note,source_quality=quality,
            temporal_assessment="These sources document or corroborate wartime identity; they do not establish the immediate pre-OSS employer or effective transfer date.",
            claim_confidence="high",publication_status="published",sources=[dict(source_key=P+k) for k in refs]))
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
