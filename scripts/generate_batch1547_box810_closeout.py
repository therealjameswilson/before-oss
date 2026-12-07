"""Review Box 810 without equating newspaper column credits or Army codes with jobs."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import re

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 810, "2026-12-07", "230/86/42/06", "b1547-box810-"
OUT = ROOT / f"research/evidence-box810-closeout_batch-1547_{DATE}.json"
OLD = ("evidence-page486-vyhnal-to-wadsworth-review_batch-992_2026-11-03.json",
       "evidence-page487-waffle-to-waite-review_batch-993_2026-11-03.json")
EARLIER = "documented_prewar_employer_found"
WAG = ("Regional histories identify the journalist and describe his OSS position. Charles Rolo’s 1942 book credits "
       "Wagener’s Chicago Times column directly. The 2018 county summary gives an early-1942 pickup; the 2010 account gives a "
       "1939 start. These may refer to different events, but the sources do not resolve the difference. The newspaper’s "
       "publication of his column and his measured radio work at KFEL do not establish a staff appointment or direct handoff. "
       "The local account separately describes an earlier associate editorship at the Chicago Abendpost.")
WABEKE = ("The Foreign Service Journal identifies Bertus Harry Wabeke as a World War II veteran and dates State "
          "Department employment to 1951. The 1944 imprint identifies the Netherlands Information Bureau as "
          "publisher of his historical study, not necessarily his employer. The padded Army comparison missed, and "
          "the earlier work chronology has not been connected to the signed OSS file.")
WACHS = ("The initialized November 1943 Army name lead lacks a protected bridge. Contemporary chapter reporting "
         "names a Denison-affiliated Ruth Wachs as a Women’s Army Corps recruiter; a prewar roster and later "
         "membership list provide education leads. Neither independently verifies the index’s middle initial and "
         "OSS appointment. Do not present the candidate’s college or WAC posting as an established match.")
WADE = ("The padded September 1940 Army record agrees with the exact initialized name. The literal lead is the same "
        "observation, not independent corroboration. The category groups soldiers, sailors, marines and coast guards; it "
        "does not identify an earlier branch, assignment or civilian workplace.")
UMN = ("The 1943 Minnesota commencement program names John E. Wachsmuth in its Coast Artillery Corps Reserve ROTC "
       "list. This is evidence of an educational affiliation for the candidate, not a paid university post, "
       "active-duty order or confirmed transfer to OSS.")

ROWS = {
    (486,25):row("Henry Waas","The index records a French note and second-lieutenant abbreviation. Henry and Henri Waas, and other national-language variants, did not establish an independently matched formation or pre-OSS appointment.","Compare the original signed spelling, French personnel records and dated posting; do not derive a civilian employer from the grade."),
    (486,26):row("Bertus Harry Wabeke",WABEKE,"Check the signed military and OSS chronology, and original correspondence or payroll for the 1944 publishing relationship.",prior=Q),
    (486,27):row("Daniel L Wachner","Exact and expanded names produced no corroborated wartime identity, dated workplace or defensible name expansion.","Recover the signed middle name, dated appointment or original employee statement."),
    (486,28):row("Ruth M Wachs",WACHS,"Check Denison records for the full name and compare the signed Army and OSS appointments before assigning either affiliation.",status=ID),
    (486,29):row("John E Wachsmuth",UMN,"Compare the signed OSS jacket with the original ROTC or commission record and verify pre-service work.",prior=Q),
    (486,30):row("Robert A Wacht","A July 1942 Reserve literal is not tied to the unusual protected field. Reserve enrollment alone does not establish active-duty entry, and no independently matched workplace was found.","Verify the original recorded field and the signed duty orders and pre-service work.",status=ID),
    (486,31):row("Ruth E Waddell","The unnumbered filing has common-name alternatives without two corroborating identifiers. Related surnames and the Wachs military lead are not evidence for this profile.","Recover signed full name, earlier locality or branch and an independently dated job.",status=ID),
    (486,32):row("William E Waddell","Five exact-name Army observations span 1942 to 1946 and differ in occupational category. The index has no protected comparison to select one.","Require two independent corroborators and the original signed chronology before using any Army observation.",status=ID),
    (486,33):row("Catherine Wade","Multiple exact-name civilian leads lack an independently dated OSS or identity bridge. A different Wade filing cannot supply earlier employment.","Find a signed full name and another independently dated identity or work marker.",status=ID),
    (486,34):coded("Charles S Wade","The protected April 1943 observation records general repairmen and mechanics. The separate September 1946 name observation is post-OSS and is not used to supply earlier work.","Find the signed actual employer and first duty assignment.",prior=F),
    (486,35):row("Emmitt M Wade",WADE,"Verify the original padded field, prior branch if any, and the signed chronology before upgrading the occupational lead.",identity=Q,status=OCC),
    (486,36):row("Grant H Wade","The full-field comparison missed, and close-name candidates did not corroborate rank, work or prior branch.","Review the original signed field and independently establish a dated job or military assignment.",status=ID),
    (486,37):row("Nena Violet Wade","The fuller given name did not identify a dated service-to-civilian link. Other Violet Wade leads are not sufficient identity evidence.","Check signed name and two dated corroborators; do not adopt a different Wade’s education or career."),
    (486,38):row("Stanley F Wade","Several Wade names and nearby Stanley records offer no two corroborating identifiers or dated workplace for this person.","Compare signed identity and first assignment; distinguish the separate Stanley S Wager filing.",status=ID),
    (486,39):row("Alfred Inge Wadell","The full-field comparison missed. Wadell and Waddell leads did not establish an alternative identity or dated job.",
                 "Review the exact signed surname, protected field and wartime-to-civilian chronology.",status=ID),
    (486,40):row("Frank Wadena","The full-field comparison missed. Results about people from Wadena County and another Wadena veteran do not identify the person in this index.",
                 "Verify the original field and retrieve a signed first appointment and pre-service work record.",status=ID),
    (486,41):row("Mildred B Wadkins","The exact initialized name and Wadkins/Watkins spelling variants yielded no employer tied to this unnumbered filing.",
                 "Find a signed expanded name and independently dated hiring record."),
    (486,42):row("Julia F Wadleigh","A same-name wartime contact listing does not identify the indexed person or name her own workplace. No employer is inferred from a relative’s record.",
                 "Seek a direct, dated work record and independently identify the signed OSS filing."),
    (486,43):coded("Frederick J Wadley III","The protected May 1943 observation agrees with the written suffix Third and records policemen and detectives in public service. It does not identify an agency or jurisdiction.",
                    "Review the signed pre-service position and the original public agency roster.",prior=F),
    (486,44):row("Milton J Wadlow","The padded comparison missed. The later RCA staff publication names a same-name employee but does not date pre-OSS employment or connect to this record.",
                 "Seek the signed first hiring date and wartime service link before adopting the RCA lead."),
    (486,45):row("Harold E Wadman","The padded comparison missed. A February 1941 literal is not independently anchored to the filing and cannot establish the earlier workplace.",
                 "Recover the signed protected field and corroborate the original occupation or posting.",status=ID),
    (486,46):row("Claude V Wadsworth","An initialized name and Major rank did not establish a signed workplace or an independent OSS date. Burial and other same-name results are not evidence of a specific earlier role.",
                 "Find a signed commission or dated unit order and the earlier work statement."),
    (487,1):row("Albert H Waffle","Literal and variant newspaper and personnel leads did not provide the independent bridge or date needed to assign a prior work role.",
                "Review full signature, original wartime branch or civilian hiring and a corroborating record."),
    (487,2):row("Siegfried Wagener",WAG,"Find a dated newspaper masthead or contract, a KFEL program or hiring record, and the original OSS appointment.",prior=H,old=EARLIER),
    (487,3):coded("Stanley S Wager","The protected March 1943 observation supplies a student category, but neither a school nor an attendance interval. Do not conflate Wager and Wagener.",
                   "Seek the signed school or earlier work history and first service assignment.",prior=F),
    (487,4):row("David E Waggoner","The full-field comparison missed. The printed T/5 grade and nearby Wagoner and Wagner names are not independent identity corroborators.",
                "Verify the original field and dated unit or civilian records before assigning an earlier workplace.",status=ID),
}
PINS = {(p,r):("name_agrees",day,code,ENTRY) for p,r,day,code in (
    (486,34,"1943-04-30","583"),(486,35,"1940-09-04","268"),(486,43,"1943-05-29","266"),
    (487,3,"1943-03-03","992"))}
LITERAL = {(486,28):1,(486,30):1,(486,32):5,(486,34):1,(486,35):1,(486,45):1,(487,3):1}
EXACT = frozenset({(486,36),(486,39),(486,40),(487,4)})
PADDED = frozenset({(486,26),(486,44),(486,45)})
PADDED_MATCH = frozenset({(486,35)})
FIELDS = {(486,25):("S/Lt.","French"),(486,46):("Major",""),(487,4):("T/5","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    note,=db.execute("SELECT notes_raw FROM source_records WHERE source_page=486 AND source_row_number=43").fetchone()
    if not re.fullmatch(r"ASN [0-9]{3}",note or ""):
        raise ValueError("Review the abbreviated note in the printed Wadley filing.")
    fields=FIELDS|{(486,43):("",note)}
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={
        pos:PrintedRow(v[0],v[1],*fields.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED,padded_matches=PADDED_MATCH)
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=486",locator="Box 810 pp. 486–487, protected fields withheld."),
          dict(army,key=P+"army",locator="Protected comparisons and separate literal leads for this box."),
          dict(tech,key=P+"tech",locator="Intake and Reserve fields do not prove work dates."),
          dict(codes,key=P+"codes",locator="Historical civilian occupational categories; PDF image 172 includes 2-66 and 2-68.")]
    for key,prior in (("county","boulder-county-wagener-b993"),("umn","umn-commencement-wachsmuth-b992"),
                      ("afsa","afsa-wabeke-b992")):
        docs.append(dict(prior_item(old,"sources",prior),key=P+key))
    for k,url,title,author,publisher,date,locator,q in (
        ("rolo","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Goes-To-War-The-Fourth-Front-Rolo-1942.pdf#page=12",
         "Radio Goes to War: The Fourth Front","Charles J. Rolo","G. P. Putnam's Sons","1942",
         "Acknowledgments (printed p. xii) names Wagener and his Chicago Times column; later notes reproduce the byline credit.",C),
        ("nomination","https://assets.bouldercounty.gov/wp-content/uploads/2017/12/hpab-agenda-and-meeting-packet-20171207.pdf#page=48",
         "Boulder County Historic Landmark nomination: Tahosa Valley Land Office",None,"Boulder County","2017",
         "PDF image 48; newspaper and KFEL associations; names the earlier Abendpost as a separate outlet.",B),
        ("wind","https://assets.bouldercounty.gov/wp-content/uploads/2020/09/dc-19-0005-public-comments.pdf#page=78",
         "Allenspark Wind, July 2010: Siegfried Wagener",None,"Allenspark Wind; Boulder County public packet","2010-07",
         "Packet PDF image 78, newsletter page 4; early factory and assembly work, Abendpost associate-editorship and different date for the column.",C),
        ("abend-catalog","https://www.library.illinois.edu/inp/results_full_public_wp.php?oclc=09642267",
         "Illinois Newspaper Directory: Abendpost (Chicago edition)",None,"University of Illinois Library",None,
         "OCLC 09642267; title and location only, not the individual's staff record.",B),
        ("wabeke-imprint","https://access.heinonline.com/HeinDocs/RELEASE202006.html","Dutch Emigration to North America, 1624–1860: digital bibliography entry",
         None,"HeinOnline","2020-06","Entry for Bertus Harry Wabeke names the 1944 Netherlands Information Bureau imprint; identification of publisher only.",B),
        ("wachs-war","https://wiki.kkg.org/images/3/3b/THE_KEY_VOL_61_NO_2_APR_1944.pdf#page=117",
         "The Key, April 1944",None,"Kappa Kappa Gamma","1944-04",
         "PDF image 117, Tuscaloosa report; WAC recruiter named Ruth Wachs and Denison affiliation; no middle initial.",C),
        ("wachs-school","https://wiki.kkg.org/images/3/38/THE_KEY_VOL_47_NO_2_APR_1930.pdf#page=116",
         "The Key, April 1930",None,"Kappa Kappa Gamma","1930-04",
         "PDF image 116, Denison chapter; Ruth Wachs in the prewar chapter record.",C),
        ("wachs-later","https://wiki.kkg.org/images/2/24/THE_KEY_VOL_114_NO_3_FALL_1997.pdf#page=42",
         "The Key, Fall 1997",None,"Kappa Kappa Gamma","1997",
         "PDF image 42, Denison memorial list; Ruth Wachs Meyer class-year lead only.",C),
        ("rca","https://www.worldradiohistory.com/ARCHIVE-RCA/RCA-Relay/RCA-Relay-1965-09-10.pdf#page=27",
         "RCA Relay, September–October 1965",None,"RCA Communications","1965-09",
         "PDF image 27 lists Milton J. Wadlow after the war; no pre-OSS employment chronology.",B),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,locator,q))
    orgs=[existing_from(db,old,k) for k in ("chicago-daily-times-b993","kfel-radio-b993","university-minnesota-b992")]
    orgs.append(dict(key=P+"abendpost",canonical_name="Abendpost (Chicago)",historical_name="Abendpost",
                     organization_type="newspaper",sector="journalism_and_media",city="Chicago",state_or_region="Illinois",
                     country="United States",normalization_notes="German-language Chicago daily, not the Chicago Daily Times or its successors."))
    refs={(486,26):("afsa","wabeke-imprint"),(486,28):("wachs-war","wachs-school","wachs-later"),
          (486,29):("umn",),(486,44):("rca",),
          (487,2):("county","rolo","nomination","wind","abend-catalog")}
    scope=EXACT|PADDED|PINS.keys()|LITERAL.keys()
    additions={
        (486,35):[result(None,None,"Soldiers, sailors, marines and coast guards, n.e.c.","unknown","medium",A,
                        "Civilian occupation field on a September 4, 1940 Army intake observation.",OPEN,
                        "The padded Army comparison yields a matching-name observation in a broad prior-service category.",
                        "Neither a named organization nor an earlier service interval is established. The protected field is shorter in the index.",
                        ("army","codes"),("tech",))],
        (487,2):[
            result("abendpost","Chicago Abendpost","Associate editor","employment","medium",C,
                   "Reported after his return to journalism in 1928; exact appointment dates are unknown.",EARLY,
                   "The Allenspark retrospective identifies Wagener as an associate editor of the German-language Chicago Abendpost.",
                   "The institutional nomination corroborates writing for the paper; the primary newsroom payroll or staff list is still needed.",
                   ("wind","nomination"),("abend-catalog",),field="named",location=("Chicago","Illinois","United States")),
            result(None,None,"Factory worker","employment","medium",C,
                   "Early U.S. work after his 1926 arrival; not precisely dated.",EARLY,
                   "The Allenspark retrospective describes factory work in Detroit after Wagener’s arrival in the United States.",
                   "The factory is unnamed; no contractor, plant or exact employer is inferred.",
                   ("wind",),field="unnamed",location=("Detroit","Michigan","United States")),
            result(None,None,"Assembly line worker","employment","medium",C,
                   "Early U.S. work before returning to journalism in 1928; not precisely dated.",EARLY,
                   "The Allenspark retrospective places Wagener in assembly-line work in Chicago before returning to journalism.",
                   "The source identifies no company, industry or plant.",
                   ("wind",),field="unnamed",location=("Chicago","Illinois","United States")),
        ],
    }
    batch=None
    for page in (486,487):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],v[6],(("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),
                  additions.get((pg,r),[])) for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 810 historical news affiliations, intake categories and unmerged names")
        if batch is None:
            batch=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                batch[table].extend(part[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,match,timing,support,context=(),**fields):
        cites=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,sources=cites,**fields)

    for page,r,aff_key,claim_key,category in (
        (486,34,"charles-wade-army-category-b992","occupation-charles-s-wade-b992","repairmen and mechanics, n.e.c."),
        (486,43,"frederick-wadley-army-category-b992","occupation-frederick-j-wadley-iii-b992","policemen and detectives, public service"),
        (487,3,"stanley-s-wager-army-category-b993","army-category-stanley-s-wager-b993","student"),
    ):
        note=ROWS[(page,r)][5]
        timing="The reported date is Army intake, not a civilian work or education interval and not an OSS assignment date."
        amend("affiliations",aff_key,end_date=None,relationship_type="student" if r==3 else "unknown",
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(claim_key,f"The protected Army observation dated {PINS[page,r][1]} records the category: {category}.",
               note,timing,("army","codes"),("tech",))
    revise("identity-bertus-harry-wabeke-b992",WABEKE,WABEKE,
           "The dated imprint is wartime; the precise OSS sequence is unknown.",("index","afsa"),("wabeke-imprint","army"))
    amend("affiliations","wachsmuth-umn-rotc-b992",end_date=None,research_notes=UMN,
          date_precision="Listed as an ROTC graduate in the June 12, 1943 commencement program; individual appointment dates unknown.")
    revise("rotc-john-e-wachsmuth-b992","The 1943 Minnesota commencement program lists the candidate John E. Wachsmuth among its ROTC graduates.",
           UMN,"Documented university training; neither an active-duty date nor an OSS accession is given.",("umn",),("index",))
    amend("affiliations","siegfried-wagener-chicago-times-b993",start_date=None,relationship_type="professional_affiliation",
          immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,claim_confidence="high",
          publication_status="published",role_title="Columnist",research_notes=WAG,
          date_precision="Contemporary credit by 1942. Later accounts give 1939 and early 1942; precise start and end dates unverified.")
    revise("immediate-siegfried-wagener-chicago-times-b993","The 1942 Rolo book explicitly credits Wagener as the author of the Chicago Times radio-monitoring column.",
           WAG,"Column credited by 1942; no employment contract, start date or direct OSS transition identified.",
           ("rolo","county"),("nomination",),claim_type="other_pre_oss_affiliation",claim_confidence="high",publication_status="published")
    revise("last-civilian-siegfried-wagener-chicago-times-b993",
           "The 2010 local account puts the column's start in 1939; the 2018 landmark history places the Times pickup in early 1942.",
           WAG,"Unresolved dating; the sources may describe different events. No last civilian job is asserted.",
           ("wind","county"),("rolo",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","siegfried-wagener-kfel-b993",research_notes=WAG)
    revise("kfel-siegfried-wagener-b993","The Boulder County histories name KFEL as Wagener’s broadcaster; the landmark history dates the first broadcasts to 1941.",
           WAG,"Earlier radio contribution; no staff status, employer or final date is established.",("county","nomination"),("wind",))
    revise("identity-siegfried-wagener-b993",WAG,WAG,"Independent publishing credit in 1942; individual dates of OSS hiring and intervening affiliations unknown.",
           ("index","county","rolo"),("nomination","wind"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ARCHIVE,ID}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box810_documentary_review",
                 query_text=f'"{name}": Box 810 p. {pos[0]}/{pos[1]}; official military, contemporary bibliography, earlier civilian and variant-name checks.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(486,26),(486,42),(486,44),(486,46),(487,2)}))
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
