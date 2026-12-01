"""Close page 139 first inspections; separate mission, household, and wartime roles."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 139, "2026-12-01", "b1248-p139-close-"
REVIEWER = "Before OSS: page 139 closeout, Ewing community service and Fagen's qualified career"
OUT = ROOT / "research/evidence-page139-closeout_batch-1248_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
COUNTS = {4:(202,4),5:(1,0),6:(119,6),10:(7,0),11:(5,0),12:(0,0),17:(723,0),
          19:(0,0),22:(0,0),23:(26,4),24:(26,2),25:(0,0),26:(0,0),28:(0,0),
          33:(0,0),35:(2,0),36:(0,0),38:(0,0),39:(1,1),40:(0,0),41:(0,0),
          42:(2,1),44:(3,1),45:(3,1)}
PRESS = {
    4:("sn82016181/1944-10-20/ed-1/?sp=25","sn83020847/1941-03-06/ed-1/?sp=7","sn87062224/1942-05-15/ed-1/?sp=1"),
    6:("sn94050542/1942-08-14/ed-1/?sp=1","sn83045863/1941-07-12/ed-1/?sp=4"),
    12:("sn83045462/1949-12-03/ed-1/?sp=4",),
    17:("sn83035189/1939-06-15/ed-1/?sp=1","sn92063852/1942-12-26/ed-1/?sp=1","sn82015425/1942-09-08/ed-1/?sp=3"),
}
CONTEXT = {
    5:("EVANS ERNESTINE","051044","PVT","enlistment","993"),
    35:("FAGA ANTHONY","200242","PVT","enlistment","688"),
    39:("FAGGART CLYDE L","151242","PVT","enlisted_reserve_corps","992"),
    42:("FAILS HERMAN C","060142","PVT","enlistment","032"),
    44:("FAIR THEODORE S","020342","PVT","enlistment","074"),
    45:("FAIR WALLACE W","251140","CPL","enlistment","593"),
}
HOLDS = {
    4:("Edward A Evans",224,I,"Edward A. Evans and Edward Evans; padded field, Army exact-name leads and contemporary press.",
       "The exploratory padded comparison gives no hit. Four of 202 literal Army names give A.; three selected wartime newspaper pages were inaccessible. No later war or earlier namesake is a second identity link.",
       "Verify the signed A., service field and dated assignment, then read the selected 1941–44 newspaper articles in context.",()),
    5:("Ernestine Evans",224,I,"Ernestine Evans, wartime Army card, journalist and Coward-McCann editor comparison.",
       "A single literal Army card gives a 1944 entry without a matching field from the OSS index. A published history documents a same-name editor at Coward-McCann, but establishes no wartime identity crosswalk. Neither career is assigned to this unnumbered filing.",
       "Obtain the signed indexed person's birth era, dated appointments and locality before choosing the literary or Army candidate.",("ernestine-mnhs",)),
    6:("Harold A Evans",224,I,"Harold A. Evans, 1941–42 press, signed military field and earlier employment.",
       "Six of 119 literal Army names give A., spanning different dates and grades. The six-character field is outside the tested comparisons, and both selected newspaper pages were inaccessible. No individual career is tied to the original.",
       "Request signed full A., field type, branch and dated first duty. Check the archival press pages only after narrowing the name.",()),
    10:("Margaret Evans",225,I,"Margaret Evans, indexed civilian, H. J. Heinz production worker and earlier civil employment.",
        "There are seven literal Army names and the OSS index specifies civilian. A Heinz history identifies a Margaret Evans in wartime aircraft-parts production, but neither it nor the index gives a crosswalk to the personnel filing. No Heinz role is attributed.",
        "Obtain the signed full name, earlier locality and civil-service assignment, then check the employment file for this woman, not a wartime namesake.",("margaret-heinz",)),
    11:("Myron O Evans",225,I,"Myron O. Evans, Myron Evans, Army field and dated pre-service job.",
        "No exact-field Army hit. Five literal Army names appear, none with O.; another middle initial or an empty middle field is not evidence for the printed O.",
        "Compare the signed O., official service field and dated first posting before using an earlier directory or employer.",()),
    12:("Naomi Evans",225,R,"Naomi Evans, wartime civilian appointment and saved 1949 Washington newspaper pointer.",
        "No literal Army result. The saved postwar newspaper page returned an access error, and an undated or postwar name mention would not date a pre-OSS job.",
        "Review the signed name and first employment details and obtain the 1949 page only as an identity lead.",()),
    17:("William Evans",225,I,"William Evans, exact field, branch and separate locality; selected 1939 and 1942 newspaper leads.",
        "No exact-field Army hit and 723 literal first-and-family-name records. The three selected newspaper pages were inaccessible. Neither uninitialized name matches nor another William Evans filing establish an employer.",
        "Get full name, service field provenance and two dated corroborating identifiers before choosing among the named candidates.",()),
    19:("Anne Therese Evers",225,R,"Anne Therese, Anne Thérèse, Anne T. and Anne Evers; earlier civilian appointment.",
        "No literal compound-name Army result or independently dated earlier role for the complete printed name. A similar European surname or spelling does not establish an alternate identity.",
        "Verify signed full given names, region and earliest posting before attaching a workplace or a spelling variant.",()),
    22:("Barbara J Ewen",225,R,"Barbara J. Ewen, Barbara Ewen; civilian appointment and earlier occupation.",
        "No literal Army result. The unnumbered original specifies civilian but neither it nor a separately dated institutional record establishes a clerkship or an employer.",
        "Get the full signed J., first civil duty and a dated locality or institutional personnel record.",()),
    23:("Donald E Ewing",225,I,"Donald E. Ewing; distinguish the E. and F. originals, first assignment and employer.",
        "Four of 26 literal Army names give E., with different dates and categories. Nothing identifies one as the unnumbered E. filing, and a job for Donald F. or another Ewing is not attributed.",
        "Verify complete E., dated unit and second identifying fact. Compare the signed E. and F. originals without merging.",()),
    24:("Donald F Ewing",225,I,"Donald F. Ewing; distinguish F. from the neighboring E. filing and earlier work.",
        "Two of 26 literal Army records give F., with different dates and civilian categories. Neither shares a protected field with the indexed person; the E. entries supply no corroboration.",
        "Get full signed F., date and place of assignment before deciding between separate candidates.",()),
    25:("Ellen Ewing",225,R,"Ellen Ewing; wartime posting, civilian work, and exclusion of earlier historical namesakes.",
        "No literal Army record or securely linked dated appointment. Civil War–era Ellen Ewing Sherman correspondence is an earlier namesake, not evidence for this filing.",
        "Verify the signed full name, dated duty and workplace; use a separate local or institutional record to identify the indexed person.",("ellen-villanova",)),
    28:("Therese Exton",225,R,"Therese, Thérèse and Theresa Exton; period institutional or government employment.",
        "No literal Army name or authenticated alternate spelling. The Frederick Exton papers and unrelated later references do not identify this filing or date prior work.",
        "Obtain the signed full name, first duty and location, then search the dated local or agency record.",("exton-hoover",)),
    33:("Jacqueline Faerber",226,R,"Jacqueline Faerber, Färber and Farber as search variants; wartime civil or Allied duty.",
        "No literal Army name or separate military or institutional record linking a spelling variant to the American filing. Similar surnames are not adopted as corrections or employers.",
        "Check signed surname, dated assignment and earlier authority before comparing variants or workplace records.",()),
    35:("Anthony Faga",226,I,"Anthony Faga and Antonio Faga as an unapproved variant; protected field and earlier work.",
        "The exact Army field returned no hit. Two literal name records survive: one with no middle marker and one with J. Neither independently identifies the indexed person or dates an attributed occupational category.",
        "Verify signed given names, protected field, locality and dated posting before attaching any Army or employer.",()),
    36:("Elizabeth A Fagan",226,R,"Elizabeth A. Fagan, Elizabeth Fagan; wartime civil or military roster and employer.",
        "No literal Army record or independent wartime source confirms the full A. and earlier workplace. Similar names without the middle marker are not attributed.",
        "Find signed A., first posting and dated locality before checking employer records.",()),
    39:("Clyde L Faggart",226,I,"Clyde L. Faggart, typed short field, reserve card and distinct school or civilian lead.",
        "One literal card gives L. and a civilian student category at the December 1942 Army Reserve entry. The padded comparison did not match. Exact school attendance and the age of the indexed man are unverified.",
        "Check the signed full L., dates and field type, then seek the original school registration for the correct man.",()),
    40:("Alfa L Fagrelius",226,R,"Alfa L. Fagrelius, Alfa Fagrelius and spelling variants; dated appointment and occupation.",
        "No literal Army name and no independently dated workplace. The similar local surname or an expanded given name cannot identify the original.",
        "Confirm signed spelling, L., dated locality and earliest posting before assigning an earlier role.",()),
    41:("John S Fahnstock",226,R,"John S. Fahnstock, Fahnestock as a search variant only; prewar employer or earlier service.",
        "The printed surname reads Fahnstock. No literal Army match or independent signed evidence establishes Fahnestock as an alias, let alone the occupation of one of its bearers.",
        "Compare signed first and family names and dated locality. Only then use a period employer, directory or posting.",()),
    42:("Herman C Fails",226,I,"Herman C. Fails, Herman Fails; January 1942 Army candidate, field and earlier work.",
        "One of two literal names gives C., but the exploratory padded-field test did not match. There is no corroborated location or dated first assignment supporting a civilian category for this filing.",
        "Verify signed full C., field type and first dated posting before adopting the Army card and its category.",()),
    44:("Theodore S Fair",226,I,"Theodore S. Fair, Second Lieutenant; commissioned identity, earlier candidate and workplace.",
        "Only one of three literal names gives S. and its March 1942 Army entry is a private. The exploratory padded field does not match; rank progression is possible but not documented for this indexed man.",
        "Use the signed second-lieutenant commission, complete S., field type and location to verify the earlier service and civilian work.",()),
    45:("Wallace W Fair",226,I,"Wallace W. Fair, infantry captain; earlier Army card versus later commission.",
        "One of three Army cards gives W. and records a corporal in November 1940. The shorter officer field was not compared as an enlisted identifier, and no contemporary commission or unit ties the two grades together.",
        "Confirm signed W., dated infantry commission and prior enlisted record before attaching any civilian category.",()),
}


def document(db, started, completed):
    idx,army,tech,_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=139",
             archival_identifier="RG 226, Entry A1-224, Boxes 224–226",locator="Printed p. 139; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal-name and applicable exact or padded field comparisons"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; separate Army entry and reserve layouts"),
    ]
    for k,url,title,creator,publisher,date,locator,quality,aid in (
        ("ernestine-mnhs","https://storage.googleapis.com/mnhs-org-support/mn_history_articles/55/v55i01p002-015.pdf#page=7",
         "Old World Symphony: Thoughts of Minnesota in the Late Work of Wanda Gág","Richard Cox and Julie L'Enfant",
         "Minnesota Historical Society",None,"Image 7; names Ernestine Evans as a Coward-McCann editor, without an OSS crosswalk",C,None),
        ("margaret-heinz","https://www.heinzhistorycenter.org/blog/general-from-pickles-to-planes-women-lead-glider-production-for-heinz-during-wwii/",
         "From Pickles to Planes: Women Lead Glider Production for Heinz During WWII",None,"Heinz History Center",None,
         "Opening paragraphs identify a same-name worker from Greentree; not a crosswalk to OSS",B,None),
        ("ellen-villanova","https://findingaids.archives.villanova.edu/repositories/3/archival_objects/25271",
         "William Tecumseh Sherman and Ellen Ewing Sherman correspondence",None,"Villanova University Special Collections",
         None,"Civil War–era namesake finding aid; not an OSS record",B,None),
        ("exton-hoover","https://hoover.archives.gov/research/manuscript-collections/exton",
         "Frederick Exton Papers, 1915–1919",None,"Herbert Hoover Presidential Library and Museum",None,
         "A different given name and war; no Thérèse employment evidence",A,None),
        ("ewing-pc","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.019_%2308_Aug_26_1944.pdf#page=6",
         "Nisei Girls Cooperate to Solve Capital Housing Problem",None,"Pacific Citizen / Japanese American Citizens League","1944-08-26",
         "Printed p. 6; distinct cooperative households, Ewing's named account, and OSS affiliation of former Japan missionary in her group",C,None),
        ("ewing-1932","https://therestorationmovement.com/_journals/ww/1932/1932-06-WW.pdf#page=16",
         "On Foreign Fields",None,"Word and Work","1932-06",
         "Printed p. 151; names Hettie Lee Ewing in Shizuoka",C,None),
        ("ewing-1940","https://www.therestorationmovement.com/_journals/ww/1940/1940-11-WW.pdf#page=11",
         "On Foreign Fields",None,"Word and Work","1940-11",
         "Image 11; says she left Japan to continue religious work in Honolulu",C,None),
        ("ewing-1942","https://therestorationmovement.com/_journals/ww/1942/1942-07-WW.pdf#page=28",
         "On Foreign Fields",None,"Word and Work","1942-07",
         "Image 28; says retired from work in Japan and then in San Antonio, not retired from all work",C,None),
        ("ewing-church","https://www.westsidechurchofchristla.org/japan-an-odyssey-of-faith",
         "Japan: An Odyssey of Faith",None,"Westside Church of Christ, Los Angeles",None,
         "Institutional history places Ewing in the prewar Churches of Christ missionary tradition in Japan",B,None),
        ("fagen-ajc","https://archives.yivo.org/?id=34394&p=collections/findingaid&q=",
         "American Jewish Committee Executive Offices: Morris Waldman files",None,"YIVO Institute for Jewish Research",None,
         "Folder 209, 1934–1936; Melvin M. Fagen, AJC staff member with correspondence and reports",
         A,"RG 347.1.29, folder 209"),
        ("fagen-bew","https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-562-635144/content/fulltext/morgenthau-diaries-0814",
         "Economic Warfare Analysis Personnel, Memorandum No. 7","Office of Economic Warfare Analysis",
         "Henry Morgenthau Jr. Diaries, vol. 562 / FRASER","1942-08-07",
         "Blockade and Supply Branch; Melvin Fagen designated Acting Chief of the Blockade Division",A,"Memorandum No. 7"),
        ("fagen-sweden","https://history.state.gov/historicaldocuments/frus1943v02/d680",
         "The Acting Secretary of State to the Minister in Sweden (Johnson)","Department of State",
         "Office of the Historian, Foreign Relations of the United States","1943-03-10",
         "FRUS 1943 II, document 680, paragraph 1 and note 25; Melvin Fagen, BEW overseas mission in Sweden",A,"FRUS 1943 II, doc. 680"),
        ("fagen-nara","https://www.archives.gov/research/holocaust/finding-aid/military/rg-226-3g.html",
         "Military Agency Records RG 226: intelligence reports",None,"National Archives",None,
         "Item 43080, February 1946, identifies Melvin Fagen in Swiss economic work; not formal OSS payroll evidence",A,"RG 226, item 43080"),
    ):
        item=source(P+k,url,title,creator,publisher,date,locator,quality)
        if aid:
            item["archival_identifier"]=aid
        docs.append(item)
    orgs=[
        dict(key=P+"churches",canonical_name="Churches of Christ (mission work in Japan)",
             historical_name="Churches of Christ",organization_type="religious missionary network",
             sector="labor_nonprofit_and_religion",country="Japan",
             normalization_notes="Denominational network for the recorded mission work, not a particular local sponsoring congregation or an employer."),
        organization(P+"ajc","American Jewish Committee","advocacy organization","labor_nonprofit_and_religion",
                     city="New York",state_or_region="New York",aliases=["AJC"]),
        dict(supplied_organization(db,"bew","c560e197-f162-5279-b2f2-b75de9c71872","Board of Economic Warfare"),key=P+"bew"),
    ]
    cases={r:(n,b,F if r in PRESS else W,15 if r==10 else 1,"ambiguous" if s==I else "unresolved",
              s,None,m,f"Box {b}: {action}",("army",*ctx),[])
           for r,(n,b,s,query,m,action,ctx) in HOLDS.items()}
    cases[26]=("Hettie Lee Ewing",225,W,1,"high_confidence","occupation_only_found",None,
        "The 1944 Pacific Citizen identifies the distinctive complete name, earlier Japan mission and Washington housemother role. Its paragraph on the larger home describes a former ten-year Japan missionary connected with OSS. Separate mission records agree on the full name, Japan and subsequent US location; the article explicitly assigns the second home to Claire Kennedy, not Ewing.",
        "Box 225: verify the date, terms and office of her first OSS appointment and seek records of the cooperative home, Honolulu ministry and sponsoring congregations. Do not infer a War Relocation Authority job from other residents’ employment.",
        ("ewing-pc","ewing-1932","ewing-1940","ewing-1942","ewing-church"),[
            result("churches","Churches of Christ","Missionary in Japan","professional_affiliation","high",C,
                   "Documented at Shizuoka in June 1932; left Japan by November 1940","documented_prewar",
                   "Hettie Lee Ewing carried out missionary work in Japan and is documented at Shizuoka in 1932.",
                   "The mission reports and the 1944 interview agree on the earlier work. The sources do not identify a payroll employer or exact sponsoring congregation, nor prove continuous work at Shizuoka.",
                   ("ewing-1932","ewing-1940","ewing-pc"),("ewing-church",),location=("Shizuoka",None,"Japan")),
            result(None,None,"Religious work following the Japan mission","unknown","high",C,
                   "Reported in November 1940; end date unknown","documented_prewar",
                   "In November 1940, Word and Work reported that Ewing left her previous field in Japan to continue religious work in Honolulu.",
                   "The contemporary report links the two locations without naming an institution, salary or precise Honolulu dates. The 1942 update locates her in Texas, not necessarily retired from all work.",
                   ("ewing-1940",),("ewing-1942","ewing-pc"),location=("Honolulu","Territory of Hawaii","United States")),
            result(None,None,"Housemother in a cooperative residence","unknown","medium",C,
                   "Named in the August 1944 issue; exact relationship to her OSS start uncertain","temporal_relation_uncertain",
                   "The Pacific Citizen names Ewing as a housemother for Japanese American women in a Washington cooperative household.",
                   "This is a civic role, not documented payroll employment or evidence of immediate sequence. The same article describes agency jobs for other residents, not a War Relocation Authority appointment for Ewing.",
                   ("ewing-pc",),("ewing-1942",),location=("Washington","District of Columbia","United States")),
        ])
    cases[38]=("Melvin M Fagen",226,W,1,"probable",I,None,
        "YIVO gives the same distinctive full name and middle initial for the AJC staff member. The dated Board of Economic Warfare and State records document a Melvin Fagen in wartime economic work; RG 226 documents the same rare name in a related February 1946 report. That report is not an OSS personnel appointment, and the printed filing has no corroborating field. Linkage remains qualified.",
        "Box 226: independently confirm signed M. and wartime office, then compare RG 226 item 43080, the BEW appointment and YIVO folder 209. Check the initial transfer or relationship to OSS before labeling either job immediate or last.",
        ("fagen-ajc","fagen-bew","fagen-sweden","fagen-nara","army"),[
            result("ajc","AJC","Staff member","employment","medium",A,
                   "Staff described in a 1934–1936 folder; exact appointment dates unknown","documented_prewar",
                   "YIVO’s finding aid identifies Melvin M. Fagen as an American Jewish Committee staff member in records from 1934–1936.",
                   "The archive documents employment for the named candidate before OSS existed. The attribution to the indexed person remains qualified and is not included in default employer analytics.",
                   ("fagen-ajc",),("fagen-nara",),field="named",location=("New York","New York","United States")),
            result("bew","Office of Economic Warfare Analysis","Acting Chief, Blockade Division","government_assignment","medium",A,
                   "Designated in August 1942; relation to any individual OSS start unknown","temporal_relation_uncertain",
                   "A dated Economic Warfare Analysis memorandum names Melvin Fagen as Acting Chief of the Blockade Division.",
                   "The appointment is under the Board of Economic Warfare, not an OSS assignment. The records do not establish whether it preceded the indexed person's first OSS duty.",
                   ("fagen-bew",),("fagen-sweden","fagen-nara"),location=("Washington","District of Columbia","United States")),
            result("bew","Board of Economic Warfare Overseas Mission","Member of the overseas mission in Sweden","government_assignment","medium",A,
                   "Attested in March 1943; exact posting and first OSS dates unknown","temporal_relation_uncertain",
                   "The State Department identifies Melvin Fagen as a member of the Board of Economic Warfare Overseas Mission in Sweden.",
                   "The wartime mission is an independent dated assignment. Its precedence relative to any personal OSS appointment is not demonstrated.",
                   ("fagen-sweden",),("fagen-bew","fagen-nara"),location=(None,None,"Sweden")),
        ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HOLDS:
            a["query_text"]=f"p. {PAGE}/{r}: "+HOLDS[r][3]
            a["rejection_reasons"]=HOLDS[r][4]
        if r in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[r])} selected saved LoC newspaper page(s) returned HTTP 403; not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(24,6):
        raise ValueError("Recheck last 24 first inspections and six claims.")
    return b


def build(db, comparison, census, context, started, completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed) or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Use the pinned sources and chronological timestamps.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=24 or {x["row_in_page"] for x in pending["people"]}!=COUNTS.keys() or (
        HOLDS.keys()|{26,38}!=COUNTS.keys()
    ):
        raise ValueError("Recheck the 24 remaining first-inspection gaps.")
    for r,counts in COUNTS.items():
        got=census["counts_by_printed_row"][str(r)]
        if (sum(got.values()),got.get("middle_agrees",0))!=counts:
            raise ValueError(f"Review the changed name counts at {PAGE}/{r}.")
    observed=context["matches_by_printed_row"]
    if {int(k) for k in observed}!={5,6,11,23,24,35,39,42,44,45} or observed["23"]!=observed["24"]:
        raise ValueError("Both separate Donald Ewing filings must report the same grouped candidate set.")
    for r,rows in observed.items():
        if len(rows)!=COUNTS[int(r)][0]:
            raise ValueError(f"Review candidate counts at {PAGE}/{r}.")
    for r,expected in CONTEXT.items():
        if expected not in [tuple(x[k] for k in ("name","entry_date_code","grade","layout","occupation_code"))
                            for x in observed[str(r)]]:
            raise ValueError(f"Recheck the literal Army card at {PAGE}/{r}.")
    checked={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in comparison["rows"] if x["row"] in COUNTS}
    if checked!=({r:("exact_eight_digit",0) for r in (11,17,35)}
                 |{r:("seven_digit_zero_padded_lead",0) for r in (4,39,42,44)}):
        raise ValueError("Recheck the scope and outcomes of the exact and exploratory field checks.")
    for r,pointers in PRESS.items():
        urls=[x for x, in db.execute("""SELECT c.candidate_url FROM candidate_matches c JOIN person_source_links USING(person_id)
          JOIN source_records s USING(source_record_id) WHERE s.source_page=? AND s.source_row_number=?
          AND c.candidate_type='source' AND c.match_assessment='unreviewed'""",(PAGE,r))]
        if not all(any(x.endswith(p) for x in urls) for p in pointers):
            raise ValueError(f"Recheck inaccessible newspaper leads at {PAGE}/{r}.")
    return document(db,started,completed)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
