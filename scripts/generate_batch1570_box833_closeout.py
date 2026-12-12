"""Close Box 833 with number-free evidence and no name-only employer attributions."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 833, "230/86/43/02", "2026-12-12", "b1570-box833-"
OUT = ROOT / f"research/evidence-box833-closeout_batch-1570_{DATE}.json"
OLD = "evidence-page501-white-to-whiting-review_batch-1011_2026-11-04.json"

PEREGRINE = (
    "The 1933 Harvard fellowship notice and an Army publication identify a plausible namesake with education in "
    "engineering and law. The Army publication dates its specified legal adviser position after World War II. "
    "Neither source supplies the independent wartime link needed to assign the career or the earlier education to this OSS filing."
)
FRED = (
    "The May 1933 Cisco Daily News identifies Frederick Whiteing as a United Press staff correspondent. "
    "The surviving printed Fred Whiteing index row has no protected field or further clue to his identity. "
    "The rare surname and compatible given names make a candidate, not a verified match or employer."
)
JORDAN = (
    "The exact protected Army comparison agrees; its 1943 record does not supply an interpretable civilian occupation. "
    "The Phillips Academy newspaper and the June 5, 1942 Lowell House program date school and committee observations. "
    "A later WGBH recollection does not establish a Harvard graduation year or earlier paid work, and the existence of the "
    "production committee does not date a direct transfer to the Army or OSS."
)
WHITLOW = (
    "Two separate rows print Flody C. and Floyd C. Whitlow. The first is unnumbered; the second's short protected field "
    "misses the padded comparison. Neither name spelling nor a later Floyd C. military lead establishes a cross-reference."
)

ROWS = {
    (501,19):coded("Norman White","The concordant reserve card gives skilled pattern or model maker, except paper. Same-name wartime mentions from other contexts do not identify his employer.",
        "Find a dated shop or manufacturer and record when reserve status became active duty.",prior=F),
    (501,20):coded("Owen V White","The individually concordant Army card records the cook category, excluding private-family cooks. It does not name a restaurant, institution, or work interval.",
        "Locate a dated employer that independently matches the signed name and earlier work.",prior=F),
    (501,21):row("Paul R White","Twenty literal Army results do not independently link the unnumbered filing to a signed wartime identity or earlier work.",
        "Recover the signed middle name and two corroborating identifiers.",status=ID),
    (501,22):row("Peregrine White",PEREGRINE,"Compare signed wartime identifiers against the 1933 fellowship and the Army biographical candidate.",status=ID),
    (501,23):coded("Peter L White","The concordant Army card records student in August 1944 without an institution. Neither that observation nor the other literal hits date a prior school interval or paid work.",
        "Locate signed enrollment and actual assignments rather than treating student as employment.",prior=F),
    (501,24):coded("Robert C White","The concordant March 1943 card lists the historical credit man category. The common-name search saturated; an air-service name lead does not corroborate a civilian credit employer.",
        "Find the signed civilian workplace and a period credit-department or payroll record.",prior=F),
    (501,25):row("Robert G White","Thirty-three literal Army observations do not establish a protected match, service branch, or earlier job. Neighboring Robert White initials are distinct.",
        "Require the signed middle name and at least two independent identity markers.",status=ID),
    (501,26):row("Robert L White","The unnumbered common-name candidate band saturated. Later records and differently initialized same-name filings do not resolve the indexed person.",
        "Recover an expanded signed name and a dated work or wartime marker first.",status=ID),
    (501,27):row("Robert W White","The common-name band saturated. A later employment-name lead does not date a wartime link or distinguish this initialized filing.",
        "Require independently dated records and two matching identity details.",status=ID),
    (501,28):coded("Samuel W White","The exact Army card records draftsman. British archive material concerns a same-name correspondent with no independent link to the signed Army and OSS identity.",
        "Seek a dated drafting office or employer; do not attach the unlinked archival candidate's newspaper.",prior=F),
    (501,29):row("Shirley White","Same-name civilian and institutional results cannot distinguish the unnumbered OSS entry or establish a preceding workplace.",
        "Identify signed full name and wartime place or assignment; do not infer a role from the given name."),
    (501,30):coded("Stanley W White","The exact January 1941 card records stenographer or typist; no employer, workplace or job interval is given.",
        "Find a dated office or civilian employer linked to the signed person.",prior=F),
    (501,31):row("Thomas I White","Three literal Army cards do not establish a protected match to this unnumbered filing. They do not identify a previous employer.",
        "Use the signed middle name to distinguish I from similarly read initials.",status=ID),
    (501,32):coded("Thomas J White","Only the exact card is accepted. It records general farm hand; the common-name band saturated and does not establish a specific farm, owner or work interval.",
        "Locate a separately corroborated farm or signed work statement; do not infer self-employment.",prior=F),
    (501,33):coded("Wallace B White","The exact card gives author, editor, or reporter, without selecting one of those roles or naming an outlet. Wallace H. White's career is a different initialized lead.",
        "Find a signed byline, staff directory or work record for the exact middle name.",prior=F),
    (501,34):coded("Wilbur C White","The exact August 1942 Reserve Corps card records chemical engineer. No plant, company, degree, active service date or earlier work interval is supplied.",
        "Check contemporaneous employers and professional registers against signed identity.",prior=F),
    (501,35):row("William H White","The literal common-name band saturated. Wartime same-name people and conjectural initials cannot identify this unnumbered filing.",
        "Require a signed expanded name and independently dated corroborators before assigning a workplace.",status=ID),
    (501,36):row("Woodrow W White","Thirty-one literal Army observations cannot identify this unnumbered filing or date earlier work.",
        "Match signed full name and independent wartime details, not a name-only selection.",status=ID),
    (501,37):row("Ralph E Whitecotton","The protected comparison confirms the name on a November 1945 card, after OSS ceased. The card is not evidence of a pre-OSS occupation or a civilian employer.",
        "Locate earlier service and signed work history; do not backdate the post-OSS occupation code.",prior=F),
    (501,38):row("Calvin L Whitehead","The exact initialized name did not independently link an institutional or wartime result to this unnumbered entry.",
        "Recover the signed middle name and confirm dated prior work separately."),
    (501,39):row("Charles S Whitehurst","The padded field comparison missed and the single literal is unlinked. The postwar Foreign Service lead and the differently specified wartime coal producer do not tie to the OSS filing.",
        "Check signed number, suffix and original recruitment chronology; do not adopt a later diplomatic post.",status=ID),
    (501,40):row("Fred Whiteing",FRED,"Confirm signed full name and a wartime link to the United Press correspondent before naming an employer.",status=ID),
    (501,41):row("Jordan M Whitelaw",JORDAN,"Check registrar records and signed 1942–1943 employment and appointment material without assuming paid music work.",
        prior=F,old="completed"),
    (501,42):row("Margery D Whiteley","Whiteley and Whitley search variants yielded no dated corroboration for the initialized unnumbered filing.",
        "Use signed spelling and middle name to check prior employment; do not merge with the next filing."),
    (501,43):row("Susan Whiteley","No independently matched earlier work or signed wartime appointment was found. The adjacent Margery Whiteley has a distinct indexed name.",
        "Recover the original signed name and dated prior work or institutional affiliation."),
    (501,44):row("William A Whitfield","Three Army literals and postwar professional namesakes lack a link to this unnumbered record or dated earlier work.",
        "Find signed middle name and two independent corroborators.",status=ID),
    (501,45):row("Ben L Whiting","One literal Army result is unlinked, and longer given-name alternatives cannot be attached without signed corroboration.",
        "Confirm the given-name form and middle name before attaching pre-service work.",status=ID),
    (501,46):row("Herbert Whiting","One literal card and related spelling variants do not establish that this unnumbered entry belongs to a particular earlier employer.",
        "Seek signed full name and a dated work or assignment record.",status=ID),
    (502,1):row("Jack Whitley","Three literal Army candidates cannot identify the earlier work of this unnumbered filing. Jack and John and Whitley and Whiteley are search variants only.",
        "Check the signed spelling and at least two independent wartime markers.",status=ID),
    (502,2):row("Flody C Whitlow",WHITLOW,"Compare the two signed jackets and explicit cross-references; preserve Flody as printed.",status=ID),
    (502,3):row("Floyd C Whitlow",WHITLOW,"Check the original number and compare the Flody filing; no Army record or earlier employer is inferred.",status=ID),
    (502,4):row("Alain S Whitman","Variants in the given name and surname do not independently establish a dated employment or service identity.",
        "Use the signed middle name and original dated recruitment or work records."),
}
PINS={(501,r):("name_agrees",d,c,k) for r,d,c,k in (
    (19,"1942-08-21","517",RES),(20,"1942-07-13","226",ENTRY),(23,"1944-08-15","992",ENTRY),
    (24,"1943-03-09","085",ENTRY),(28,"1942-12-07","048",ENTRY),(30,"1941-01-27","137",ENTRY),
    (32,"1944-04-12","316",ENTRY),(33,"1942-10-14","006",ENTRY),(34,"1942-08-26","015",RES),
    (37,"1945-11-20","479",ENTRY),(41,"1943-02-09","993",ENTRY),
)}
LITERALS={(501,r):n for r,n in ((19,11),(20,1),(21,20),(22,2),(23,3),(25,33),(28,4),(30,7),(31,3),
                                (33,2),(34,3),(36,31),(37,1),(39,1),(41,1),(44,3),(45,1),(46,1))}
LITERALS[(502,1)]=3
PADDED=frozenset({(501,39),(502,3)})
SATURATED=frozenset((501,r) for r in (24,26,27,32,35))


def verify_box(db,archive):
    pair=db.execute("""
        SELECT s.source_row_number,length(coalesce(s.serial_number_normalized,'')),p.person_id
        FROM source_records s JOIN person_source_links p USING(source_record_id)
        WHERE source_page=502 AND source_row_number IN (2,3) ORDER BY s.source_row_number
    """).fetchall()
    if [(r,n) for r,n,_ in pair]!=[(2,0),(3,7)] or len({p for _,_,p in pair})!=2:
        raise ValueError("The separately printed Whitlow filings require rechecking.")
    verify_cohort(db,archive,box=BOX,location=LOC,printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,saturated=SATURATED,padded_misses=PADDED)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 833",
            locator="Printed p. 501 rows 19–46 and p. 502 rows 1–4; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped individually concordant Army and reserve records; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment and reserve-event layouts; observation dates, not employment intervals."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation labels; no employer field."),
        dict(prior_item(old,"sources","loc-bernstein-scrapbook-whitelaw-b1011"),key=P+"lowell"),
        dict(prior_item(old,"sources","phillipian-whitelaw-b1011"),key=P+"phillipian"),
        source(P+"wgbh","https://www.wgbhalumni.org/2021/06/17/the-money-room-how-i-got-there/",
            "The Money Room: How I Got There",None,"WGBH Alumni Network","2021-06-17",
            "Recollection of later broadcast career and undated degree; context only.",C),
        source(P+"cisco","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/b169ebc6-9205-4690-96ad-c393f726df98/content#page=3",
            "Behind the War Scenes in the Far East","Frederick Whiteing","Cisco Daily News / Texas Tech University Libraries","1933-05-16",
            "Printed p. 3; United Press staff-correspondent byline, not an OSS identity bridge.",C),
        source(P+"crimson","https://www.thecrimson.com/article/1933/6/22/seven-members-of-1933-awarded-fellowships/",
            "Seven Members of 1933 Awarded Fellowships for Study and Travel",None,"The Harvard Crimson","1933-06-22",
            "Fiske Scholarship and class of 1933; candidate only.",C),
        source(P+"army-news","https://asc.army.mil/docs/pubs/alt/archives/1963/Aug_1963.PDF#page=23",
            "AROD Employee Drafts Final SACLANT Summary",None,"Army Research and Development Newsmagazine","1963-08",
            "PDF image 23; named postwar legal-adviser role and earlier education, but no OSS identification.",A),
        source(P+"british-index","https://cdn.nationalarchives.gov.uk/documents/file-list-kv-march-2011.pdf#page=29",
            "March 2011 release list: KV 2/3505",None,"The National Archives (UK)","2011-03",
            "PDF image 29; similarly named overseas correspondent, not linked to the indexed draftsman.",A),
        source(P+"coal","https://www.govinfo.gov/content/pkg/FR-1942-12-15/pdf/FR-1942-12-15.pdf#page=71",
            "Federal Register: Bituminous Coal Division docket B–281",None,"U.S. Government Printing Office","1942-12-15",
            "PDF image 71; Charles Whitehurst without matching middle name or wartime identity bridge.",A),
    ]
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("phillips","10e3d23c-79af-5b41-b2e9-d3b47e1a69d7"),("lowell-org","f2a0c139-84ca-593b-a5cf-9331c58a1010"),
    )]
    refs={(501,22):("crimson","army-news"),(501,28):("british-index",),(501,39):("coal",),(501,40):("cisco",),
          (501,41):("lowell","phillipian","wgbh")}
    army_scope=set(PINS)|set(LITERALS)|PADDED|SATURATED
    batch=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 833 dated education and occupational evidence, with namesakes withheld",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=[],claims=[],person_updates=[],research_attempts=[])
    people={}
    for page in (501,502):
        cases={r:(v[0],BOX,v[2],4 if (p,r)==(501,39) else 3 if p==501 else 1,
                  v[3],v[4],None,v[5],v[6],(("army","tech","codes") if (p,r) in army_scope else ())+refs.get((p,r),()),[])
               for (p,r),v in ROWS.items() if p==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=f"{P}p{page}-",page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            pos=(page,r)
            people[pos]=u["person_id"]
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box833_documentary_review",research_agent_version=P+"v1",
                query_text=f'"{cases[r][0]}": p. {page} row {r}; separately scoped wartime, indexed, variant-name and period occupation research.',
                rejection_reasons=ROWS[pos][5],
                candidate_sources_rejected=LITERALS.get(pos,0) if pos not in PINS else 0)
        for k in ("person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def links(items):
        return [dict(source_key=P+k,locator_override=loc,support_type=kind) for k,loc,kind in items]

    def revise(key,statement,note,timing,items):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            match_notes=note,identity_match_assessment=note,temporal_assessment=timing,sources=links(items))

    S, CTX = "supports","context_only"
    for r in (19,20,23,24,28,30,32,33,34):
        slug=ROWS[(501,r)][0].lower().replace(" ","-")
        aff_key=f"{slug}-army-occupation-row{r}-b1011"
        category=prior_item(old,"affiliations",aff_key)["occupation"]
        _,date,code,layout=PINS[(501,r)]
        intake="Enlisted Reserve Corps intake" if layout==RES else "Army enlistment"
        timing=f"The {date} {intake} dates the category observation alone; no job interval or first OSS appointment is established."
        amend("affiliations",aff_key,end_date=None,date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=ROWS[(501,r)][5])
        revise(f"occupation-{slug}-row{r}-b1011",f"The {date} {intake} lists the category {category}; no employer or institution is named.",
            ROWS[(501,r)][5],timing,(("army",f"{date}, {intake}; protected field withheld",S),("codes",code,S),("tech","Intake layouts",CTX)))
    amend("affiliations","jordan-whitelaw-phillips-student-b1011",organization_key=P+"phillips",end_date=None,
        date_precision="The February 26, 1938 school newspaper dates an observation of student participation, not his departure.")
    revise("student-jordan-whitelaw-phillips-b1011",
        "Phillips Academy's student newspaper identifies Jordan Whitelaw as a Means Essay Prize competitor in February 1938.",
        JORDAN,"School participation is documented before the war; it does not establish an attendance interval or employment.",
        (("phillipian","Issue pp. 1 and 4",S),("army","Protected identity comparison; identifier withheld",CTX)))
    amend("affiliations","jordan-whitelaw-lowell-musical-b1011",organization_key=P+"lowell-org",end_date=None,
        pre_oss_temporal_basis=EARLY,date_precision="June 5, 1942 performance program, not the committee appointment or separation date.",
        research_notes=JORDAN)
    revise("affiliation-jordan-whitelaw-lowell-musical-b1011",
        "The June 5, 1942 Lowell House Musical Society program names Jordan Whitelaw on the production committee.",
        JORDAN,"Earlier documentary observation; neither a paid job nor the immediate predecessor to OSS.",
        (("lowell","PDF image 16; scrapbook p. 10",S),("army","February 1943 intake, not an OSS assignment order",CTX),
         ("wgbh","Postwar reminiscence; no earlier employment established",CTX)))
    for pos,name,note,items in (
        ((501,22),"peregrine",PEREGRINE,(("crimson","Scholarship notice",S),("army-news","PDF image 23; not wartime identification",CTX))),
        ((501,40),"whiteing",FRED,(("cisco","Printed p. 3, identified byline",S),)),
    ):
        batch["claims"].append(dict(key=P+"candidate-"+name,person_id=people[pos],claim_type="identity",
            claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="No individual OSS appointment or authenticated identity cross-reference.",
            source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",sources=links(items)))
    return EvidenceBundle.model_validate(batch)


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
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                     ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
