"""Reconcile Box 803: earlier legal practice, medical training and dated wartime identity."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, DATE, LOCATION, P = 803, 482, "2026-12-07", "230/86/42/05", "b1539-box803-"
OUT = ROOT / f"research/evidence-box803-closeout_batch-1539_{DATE}.json"
OLD = ["evidence-page482-william-verback-to-frederick-vetlesen-review_batch-984_2026-10-31.json"]
PREWAR, EMPLOYER = "documented_prewar_employer_found","verified_employer_found"
VERKAMP = ("The exact initialized name and protected field identify a Reserve enrollment in October 1942. "
           "The obituary describes leaving University of Cincinnati engineering studies to enter the Army in "
           "1943 and later OSS service. The Reserve date is not a 1942 active-duty date; the obituary is "
           "not an exact accession order. A same-name Ohio State listing requires a separate identity and date check.")
VERRILL = ("The unusually distinctive exact name appears in a 1928 Portland law-firm counsel listing and a "
           "1931 American Field Service directory. A December 1942 Army record independently calls Robinson "
           "Verrill an Air Corps major and identifies him as a lawyer; a 1947 Maine legislative record styles "
           "him Colonel. Together these support the indexed officer's earlier practice. The last civilian "
           "employer and the exact Air Corps-to-OSS sequence are not established.")
VERZEANO = ("The exact protected Army match and the Marseille museum identification support Marcel Verzeano, "
            "also documented as Marcel Verzeanu and Maurice Rivière. His own chronology records a Pisa medical "
            "degree in 1936, French Armed Forces service in 1939–40, New York hospital training in 1942 and 1943, "
            "and U.S. Army Medical Corps service from 1943. A colleague's account and a dated museum photograph "
            "independently document the Marseille relief role. No unnamed hospital is assigned a name, and no "
            "exact OSS transfer date is inferred.")
VERHAEGHE = ("The uncommon exact initialized name and 1st Lt rank agree with the original OSS roster and a "
             "separate institutional account naming the Indiana officer. The padded Army comparison missed; "
             "the May 1942 same-name Army literal does not independently establish the first Army appointment "
             "or a civilian employer.")
VERNAY = ("Two Sanford Herald accounts name Margaret Vernay and place her OSS connection in wartime. "
          "A 1939 social column names Margie Vernay in a Washington position without stating employer or duties. "
          "The relationship to the printed Verrnay spelling is strongly supported; the nickname reference and "
          "the earlier work remain qualified, and the notices do not establish an exact accession date.")
VERSCHOOR = ("A 1968 report of the Albany dean's talk names Irving Verschoor and reports work with British "
             "intelligence and OSS, with no date or order for either. SUNY independently identifies the initialized "
             "name as a dean. The wartime literal and the retrospective report are leads, not proof of his immediate "
             "preceding affiliation or of a particular airfield or prior job.")
VESELIN = ("A May 1946 newspaper account preserved by the Reagan Library names Joseph Veselinovich, a St. Louis "
           "resident born in Yugoslavia, as a wartime OSS lieutenant. A January 1942 literal records the same "
           "name and Yugoslav nativity. Neither resolves the shared index field with a differently named lieutenant "
           "in Box 633; the padded comparison missed. The literal is not attached without independent original identifiers.")

ROWS = {
    26:row("Francis C Verger","Francis and Frank variants did not link the initialized index name to a dated civilian or military appointment. Earlier and later namesakes supply no signed bridge.","Retrieve the signed full name and pre-service work statement."),
    27:row("George W Verghis","The NPS account and Greek Operational Group memorial corroborate this exact distinctive officer. They describe wartime OSS service, not an earlier employer. The padded Army comparison missed and the March 1941 literal is not identified independently.","Compare first Army and OSS orders and original employment papers.",prior=H),
    28:row("Henri L Vergon","The print gives S/Lt and French. French search variants did not identify a dated position, unit or verified full signed name.","Consult original French or Allied appointment records and the OSS jacket; do not expand the middle initial."),
    29:row("George M Verhaeghe",VERHAEGHE,"Retrieve signed commission and OSS transfer orders and a dated work record.",prior=Q,identity=H),
    30:row("Joseph P Verkamp",VERKAMP,"Obtain University of Cincinnati and Ohio State attendance records, the first active-duty order and the exact OSS start.",prior=H,old=DONE),
    31:coded("Robert L Verlin","The April 1942 protected Army card records the photographer category. A newspaper image credit or a same-name military listing does not identify his studio, date the work or establish an OSS transition.","Find the original work statement and independently identified studio or employer records."),
    32:coded("Robert J Vermillion","The protected April 1943 Army card records the checkers category. Civil-directory and military namesakes do not identify his employer or the type of work being checked.","Retrieve his signed previous occupation and employer statement."),
    33:row("Frank Vernon","Two exact Army literals give different intake dates and job categories. The unnumbered filing and common name do not select between these or other civilians.","Find the signed full name and at least two independent wartime identifiers.",status=ID),
    34:coded("Robert L Vernon","A protected September 1942 Reserve card records salespersons. Seven other initialized Army literals cannot be combined with it. Reserve enrollment does not establish active duty or name the firm.","Keep separate from Frank Vernon and homonyms; check signed active-duty and employer records."),
    35:row("Joseph R Verreault","Exact and French-Canadian variant results did not independently link a dated earlier workplace to the initialized filing.","Request a signed full name and original documented employment or military assignment."),
    36:row("Robinson Verrill",VERRILL,"Find original law partnership dates and military accession and OSS transfer orders; do not infer modern firm names or an uninterrupted practice.",prior=Q,old=PREWAR,identity=H,status=EMPLOYER),
    37:row("Margaret Verrnay",VERNAY,"Look for an original 1939 Washington directory or appointment and the signed OSS form. Do not borrow a relative's foreign-service employment.",identity=H,status=ARCHIVE),
    38:row("Irving A Verschoor",VERSCHOOR,"Seek contemporaneous U.S. and Allied appointment records, the signed middle name and dated civilian employment. Check whether the Army literal belongs to the same person.",identity=Q,status=ID),
    39:row("Marcel Verzeano",VERZEANO,"Request internship and residency registers, the start and transfer dates for military work, and relief staff appointment records before asserting an employer or immediate military predecessor.",prior=H,old=OCC,status=DONE),
    40:row("Joseph Veselinovich",VESELIN,"Compare both original jackets and the signed commission and protected field; never transfer the other lieutenant's record or assign this literal.",prior=CON,old=CON_STATUS),
}
FIELDS={28:("S/Lt","French"),29:("1st Lt",""),30:("Pfc",""),36:("Lt Col",""),39:("Capt",""),40:("2nd Lt","")}
PINS={(PAGE,r):("name_agrees",d,c,k) for r,d,c,k in (
    (30,"1942-10-28","993",RES),(31,"1942-04-16","056",ENTRY),(32,"1943-04-14","103",ENTRY),
    (34,"1942-09-28","175",RES),(39,"1943-12-11","026",ENTRY),
)}
LITERAL={(PAGE,r):n for r,n in {27:1,29:1,30:1,31:1,32:1,33:2,34:8,38:1,39:1,40:1}.items()}
MISSES=frozenset({(PAGE,27),(PAGE,29),(PAGE,40)})
GOV="https://www.govinfo.gov/content/pkg/SERIALSET-10847_00_00-163-1768-0000/pdf/SERIALSET-10847_00_00-163-1768-0000.pdf#page=6"
SANFORD="https://richesmi.cah.ucf.edu/sanford_herald/files/original/"


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=482",archival_identifier="RG 226, Entry A1-224, Box 803",
               locator="Printed p. 482 rows 26–40; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 803 protected comparisons and bounded initialized-name leads."),
          dict(tech,key=P+"tech",locator="Reserve enrollment, Army entry, and dated category observations are distinct."),
          dict(codes,key=P+"codes",locator="Civilian occupation categories, not employer names or work dates."),
          dict(codes,key=P+"nativity",stable_url=codes["stable_url"]+"#page=160",locator="PDF image 160: wartime nativity code N8, Yugoslavia.")]
    for k,key in (("case","verrill-court-opinion-b984"),("obit","verkamp-obituary-b984"),("nps","nps-george-verghis-b984"),
                  ("fry","varian-fry-verzeano-b984")):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,publisher,dated,loc,quality in (
        ("afs-dir","https://scvhistory.com/scvhistory/files/ra3101/ra3101.pdf#page=64","Directory of the American Field Service Association",
         "American Field Service Association","Santa Clarita Valley History In Pictures","1931-09","PDF image 64: Verrill's name, lawyer occupation, and named Portland firm.",B),
        ("afs-roster","https://www.gwpda.org/memoir/AFShist/AFS3l9.htm","History of the American Field Service in France, Appendix G",
         "American Field Service members","Great War Primary Documents Archive","1920","Verrill, Robinson: wartime volunteer roster, S.S.U. 3.",C),
        ("afs-bulletin","https://the-afs-archive.org/files/item/item_AFSB35.pdf#page=4","American Field Service Bulletin: Present Activities of Former A.F.S. Men",
         "American Field Service","The AFS Archive",None,"PDF image 4: Robinson Verrill, S.S.U. 3, subsequently 2nd Lieutenant, Field Artillery.",A),
        ("air",GOV,"Congressional Serial Set: War Department correspondence concerning Enid M. Albertson",
         "U.S. War Department","U.S. Government Publishing Office","1942-12-16","PDF image 6: 16 December endorsement, I Troop Carrier Command, identifying Maj. Robinson Verrill, Air Corps; prior paragraph identifies him as a lawyer.",A),
        ("maine","https://lldc.mainelegislature.org/Open/LegRec/_93/House/LegRec_1947-02-27_HP_p0315-0329.pdf#page=11",
         "Maine Legislative Record, House, February 27, 1947","Maine House of Representatives","Maine State Law and Legislative Reference Library",
         "1947-02-27","Printed p. 323: Col. Robinson Verrill; corroborates rank context, not employment.",A),
        ("museum","https://www.museedelaresistanceenligne.org/media11542-Photo-de-membres-du-Comit","Photo de membres du Comité américain de secours à la gare de Cerbère, 6 septembre 1941",
         "Murel","Musée de la Résistance en ligne","1941-09-06","Photograph caption and Verzeanu/Verzeano biographical note, documenting alternate spelling and Maurice Rivière.",B),
        ("memoir","https://www.varianfry.org/ebel_memoir_en.htm","An Unsentimental Education","Miriam Davenport Ebel",
         "Varian Fry Institute","1998","First-person account of the Marseille relief team; identifies Verzeano as the team's physician.",C),
        ("self","https://yearthatmattered.com/verzeano_en.htm","Biographical note and history of his association with the Varian Fry mission in Marseille",
         "Marcel Verzeano","And a Year That Mattered project",None,"Biographical note: 1936 Pisa degree, French Armed Forces, New York internship and residency, U.S. Army Medical Corps.",C),
        ("uci","https://www.reg.uci.edu/catalogue/1969-1970Catalogue.pdf#page=20","UC Irvine General Catalogue, 1969–1970",
         "University of California, Irvine","UC Irvine Registrar","1969","PDF image 20: faculty listing records the University of Pisa medical degree, without year.",B),
        ("lat","https://www.latimes.com/archives/la-xpm-1997-06-05-me-258-story.html","Man Honored for Saving Jews in War",
         None,"Los Angeles Times","1997-06-05","Interview and relief chronology identify Verzeano's 1940 role in Marseille.",C),
        ("roster","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=87","OSS Special Operations award materials: roster",
         "Office of Strategic Services","National Archives and Records Administration",None,"104-10165-10120, PDF image 87; 1st Lt George M. Verhaeghe entry.",A),
        ("pier21","https://508pir.org/pdf_files/Dutch_Immigrant_and_WWII_Spy_Rev_Arie_Bestebreurtje.pdf#page=2",
         "A Dutch immigrant and WWII veteran: Arie Bestebreurtje",None,"Canadian Museum of Immigration at Pier 21 (copy hosted by 508 PIR history site)",None,
         "PDF image 2: George Verhaeghe from Indiana; independent wartime identity corroboration.",B),
        ("greek","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=5",
         "Greek Operational Group (OSS) Soldier Monument",None,"American War Memorials Overseas",None,
         "Memorial roster: George W. Verghis; does not establish earlier service.",B),
        ("osu","https://cbe.osu.edu/sites/default/files/uploads/1951_annual_report_0.pdf#page=10","Ohio State chemical engineering alumni report, 1951",
         None,"Ohio State University","1951","PDF image 10: same-name Joseph P. Verkamp entry, an education lead only.",B),
        ("vernay1939",SANFORD+"2f6adce9281fba09ccb124fa9bd51b6f.pdf#page=4","The Sanford Herald: Social Lights",None,
         "The Sanford Herald / UCF RICHES","1939-12-30","PDF image 4: Margie Vernay identified in a Washington position, with no employer named.",C),
        ("vernay1943",SANFORD+"e0e50bcd9835f08f16724d4e1a999e69.pdf#page=4","The Sanford Herald: Miss Margaret Vernay Engaged To Marry",None,
         "The Sanford Herald / UCF RICHES","1943-02-26","PDF image 4: name as printed and OSS employment context, not an exact start date.",C),
        ("vernay-obit",SANFORD+"b388bb57205f13c4bb16f417bf09ab6e.pdf#page=12","The Sanford Herald: Margaret Vernay Jewett obituary",None,
         "The Sanford Herald / UCF RICHES",None,"PDF image 12, printed p. 13A: corroborates spelling and wartime OSS connection.",C),
        ("spotlight","https://webapps.bethlehempubliclibrary.org/spotlight/years/1968/1968-11-28.pdf#page=16","The Spotlight: report of cooperative extension annual meeting",
         None,"Bethlehem Public Library","1968-11-28","Printed p. 16: Verschoor's recollections of airfield volunteering and work with British intelligence and OSS, undated.",C),
        ("suny","https://archives.albany.edu/description/catalog/ua671","Department of Information Studies Records",None,
         "University at Albany Libraries, Special Collections",None,"UA 671: names Irving A. Verschoor as first dean; postwar identity context only.",B),
        ("sun","https://www.reaganlibrary.gov/public/2022-06/40-302-12010044-OA11518-007-2019.pdf#page=66","New York Sun coverage of the Mihailovich commission of inquiry",None,
         "New York Sun, clipping held by Ronald Reagan Presidential Library","1946-05-17","PDF image 66: Joseph Veselinovich's reported wartime rank and place of origin; identity corroboration only.",C),
    ):
        docs.append(source(P+k,url,title,creator,publisher,dated,loc,quality))
    orgs=[existing_from(db,old,k) for k in ("university-cincinnati-b984","centre-americain-secours-b984","verrill-hale-booth-ives-b984","us-army-b984")]
    orgs.extend(existing_org(db,P+k,oid) for k,oid in (
        ("afs","393fb75c-520a-5a51-91d6-0df0f0983f58"),("air-org","27378252-f855-504f-b916-d3fb6fb40fd0"),
        ("army-med","684d8dc3-57fe-51f0-88a2-084514015c8f")))
    for k,name,kind,sector,city,region,country,note in (
        ("pisa","University of Pisa Medical School","medical school","academia_and_research","Pisa","Tuscany","Italy",
         "Period medical school named by the degree holder and the UC Irvine catalogue; not an employer."),
        ("french-forces","French Armed Forces","armed forces","military",None,None,"France",
         "Broad designation in the first-person chronology; branch and unit were not stated."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    extra={
        30:[result("us-army-b984","Army of the United States, Enlisted Reserve Corps","Enlisted Reserve Corps enrollee","military_assignment","high",A,
                   "Reserve enrollment October 28, 1942. Later active-duty and OSS orders not seen.",EARLY,
                   "The matched Army card records Verkamp's Enlisted Reserve Corps enrollment in October 1942.",
                   "A Reserve enrollment is neither an active posting nor proof of the immediate predecessor unit.",("army",),("tech","obit"),start="1942-10-28")],
        36:[result("afs","American Field Service, S.S.U. 3","First World War volunteer","volunteer","high",C,
                   "Listed in the 1917 roster; later field artillery grade noted separately.",EARLY,
                   "The historic roster lists Robinson Verrill in American Field Service section S.S.U. 3.",
                   "Volunteer service during the First World War; the AFS bulletin distinguishes his subsequent military grade.",("afs-roster","afs-bulletin"),("afs-dir",),start="1917"),
            result("air-org","Air Corps, Headquarters I Troop Carrier Command","Army Air Corps major","military_assignment","high",A,
                   "Documented December 16, 1942; exact first posting and subsequent transfer not established.",OPEN,
                   "A December 1942 Army endorsement identifies Major Robinson Verrill in the Air Corps at I Troop Carrier Command.",
                   "Wartime branch and then-current rank are documented, but the record does not state their relationship to OSS accession.",
                   ("air",),("maine",),location=("Indianapolis","Indiana","United States"))],
        37:[result(None,None,"Washington position (employer and duties unstated)","unknown","medium",C,
                   "Social-column observation December 1939; no employment interval or title reported.",EARLY,
                   "A December 1939 Sanford Herald column lists Margie Vernay as holding a position in Washington, D.C.",
                   "A likely earlier work observation, not proof of a paid appointment, any particular agency, or a last civilian employer.",
                   ("vernay1939",),("vernay1943","vernay-obit"),location=("Washington","District of Columbia","United States"))],
        38:[result(None,None,"Airfield volunteer (qualified recollection)","volunteer","medium",C,
                   "Recalled as a youth activity in 1968; years and relation to OSS undated.",OPEN,
                   "A 1968 newspaper account of Irving Verschoor’s talk reports helping at airfields on Long Island when young.",
                   "The airfields, ages, duties and interval are unspecified; the indexed identity and sequence are qualified.",
                   ("spotlight",),("suny",),location=(None,"New York","United States"))],
        39:[result("pisa","University of Pisa","Medical student; M.D. in 1936","student","high",C,
                   "His chronology dates the degree to 1936; study start unknown.",EARLY,
                   "Verzeano dates his University of Pisa medical degree to 1936; the UC Irvine catalogue independently gives the same medical school.",
                   "Education only. The catalogue corroborates the school, while his own chronology supplies the year.",("self","uci"),start=None,end="1936",
                   location=("Pisa","Tuscany","Italy")),
            result("french-forces","French Armed Forces","Wartime military service (branch unstated)","military_assignment","medium",C,
                   "1939–40 as reported in his autobiographical chronology.",EARLY,
                   "Verzeano's biographical note records French Armed Forces service in 1939 and 1940.",
                   "No original unit, branch or duty station is identified. This interval preceded the later U.S. Army accession.",("self",),("museum",),start="1939",end="1940"),
            result(None,None,"Hospital intern and resident (institutions unreported)","professional_affiliation","high",C,
                   "Reported during 1942 and 1943; start and end dates for individual posts unverified.",EARLY,
                   "Verzeano's chronology places his internship and residency in New York City hospitals in 1942 and 1943.",
                   "The names and terms of the hospitals are not stated; the chronology places training before his military service, not necessarily immediately before OSS.",
                   ("self",),("uci",),start="1942",end=None,location=("New York","New York","United States")),
            result("army-med","United States Army Medical Corps","Military medical service","military_assignment","high",C,
                   "He reports Medical Corps service from 1943. The separate Army card dates intake to December 11, 1943.",
                   OPEN,"The autobiographical chronology identifies U.S. Army Medical Corps service beginning in 1943.",
                   "The Army card establishes intake, not the effective date of appointment to that corps or the sequence into OSS.",
                   ("self","army"),("tech",),start="1943")],
    }
    # Assemble accepts organization aliases as unprefixed addition keys only.
    orgs.append(dict(existing_from(db,old,"us-army-b984"),key=P+"us-army-b984"))
    refs={27:("nps","greek"),29:("roster","pier21"),30:("obit","osu"),36:("case","afs-dir","afs-roster","afs-bulletin","air","maine"),
          37:("vernay1939","vernay1943","vernay-obit"),38:("spotlight","suny"),39:("museum","memoir","self","uci","lat","fry"),40:("sun","nativity")}
    alias={37:["Margaret Vernay","Margie Vernay","Margaret Vernay Jewett"],39:["Marcel Verzeanu","Maurice Rivière"]}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],alias.get(r),v[5],v[6],
              (("army","tech","codes") if (PAGE,r) in set(PINS)|set(LITERAL)|MISSES else ())+refs.get(r,()),extra.get(r,[]))
           for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 803 legal chronology, medical training, and identity review")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,stem,category in ((31,"robert-l-verlin","photographers"),(32,"robert-j-vermillion","checkers"),
                            (34,"robert-l-vernon","salespersons"),(39,"marcel-verzeano","physicians and surgeons")):
        note=ROWS[r][5]
        timing="This category dates to Army intake or Reserve enrollment, not the start or end of any employment."
        amend("affiliations",f"{stem}-occupation-b984-row{r}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="unknown",employer_name_status=None,date_precision=timing,research_notes=note)
        cite(f"occupation-{stem}-b984-row{r}",f"The Army card dated {PINS[(PAGE,r)][1]} records the civilian category: {category}.",
             note,timing,("army","codes"),("tech",))
        cite(f"identity-{stem}-army-b984-row{r}",note,note,timing,("index","army"),("tech","museum","self") if r==39 else ("tech",))
    amend("affiliations","joseph-verkamp-cincinnati-student-b984",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="University study before reported 1943 active service; last attendance date unknown.",research_notes=VERKAMP)
    cite("last-civilian-joseph-verkamp-student-b984",
         "His obituary reports engineering study at the University of Cincinnati before he entered Army service.",
         VERKAMP,"October 1942 documents Reserve enrollment; it does not contradict a separate 1943 active-service transition.",
         ("obit",),("army","tech","osu"))
    cite("identity-joseph-p-verkamp-army-b984-row30",VERKAMP,VERKAMP,"The Army observation is Reserve enrollment only.",
         ("index","army","obit"),("tech",))
    amend("affiliations","robinson-verrill-law-firm-b984",identity_confidence=H,claim_confidence="high",publication_status="published",
          start_date=None,end_date=None,date_precision="Documented in a 1928 court opinion and a September 1931 directory; tenure endpoints unknown.",research_notes=VERRILL)
    cite("other-pre-oss-robinson-verrill-law-firm-b984","A federal court opinion and an American Field Service Association directory name Robinson Verrill at Verrill, Hale, Booth & Ives in Portland.",
         VERRILL,"An earlier named employer, not necessarily the firm immediately preceding military or OSS service.",
         ("case","afs-dir"),("air","maine"),claim_confidence="high",publication_status="published")
    amend("affiliations","marcel-verzeano-american-rescue-center-b984",research_notes=VERZEANO,
          role_title="Relief staff member and physician",
          date_precision="Active by August 1940 in the first-person account and documented on September 6, 1941; no contract dates.")
    cite("other-pre-oss-marcel-verzeano-rescue-center-b984","Accounts by Verzeano and a colleague identify his relief and physician roles in Marseille; the museum identifies him in a September 1941 staff photograph.",
         VERZEANO,"The Marseille organization is distinct from its U.S. sponsor; paid employment and the immediate OSS predecessor remain unverified.",
         ("self","memoir","museum"),("lat","fry"))
    note=ROWS[27][5]
    cite("identity-george-verghis-greek-og-b984",note,note,"The sources date OSS association, not earlier civilian employment.",
         ("index","nps","greek"),("army",))
    identity={
        29:(A,"high","published",("index","roster","pier21")),
        36:(A,"high","published",("index","air","case","afs-dir","maine")),
        37:(C,"high","published",("index","vernay1943","vernay-obit","vernay1939")),
        38:(C,"medium","publish_qualified",("index","spotlight","suny")),
        40:(C,"conflicting","conflicting",("index","sun","army","nativity")),
    }
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        if status in {ARCHIVE,ID,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box803_documentary_review",
                 query_text=f'"{name}": Box 803 p. {PAGE}/{r}; identity variants, dated prior affiliations and wartime orders.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or (PAGE,r) in MISSES))
        if r in identity:
            quality,grade,visibility,support=identity[r]
            batch["claims"].append(dict(key=P+f"identity-{r}",person_id=u["person_id"],claim_type="identity",
                claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="The dated identity sources do not establish the exact OSS transfer or accession.",
                source_quality=quality,claim_confidence=grade,publication_status=visibility,
                sources=[dict(source_key=P+k) for k in support]))
    pair=db.execute("""SELECT DISTINCT l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
                       WHERE (s.source_page=482 AND s.source_row_number=40) OR (s.source_page=384 AND s.source_row_number=17)""").fetchall()
    if len(pair)!=2:
        raise ValueError("The cross-box shared-field records must remain separate.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={(PAGE,r):PrintedRow(v[0],v[1],*FIELDS.get(r,("",""))) for r,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_misses=MISSES,shared_misses=frozenset({(PAGE,40)}))
    literal=scan_name_leads_bounded(archive,{"veselinovich":NameProbe(("VESELINOVICH","JOSEPH"))})["veselinovich"]
    if literal.saturated or [c.nativity_code for c in literal.leads]!=["N8"]:
        raise ValueError("Veselinovich's independent literal nativity observation changed.")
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
