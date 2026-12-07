"""Compare every Box 740 filing and separate pre-OSS evidence from later intake."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 740, "2026-12-07", "b1476-box740-"
OUT = ROOT / f"research/evidence-box740-closeout_batch-1476_{DATE}.json"
OLD = ("evidence-page445-starr-to-stauski-review_batch-909_2026-10-25.json",
       "evidence-page445-stavanja-to-steele-review_batch-910_2026-10-25.json")
AMB, CONFLICT, CONF, VERIFIED, PRE = "ambiguous", "conflicting", "confirmed", "verified_employer_found", "documented_prewar_employer_found"
D = "D_correlative_or_secondary"
STARY = ("The exact, nonshared Army field and name match a January 1944 card. The available amended "
         "code list and November 1945 instruction do not establish the student interpretation for that card's date.")
STAVANJA = ("The exact protected officer reference and uncommon name match the wartime Board interview. The interview "
            "places Army entry in October 1940, commissioning through OCS in June 1942, and assignment to OSS in October 1943. "
            "An exact-name enlisted card corroborates the Army entry month, not the officer reference or last Army posting.")
STAVRIANCOS = ("The scholarly notice and 1942 journal establish Leften Stavros Stavrianos's faculty affiliation and wartime pathway. "
              "No original document connects both variant spellings to this particular index row. The identity remains probable.")
STARRETT = ("The later memorandum uses Deane W. Starrett, combining the spellings of two separate index filings. "
            "The archival citation does not securely identify either earlier dossier or a pre-OSS employer.")
STATHAKOS = ("Exact initialized name, a wartime roster and later Texas biographical evidence support the candidate. "
             "A literal September 1941 enlisted card does not bridge the conflicting officer references. University athletics is not employment.")
STARRING = ("A literal May 1942 Army card for the initialized name is compatible with a younger namesake. "
            "The securities and court records do not connect the older namesake to this captain. No commissioning or protected-field match exists.")
STAVROU = ("The nonshared field and exact initialized name match a card dated October 19, 1945, after OSS was dissolved. "
           "Its civil-engineer category does not establish pre-OSS work, a start date, or a named employer.")
STAVES = ("The exact, nonshared Army field agrees on the name, with Jr. on the card. The July 1946 intake was after "
          "OSS dissolution and does not establish an earlier occupation or date of U.S. military service during OSS.")
STAUB = ("The wartime historical account does not distinguish this lieutenant from the adjacent ungraded Army match. "
         "No assignment or civilian occupation from the other dossier has been transferred.")
STATHIS = ("The exact Army card identifies a hotel and restaurant manager category. The obituary's reference to renewing "
           "a restaurant association does not identify his earlier job, employer relationship, dates or first OSS posting.")

# Name, previous identity/priority status/attempt count, next status, finding and follow-up.
ROWS = {
    2:("Deane W Starret",AMB,ARCHIVE,1,ID,STARRETT+" This row's exact protected comparison missed.","Find a signed wartime identity and compare both dossiers."),
    3:("Dean W Starrett",AMB,ARCHIVE,1,ID,STARRETT+" The printed master-sergeant rank is retained.","Find a wartime roster with rank and signed full name before using the later citation."),
    4:("Mason B Starring",U,ARCHIVE,1,ID,STARRING,
       "Verify signed suffix and trace the May 1942 enlisted card to a commission before publishing an earlier role."),
    5:("William T Starry",H,OCC,1,OCC,"The exact matching February 1941 Army record has a broad actors-and-actresses category, not a named stage, studio or employer.",
       "Look for a dated production credit or signed employment entry and first posting."),
    6:("Kenneth E Startin",U,ARCHIVE,1,ID,"A one-zero-padded comparison gives a name-agreeing November 1945 card after OSS dissolution. It is a lead, not confirmation or a pre-OSS job.",
       "Verify the original field and earlier wartime duty or hiring paperwork."),
    8:("John G Stary",H,OCC,1,ARCHIVE,STARY,"Check dated enrollment or work papers and first Army and OSS orders."),
    9:("Edward Starz",AMB,ARCHIVE,1,ID,"The no-initial filing is not corroborated by the military history specific to Edward A. Starz.",
       "Check distinct signed dossiers; do not infer duplication or transfer a wartime role."),
    10:("Edward A Starz",H,ARCHIVE,1,ARCHIVE,"The Army history corroborates the initialized name, compatible grade and a late OSS technical role. The independent exact enlistment-field comparison missed.",
        "Obtain the first Army posting, prior civilian work history and OSS transfer order."),
    11:("Albert E Stasik",U,ARCHIVE,3,ARCHIVE,"The exact comparison missed; an obituary names a candidate of compatible age but lacks a grade or wartime filing link.",
        "Confirm the original Army field and signed unit or occupational record."),
    12:("Ernest A Stasik",U,ARCHIVE,1,ARCHIVE,"An exact-name obituary describes a person born after the war. It cannot identify the technician-third-grade filing.",
        "Find a contemporaneous roster with the rank and signed work history."),
    13:("Marion F Staszewski",U,ARCHIVE,1,ARCHIVE,"The exact Army comparison missed; no alternate spelling supplies corroborating wartime particulars.",
        "Confirm the signed spelling and use the original service or hiring record."),
    14:("James F Stathakos",CONFLICT,"conflicting_sources",1,"conflicting_sources",STATHAKOS,
        "Compare original orders and filed personnel papers; retain both number readings privately."),
    15:("George J Stathis",H,OCC,1,OCC,STATHIS,"Locate a prewar restaurant directory or dated hiring record and verify his first military posting."),
    16:("Joseph M Staub",U,ARCHIVE,1,ARCHIVE,"Common-name military leads lack a matching middle initial and personnel linkage for the technical-sergeant filing.",
        "Verify signed full name and locate original promotion or unit orders."),
    17:("Robert Staub",H,OCC,1,OCC,"An exact match dates July 1942 Army intake and a broad transportation category, but does not connect this filing to the wartime historical account.",
        "Identify the employer from signed work history and test both dossiers against first duty orders."),
    18:("Robert Staub",AMB,ARCHIVE,1,ID,STAUB,"Compare the lieutenant's orders and the separate enlisted-linked dossier."),
    19:("Robert W Stauder",U,ARCHIVE,1,ARCHIVE,"Burial and same-name leads lack independent wartime markers. The field format alone does not establish rank.",
        "Find signed names, original commission or assignment, and civilian history."),
    20:("Harold D Stauffer",U,ARCHIVE,1,ARCHIVE,"One literal Army card lacks an independent bridge to the filing's different field format.",
        "Find two independent matching particulars in original orders or employment records."),
    21:("John R Stauffer",U,ARCHIVE,1,ARCHIVE,"The one-zero-padded field comparison missed. Two literal Army leads, with differing intake years, do not establish a filing-level identity.",
        "Check the original protected field, signed name, and prior assignment."),
    22:("Theodore R Stauffer",H,OCC,1,OCC,"The matching Army card's gardener or groundskeeper category does not identify any park, cemetery, employer or work dates.",
        "Verify a dated grounds appointment or payroll record and unit orders."),
    23:("Joe F Stauski",H,OCC,1,OCC,"The exact 1942 card's mineral-extraction category does not name a mine, company, or specific occupation.",
        "Look for an original work history or union/employer register and first posting."),
    24:("Lewis C Stavanja",CONF,VERIFIED,1,VERIFIED,STAVANJA,
        "Verify the last Army unit and whether White Motor was his final civilian employer; the report gives no last civilian work date."),
    25:("Joseph W Staves",H,ARCHIVE,1,ARCHIVE,STAVES,"Locate an independently dated wartime posting and work history, not the later intake alone."),
    26:("Aristides Stavrakis",U,ARCHIVE,1,ARCHIVE,"A similarly named later aviation record lacks consistent wartime identity markers; neither aviation work nor rank is established.",
        "Check signed full name, nationality as documented, and earlier hiring or posting."),
    27:("Lefterios S Stavriancos","probable",PRE,1,PRE,STAVRIANCOS,
        "Seek signed wartime personnel records and Smith payroll/leave records; check the reported earlier Queen's appointment."),
    28:("Theharis S Stavrides",U,ARCHIVE,1,ARCHIVE,"Search variants have not established that a separately spelled record belongs to the indexed wartime person.",
        "Read the signed spelling and country/branch information and prior work history."),
    29:("John M Stavrou",H,OCC,1,ARCHIVE,STAVROU,"Find documentation of engineering work dated before OSS; do not backdate the post-OSS record."),
    30:("Wyman Steadman",U,ARCHIVE,1,ARCHIVE,"The visible literal name has no corroborated wartime documentary identity. Much earlier namesakes cannot apply.",
        "Verify signed full name, possible orthographic variant and first hiring or service papers."),
    31:("Charles B Stearns",U,ARCHIVE,3,ARCHIVE,"Common-name officer and college roster searches produce no two compatible identifiers. Do not assign adjacent Stearns profiles.",
        "Verify signed full name and dated military or institutional papers."),
}
RANKS={3:"M/Sgt",4:"Capt",10:"T/4",11:"T/3",12:"T/3",14:"Capt",15:"SGT T/5",16:"T/SGT",18:"LT"}
PINS={5:("170241","002"),6:("241145","055"),8:("180144","992"),15:("110343","071"),
      17:("310742","144"),22:("110243","340"),23:("071242","922"),25:("300746","590"),29:("191045","010")}
MISSES={2,10,11,13,14,21,24}
PAD={6,14,21,24}
CODE={5:170,8:304,15:171,17:171,22:172,23:174,29:239}
LITERAL={4:1,5:1,6:1,8:1,14:1,15:1,17:2,18:2,20:1,21:2,23:1,24:1,29:1}
LITERAL_DATE={4:"090542",14:"230941",24:"151040"}
OCC_KEY={5:"william-t-starry-row5",8:"john-g-stary-row8",15:"george-j-stathis-row15",
         17:"robert-staub-row17",22:"theodore-r-stauffer-row22",23:"joe-f-stauski-row23"}
REFS={2:("nps","cia"),3:("nps","cia"),4:("court","frb"),10:("army-history",),
      11:("albert",),12:("ernest",),14:("ut",),15:("stathis",),17:("staub",),18:("staub",),
      24:("board",),25:("oss-end",),27:("smith","ahr","gale","clark"),29:("oss-end",)}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
       coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status
       FROM source_records s JOIN person_source_links l USING(source_record_id)
       JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in rows]==[(445,r,v[0],RANKS.get(r,""),"","230/86/41/03") for r,v in ROWS.items()]
    assert len({r[-2] for r in rows})==len(rows)==29
    assert all(r[-1]==ROWS[r[1]][1] for r in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=445 AND source_row_number=7").fetchone()==(752,)
    plans,diag=plan(db,445,445,True)
    keys={tuple(r[-3:-1]):r[1] for r in rows if tuple(r[-3:-1]) in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    for key,r in keys.items():
        assert not diag[key]["shared_identifier"]
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PAD else "exact_eight_digit")
    planned={n:[x for x in g if (x.source_record_id,x.person_id) in keys] for n,g in plans.items()}
    cards={}
    for card in _verified_scan(archive,{k:v for k,v in planned.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in cards
        cards[r]=(card.entry_date_code,card.occupation_code,card.alignment,card.card_layout)
        if r==25:
            assert card.army_name=="STAVES JOSEPH W JR"
    assert cards=={r:(*v,"name_agrees",ENTRY) for r,v in PINS.items()}
    names=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    observed={}
    for offset in range(0,len(names),24):
        probes={r[0]:NameProbe(tuple(_tokens(" ".join(filter(None,r[1:5])))),r[5],True) for r in names[offset:offset+24]}
        observed.update(scan_name_leads_bounded(archive,probes))
    assert not any(x.saturated for x in observed.values())
    assert {r:len(x.leads) for r,x in observed.items() if x.leads}==LITERAL
    for r,code in LITERAL_DATE.items():
        assert observed[r].leads[0].entry_code==code
    assert observed[4].leads[0].birth_year_code=="23"


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,445,2,BOX),locator="Printed p. 445, Box 740 rows 2–6 and 8–31; row 7 is Box 752"),
          dict(army,key=P+"army",locator="Review of eligible Box 740 fields; protected values withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46: enlistment and civilian category; image 65: November 1945 student instruction")]
    for page in sorted(set(CODE.values())):
        docs.append(dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",
                         locator=f"Physical PDF p. {page}; historical occupational groups as listed, not work dates"))
    for label,key in (("nps","nps-starrett-training-b909"),("army-history","army-swj-starz-b909"),
                      ("ut","ut-athletics-stathakos-b909"),("stathis","brooklyn-eagle-stathis-transcript-b909"),
                      ("staub","army-review-staub-varsity-b909"),("smith","southeast-europe-stavrianos-b910"),
                      ("ahr","ahr-stavrianos-smith-b910")):
        docs.append(dict(prior_item(old,"sources",key),key=P+label))
    docs.append(dict(prior_item(old,"sources","hoover-oss-bari-board-b910"),key=P+"board",
                     stable_url="https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=50",
                     locator="Physical PDF image 50, section XXVII; working chronology; protected reference withheld"))
    for label,url,title,creator,repo,date,loc,quality in (
        ("cia","https://www.cia.gov/resources/csi/static/OSS-Training-During-WWII.pdf#page=24","OSS Training During WWII",
         "John Whiteclay Chambers II","CIA Center for the Study of Intelligence","2010","PDF image 24, notes citing May 1949 memorandum",C),
        ("court","https://case-law.vlex.com/vid/starring-v-american-hair-897313068","Starring v. American Hair and Felt Co.",
         "Delaware Court of Chancery","vLex court-opinion copy","1937","21 Del. Ch. 380, 191 A. 887; case-party identity cannot be linked to indexed captain",A),
        ("frb","https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19220527.pdf#page=85","Commercial and Financial Chronicle",
         None,"Federal Reserve Bank of St. Louis, FRASER","1922-05-27","Physical image 85: commercial namesake",C),
        ("albert","https://www.dignitymemorial.com/obituaries/elmhurst-il/albert-stasik-6686152","Albert E Stasik obituary",
         None,"Dignity Memorial","2015","Exact-name candidate; no independently corroborating wartime particulars",D),
        ("ernest","https://tubecityonline.com/2026/06/ernest-a-stasik/","Ernest A. Stasik obituary",
         None,"Tube City Online","2026-06","A later-generation namesake; all unrelated details omitted",C),
        ("oss-end","https://www.archives.gov/research/military/ww2/oss","Office of Strategic Services Records",
         "National Archives and Records Administration","National Archives and Records Administration",None,
         "History: abolition effective October 1, 1945",A),
        ("gale","https://www.encyclopedia.com/arts/educational-magazines/stavrianos-leften-stavros-1913-2004","Stavrianos, Leften Stavros",
         None,"Contemporary Authors, Encyclopedia.com copy",None,"Biographical sketch; reports Queen's University before Smith",D),
        ("clark","https://www.clarku.edu/commencement/honorary-degree-recipients/","Clark University honorary degree recipients",
         "Clark University","Clark University",None,"Stavrianos entry; institutional career context, not a filing bridge",B),
    ):
        docs.append(source(P+label,url,title,creator,repo,date,loc,quality))
    return docs


def roles(r):
    if r==24:
        return [result("army-org","Army","Officer Candidate School; commissioned in June 1942","military_assignment","high",A,
                       "Commission month documented; school location and attendance dates unstated",EARLY,
                       "The Board interview says Stavanja earned his commission through Officer Candidate School in June 1942.",
                       "A prior military training affiliation, not the last unit before OSS.",("board",))]
    if r not in {5,8,15,17,22,23}:
        return []
    when=historical_entry_date(PINS[r][0])
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated intake; first posting and OSS appointment unknown",EARLY if r==5 else OPEN,
                   f"The name and protected field match the Army intake record dated {when}.",
                   "This dates an Army intake record, not an employer departure, duty order or first OSS appointment.",
                   ("army","tech"),start=when)]


def revise(bundle,old):
    def edit(table,key,**changes):
        bundle[table].append(dict(prior_item(old,table,key),**changes))

    def links(*keys):
        return [dict(source_key=P+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(keys)]

    for r,stem in OCC_KEY.items():
        when=historical_entry_date(PINS[r][0])
        rejected=r==8
        status=dict(claim_confidence="unresolved",publication_status="rejected") if rejected else {}
        occurrences={"occupation":None} if rejected else {}
        edit("affiliations",stem+"-occupation-b909",relationship_type="unknown",end_date=None,
             pre_oss_temporal_basis=OPEN,date_precision=f"Army intake record dated {when}; no independently dated civilian role",
             research_notes=ROWS[r][5],**status,**occurrences)
        revised={"claim_text":"The January 1944 Army card does not establish student status."} if rejected else {}
        edit("claims","occupation-"+stem+"-b909",evidence_excerpt=None,evidence_paraphrase=ROWS[r][5],
             temporal_assessment="The intake date is not a date of civilian work or evidence of the last pre-OSS role.",
             sources=links("army",f"code{CODE[r]}","tech"),**status,**revised)
    edit("affiliations","john-stavrou-civil-engineer-b910",relationship_type="unknown",end_date=None,
         date_precision="October 19, 1945 Army card; after OSS dissolution",publication_status="rejected",research_notes=STAVROU)
    edit("claims","occupation-john-stavrou-b910",evidence_excerpt=None,evidence_paraphrase=STAVROU,
         temporal_assessment="Post-OSS context only; this source is insufficient for a pre-OSS occupation claim.",
         publication_status="rejected",sources=links("army","oss-end","code239"))
    edit("affiliations","lewis-stavanja-army-b910",organization_key=P+"army-org",
         role_title="U.S. Army service; commissioned June 1942",
         research_notes="The dates mark Army entry and OSS assignment, not the full term of an infantry commission or separation from the Army.")
    edit("affiliations","lewis-stavanja-white-motor-b910",organization_name_as_found="White Motor Car Company",
         organization_key=P+"white",end_date=None,pre_oss_temporal_basis=EARLY,city=None,state_or_region=None,
         date_precision="Earlier civilian job; exact work dates, plant and date of departure unstated",
         research_notes="Named earlier employer; not established as the final civilian employer before active duty.")
    edit("claims","identity-lewis-stavanja-b910",evidence_excerpt=None,evidence_paraphrase=STAVANJA,sources=links("board","index","army"))
    edit("claims","immediate-lewis-stavanja-army-b910",evidence_excerpt=None,evidence_paraphrase=STAVANJA,
         temporal_assessment="The October 1943 date is the OSS assignment; the last duty unit and date of Army separation are not stated.",sources=links("board","army"))
    edit("claims","employer-lewis-stavanja-white-motor-b910",evidence_excerpt=None,
         evidence_paraphrase="The Board interview names the White Motor Car Company rear-axle assembly line as his civilian work.",
         temporal_assessment="Earlier civilian work before the October 1940 Army entry. No work dates, plant or last-employer statement.",sources=links("board"))
    edit("affiliations","stavriancos-smith-b910",organization_key=P+"smith-org",end_date=None,last_civilian_pre_service=False,
         date_precision="Appointment reported in 1939; faculty affiliation documented in 1942; no departure date",
         research_notes=STAVRIANCOS)
    edit("claims","employer-stavriancos-smith-b910",evidence_excerpt=None,
         temporal_assessment="The biography reports OSS recruitment during Smith employment; it does not date his departure from Smith.",
         sources=links("smith","ahr","clark"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    orgs=[existing_org(db,P+"army-org",ARMY_ID),
          existing_org(db,P+"white","d86e8a60-4f13-59b6-9911-a886e5618c40")]
    smith_id,=db.execute("""SELECT a.organization_id FROM affiliations a JOIN person_source_links l USING(person_id)
        JOIN source_records s USING(source_record_id) WHERE s.box_number=740 AND s.source_row_number=27
        AND a.organization_name_as_found='Smith College' AND a.relationship_type='employment'""").fetchone()
    orgs.append(existing_org(db,P+"smith-org",smith_id))
    cases={r:(name,BOX,prior,n,identity,status,["Joseph W. Staves Jr."] if r==25 else None,
              notes,f"Box {BOX}: {todo}",("army",*REFS.get(r,()),*(("tech",f"code{CODE[r]}") if r in CODE else ())),roles(r))
           for r,(name,identity,prior,n,status,notes,todo) in ROWS.items()}
    bundle=assemble(db,started,completed,documents(old),orgs,cases,prefix=P,
                    reviewer="Before OSS Box 740: original index, dated Army cards, OSS board, verified source context",
                    page=445,access_date=DATE)
    for r,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        a.update(query_text=f'"{ROWS[r][0]}": printed p. 445 row {r}; index and Army identity comparison; renewed documentary sources where applicable.',
                 query_variant_type="box740_documentary_review",rejection_reasons=ROWS[r][5],
                 candidate_sources_rejected=int(r in (2,3,4,6,9,11,12,14,18,19,26,28,30,31)))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revise(bundle,old)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
