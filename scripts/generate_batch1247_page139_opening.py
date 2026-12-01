"""Review page 139 Army fields, independently corroborated careers and held leads."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 139, "2026-12-01", "b1247-p139-open-"
REVIEWER = "Before OSS: page 139 opening and the Fàbrega maritime and military sequence"
OUT = ROOT / "research/evidence-page139-opening_batch-1247_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1247_page139_opening.csv"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
REVISTA = ("https://pandora.irla.cat/pandora/high.raw?attachment="
           "19460315-La+Nostra+Revista+%5BCiutat+de+M%C3%A8xic%2C+1946-1954%5D.pdf"
           "&id=0000205863&name=00000001.original.pdf#page=")
CIA = "https://www.cia.gov/resources/csi/static/Roderick-Steve-Hall.pdf#page=24"
CASES = {
    1:Case("Arlo L Evans",224,"110543","097",occupation="Managers and officials, not elsewhere classified",image=171,
           extra="The May 1943 Army entry is as a private. The later staff-sergeant index grade is not his civilian title."),
    2:Case("Charles H Evans",224,"270143","118",occupation="General industry clerks",image=171,
           extra="42 literal first-and-family names give H.; only the matched exact nonshared field clears this review. Other newspaper namesakes were not used."),
    3:Case("Clarence Evans Jr.",224,"231142","101",occupation="Bookkeepers and cashiers, except bank cashiers",image=171,
           extra="The Army record includes Jr. and supplies an additional middle marker. Do not apply that marker as an index correction."),
    7:Case("James L Evans",224,"050842","893",occupation="Metal-product fabrication, not elsewhere classified",image=174,
           extra="Forty literal names give L.; the exact nonshared field is the basis for attributing the category. It names no trade specialty or firm."),
    9:Case("Jesse L Evans",224,"110242","002",alignment="name_conflict",
           extra="The exact field returns another name. Seven first-and-family-name leads with L. do not repair the conflicting original."),
    13:Case("Paul R Evans",225,"140843","964",extra="The residual manufacturing group does not identify a usable prior occupation, trade or employer."),
    14:Case("Ralph Evans",225,"211042","693",extra="There are 75 literal name candidates and no printed middle information."),
    18:Case("Robert K K Everest",225,"170842","992",layout=RESERVE,
            extra="The separate Army rendering gives one K. and a Jr. suffix; neither is entered as an index correction."),
    20:Case("Raymond E Evers",225,"070743","513",occupation="Miscellaneous-product manufacturing, not elsewhere classified",image=174,
            extra="The printed T/5 grade is not asserted to be the July 1943 entry grade."),
    21:Case("Leonard C Everson",225,"091242","992",layout=RESERVE,occupation="Student",image=304,
            extra="The only literal name supplies C.; the reserve-entry code gives no school, degree or paid work."),
    29:Case("Dale E Eyer",225,"011043","583",occupation="Mechanics and repair workers, not elsewhere classified",image=175,
            extra="No garage, industry or employer is inferred from the residual classification."),
    30:Case("Earl Ezzell",225,"081045","144",alignment="name_conflict",
            extra="Do not attribute any occupation or late wartime entry from this different-name card."),
    31:Case("Salvador Fabrega",226,"310743","068",extra="The exact Army card agrees with the index field; it is not a crosswalk to the different field reprinted in the CIA study."),
    32:Case("Anthony J Facciolo",226,"200243","134",occupation="Shipping and receiving clerks",image=171,
            extra="The dated Army card does not identify the local employer or specific shipping role."),
    37:Case("Hubert F. Fagan",226,"140742","932",occupation="Construction occupations, not elsewhere classified",image=174,
            extra="The Army category does not identify a construction trade, employer or a particular jobsite."),
    46:Case("Donald C Fairbairn",226,"080443","485",occupation="Welders and flame cutters",image=174,
            extra="The T/Sgt. original is not assigned any occupation from the unrelated William Fairbairn. The category does not name a firm."),
}
PRESS = {
    2:("sn82014085/1942-08-11/ed-1/?sp=10",),
    7:("sn85059872/1942-04-18/ed-1/?sp=3",),
    9:("sn83045462/1943-02-21/ed-1/?sp=22",),
    13:("sn83045462/1940-03-31/ed-1/?sp=46",),
    43:("sn85060004/1937-01-25/ed-1/?sp=18","sn85060004/1937-01-21/ed-1/?sp=24"),
}
CONTEXT = {
    3:("EVANS CLARENCE L JR","231142","101","PVT"),
    18:("EVEREST ROBERT K JR","170842","992","PVT"),
    31:("FABREGA SALVADOR","310743","068","PVT"),
    34:("FAFARD PAUL J","070239","595",""),
}
HOLDS = {
    8:("Jean M Evans",224,W,"Jean M. Evans, Major; wartime Army and other service rosters, earlier employment.",
       "One of three literal Army candidates gives M. Neither it nor the wartime same-name notices independently link the printed Major to a dated first assignment.",
       "Obtain signed M., branch and commission dates before attaching an Army or civilian role.",()),
    15:("Ruth E Evans",225,W,"Ruth E. Evans; keep the first original, locality and employer separate.",
       "Two of six literal Army names give E. Both unnumbered Box 225 filings use the same name; neither identifies one of the Army leads. No employment is carried from the adjacent original.",
       "Compare the two independent originals for signed names, dated appointments and a second distinguishing identifier.",()),
    16:("Ruth E Evans",225,F,"Ruth E. Evans; keep the second original and its newspaper leads separate.",
       "Two of six literal Army names give E. Date and office are not confirmed for either printed filing. The prior newspaper candidates do not independently establish an identity, and were not used to assign a career.",
       "Inspect both originals and the saved newspaper pages; do not merge or assign an employer until the dated identities can be distinguished.",()),
    27:("John E Exter",225,W,"John E. Exter / John Exter; academic and early Federal Reserve chronology.",
       "No literal Army name hit. A documentary study dates the economist John Exter’s study and Federal Reserve service, but does not establish an independent wartime link to the unnumbered OSS John E. filing.",
       "Verify signed full E., appointment date and wartime personnel description; seek a dated employer source for that person rather than backfilling the economist’s biography.",
       ("exter-paper",)),
    34:("Paul J Fafard",226,W,"Paul J. Fafard; padded-field and rare-name lead, compare entry and birth-era markers.",
       "The exploratory padded field yields the single agreeing literal name. The reported 1939 entry has blank grade and the birth-year code does not fit the recorded date as an adult entry. This does not qualify as an exact field or chronological job match.",
       "Review the full original name and identifier and compare a dated military record before applying the code or service date.",()),
    43:("Ralph E Fair",226,F,"Ralph E. Fair / Ralph Emerson Fair Sr. and Jr.; Texas city directory, oil business, and WWII appointments.",
       "The period Dallas directory names Ralph E. Fair Inc. in an employee entry, and municipal history identifies the older oilman. Four of seven literal Army records give E.; the unnumbered OSS original does not select one or independently identify the oilman. His son’s biography is not evidence for the father’s OSS service.",
       "Obtain the signed full E., dated wartime role and separate geographic or birth-era evidence to distinguish the oilman from other same-name men. Check the saved 1937 pages when available. Do not add to Oil Companies on this evidence.",
       ("fair-dir","fair-city","fair-jr")),
}


def details(db,started,completed):
    refs=(
        ("fab-interview",REVISTA+"29","Salvador Fàbrega, paracaigudista català","J. M. Poblet",
         "La Nostra Revista; Memòria Esquerra digital archive","1946-03-15",
         "PDF image 29 onward; February 1946 interview recounts prewar shipping and Toulouse kitchen placement",C),
        ("fab-ship",REVISTA+"31","Salvador Fàbrega, paracaigudista català — continuation","J. M. Poblet",
         "La Nostra Revista; Memòria Esquerra digital archive","1946-03-15",
         "PDF images 31–32 (printed pp. 111–112); voyage aboard Robert Luckenbach before US Army entry",C),
        ("fab-cia",CIA,"Roderick ‘Steve’ Hall, appendix: Fàbrega statement",None,
         "CIA Center for the Study of Intelligence","1945-05-29",
         "PDF image 24; reprinted first-person statement, one protected digit differs from the index",A),
        ("fab-nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",None,
         "Tacoma section, notes 92–102; wartime OSS identifies Sgt. Salvadore Fabrega as interpreter",A),
        ("fab-vila","https://www.vilaweb.cat/noticies/salvador-fabrega-el-figuerenc-condecorat-pels-eua-per-haver-se-infiltrat-rere-les-linies-nazis/",
         "Salvador Fàbrega, el figuerenc condecorat pels EUA","Martí Crespo","VilaWeb","2026-05-29",
         "Career paragraphs; interpreter, Spanish Civil War and reported French Foreign Legion; US entry year differs from exact Army card",C),
        ("fab-cte","https://pares.mcu.es/ParesBusquedas20/catalogo/autoridad/139174","Compañía Trasatlántica Española",
         "Ministerio de Cultura","Portal de Archivos Españoles",None,"Corporate authority; historical name and activity only",A),
        ("fab-museum","https://www.mmb.cat/blog/recerca/digitalizacion-de-un-fondo-sobre-las-tripulaciones-de-la-compania-trasatlantica-espanola/",
         "Digitalización de un fondo sobre las tripulaciones de la Compañía Trasatlántica Española",
         "Museu Marítim de Barcelona","Museu Marítim de Barcelona","2015-03-12",
         "Archive announcement; records include personnel registers through approximately 1936; no name-bearing page inspected",B),
        ("fab-copa","https://www.lavozdelarepublica.es/2024/05/salvador-fabrega-un-heroe-catalan.html",
         "Salvador Fàbrega: un héroe catalán",None,"La Voz de la República","2024-05",
         "Later account mentions Copacabana; appointment, duties and chronology remain unverified","D_correlative_or_secondary"),
        ("fair-dir","https://texashistory.unt.edu/ark:/67531/metapth806916/m1/1254/",
         "Dallas City Directory, 1934–35",None,"University of North Texas, Portal to Texas History","1934",
         "Image 1254; secretary's employer is Ralph E. Fair Inc.; not an OSS identity record",C),
        ("fair-city","https://www.fairoaksranchtx.org/DocumentCenter/View/2057/FOR-2018-2019-Budget-FINAL#page=22",
         "Fair Oaks Ranch FY 2018–2019 budget, community profile","City of Fair Oaks Ranch","City of Fair Oaks Ranch","2018",
         "Image 22, community history; identifies Ralph Fair Sr. as an oilman in the 1930s",B),
        ("fair-jr","https://www.legacy.com/us/obituaries/sanantonio/name/ralph-fair-obituary?id=55285258",
         "Ralph Emerson Fair, Jr.",None,"San Antonio Express-News","2024",
         "Biography distinguishes the son born in 1933 from Ralph Emerson Fair Sr.; not an OSS reference",C),
        ("exter-paper","https://sites.krieger.jhu.edu/iae/files/2021/10/The-Currency-Board-Debate-of-the-1940s-1960s.pdf#page=27",
         "The Currency Board Debate of the 1940s–1960s",None,"Johns Hopkins Institute for Applied Economics","2021-10",
         "Image 27; John Exter biographical outline, credentials and Federal Reserve dates; does not link the indexed person",C),
    )
    docs=[source(P+k,*values) for k,*values in refs]
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("legion","1a41cf2e-f9b1-554e-b5d9-db1dc4193761","French Foreign Legion"),
    )]
    orgs.extend(dict(key=P+k,canonical_name=n,historical_name=h,organization_type=t,sector=s,
                     country=c,city=city,aliases=a,normalization_notes=note) for k,n,h,t,s,c,city,a,note in (
        ("cte","Compañía Trasatlántica Española","Compañía Trasatlántica","shipping company","business_and_industry",
         "Spain","Barcelona",["Companyia Transatlàntica de Barcelona","Compañía Transatlántica"],
         "PARES corporate authority 139174; retains the source’s prewar Catalan wording on the affiliation; distinct from the French line."),
        ("republic","Spanish Republican forces","Spanish Republican forces","military","military",
         "Spain",None,[],"Broad designation; does not infer an exact named unit from campaign or duties."),
        ("maison","Maison des Étudiants (Toulouse)","Maison des Étudiants","hostel or student residence","unknown",
         "France","Toulouse",[],"Source names a kitchen placement; legal operator, salary and dates unknown."),
        ("luck","Robert Luckenbach","Robert Luckenbach","merchant vessel","business_and_industry",
         None,None,[],"Vessel, not a corporate employer or proof of formal merchant-marine enlistment."),
    ))
    docs_by_row={r:(n,b,prior,1,"ambiguous",I,None,match,f"Box {b}: {follow}",("army",*context),[])
                 for r,(n,b,prior,query,match,follow,context) in HOLDS.items()}
    docs_by_row[31]=("Salvador Fabrega",226,W,1,"high_confidence","documented_prewar_employer_found",
        ["Salvador Fàbrega","Salvador Fàbrega i Llauradó","Salvadore Fabrega"],
        "The exact nonshared field and distinctive name on the July 1943 Army card agree with the OSS index. The 1945 first-person statement reprinted by CIA has the same distinctive name but one different protected digit; the NPS wartime history and Poblet interview independently link the man and his OSS interpreter role. The discrepant field is not adopted as a replacement.",
        "Box 226: compare the original 1945 signed statement, exact Army orders, first OSS assignment and Barcelona crew registers. Seek Toulouse and Robert Luckenbach staffing records, and resolve the later New York nightclub and initial entry-date claims.",
        ("army","tech","fab-cia","fab-nps","fab-copa","fab-museum"),[
            result("cte","Companyia Transatlàntica de Barcelona","Maritime interpreter","employment","high",C,
                   "Documented before the Spanish Civil War and reported in post in July 1936","documented_prewar",
                   "Salvador Fàbrega worked as an interpreter for the Barcelona-based Compañía Trasatlántica before his Spanish Civil War service.",
                   "The 1946 profile based on a personal interview and the later reporting agree on the employer and work. Exact contract dates and any later employer are not inferred.",
                   ("fab-interview","fab-vila"),("fab-cia","fab-cte","fab-museum"),field="named",location=("Barcelona",None,"Spain")),
            result("republic","Fronts de l’Ebre i d’Aragó","Military service for the Spanish Republic","military_assignment","high",C,
                   "Spanish Civil War, 1936–1939; specific start and end unknown","documented_prewar",
                   "Poblet places Fàbrega in Spanish Republican military service on the Ebro and Aragón fronts.",
                   "The reported Civil War assignment precedes exile and US service. It is not the immediate OSS predecessor.",
                   ("fab-interview","fab-vila"),("fab-nps",),location=(None,None,"Spain")),
            result("maison","Maison des Etudiants","Reported kitchen placement","unknown","medium",C,
                   "During his time in France, after the Spanish Civil War and before departure for America","documented_prewar",
                   "Poblet reports that Fàbrega was offered a kitchen place at Toulouse’s Maison des Étudiants and soon left Toulouse.",
                   "This supports a qualified institutional placement. The source does not give a title, salary, formal employment or exact duration.",
                   ("fab-interview",),location=("Toulouse",None,"France")),
            result("legion","Legió Estrangera francesa","Reported French Foreign Legion service","military_assignment","medium",C,
                   "Reported during exile in France; date and unit unconfirmed","documented_prewar",
                   "Martí Crespo reports that Fàbrega served in the French Foreign Legion before reaching the United States.",
                   "The near-contemporary interview describes time in France but does not independently corroborate the Legion assignment. Accounts of arrival across the Atlantic disagree on year.",
                   ("fab-vila",),("fab-interview",),location=(None,None,"France")),
            result("luck","Robert Luckenbach","Reported wartime voyage aboard merchant vessel","unknown","medium",C,
                   "Wartime; described after Pearl Harbor and before United States Army induction","documented_prewar",
                   "Poblet’s interview places Fàbrega aboard the merchant ship Robert Luckenbach before US Army entry.",
                   "The voyage is not treated as a named employer or as proof of job title, compensation, formal crew enrollment or uninterrupted prior employment.",
                   ("fab-ship",),("fab-nps",)),
            result("army-us","exèrcit nordamericà","United States Army enlistment and early training","military_assignment","high",A,
                   "Exact card dated 31 July 1943; earliest service and OSS transfer dates unverified","documented_prewar",
                   "The matching Army entry records Fàbrega as a private in July 1943. His 1946 interview describes Army training before later wartime OSS duties.",
                   "Recent reporting gives 1942 as the enlistment year, while the pinned dated card is July 1943. These may describe different events; neither is used to assert a direct transfer or precise OSS start.",
                   ("army","fab-ship"),("fab-nps","fab-vila")),
        ])
    return assemble(db,started,completed,docs,orgs,docs_by_row,prefix=P,reviewer=REVIEWER,page=PAGE)


def build(db,comparison,census,context,overlap,started,completed):
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=46 or {v["row_in_page"] for v in pending["people"]}!=set(range(1,47)):
        raise ValueError("Update the full 46-profile starting boundary before reusing this batch.")
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (context["payload_sha256"],context["army_records_audited"])!=pin or (
        overlap["entry_page"],overlap["entry_row"],overlap["image"],overlap["first_person_name_agrees"],
        overlap["differing_field_digits"],overlap["wartime_document_date"]
    )!=(139,31,24,True,1,"1945-05-29"):
        raise ValueError("Verify the redacted contrast with the reprinted 1945 statement.")
    for r,expected in CONTEXT.items():
        if expected not in [tuple(x[k] for k in ("name","entry_date_code","occupation_code","grade"))
                            for x in context["matches_by_printed_row"][str(r)]]:
            raise ValueError(f"Recheck literal Army context for {PAGE}/{r}.")
    left,right=db.execute("""SELECT p.person_id,p.possible_duplicate_group FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=? AND s.source_row_number IN(15,16) ORDER BY s.source_row_number""",(PAGE,)).fetchall()
    if left[0]==right[0] or not left[1] or left[1]!=right[1]:
        raise ValueError("Preserve the separate Ruth Evans originals and their shared possible-duplicate group.")
    for r,want in PRESS.items():
        urls=[v for v, in db.execute("""SELECT c.candidate_url FROM candidate_matches c
            JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r))]
        if not all(any(v.endswith(x) for v in urls) for x in want):
            raise ValueError(f"Recheck inaccessible newspaper leads at {PAGE}/{r}.")
    # The pinned census also covers complete compound given names, which
    # are outside the reusable exact-page helper's single-given-name census.
    literal_only=dict(census,counts_by_printed_row={
        k:v for k,v in census["counts_by_printed_row"].items() if k not in {"18","19","26"}
    })
    b,decisions=build_exact_page(db,comparison=comparison,census=literal_only,page=PAGE,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    exact_rows=[r for r in sorted(CASES)]
    extra=details(db,started,completed)
    fab,= [x["person_id"] for x in extra["research_attempts"] if x["key"]==P+"attempt-31"]
    for field in ("person_updates","research_attempts"):
        b[field]=[item for item in b[field] if item["person_id"]!=fab]
    for r,reason,follow in (
        (14,"Exact field agrees with the two printed names, but 75 literal candidates and missing middle data leave this common-name crosswalk provisional.",
         "Verify signed full name, locality and dated duty before reading a work category into the 1942 Army candidate."),
        (18,"Exact field agrees, but the Army card gives one K. and the suffix Jr.; the OSS original gives two K. markings and no suffix.",
         "Compare both originals and school or locality evidence before assigning the 1942 reserve-entry student category."),
    ):
        index=exact_rows.index(r)
        candidate,_,_=decisions[index]
        decisions[index]=(candidate,"plausible",reason)
        a,=[x for x in b["research_attempts"] if x["key"]==P+f"attempt-{r}"]
        u,=[x for x in b["person_updates"] if x["person_id"]==a["person_id"]]
        action=f"Box {CASES[r].box}: {follow}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons="No occupation is assigned from the held candidate.",next_action=action)
    for k,items in extra.items():
        if isinstance(items,list):
            b.setdefault(k,[]).extend(items)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        if row in HOLDS:
            a["query_text"]=f"p. {PAGE}/{row}: "+HOLDS[row][3]
            a["rejection_reasons"]=HOLDS[row][4]
        if row in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[row])} selected saved newspaper page(s) returned HTTP 403; not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(22,16,16):
        raise ValueError("Recheck number of first inspections, cited findings and field decisions.")
    return b,decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context","fabrega-overlap"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
            json.loads(args.context.read_text()),json.loads(args.fabrega_overlap.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
