"""Box 794 documentary review: overlapping work, distinct Underwoods, and postwar controls."""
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
from scripts.generate_batch1524_box788_closeout import DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 794, "230/86/42/04", "2026-12-07", "b1530-box794-"
OUT = ROOT / f"research/evidence-box794-closeout_batch-1530_{DATE}.json"
OLD = ("evidence-page477-joe-ulmer-to-morris-unterberger-review_batch-974_2026-10-30.json",
       "evidence-page478-henry-untermeyer-to-robert-vacasovich-review_batch-975_2026-10-30.json")
V, PRE = "verified_employer_found", "documented_prewar_employer_found"
QUAL = dict(claim_confidence="medium", publication_status="publish_qualified")
IRVIN = ("The Presbyterian Historical Society explicitly identifies the same initialized housing manager as a wartime OWI "
         "and OSS consultant. The Philadelphia Housing Authority appointment in August 1941 preceded OSS and continued through "
         "May 1951. Treat it as a documented civilian employer that overlapped consulting, not an employer he left to join OSS.")
HORACE_H = ("Two studies identify Horace Horton Underwood and discuss his wartime OSS records. He taught and held the "
            "vice presidency and then the presidency of Chosen Christian College. He worked with the Presbyterian mission board "
            "after repatriation, alongside wartime information work. The start of the board role, pay and individual OSS "
            "appointment are not dated sufficiently to assert a last employer or a direct transfer.")
HORACE_G = ("The Korea Society and Yonsei identify the younger Horace Grant Underwood as an English instructor and Pacific "
            "Navy language officer. One account places his return and teaching in 1939, while the archive dates the instructor "
            "role to 1940–1941. Neither links his naval career directly to this unnumbered OSS filing; do not use his father's OSS papers.")
RICHARD = ("The protected Army comparison, exact initialized name and birth-year agreement distinguish Richard F Underwood. "
           "The obituary explicitly describes late-war Army and OSS service and identifies schooling before the 1942 departure "
           "from Korea. It identifies Adelphi Academy without independently dating its completion relative to the 1945 intake.")
MATTHEW = ("The protected December 1942 Army card and the named wartime OSS postal cover agree on the uncommon name. "
           "The Army card reports a stock-clerk category, not an employer or start/end date. The cover documents wartime duty, not prior work.")
WARREN = ("The sole September 1942 Army reserve literal is a candidate, not an independent OSS link. Berkeley and the obituary "
          "identify Warren Walter Unna and a 1943 degree. They place Chronicle employment before joining the Post, not necessarily "
          "before wartime or military service. The interview in which he was the interviewer describes the subject's OSS career, not his own.")
KAZUO = ("The private comparison agrees between the printed protected field and the line for Kazuo Unoki in the MIS language-school "
         "register. The Fort Snelling class is dated 1946, after OSS. It identifies the person but does not document an earlier employer "
         "or establish a transfer from language school to OSS.")
HENRY = ("The February 1941 Broadcasting notice and 1957 retrospective independently document the broadcaster's WABC career "
         "before active Army duty. The yearbook supplies wartime continuity for that broadcaster, not an explicit link to the "
         "unnumbered OSS filing. Keep these as qualified biographical evidence rather than an established OSS transfer or identity.")

ROWS = {
    (477,28):row("George A Uman","Other Uman names and civilian directory hits neither resolve this initialized entry nor date pre-OSS work.","Verify signed full name and earlier appointments."),
    (477,29):row("Karl S Umberger","The padded comparison missed; the one 1941 literal and other Umberger records do not link to the field or a prior workplace.","Check the original identifier type, signature and earlier work.",status=ID),
    (477,30):row("Marcia Umbsen","A same-name California banking report is a depositor record, not employment. Directory and firm-name leads neither identify work by Marcia nor link her to this unnumbered filing.","Verify signed identity and earlier work; do not attach a namesake's real-estate firm."),
    (477,31):coded("Max E Umpleby","The 1943 Army card records a student category, not a school or attendance dates. A division roster corroborates a wartime Army lead but does not establish a prior institution.","Find education and first Army or OSS assignment records."),
    (477,32):row("Irvin W Underhill",IRVIN,"Locate dated OWI/OSS appointment records and the mission-board furlough or pay record.",prior=H,old=V),
    (477,33):row("Claire Leon Underwood","Neither the complete printed name nor variants identified a secure earlier position. Later Claire Underwood references are not corroborators.","Preserve the printed middle name Leon; verify signed record, dates and actual prior affiliation."),
    (477,34):row("Gailey B Underwood","The 1942 Army literal is not independently linked to the unnumbered filing. Other Gailey references do not establish earlier work.","Verify full name, service details and a dated work statement.",status=ID),
    (477,35):row("George W Underwood","The protected comparison missed and the seven literal Army entries do not establish a match. They do not supply an identifiable earlier employer for this filing.","Seek the full name and two independent service or civilian corroborators.",status=ID),
    (477,36):row("Horace H Underwood",HORACE_H,"Consult RG 226 E92 folder 364 and the mission board appointment record for timing and employment terms.",prior=H,old=PRE),
    (477,37):row("Horace G Underwood",HORACE_G,"Locate a signed cross-reference to the younger man's specific wartime assignment and faculty appointment.",prior=H,old=PRE,identity=Q,status=ID),
    (477,38):row("Irene J Underwood","Civic and wartime same-name references did not independently identify this unnumbered filing or earlier work.","Find signed middle name and an independently dated work history."),
    (477,39):row("James B Underwood","The two January 1946 literal Army entries are additional leads, not matches to the unnumbered OSS filing or proof of an earlier job.","Seek two wartime identifiers and original prior-work statement.",status=ID),
    (477,40):row("Orval Underwood","The exact field comparison missed. Orval/Orville search variants do not establish a signed identity or a prior position.","Check the exact printed forename, original field type and dated earlier work.",status=ID),
    (477,41):row("Richard F Underwood",RICHARD,"Find the dated Adelphi enrollment and initial Army and OSS orders; do not backdate later degrees.",prior=H,old=OCC,status=DONE),
    (477,42):row("William A Underwood","The padded comparison missed. Seven literal candidate cards with differing dates and categories cannot be attached to this initialized filing.","Require independent signed identifiers; verify a dated earlier job.",status=ID),
    (477,43):coded("Matthew J Ungerleider",MATTHEW,"Find the signed civilian employment history and unit orders. Do not use a postal cover as proof of a civilian role."),
    (477,44):row("Warren W Unna",WARREN,"Seek a wartime service document that independently links him to OSS, and a dated early Chronicle staff record.",prior=Q,old=OCC,status=ID),
    (477,45):row("Kazuo Unoki",KAZUO,"Request earlier assignments and any pre-service work statement, not a projection of 1946 training.",prior=H,identity=F),
    (477,46):row("Morris Unterberger","The literal and variant searches did not independently tie contemporaneous civil or wartime namesakes to the unnumbered filing or a dated role.","Confirm the signed name, service context and original prior work."),
    (478,1):row("Henry Untermeyer",HENRY,"Seek the individual OSS file or signed Army service record connecting the radio producer to this listing.",prior=H,old=PRE,identity=Q,status=ID),
}
PINS={(477,31):("name_agrees","1943-03-10","992",ENTRY),(477,41):("name_agrees","1945-06-27","992",ENTRY),
      (477,43):("name_agrees","1942-12-02","138",ENTRY)}
LITERAL={(477,r):n for r,n in ((29,1),(31,1),(34,1),(35,7),(39,2),(41,2),(42,7),(43,1),(44,1))}
PAD=frozenset({(477,29),(477,42)})
MISSES=frozenset({(477,35),(477,40),(477,45)})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=477",archival_identifier="RG 226, Entry A1-224, Box 794",
               locator="Printed pp. 477/28–46 and 478/1; distinct Underwood filings."),
          dict(army,key=P+"army",locator="Scoped exact, padded and literal comparisons; protected numbers withheld."),
          dict(tech,key=P+"tech",locator="Army and reserve observation date and layout semantics."),
          dict(codes,key=P+"codes",locator="Civilian status categories are not employers or dated work.")]
    for k,key in {
        "phs":"phs-irvin-underhill-papers-b974","phs-bio":"phs-irvin-underhill-biography-b974",
        "koreasociety":"korea-society-horace-underwood-b974","yonsei":"yonsei-horace-underwood-b974",
        "ihouse":"berkeley-ihouse-warren-unna-b974","air":"eighth-afhs-matthew-ungerleider-b974",
        "trade57":"broadcasting-henry-untermeyer-b975",
    }.items():
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,publisher,date,loc,q in (
        ("murrow","https://exhibits.tufts.edu/spotlight/edward-r-murrow/feature/social-work-nonprofits-philanthropy",
         "Social Work, Nonprofits, & Philanthropy","Tufts Archival Research Center","Tufts University",None,"This I Believe: Irvin Underhill, Richard Allen Homes manager; corroborates role, not start date.",B),
        ("koreajournal","https://www.accesson.kr/kj/assets/pdf/8543/journal-60-4-86.pdf",
         "Korean Sovereignty, Liberal Democratic Society, and the Underwoods, 1916–1951","Elizabeth Underwood","Korea Journal","2020","Printed pp. 91, 98 and 111–112; college sequence and RG 226 Entry 92, folder 364 references.",C),
        ("seoul","https://iris.unive.it/retrieve/e4239ddd-b21f-7180-e053-3705fe0a3322/No_Distinction_between_Sacred_and_Secular.pdf#page=12",
         "No Distinction between Sacred and Secular: Horace H. Underwood and Korean-American Relations, 1934–1948","An Jong Chol","Seoul Journal of Korean Studies","2010","Printed pp. 235–237; 1942 return, mission-board work and wartime information work.",C),
        ("richard","https://www.renner-wikoffchapel.com/obituaries/richard-underwood",
         "Richard F. Underwood obituary",None,"Renner-Wikoff Chapel","2023","Birth-year context, early schooling and explicit late-war OSS service.",C),
        ("postal","https://militaryphs.org/B/BUL_Sum_2014.pdf#page=5",
         "Office of Strategic Services (OSS): wartime postal evidence",None,"Military Postal History Society Bulletin","2014","Summer issue, pp. 5–6, figure 3; contemporary envelope to OSS detachment and matching name.",C),
        ("unoki","https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=162",
         "Military Intelligence Service Language School Registry 1941–46",None,"Japanese American Veterans Association",None,"PDF image 162; Fort Snelling 1946 class; protected field checked and omitted.",B),
        ("unnapost","https://www.washingtonpost.com/local/obituaries/warren-unna-journalist-and-post-bureau-chief-in-india-dies-at-93/2017/02/14/44456e1a-f2db-11e6-a9b0-ecee7ce475fc_story.html",
         "Warren Unna, journalist and Post bureau chief in India, dies at 93",None,"The Washington Post","2017-02-14","Degree and Army context; Chronicle career not dated before Army entry.",C),
        ("macomber","https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004mac07/2004mac07.pdf#page=1",
         "Interview with William B. Macomber Jr.","Warren Unna","Library of Congress",None,"Title and introduction: Unna was interviewer, not the subject who describes OSS.",A),
        ("trade41","https://www.worldradiohistory.com/Archive-BC/BC-1941/1941-02-03-BC.pdf#page=34",
         "Broadcasting, 3 February 1941: WABC personnel notice",None,"Broadcasting","1941-02-03","Printed p. 32; WABC program producer enters active Army service.",C),
        ("yearbook","https://www.worldradiohistory.com/Archive-BC-YB/1944/1944-BC-YB.pdf#page=64",
         "Broadcasting Yearbook, 1944: wartime service roster",None,"Broadcasting","1944","PDF image 64; Untermeyer as Army major affiliated with WABC, no OSS assignment.",C),
        ("umpleby","https://worldwartwoveterans.org/wp-content/uploads/2023/02/Roster-Part-A-Pictorial-History-of-the-36th-Infantry-Division-Texas-Infantry-Division-Part-3-of-4.pdf#page=51",
         "Pictorial History of the 36th Infantry Division: roster",None,"36th Infantry Division",None,"PDF image 51; Max E. Umpleby roster observation; exact school or dates not given.",C),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    org_names={"pha":"Philadelphia Housing Authority","mission":"Presbyterian Church in the U.S.A. West Africa Mission",
               "yonhi":"Yonhi College","board":"Board of Foreign Missions of the Presbyterian Church in the U.S.A.",
               "berkeley":"University of California, Berkeley","wabc":"WABC (CBS-owned New York radio station)"}
    ids={k:db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(n,)).fetchone()[0] for k,n in org_names.items()}
    ids.update(navy="f45dd890-7883-5272-9f32-4eb34218760f",army="28a26f92-78af-5a1a-9c09-a843eb5975b4")
    for k,b,slug in (("navy",0,"horace-g-underwood-us-navy-language-officer-b974"),("army",1,"henry-untermeyer-army-b975")):
        organization_key=prior_item(old,"affiliations",slug)["organization_key"]
        cj=prior_item(old,"organizations",organization_key)
        # Resolve the historical linked branch, not any same-named organization.
        rows=db.execute("""SELECT DISTINCT a.organization_id FROM affiliations a
                          JOIN person_entities p USING(person_id) JOIN organizations o USING(organization_id)
                          WHERE p.display_name=? AND o.canonical_name=?""",
                        (("Horace G Underwood","Henry Untermeyer")[b],cj["canonical_name"])).fetchall()
        ids[k],=rows[0]
        if len(rows)!=1:
            raise ValueError(f"Ambiguous previous branch for {k}")
    orgs=[existing_org(db,P+k,v) for k,v in ids.items()]
    orgs.append(dict(key=P+"seoul-school",canonical_name="Seoul Foreign School",historical_name="Seoul Foreign School",
                     organization_type="school",sector="academia_and_research",city="Seoul",country="Korea",
                     normalization_notes="Historical school; earlier attendance, not an employer or degree."))
    additions={
        (477,32):[result(None,None,"Bank cashier","employment","high",B,"Several years before entering ministry in 1925; work dates unstated.",
                          EARLY,"The archived biographical note records earlier bank cashier work in Philadelphia.",
                          "No bank name or exact employment interval is given.",("phs",),field="unnamed",
                          location=("Philadelphia","Pennsylvania","United States"))],
        (477,36):[
            result("yonhi","Chosen Christian College","Professor","employment","high",C,"Before or alongside administrative duties; exact term unassigned.",
                   EARLY,"The scholarly history identifies teaching as a separate stage of Horace Horton's Chosen Christian College career.",
                   "The professorial role is distinct from later officer titles; no exact dates or payroll transition are asserted.",("koreajournal",),field="named"),
            result("yonhi","Chosen Christian College","Vice president","employment","high",C,"Vice presidency documented from 1928; later presidency is recorded separately.",
                   EARLY,"The scholarly history identifies his college vice presidency in 1928.","Exact final day not stated.",("koreajournal",),start="1928",field="named"),
            result("board","Presbyterian Church in the U.S.A. Board of Foreign Missions","Mission-board officer","professional_affiliation","high",C,
                   "After repatriation in 1942; also held during wartime information work.",OPEN,
                   "The study identifies the older Underwood's U.S. mission-board work alongside wartime information work.",
                   "The study does not establish pay, exact appointment date, or cessation of board work at OSS entry.",("seoul",),("koreajournal",)),
        ],
        (477,41):[
            result("seoul-school","Seoul Foreign School","Pupil","student","high",C,"Before the documented 1942 departure from Korea.",
                   EARLY,"The obituary identifies Richard's formal schooling in Seoul before repatriation.",
                   "Schooling predates Army service; exact enrollment and leave dates are not supplied.",("richard",),("army",),
                   location=("Seoul",None,"Korea")),
            result("army","United States Army","Soldier","military_assignment","high",A,"June 1945 Army entry; later wartime OSS service, exact sequence not stated.",
                   OPEN,"The protected match dates Army entry to June 1945; the obituary confirms Army and late-war OSS service.",
                   "No individual first OSS assignment or intervening unit is dated.",("army","richard"),start="1945-06"),
        ],
    }
    refs={31:("umpleby",),32:("phs","phs-bio","murrow"),36:("koreajournal","seoul"),37:("koreasociety","yonsei"),
          41:("richard",),43:("postal","air"),44:("ihouse","unnapost","macomber"),45:("unoki",),1:("trade41","trade57","yearbook")}
    variants={32:["Irvin Windfield Underhill Jr."],36:["Horace Horton Underwood"],37:["Horace Grant Underwood II"],44:["Warren Walter Unna"]}
    batch=None
    for page in (477,478):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get(r),v[5],f"Box 794: {v[6]}",
                  (("army","tech","codes") if (page,r) in set(PINS)|set(LITERAL)|PAD|MISSES else ())+refs.get(r,()),additions.get((page,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        assembled=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                           reviewer="Before OSS: Box 794 overlapping civilian work, service, and candidate identities")
        if batch is None:
            batch=assembled
        else:
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(assembled[key])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,slug in ((31,"max-e-umpleby"),(41,"richard-f-underwood"),(43,"matthew-j-ungerleider")):
        note=ROWS[477,r][5]
        timing="Army intake records a category, not dates of work or enrollment."
        amend("affiliations",f"{slug}-occupation-b974",relationship_type="unknown",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        cite(f"occupation-{slug}-b974",note,timing,("army","codes"),("tech",),claim_type="occupation")
    amend("affiliations","irvin-underhill-philadelphia-housing-authority-b974",organization_key=P+"pha",
          immediate_pre_oss=False,last_civilian_pre_service=True,pre_oss_temporal_basis=OPEN,
          date_precision="August 1941–May 1951 appointment; 1940s OSS consulting overlapped; no transfer date.",research_notes=IRVIN)
    cite("immediate-irvin-underhill-pha-b974","The Philadelphia Housing Authority appointment was already underway when Underhill undertook OSS consulting.",
         IRVIN,("phs","murrow"),("phs-bio",),claim_type="other_pre_oss_affiliation")
    cite("last-civilian-irvin-underhill-pha-b974","Philadelphia Housing Authority is Underhill's last documented civilian employer before wartime consulting; he retained the housing role.",
         IRVIN,("phs","murrow"),("phs-bio",))
    amend("affiliations","irvin-underhill-west-africa-mission-b974",organization_key=P+"mission",research_notes="Appointed in March 1928; in Cameroun from 1929 to furlough in November 1940. Furlough did not end his mission association; resignation in 1947.",
          date_precision="Mission appointment to return on furlough, not termination of board affiliation.")
    amend("affiliations","horace-h-underwood-yonhi-president-b974",organization_key=P+"yonhi",
          organization_name_as_found="Chosen Christian College",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          date_precision="1934–1941 according to the studies; the relation of later mission-board work to OSS entry is not dated.",
          claim_confidence="high",publication_status="published",research_notes=HORACE_H)
    cite("identity-horace-horton-underwood-b974",HORACE_H,"The studies locate his individual wartime records; this is not his son's Naval service.",("index","koreajournal","seoul"))
    cite("last-civilian-horace-h-underwood-yonhi-b974","Horace Horton Underwood served as president of Chosen Christian College from 1934 to 1941.",
         "This was earlier confirmed college employment, not necessarily the last civilian role.",("koreajournal","seoul"),
         claim_type="other_pre_oss_affiliation",claim_confidence="high",publication_status="published")
    amend("affiliations","horace-g-underwood-chosen-christian-college-b974",organization_key=P+"yonhi",
          identity_confidence=Q,start_date=None,end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Teaching documented by 1940; sources differ on whether the role began after the 1939 return or in 1940.",research_notes=HORACE_G,**QUAL)
    amend("affiliations","horace-g-underwood-us-navy-language-officer-b974",organization_key=P+"navy",
          identity_confidence=Q,end_date=None,research_notes=HORACE_G,**QUAL)
    for key in ("identity-horace-grant-underwood-ii-b974","last-civilian-horace-g-underwood-chosen-b974","other-horace-g-underwood-navy-b974"):
        cite(key,HORACE_G,"College teaching precedes reported Navy service; chronology of any OSS assignment not independently documented.",("koreasociety","yonsei"),**QUAL)
    cite("identity-richard-f-underwood-army-b974",RICHARD,"The June 1945 intake is separate from the OSS appointment.",("index","army","richard"))
    cite("identity-matthew-j-ungerleider-b974",MATTHEW,"The 1942 card and 1944 postal evidence are separate observations.",("index","army","postal"),("air",))
    amend("affiliations","warren-unna-uc-berkeley-student-b974",organization_key=P+"berkeley",
          pre_oss_temporal_basis=OPEN,research_notes=WARREN,date_precision="Degree in 1943; the date of any OSS appointment is unverified.")
    cite("identity-warren-unna-candidate-b974",WARREN,"The later Chronicle role is not shown to predate service.",("ihouse","unnapost"),("army","macomber"))
    cite("other-warren-unna-berkeley-student-b974","The probable candidate graduated from Berkeley in international relations in 1943.",
         "The reported degree does not date an OSS assignment or name an earlier employer.",("ihouse","unnapost"),("army",))
    cite("identity-kazuo-unoki-mis-b974",KAZUO,"Fort Snelling training was 1946, not a proven pre-OSS posting.",("index","unoki"),
         source_quality=B,claim_confidence="confirmed",publication_status="published")
    amend("affiliations","henry-untermeyer-wabc-b975",organization_key=P+"wabc",identity_confidence=Q,research_notes=HENRY,**QUAL)
    amend("affiliations","henry-untermeyer-army-b975",organization_key=P+"army",identity_confidence=Q,end_date=None,
          pre_oss_temporal_basis=OPEN,research_notes=HENRY,**QUAL)
    for key in ("identity-henry-untermeyer-b975","last-civilian-henry-untermeyer-wabc-b975","wartime-henry-untermeyer-army-b975"):
        cite(key,HENRY,"The two articles document Army entry in 1941, not an individual OSS posting.",("trade41","trade57"),("yearbook",),**QUAL)

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status==ID or pos[1] in {32,36,41,43,45}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box794_documentary_review",
                 query_text=f'"{name}": Box 794 p. {pos[0]}/{pos[1]}; exact OSS identity, evidence-linked earlier work, institutional records and literal variants.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos[1] in {28,30,33,38,46}))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_misses=PAD,exact_misses=MISSES)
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
