"""Box 840 review: decode historical occupation families and protect identity boundaries."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 840, "230/86/43/03", "2026-12-12", "b1578-box840-"
OUT = ROOT / f"research/evidence-box840-closeout_batch-1578_{DATE}.json"
OLD = ("evidence-page505-asa-e-williams-to-june-williams-review_batch-1015_2026-11-04.json",
       "evidence-page506-lansing-williams-to-lawrence-j-willinger-review_batch-1016_2026-11-04.json")
OCC, PREWAR, DISPUTED = "occupation_only_found", "documented_prewar_employer_found", "conflicting_sources"
IAN = ("The exact distinctive full name agrees in the index and contemporary broadcasting notices. "
       "The 1941 item says he had volunteered and was awaiting orders, not that he had entered active duty. "
       "Two January 1942 notices establish NBC employment; neither dates his individual entry into OSS. "
       "The separate broadcaster Wythe Williams's career is not attributed to Ian.")
LANSING = ("Two published histories name the same distinctive Lansing Williams in wartime OSS work in Turkey. "
           "Ohio State's institutional history places its same-name scientist in Marine service in a different "
           "theater during the war. The match from the two histories is high confidence, not a signed personnel-file "
           "identification, and none of those records documents a pre-OSS employer.")
NORMAN = ("One protected field returned two Army entries: a concordant May 1942 name and a conflicting "
          "April 1943 name with different work details. Their common field is not sufficient to choose a career. "
          "Neither occupation, grade, enlistment date nor prior assignment is adopted.")
HAROLD_D = ("The July 1942 protected card bears a materially different name. The seventeen name-only leads "
            "do not restore identity or document employment. No conflicting card's details are carried over.")
MILTON = ("The concordant Army intake was November 27, 1945, after OSS was dissolved. It supports the protected "
          "identity comparison only; the observed occupation is not accepted as pre-OSS evidence.")
OSCAR = ("The name agrees only on a padded-field lead dated October 23, 1945, after OSS was dissolved. "
         "Neither this lead nor nine unlinked literal cards establish wartime identity or pre-OSS work.")
ROWS = {
    (505,29):row("Harold A Williams","Twenty-seven unlinked Army name results and similar wartime names do not establish earlier work.",
                 "Find the signed middle name, wartime role, and a second corroborator before connecting civilian evidence."),
    (505,30):row("Harold D Williams",HAROLD_D,"Compare signed originals and independent war service before resolving the protected-name conflict.",
                 prior="conflicting",old=DISPUTED),
    (505,31):row("Harold P Williams","The concordant June 1943 Army card has a category for meat cutting outside slaughtering and packing houses. The historical index establishes the code family, not the workplace.",
                 "Seek a contemporaneous work statement for the named employer and dates.",prior=F,status=OCC),
    (505,32):row("Harold W Williams","Twenty-four literal names are unlinked. Different Harold initials in adjacent filings are not variants of this record without documentation.",
                 "Retrieve signed name and independent service and work evidence."),
    (505,33):row("Helen M Williams","Four unlinked literal cards and similar-name war-service references do not bridge the unnumbered filing to a dated job.",
                 "Require signed full name and corroborating wartime and employment records."),
    (505,34):row("Herbert H Williams","The printed P-3 civilian grade is not an employer or an Army rank. Ten Army name literals do not link to the filing.",
                 "Seek a signed civilian appointment and prior work record rather than using a military namesake."),
    (505,35):row("Herbert J Williams","Seventeen literal names and other initialized candidates do not identify a dated earlier employer.",
                 "Find a sustained signed-name match and independent wartime appointment."),
    (505,36):row("Houston Hiatt Williams","The double given-name field is retained. Results that split Houston and Hiatt among separate names do not document this filing's wartime service or work.",
                 "Check how the full signed name appears in wartime records before expanding an abbreviated variant."),
    (505,37):row("Ian Wythe Williams",IAN,"Seek the actual Army order or civilian recruiting file, NBC departure or leave record and first OSS assignment.",
                 prior=H,old=PREWAR),
    (505,38):row("Irene Ellen Williams","The full printed form and meaningful variants did not establish a dated work link; similarly named wartime biographies lack independent corroboration.",
                 "Use the original signed name and dated appointment to distinguish namesakes."),
    (505,39):coded("Jack R Williams","The exact May 1943 card gives the broad driver category, not a named employer, vehicle, or job dates. Twenty literal cards are not interchangeable.",
                   "Identify a dated civilian transportation employer or documented independent operation.",prior=F),
    (505,40):row("Jacklyn Williams","Alternate spellings and catalog searches did not establish a signed wartime-to-work match. The printed given name is retained.",
                 "Verify signed spelling and an independent dated job or appointment."),
    (505,41):row("James C Williams","The common-name comparison saturated; none of the catalog or wartime name leads independently identifies this unnumbered filing.",
                 "Require signed middle name and two corroborators before taking a named workplace."),
    (505,42):row("James J Williams","The printed first lieutenant rank and a saturated literal search do not identify a commission or earlier employer.",
                 "Match an original commission and another wartime marker, then verify the earlier job."),
    (505,43):row("Jeannette R Williams","Exact and variant searches did not establish an independent wartime and earlier employment link.",
                 "Recover signed middle name and corroborate it in a dated civilian work source."),
    (505,44):row("John Williams","A saturated literal search and absence of initials leave many official namesakes. No earlier occupation is assigned from this generic name.",
                 "Use the signed personnel jacket and independent military or institutional records."),
    (505,45):row("John W Williams","The initialized search saturated. The separate John Williams filing is not interchangeable and no dated work evidence selects a candidate.",
                 "Retrieve signed full name, wartime assignment and independent previous employer evidence."),
    (505,46):row("June Williams","The private rank is printed, but the unlinked literal Army lead and alternative wartime names are insufficient to identify this filing.",
                 "Find a signed service record linking the printed rank and dated civilian work."),
    (506,1):row("Lansing Williams",LANSING,"Locate a signed recruit history naming earlier work. Do not attach the scientist, Michigan proprietor or later firms to the Turkey record.",
                identity=H),
    (506,2):row("Lauri A Williams","The printed Lauri and variants such as Laurie did not independently link to a dated work source.",
                "Confirm the signed name, first wartime appointment and independent earlier work."),
    (506,3):row("Layton R Williams","Similar wartime names and spelling variants did not identify the signed office or civilian workplace.",
                "Verify the signed surname and middle name before adopting a dated employment finding."),
    (506,4):row("Malcolm J Williams","Two unlinked Army name results do not corroborate a dated pre-OSS job for this filing.",
                "Require two independent details linking the signed name to earlier work."),
    (506,5):row("Margaret C Williams","One literal Army lead does not identify this common-name filing or any workplace.",
                "Verify the expanded middle name and independently dated wartime and civilian evidence."),
    (506,6):row("Mary C Williams","The unnumbered initialized filing lacks an independent wartime-to-work bridge. Mary E. is a separate printed filing.",
                "Confirm signed middle name and two independent identity markers."),
    (506,7):row("Mary E Williams","Five unlinked Army literals and similar civilian names are insufficient to select a prior employer.",
                "Find the original signed name and separate dated work and wartime records."),
    (506,8):row("Melvin Williams","Thirty unlinked literal Army candidates and wartime namesakes cannot corroborate a dated earlier workplace.",
                "Use a signed full name or protected field and another independent identity marker."),
    (506,9):row("Milton D Williams",MILTON,"Find a dated wartime and earlier job record independent of the post-OSS Army observation.",prior=F),
    (506,10):coded("Morris S Williams","The exact February 1943 card records a broad apprenticeship category. It does not identify a particular trade, sponsor or employer.",
                   "Find a dated apprenticeship register, named sponsor and actual dates.",prior=F),
    (506,11):row("Nathaniel Williams","The literal search saturated and prior checked Army and archive leads remain unlinked. The name does not identify a wartime or workplace record.",
                 "Recover signed full name and two independent markers before reopening civilian namesakes."),
    (506,12):row("Norman Williams",NORMAN,"Resolve both original records and their independent wartime contexts before adopting any Army category.",
                 prior="conflicting",old=DISPUTED),
    (506,13):row("Oscar C Williams",OSCAR,"Check the original field and dated wartime evidence; do not backdate the post-OSS Army observation."),
    (506,14):coded("Payne Williams II","The concordant October 1942 reserve card lists student, not a school or occupation. The later copyright registration does not document earlier employment.",
                   "Verify the suffix, actual attendance dates and any civilian appointment.",prior=H),
    (506,15):row("Peter W Williams","The exact December 1943 field matches a machine-shop and related category in the historical codebook. It does not identify a machinist specialty or an employer.",
                 "Locate a dated named shop or factory and the original work statement.",prior=F,status=OCC),
    (506,16):row("Randolph A Williams","One Army literal remains unlinked and provides no reliable pre-OSS workplace.",
                 "Corroborate the signed name in two wartime and civilian sources."),
    (506,17):row("Robert G Williams","The literal search saturated; no dated evidence selects this unnumbered filing from common-name Army candidates.",
                 "Seek signed middle name and two independent links before adopting earlier work."),
    (506,18):row("Robert L Williams","The common-name search saturated. The adjacent Robert G. filing does not bridge this initialized record to a named employer.",
                 "Identify the signed name, independent wartime marker and dated earlier workplace."),
}
PINS = {
    (505,30):("name_conflict","1942-07-24","175",ENTRY),
    (505,31):("name_agrees","1943-06-30","958",ENTRY),
    (505,39):("name_agrees","1943-05-07","736",ENTRY),
    (506,9):("name_agrees","1945-11-27","014",ENTRY),
    (506,10):("name_agrees","1943-02-10","799",ENTRY),
    (506,12):("name_conflict","1943-04-17","574",ENTRY),
    (506,13):("name_agrees","1945-10-23","345",ENTRY),
    (506,14):("name_agrees","1942-10-17","992",RES),
    (506,15):("name_agrees","1943-12-09","478",ENTRY),
}
ADDITIONAL = {(506,12):(("name_agrees","1942-05-01","133",ENTRY),)}
LITERALS = {(505,n):k for n,k in {29:27,30:17,31:4,32:24,33:4,34:10,35:17,39:20,46:1}.items()} | {
    (506,n):k for n,k in {4:2,5:1,7:5,8:30,9:1,10:1,12:17,13:9,15:4,16:1}.items()
}
SAT = frozenset({(505,41),(505,42),(505,44),(505,45),(506,11),(506,17),(506,18)})
PRIOR = {(506,1):16,(506,11):14}
NEW_CODES = {(505,31):"meatcutter outside slaughtering and packing houses",
             (506,15):"machine-shop and related occupations, not elsewhere classified"}
OLD_CODES = {
    (505,39):("jack-r-williams","chauffeur or bus, taxi, truck, or tractor driver"),
    (506,10):("morris-s-williams","apprentice to another trade"),
    (506,14):("payne-williams-ii","student"),
}


def verify_box(db,archive):
    rank={(505,34):"P-3",(505,42):"1st Lt.",(505,46):"Pvt.",(506,15):"T/4"}
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],rank.get(pos,"")) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,additional_cards=ADDITIONAL,
        padded_matches=frozenset({(506,13)}),saturated=SAT)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=505",
             archival_identifier="RG 226, Entry A1-224, Box 840",
             locator="Printed p. 505 rows 29–46 and p. 506 rows 1–18."),
        dict(army,key=P+"army",locator="Scoped Box 840 comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army intake layout, dates and status; reserve and enlistment are distinct."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation categories."),
        dict(codes,key=P+"codes-177",stable_url=codes["stable_url"]+"#page=177",
             locator="PDF image 177, printed pp. xxii–xxiii; groups 4-78 (machine shop) and 9-58 (meatcutters outside slaughtering and packing houses)."),
        source(P+"timeline","https://www.archives.gov/research/guide-fed-records/groups/226.html",
               "Guide to Federal Records: Records of the Office of Strategic Services",None,
               "National Archives and Records Administration",None,"§ 226.1, OSS abolished effective October 1, 1945.",A),
        source(P+"billboard","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1942/Billboard%201942-01-17.pdf#page=6",
               "The Billboard, January 17, 1942","Editorial staff","The Billboard / World Radio History","1942-01-17",
               "Printed p. 6, short personnel item announcing Ian Wythe Williams's NBC International Division appointment.",C),
        source(P+"rubin","https://readerslibrary.org/wp-content/uploads/Istanbul-Intrigues.pdf#page=107",
               "Istanbul Intrigues","Barry Rubin","McGraw-Hill","1989",
               "PDF image 107, wartime personnel in Izmir; names Lansing Williams as OSS personnel in Turkey.",C),
        source(P+"bauer","https://dokumen.pub/jews-for-sale-9780300160529.html",
               "Jews for Sale? Nazi-Jewish Negotiations, 1933–1945","Yehuda Bauer","Yale University Press","1994",
               "Chapter describing wartime Istanbul personnel; identifies Lansing Williams as OSS administrative staff.",C),
        source(P+"ohio","https://plantpath.osu.edu/sites/plantpath/files/imce/images/Anniversary/Plant%20Pathology%20in%20Ohio%20Chapters%201-6.pdf#page=52",
               "Plant Pathology in Ohio: departmental history",None,"The Ohio State University",None,
               "Department history, personal recollections of Lansing Williams and Fritz Schmitthenner; Pacific Marine service distinguishes the namesake.",B),
    ]
    carried={"broadcast41":"broadcasting-ian-wythe-williams-1941-b1015",
             "broadcast42":"broadcasting-ian-wythe-williams-1942-b1015"}
    docs.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in carried.items())
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("nbc","f8b54577-fc09-5c6a-9b36-d68aee691c07"),("embassy","e5d598df-1587-56c1-9bfe-5e474ef19ba3"),
    )]
    context={(505,37):("broadcast41","broadcast42","billboard"),(506,1):("rubin","bauer","ohio"),
             (506,9):("timeline",),(506,13):("timeline",)}
    parts=[]
    for page in (505,506):
        cases={}
        for (p,n),v in ROWS.items():
            if p!=page:
                continue
            pos=(p,n)
            new=[]
            if pos in NEW_CODES:
                date,category=PINS[pos][1],NEW_CODES[pos]
                timing=f"The {date} Army intake dates the occupational observation, not an employment interval or first OSS date."
                new=[result(None,None,category,"unknown","medium",A,timing,OPEN,
                            f"The {date} Army card records {category} without naming a workplace.",
                            timing,("army","codes-177"),("tech",))]
            cases[n]=(v[0],BOX,v[2],PRIOR.get(pos,1),v[3],v[4],None,v[5],v[6],
                      (("army","tech","codes") if pos in {*PINS,*LITERALS,*SAT} else ()) +context.get(pos,()),new)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE,
                      reviewer="Before OSS: Box 840 contemporary broadcasting, wartime identity and occupation-code review")
        for n,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            pos=(page,n)
            if pos in SAT or pos in {(505,30),(505,34),(505,36),(505,38),(505,46),(506,1),(506,12),(506,13)}:
                u["archival_review_priority"]="high"
            a.update(key=f"{P}p{page}-attempt-{n}",query_variant_type="box840_documentary_review",
                     query_text=f'"{cases[n][0]}": printed p. {page} row {n}; exact and variant names, Army and OSS references, and period employment or institutional records.',
                     rejection_reasons=ROWS[pos][5],
                     candidate_sources_rejected=LITERALS.get(pos,0) if cases[n][5]==ARCHIVE else int(pos in {(505,30),(506,12)}))
            if pos==(506,1):
                a["candidate_sources_rejected"]=2
                part["claims"].append(dict(key=P+"lansing-identity",person_id=u["person_id"],claim_type="identity",
                    claim_text="The rare indexed name matches the Lansing Williams identified in two histories of wartime OSS service in Turkey.",
                    evidence_paraphrase=LANSING,identity_match_assessment=LANSING,match_notes=LANSING,
                    temporal_assessment="The sources place him in OSS during the war but do not identify a pre-OSS workplace or first posting date.",
                    source_quality=C,claim_confidence="high",publication_status="published",
                    sources=[dict(source_key=P+k,support_type="context_only" if k=="ohio" else "supports")
                             for k in ("index","rubin","bauer","ohio")]))
        for a,c in zip(part["affiliations"],[c for c in part["claims"] if c.get("affiliation_key")],strict=True):
            a.update(occupation=a["role_title"],role_title=None)
            c["claim_type"]="occupation"
        parts.append(part)
    b=parts[0]
    for table in ("affiliations","claims","person_updates","research_attempts"):
        b[table].extend(parts[1][table])
    carried_dates={d["key"]:d["access_date"] for d in docs if d["key"] in {P+k for k in carried}}
    for doc in b["sources"]:
        if doc["key"] in carried_dates:
            doc["access_date"]=carried_dates[doc["key"]]

    def amend(table,key,**fields):
        b[table].append(dict(prior_item(old,table,key),**fields))

    S, CTX="supports","context_only"

    def revise(key,statement,note,timing,links):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k,support_type=t) for k,t in links])

    for pos,(slug,category) in OLD_CODES.items():
        page,n=pos
        _,date,_,event=PINS[pos]
        batch=1015 if page==505 else 1016
        label="reserve intake" if event==RES else "enlistment intake"
        timing=f"The {date} Army {label} dates the category observation, not a civilian work or school interval."
        amend("affiliations",f"{slug}-army-occupation-row{n}-b{batch}",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-row{n}-b{batch}",
               f"The Army {label} records {category}, without identifying an employer or school.",
               ROWS[pos][5],timing,(("army",S),("codes",S),("tech",CTX)))
    for key,note in (("harold-d-williams-identity-conflict-b1015",HAROLD_D),("norman-williams-army-conflict-b1016",NORMAN)):
        revise(key,note,note,"No earlier employment or service transition is assigned from the conflicting comparisons.",
               (("index",S),("army",S),("tech",CTX)))
    revise("identity-milton-d-williams-row9-b1016",
           "The protected field supports an Army identity comparison, not pre-OSS occupational history.",
           MILTON,"The November 1945 Army entry is after OSS dissolution.",(("index",S),("army",S),("timeline",CTX)))
    revise("identity-ian-wythe-williams-b1015",
           "The indexed Ian Wythe Williams matches the distinctive name documented in contemporary radio-trade notices.",
           IAN,"June 1941 volunteering and January 1942 employment are evidenced; an active-duty or OSS start date is not.",
           (("index",S),("broadcast41",S),("broadcast42",S),("billboard",S)))
    amend("affiliations","ian-wythe-williams-nbc-b1015",organization_key=P+"nbc",employer_name_status="named",
          date_precision="Appointment reported January 17 and 19, 1942; exact hiring, departure and transfer dates unknown.",
          research_notes="Two contemporary trade reports agree on the division. No evidence makes it the last civilian employer or demonstrates a direct transition to OSS.")
    revise("ian-wythe-williams-nbc-claim-b1015",
           "Two January 1942 trade notices place Ian Wythe Williams with NBC's international division; Broadcasting names his French-section announcing role.",
           IAN,"Employment is documented before OSS was established. It is not assigned as an immediate predecessor or last civilian employer.",
           (("broadcast42",S),("billboard",S),("broadcast41",CTX)))
    amend("affiliations","ian-wythe-williams-embassy-paris-b1015",organization_key=P+"embassy")
    return b


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
