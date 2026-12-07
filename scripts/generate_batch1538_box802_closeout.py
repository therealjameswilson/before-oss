"""Audit Box 802: predecessor assignments, civic work, study, and lookalike filings."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, DONE, F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 802, "2026-12-07", "230/86/42/05", "b1538-box802-"
OUT = ROOT / f"research/evidence-box802-closeout_batch-1538_{DATE}.json"
OLD = ["evidence-page482-edward-c-veigel-to-m-p-veran-review_batch-983_2026-10-30.json",
       "evidence-area-b-enlisted-and-velleman-review_batch-038_2026-07-29.json"]
D = "D_correlative_or_secondary"
VELLA = ("Cambridge's scholarly notice explicitly places Berkeley study from 1942, Army Thai-language training, "
         "and later OSS service in that order. The Siam Society independently corroborates the education, training "
         "and wartime OSS role; the linked April 1943 Army student category neither names a school nor dates enrollment.")
MORITZ = ("The protected Army field agrees with the indexed Moritz Velleman. The Sousa Mendes Foundation "
          "catalogues his 1940 visas and documents his June 17 assistance at the Portuguese consulate in Bordeaux. "
          "His own account also describes work at an unnamed Lisbon office. The January 1942 Army card records "
          "retail managers without naming a business. NPS, citing Guay, corroborates Army-to-OSS recruitment; "
          "the original transfer date and last Army unit are not established.")
MALCOLM = ("An airborne roster names Malcolm M. Vendrick and its protected field agrees when the printed OSS "
           "field is zero-padded; it corroborates the June 1940 Army comparison. The contemporary December 1941 "
           "Company B, 894th Tank Destroyer Battalion roster independently names Malcolm M. Vendrick. "
           "The two unit associations do not establish posting sequence, the last unit before OSS, or a civilian employer.")
LAURO = ("The protected May 1943 Army card records students, and a National Archives finding aid independently "
         "names Lauro Venturi in Macon naturalization records in 1943. A 1949 author notice reports Harvard graduation "
         "without an attendance year. Getty documents his editorial credit on Salient, with issues dated 1944 and 1946. "
         "Neither source fixes the first OSS appointment, and the editorial credit is not an employment term.")

ROWS = {
    (481,46): row("Lena B Veazey","The last filing on page 481 belongs to Box 802. Exact and Veasey variants in directory and wartime searches do not independently link the filing to an identified earlier role.","Retrieve signed name, original appointment and dated prior work statement."),
    (482,1): row("Edward C Veigel","The protected match is shared with Edward C Viegel on page 483 and records a student category. This is not a school or independent confirmation that the filings represent the same person.","Compare both jackets and original spelling and education records; keep the filings separate.",prior=AMB,status=ID),
    (482,2): coded("Rock G Veilleux","The protected July 1943 card records manufacture of paper goods, not a mill or job title. The wartime name and an oral history's Maine surname reference corroborate the service context without naming a prior employer. A census index lead lacks a signed match.","Find the original draft or employment statement and inspect period Winslow and Waterville records without assuming a local mill was his employer."),
    (482,3): row("Evelyn M Veith","Neither the initialized name nor spelling variants identify a documented employer or a dated wartime record linked to this filing.","Seek the signed name, birth context and dated prior employment statement."),
    (482,4): row("Paul Velay","The printed French note and sergeant rank are preserved. Exact and accented-name searches did not establish an earlier French, Allied or civilian post.","Find a signed French personnel record and contemporaneous first attachment orders."),
    (482,5): row("Hermes Velez","Velez and Vélez queries yielded no signed wartime bridge to a particular person or a dated employer.","Obtain signed name and any additional surnames before searching service or work records."),
    (482,6): coded("Anthony J Vella","One protected match identifies the November 1942 Army card and warehousing/handling category for this row only. Two other same-name cards report different occupations. The matched category does not name a firm.","Compare both signed jackets; do not assign this occupation to the unnumbered filing."),
    (482,7): row("Anthony J Vella","This separately printed filing has no protected match of its own. Three exact initialized name observations do not identify this filing or justify borrowing row 6's occupation.","Seek signed jacket fields and another independent identifier; preserve both entities.",prior=AMB,status=ID),
    (482,8): row("Walter F Vella",VELLA,"Seek the original ASTP assignment and first OSS orders for dates. Do not treat Berkeley enrollment as employment.",prior=F,old=DONE),
    (482,9): row("Arthur H Velleman","The padded comparison misses. The previously recorded London Documents Division lead remains probable, not proof of prior work or a signed link to the indexed first lieutenant. Moritz's separate filing supplies no such bridge.","Retrieve original protected field and commission papers; do not assign the adjacent filing's affiliations.",prior=Q,status=ID),
    (482,10): row("Moritz Velleman",MORITZ,"Seek the 1940–42 employer record and the original Army and OSS assignments; do not project a postwar company backward.",prior=H,old=DONE),
    (482,11): coded("Guss Vellios","The protected match spells Gus. The OSS memorial independently supports this spelling and service; the Army category is decorators and window dressers. A same-nicknamed florist served in a different war, and does not identify this man's prewar business.","Compare original employment history and first military orders. Keep the printed Guss spelling and the documented Gus variant."),
    (482,12): row("Alex L Vellis","The protected September 1942 card and independent memorial identify the indexed person. The residual military-category code does not name his unit at entry or identify a civilian employer. The Pittsburgh legislative entry is postwar.","Check a signed employer statement and original attachment orders, not the later legislative list.",prior=H),
    (482,13): coded("Lawson R Venable","The protected December 1945 Army intake records laboratory technicians and assistants after OSS had been dissolved. It does not establish wartime laboratory work or a named employer. A possible initialized burial record adds no earlier work statement.","Find earlier signed Army and OSS records and a dated employer source."),
    (482,14): row("Theodore Venard","One March 1942 Army literal has a civilian category but no protected or commissioning bridge to the indexed first lieutenant.","Review original commission and signed work records before assigning the literal.",status=ID),
    (482,15): row("Malcolm Vendrick",MALCOLM,"Obtain the original transfer papers to date the airborne assignment and OSS accession; seek a signed earlier work history.",identity=H,status=DONE),
    (482,16): coded("Anthony A Veneruso","The protected March 1943 card records semiskilled automotive manufacturing. A later obituary names a retirement employer but does not place that job before service.","Find the original pre-service employer statement; do not assign the late-career company to the 1943 code."),
    (482,17): row("Irene A Venit","Initialized, variant surname and period newspaper searches yielded no signed wartime identity and earlier employment bridge.","Seek a document giving the full name, accession and dated previous work."),
    (482,18): coded("Claude H Venon","The protected April 1943 card records students but no school. A burial register corroborates the initialized name and Army generation, and an obituary index is only a pointer. Later artist activity does not establish wartime employment.","Review the original obituary, pre-service school register and signed intake statement."),
    (482,19): row("Atta B Venson","Exact and expanded given-name searches produced no independently linked wartime or earlier appointment; later surname-only references do not identify the filing.","Obtain the original signature, full initial and work history."),
    (482,20): row("Annina Ventrella","Italian and English searches did not independently connect the precise indexed name to a verified earlier role. Other first names cannot substitute for Annina.","Check original signed spelling, nationality evidence and dated employment or schools."),
    (482,21): coded("Jose Ventura","The January 1941 protected card records a broad kitchen-work category. It names neither the establishment type actually worked in nor a restaurant, rail company or other employer.","Find signed service and work records; do not borrow the longer names of other José Ventura candidates."),
    (482,22): row("Lauro Venturi",LAURO,"Seek Harvard matriculation, original 1943 naturalization papers and first OSS orders. Treat documented Salient participation as wartime with unresolved sequence.",prior=H,old=OCC),
    (482,23): row("M P Veran","The printed initials and Veran/Véran variants do not establish a full name or nationality. Nothing consulted links an earlier role to this filing.","Request the signed full name and first posting; do not expand the initials from a namesake."),
    (482,24): row("William Verback","Exact and alternate spellings did not produce a wartime identity bridge. The Civilian Conservation Corps reference for George Verback is not this individual's employment.","Retrieve signed middle name, service link and a dated work record."),
    (482,25): row("Madeline Verga","The December 1942 Army literal records a stenographer/typist category but lacks an independent link to the unnumbered filing. Civil-directory alternatives do not settle the match.","Find an original signed work history and wartime identity before assigning an occupation.",status=ID),
}
PINS = {(482,r):(name,date,code,ENTRY) for r,name,date,code in (
    (1,"name_agrees","1943-02-11","992"),(2,"name_agrees","1943-07-23","642"),
    (6,"name_agrees","1942-11-28","788"),(8,"name_agrees","1943-04-03","992"),
    (10,"name_agrees","1942-01-12","072"),(11,"name_conflict","1942-11-04","043"),
    (12,"name_agrees","1942-09-17","993"),(13,"name_agrees","1945-12-22","050"),
    (15,"name_agrees","1940-06-19","545"),(16,"name_agrees","1943-03-10","702"),
    (18,"name_agrees","1943-04-14","992"),(21,"name_agrees","1941-01-27","229"),
    (22,"name_agrees","1943-05-14","992"),
)}
LITERALS = {(482,r):1 for r in (1,2,8,10,12,13,14,16,18,21,22,25)} | {(482,6):3,(482,7):3}
FIELDS = {2:("T-5",""),4:("Sgt","French"),9:("1st Lt",""),14:("1st Lt",""),15:("Sgt",""),18:("Pfc","")}
OCCS = {
    2:("rock-g-veilleux","manufacture of paper goods"),
    6:("anthony-j-vella","warehousing, storekeeping, handling, loading and related occupations not elsewhere classified"),
    8:("walter-f-vella","students"),10:("moritz-velleman","retail managers"),
    11:("guss-vellios","decorators and window dressers"),13:("lawson-r-venable","laboratory technicians and assistants"),
    16:("anthony-a-veneruso","semiskilled automotive manufacturing occupations not elsewhere classified"),
    18:("claude-h-venon","students"),21:("jose-ventura","kitchen work in named establishment types as a broad classification"),
    22:("lauro-venturi","students"),
}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=482",archival_identifier="RG 226, Entry A1-224, Box 802",
               locator="Printed p. 481 row 46 and p. 482 rows 1–25; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 802 protected comparison and bounded literal name probes."),
          dict(tech,key=P+"tech",locator="Army intake dates are not dates of employment."),
          dict(codes,key=P+"codes",locator="Civilian occupation categories, including 992 (students) and 050 (laboratory technicians and assistants).")]
    for k,key in (("cambridge","cambridge-walter-vella-b983"),("vellis","us-war-memorials-alex-vellis-b983"),
                  ("greek-memorial","us-war-memorials-greek-og-b983"),
                  ("nps-area-b","nps-instructing-area-b-enlisted-batch038"),("arthur-docs","psywarrior-oss-counterfeit-products-arthur-velleman")):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,repo,dated,locator,quality in (
        ("siam","https://thesiamsociety.org/wp-content/uploads/1981/03/JSS_069_0q_Obituaries.pdf#page=6","In Memory of Walter Francis Vella",
         None,"Journal of the Siam Society","1981","Vol. 69, PDF image 6: Berkeley degrees, wartime language training and 1945 OSS posting.",C),
        ("mendes","https://sousamendesfoundation.org/family/velleman","Velleman: visa records and testimony",None,
         "Sousa Mendes Foundation",None,"About the Family and testimonial: identifies Moritz and documents assistance on June 17, 1940.",B),
        ("mendes-account","https://www.joodsmonument.nl/nl/page/617617/emigration","Emigration","Moritz Velleman",
         "Joods Monument","2019-09-14","First-person recollection of reaching Bordeaux and work in an unnamed friend's Lisbon office.",B),
        ("moritz-obit","https://patch.com/new-york/portwashington/moritz-velleman-longtime-port-washington-resident-dies",
         "Moritz Velleman, Long-time Port Washington Resident, Dies","David Velleman","Port Washington Patch","2013-04-30",
         "Career paragraph: family account of basic training followed by OSS; no dated prior firm.",D),
        ("vendrick1941","https://tankdestroyer.net/images/stories/ArticlePDFs3/894th_Christmas_1941_Menu_Co._B.pdf#page=2",
         "Company B, 894th Tank Destroyer Battalion Christmas roster","Company B, 894th Tank Destroyer Battalion",
         "TankDestroyer.net document collection","1941-12","PDF image 2, Malcolm M. Vendrick entry; a dated unit observation, not an assignment term.",C),
        ("vendrick505","https://www.ww2-airborne.us/units/505/rosters/505_roster_b.html","505th Parachute Infantry Regiment, Company B roster",
         None,"WWII Airborne historical roster project",None,"Vendrick, Malcolm M., entry; independently compared with the protected index field without reproducing it.",C),
        ("venturi1943","https://www.archives.gov/atlanta/finding-aids/rg21-1136717","Petitions for Naturalization, Macon, Georgia: index",
         "U.S. District Court, Middle District of Georgia","National Archives at Atlanta",None,
         "Lauro Venturi, petition 1547, 1943, Petition & Record Box 3 DO-07; locator only, not the petition contents.",A),
        ("venturi1949","https://psi329.cankaya.edu.tr/uploads/files/Venturi%2C%20Roberto%20Rossellini%20%281949%29.pdf#page=2",
         "Roberto Rossellini: author note","Lauro Venturi","Hollywood Quarterly, hosted by Çankaya University","1949",
         "PDF image 2, introductory author note: Harvard graduation reported without year.",C),
        ("salient","https://www.getty.edu/research/collections/static/pdf/2023.M.59.pdf#page=10",
         "Finding aid for the Anthony M. Clark papers",None,"Getty Research Institute",None,
         "2023.M.59, Series III, Box 19 Folders 5–6, Salient nos. III (1944) and IV (1946), editors identified.",A),
        ("haillot","https://www.monde-diplomatique.fr/2021/03/HAILLOT/62844","Filmer la peinture","Joséphine Haillot",
         "Le Monde diplomatique","2021-03","Note 3 identifies Venturi's pseudonymous 1944 Salient contributions.",C),
        ("veilleux","https://www.plan-sussex-1944.net/fr/pdf/infiltrations_en_france-2026.pdf#page=200",
         "Historique des infiltrations en France, revision 113",None,"Plan Sussex historical documentation","2026",
         "PDF image 200, wartime initialized Rock G. Veilleux entry; identity context only.",C),
        ("veilleux-oral","https://cls.louisiana.edu/media?field_accession_no__value=&field_collection_value=All&keys=&page=183",
         "World War II oral history collection: Armentor interview",None,"Center for Louisiana Studies",None,
         "Armentor interview synopsis: Veilleux from Maine; does not spell out given name or give civilian work.",B),
        ("vellios","https://uswarmemorials.org/html/people_details.php?PeopleID=24838","Vellios, Gus",None,"American War Memorials Overseas",None,
         "Memorial person record; wartime identity and spelling only.",B),
        ("venon","https://www.interment.net/data/us/new-york/saratoga-county/saratoga-national-cemetery/transcription/349.php?page=246",
         "Gerald B. H. Solomon Saratoga National Cemetery register",None,"Interment.net transcription of VA records",None,
         "Claude H. Venon, wartime Army service; no school or prior employer.",D),
        ("venon-obit","https://www.norwalklib.org/ArchiveCenter/ViewFile/Item/232#page=70","Cumulative obituary index",
         None,"Norwalk Public Library",None,"PDF image 70: Claude H. Venon, March 2, 2017, A8; access pointer only.",B),
        ("veneruso","https://www.legacy.com/us/obituaries/ctpost/name/anthony-veneruso-obituary?id=27610283",
         "Anthony A. Veneruso obituary",None,"Connecticut Post","2003","Late-career employer is reported, with no evidence it predates wartime service.",C),
    ):
        docs.append(source(P+k,url,title,creator,repo,dated,locator,quality))

    orgs=[existing_from(db,old,k) for k in ("uc-berkeley-b983","army-astp-b983","united-states-army")]
    orgs.append(existing_org(db,P+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"))
    for k,name,kind,sector,city,region,country,note in (
        ("consulate","Portuguese Consulate in Bordeaux","diplomatic post","federal_government","Bordeaux",None,"France",
         "Historical Portuguese diplomatic office in France, distinct from paid consular appointments."),
        ("tank","Company B, 894th Tank Destroyer Battalion","Army unit","military",None,None,"United States",
         "Contemporary roster heading; do not merge the unit with the 505th Parachute Infantry Regiment."),
        ("salient-org","Salient (Cambridge periodical)","literary and arts periodical","journalism_and_media","Cambridge","Massachusetts","United States",
         "Independent periodical named in the Getty inventory; no university payroll relationship inferred."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))

    additions={
        10:[result("consulate","Portuguese Consulate in Bordeaux","Assisted with refugee visas","volunteer","high",B,
                   "Documented on June 17, 1940; no extended appointment known.",EARLY,
                   "The Sousa Mendes Foundation documents Velleman helping the Portuguese consulate process refugee visas in June 1940.",
                   "This was documented assistance, not an identified paid consular position or last civilian employer.",
                   ("mendes",),("mendes-account","army"),start="1940-06-17",location=("Bordeaux",None,"France"))],
        15:[result("tank","Company B, 894th Tank Destroyer Battalion","Listed on company roster","military_assignment","high",C,
                   "Listed in December 1941; unit entry and separation dates unknown.",EARLY,
                   "The 1941 Christmas roster of Company B, 894th Tank Destroyer Battalion names Malcolm M. Vendrick.",
                   "The roster predates the establishment of OSS. A separate airborne roster provides an identity bridge but does not date a last posting.",
                   ("vendrick1941","vendrick505"),("army","tech"),start=None)],
        22:[result("harvard","Harvard","University student (dates unverified)","student","medium",C,
                   "An author note published in 1949 reports graduation; attendance and graduation years unverified.",OPEN,
                   "An author note reports that Lauro Venturi graduated from Harvard before studying cinema in Rome.",
                   "The intake card records a student category but does not name Harvard; the attendance dates relative to OSS remain unverified.",
                   ("venturi1949",),("army","venturi1943")),
            result("salient-org","Salient","Editor and contributor (wartime sequence unverified)","professional_affiliation","medium",A,
                   "The Getty catalogues issues from 1944 and 1946; a separate bibliography dates two 1944 contributions.",OPEN,
                   "The Getty finding aid lists Venturi among the Salient editors, and a published account identifies two wartime contributions.",
                   "This is a documented editorial credit, not a paid post or evidence that work preceded OSS. No uninterrupted term is inferred.",
                   ("salient","haillot"),("venturi1949",),location=("Cambridge","Massachusetts","United States"))],
    }
    refs={2:("veilleux","veilleux-oral"),8:("cambridge","siam"),9:("arthur-docs",),
          10:("mendes","mendes-account","moritz-obit","nps-area-b"),
          11:("vellios","greek-memorial"),12:("vellis",),15:("vendrick1941","vendrick505"),16:("veneruso",),
          18:("venon","venon-obit"),22:("venturi1943","venturi1949","salient","haillot")}
    variants={8:["Walter Francis Vella"],11:["Gus Vellios"],15:["Malcolm M. Vendrick"]}
    batch=None
    for page in (481,482):
        cases={r:(v[0],BOX,v[2],2 if (pg,r)==(482,10) else 1,v[3],v[4],variants.get(r) if pg==482 else None,v[5],v[6],
                  (("army","tech","codes") if (pg,r) in set(PINS)|set(LITERALS)|{(482,9)} else ())
                  +(refs.get(r,()) if pg==482 else ()),additions.get(r,[]) if pg==482 else [])
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 802 Army and documentary evidence review")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,(stem,category) in OCCS.items():
        note=ROWS[(482,r)][5]
        timing="An Army card observation dates a category, not the start or end of a civilian job."
        if r==13:
            timing="This December 1945 intake was after OSS ended; it does not establish when or for whom he did laboratory work."
        amend("affiliations",f"{stem}-occupation-b983-row{r}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="unknown",employer_name_status=None,date_precision=timing,research_notes=note)
        cite(f"occupation-{stem}-b983-row{r}",f"The Army card dated {PINS[(482,r)][1]} records the civilian category: {category}.",
             note,timing,("army","codes"),("tech",))
        cite(f"identity-{stem}-army-b983-row{r}",note,note,timing,("index","army"),
             ("tech",)+({2:("veilleux",),11:("vellios",),18:("venon",),22:("venturi1943",)}.get(r,())))

    amend("affiliations","walter-vella-berkeley-student-b983",pre_oss_temporal_basis=EARLY,
          date_precision="Entered in 1942; military service followed. No exact attendance endpoint.",research_notes=VELLA)
    cite("last-civilian-walter-vella-berkeley-b983","Vella entered Berkeley as a student in 1942, before entering military service.",
         VELLA,"The documented relationship is student, not employment or a last civilian employer.",("cambridge",),("siam","army"),
         claim_type="other_pre_oss_affiliation")
    amend("affiliations","walter-vella-astp-b983",research_notes=VELLA)
    cite("immediate-walter-vella-astp-b983","Army Thai-language training preceded Vella's OSS assignment.",
         VELLA,"The scholarly notice describes the sequence but neither notice gives the precise transfer date.",("cambridge","siam"),("army",))
    cite("identity-walter-francis-vella-b983",VELLA,VELLA,"Separate, consistent sources corroborate the wartime chronology.",
         ("index","army","cambridge","siam"))
    amend("affiliations","moritz-velleman-united-states-army",start_date="1942-01-12",
          date_precision="Army entry recorded January 12, 1942; OSS recruitment reported, effective date and Army unit unknown.",research_notes=MORITZ)
    cite("immediate-moritz-velleman-united-states-army",
         "The Army card dates Velleman's entry to January 1942. The NPS account and obituary describe his subsequent OSS recruitment from Army service.",
         MORITZ,"The immediate predecessor branch is documented; original posting, training dates and exact transfer date remain unknown.",
         ("army","nps-area-b"),("tech","moritz-obit"))
    cite("identity-moritz-velleman-area-b",MORITZ,MORITZ,"The protected Army comparison and corroborating accounts support the order of events.",
         ("index","army","nps-area-b","mendes-account"),("mendes","moritz-obit"))
    note=ROWS[(482,12)][5]
    cite("identity-alex-vellis-greek-og-b983",note,note,"The memorial describes OSS service, not a pre-OSS Army posting or occupation.",("index","army","vellis"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ID,ARCHIVE}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box802_documentary_review",
                 query_text=f'"{name}": Box 802 p. {pos[0]}/{pos[1]}; variant names, wartime identity and independently dated earlier work.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos[1] in {11,13,16,22}))
        if pos==(482,15):
            batch["claims"].append(dict(key=P+"vendrick-identity",person_id=u["person_id"],claim_type="identity",
                claim_text=MALCOLM,evidence_paraphrase=MALCOLM,identity_match_assessment=MALCOLM,match_notes=MALCOLM,
                temporal_assessment="December 1941 is a dated roster observation; the airborne roster is not a dated transfer.",
                source_quality=C,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","army","vendrick505","vendrick1941")]))
    for page1,row1,page2,row2 in ((482,6,482,7),(482,9,482,10),(482,11,482,12)):
        ids=db.execute("""SELECT DISTINCT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                          WHERE (source_page=? AND source_row_number=?) OR (source_page=? AND source_row_number=?)""",
                       (page1,row1,page2,row2)).fetchall()
        if len(ids)!=2:
            raise ValueError("Distinct Box 802 filings must remain separate.")
    veigel=db.execute("""SELECT DISTINCT p.person_id FROM source_records s JOIN person_source_links p USING(source_record_id)
                         WHERE (s.source_page=482 AND s.source_row_number=1)
                         OR (s.source_page=483 AND s.display_name='Edward C Viegel')""").fetchall()
    if len(veigel)!=2:
        raise ValueError("The cross-box Veigel/Viegel pair must remain separate.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos[1],("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_misses=frozenset({(482,9)}),padded_matches=frozenset({(482,15)}),
                  shared_matches=frozenset({(482,1)}),spelling_checks={(482,11):("VELLIOS","GUS")})
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
