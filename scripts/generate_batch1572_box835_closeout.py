"""Audit 25 Box 835 filings with pre-service evidence distinct from Army intake."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 835, "230/86/43/03", "2026-12-12", "b1572-box835-"
OUT = ROOT / f"research/evidence-box835-closeout_batch-1572_{DATE}.json"
OLD = ["evidence-page502-whitley-to-wiener-review_batch-1012_2026-11-04.json",
       "evidence-page503-wiener-to-wiley-review_batch-1013_2026-11-04.json"]
DONE, CON = "completed", "conflicting"

GEORGE = ("The concordant Army intake establishes the indexed George A. Wickes. His own recorded interview confirms "
          "the Army sent him to Berkeley to study Vietnamese. The Oregon Quarterly dates that posting to 1943 and "
          "connects it to his OSS recruitment; a separate interview identifies the Army Specialized Training Program. "
          "He was a soldier studying at Berkeley, not its employee. The card's civilian student code does not name a school.")
HOWARD = ("A June 1943 letter identifies Howard Wiedemann as a Navy ensign then serving in OSS. That contemporary "
          "name, service branch and wartime agency agree with the later indexed naval lieutenant (junior grade). "
          "The same correspondence identifies Howard M. Wiedemann as a University of Buffalo graduate and an Institute-funded "
          "researcher and places him in Harvard's graduate program. Research support and enrollment are not appointments to paid staff.")
DONALD = ("The concordant February 1941 card records the broad author/editor/reporter category, without naming an outlet. "
          "The Rochester-area 1940 directory contains an identically initialized student, but lacks a second independent "
          "link to the Army record. A manufacturing-worker hit in the 1943 directory falls under a different surname heading.")
FREDERICK = ("Padding the short protected field returns a name-concordant 1939 Army card, but the padding is a "
             "hypothesis and the Army birth-year field cannot be reconciled to the namesakes reviewed. The civilian code is not attributed.")
HENRY = ("The exactly matching protected field points to a materially different name on an April 1946 Army card, "
         "after OSS had been disbanded. Neither that card's occupation nor the unlinked literal-name hit identifies this filing.")

ROWS = {
    (502,27):coded("Charles F Wible Jr.","The concordant April 1943 reserve intake records student without naming a school. The Seymour graduate-study notice dates from 1946, not before OSS.","Find original pre-service enrollment and the signed reserve-to-active service dates.",prior=F),
    (502,28):row("Robert Wichmann","The unnumbered filing has no independent evidence linking a name variant to wartime service and earlier work.","Check the signed name and first wartime assignment; do not substitute Wichman or Wickmann."),
    (502,29):coded("Frank J Wicichowski","The concordant 1943 card records unskilled nonprocess manufacturing, with no named plant. A differently initialized obituary-index hit is not this person.","Find a dated employer and signed work statement; preserve Wicichowski as printed.",prior=F),
    (502,30):row("Norman C Wicker","One literal Army candidate could not be independently tied to this filing. The neighboring Norman E. entry has a different printed initial.","Recover the signed middle name and corroborating wartime details before assigning earlier work."),
    (502,31):row("Norman E Wicker","One unlinked Army literal does not establish the identity or job of the Norman E. filing. The Norman C. entry remains separate.","Compare signed names and job records against both jackets."),
    (502,32):row("Eleanor E Wickert","Name variants and dated-work searches did not independently identify this unnumbered filing or a pre-OSS post.","Obtain a signed expanded name and dated recruitment or earlier employment statement."),
    (502,33):row("George A Wickes",GEORGE,"Seek Army school and reassignment orders to date his transfer; separate possible civilian study before Army entry.",
                 prior=F,old="occupation_only_found",status=DONE),
    (502,34):row("John A Wickham","Same-name military results were insufficient to distinguish this unnumbered entry from other generations and branches.","Require a signed middle name and two independent identity markers."),
    (502,35):row("Richard V Wickham","A single literal Army name has no identifying link to the filing or named earlier employer.","Verify the signed middle name and an independent dated wartime record."),
    (502,36):row("Jeannette Wicks","Jeannette and Jeanette, and Wicks and Wickes, are query variants. Searches did not substantiate a dated work or wartime identity match.","Recover signed spelling and earlier work before linking any of the candidates."),
    (502,37):row("Walter F Wicks","Wicks and Wickes queries surfaced differently initialized names without an independent match or pre-OSS workplace.","Check signed middle name and dated service and work records."),
    (502,38):coded("Donald R Widman",DONALD,"Compare a signed middle name and study history with the Rochester directory, and seek a dated byline or staff record.",prior=F),
    (502,39):row("Frederick J Widmayer",FREDERICK,"Check the signed original field, year of birth, branch and first service action. Keep the padded card provisional.",identity="probable"),
    (502,40):coded("Dean R Widrig","The December 1942 reserve card gives a combined line or field-service occupation. Searches do not distinguish telephone, telegraph or power work, or name a company.","Check the original work history and active-duty date; do not assume a public utility.",prior=F),
    (502,41):row("Howard Wiedemann",HOWARD,"Check the Navy commission, dated assignment orders and Institute administrative files for any explicit employment arrangement.",identity=H,status=DONE),
    (502,42):row("Hermann C Wiegert","The exact Army comparison missed. Hermann/Herman and Wiegert/Wiegart searches do not establish a dated earlier post.","Read the original protected field and signed full name before attaching a branch or employer."),
    (502,43):row("Clarion B Wiener","The distinctive printed given name did not yield an independent wartime or employment link. Plausible OCR expansions are not corrections.","Confirm the original signature and seek prewar work under verified variants."),
    (502,44):row("Irene P Wiener","Same-name international archival results lack the printed middle initial and a second corroborator. No earlier post can be assigned.","Check signed name and wartime place or appointment before adopting an earlier-work lead."),
    (502,45):row("Louis L Wiener","A differently specified earlier serviceman and surname variants do not independently identify this filing or earlier employer.","Recover signed middle name and separate wartime evidence."),
    (502,46):row("Max Wiener","Three unlinked Army name results cannot select an identity. European and U.S. same-name records are not interchangeable.","Confirm full signature, branch and at least two independently corroborated identifiers."),
    (503,1):row("Thomas Wiener","Name and historical variant searches did not connect the filing to an independently dated employer or wartime appointment.","Check signed given and middle names and original career statement."),
    (503,2):row("Walter F Wiener","Unnumbered entry and no independently tied employment or prior assignment despite initial and spelling variants.","Use a signed expanded middle name and corroborating wartime identifiers."),
    (503,3):row("August I Wieners","The exact protected comparison missed. Preserve the printed final s, initial and Pfc. grade; no earlier job is established.","Check the original protected field and dated active-duty and prior-work history."),
    (503,4):row("Harold J Wiens","A lone Army literal and differently named service leads are not enough to assign earlier employment.","Confirm signed middle name and independent wartime details; retain Wiens as printed."),
    (503,5):row("Henry W Wieringa",HENRY,"Compare the signed original jacket and active-service chronology; do not attribute the 1946 card or an employer.",prior=CON,old="conflicting_sources"),
}
PINS = {(502,r):("name_agrees",date,code,layout) for r,date,code,layout in (
    (27,"1943-04-27","992",RES),(29,"1943-03-11","963",ENTRY),(33,"1943-07-14","992",ENTRY),
    (38,"1941-02-25","006",ENTRY),(39,"1939-11-06","556",ENTRY),(40,"1942-12-09","553",RES),
)}
PINS[503,5]=("name_conflict","1946-04-22","078",ENTRY)
LITERALS={(502,r):1 for r in (27,29,30,31,33,35,38,39,40)}|{(502,46):3,(503,4):1,(503,5):1}
RANKS={(502,27):"Cpl.",(502,33):"Sgt.",(502,41):"Lt. (jg)",(503,3):"Pfc."}
PADDED=frozenset({(502,39)})
MISSES=frozenset({(502,42),(503,3)})


def verify_box(db,archive):
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),"Navy" if pos==(502,41) else "") for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_matches=PADDED,exact_misses=MISSES,
        spelling_checks={(503,5):("PULS","KENNETH","M")},
        background_checks={(502,39):("23","85"),(502,38):("23","18")})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(k) for k in OLD]
    idx,army,tech,codes=official()
    icwa="https://www.icwa.org/wp-content/uploads/2018/04/May-Kenneth-V.1.pdf"
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 835",
             locator="Printed p. 502 rows 27–46 and p. 503 rows 1–5. Protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 835 card comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Enlistment and Enlisted Reserve Corps layouts, date and background fields."),
        dict(codes,key=P+"codes",locator="Army compiled civilian occupation categories."),
        source(P+"quarterly","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/0684733e-6c6a-42c5-8920-6bae0184ccb0/content#page=52",
            "The Spy Who Taught Me","Laurie Notaro","Oregon Quarterly / University of Oregon","2017",
            "Autumn issue, PDF image 52; study at Berkeley in 1943 and subsequent OSS recruitment.",B),
        source(P+"interview","https://www.klcc.org/education/2017-09-29/uo-professor-remembers-his-time-as-a-spy-in-vietnam",
            "UO Professor Remembers His Time As A Spy In Vietnam","Rachael McDonald","KLCC","2017-09-29",
            "Recorded interview and transcript; Wickes describes Army-directed Vietnamese study at Berkeley.",C),
        source(P+"program","https://ardsleyhistoricalsociety.squarespace.com/the-timepiece/textbook-wars",
            "Textbook Wars — The Missing Lessons of the Vietnam War",None,"Ardsley Historical Society",None,
            "Note 10; author's interview identifies the Army Specialized Training Program.",C),
        source(P+"icwa37","https://www.icwa.org/wp-content/uploads/2015/10/JNH-20.pdf#page=14",
            "Miscellaneous correspondence with John N. Hazard","Walter S. Rogers","Institute of Current World Affairs","1937-04",
            "PDF image 14; trustees approve recommendations for May and Wiedemann; terms had not yet been settled.",A),
        source(P+"icwa38",icwa,"Letter to James E. Brown Jr.","Walter S. Rogers","Institute of Current World Affairs","1938-01-14",
            "Kenneth O. May Volume 1, January 14, 1938 letter, second sheet; names Howard M. Wiedemann and his funded research.",A),
        source(P+"icwa40",icwa+"#page=143","Letter to Kenneth May","Walter S. Rogers","Institute of Current World Affairs","1940-05-27",
            "PDF image 143, May 27 letter; records the Harvard philosophy preliminary examination.",A),
        source(P+"icwa43",icwa+"#page=176","Letter to Kenneth May",None,"Institute of Current World Affairs","1943-06-21",
            "PDF image 176; a contemporary letter reports Wiedemann serving in OSS as a Navy ensign.",A),
        source(P+"buffalo","https://www.buffalo.edu/content/cas/philosophy/news/nousletter/_jcr_content/par/download_17/file.res/Nousletter18_2007.pdf#page=12",
            "Nousletter, no. 18",None,"University at Buffalo, Department of Philosophy","2007",
            "PDF image 12, alumni notice: Howard Wiedemann's 1937 philosophy MA and subsequent Harvard studies.",B),
        source(P+"irondequoit","https://www.libraryweb.org/rochsubdir/1940/1940names-irondequoit.pdf#page=161",
            "Irondequoit directory, 1940",None,"Central Library of Rochester and Monroe County","1940",
            "PDF image 161; names a Donald R. Widman as a student; unassigned identity lead.",C),
    ]
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("astp","f3c2644a-1bef-5648-b7bc-5b3cf6896bdf"),("berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
        ("buffalo","aad9fad6-1e64-5b0a-8340-412e515d3a03"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
    )]
    orgs.append(organization(P+"icwa","Institute of Current World Affairs","research institute",
        normalization_notes="Preserve the contemporary Institute name; grant support is distinct from employment."))
    careers={
        (502,33):[
            result("astp","Army Specialized Training Program","Soldier assigned to Vietnamese-language training",
                "military_assignment","high",B,"At Berkeley in 1943; exact posting and transfer dates not documented.","explicit_immediate",
                "The Army assigned George Wickes to Vietnamese-language study at Berkeley through the Army Specialized Training Program before OSS recruited him.",
                "The Oregon Quarterly interview directly links his Army posting to OSS recruitment. The 1943 date is for the posting, not his first OSS appointment.",
                ("quarterly","interview","program"),("army",),start="1943",location=("Berkeley","California","United States"),immediate=True),
            result("berkeley","University of California at Berkeley","Vietnamese-language student on Army assignment","student","high",B,
                "Studied there in 1943; exact dates and degree status not established.",EARLY,
                "Wickes studied Vietnamese at the University of California, Berkeley, while assigned there by the Army.",
                "The university was the host for his wartime training. No employment or civilian degree is documented by these sources.",
                ("quarterly","interview"),("program",),start="1943",location=("Berkeley","California","United States")),
        ],
        (502,41):[
            result("buffalo","University of Buffalo","Graduate student in philosophy","student","high",B,
                "MA recorded in 1937; exact dates of enrollment not established.",EARLY,
                "Howard Wiedemann received a philosophy MA at the University of Buffalo in 1937.",
                "The alumni notice names his degree; the 1938 institutional letter independently names the university.",
                ("buffalo","icwa38"),("icwa43",),end="1937",location=("Buffalo","New York","United States")),
            result("icwa","Institute of Current World Affairs","Institute-funded researcher","professional_affiliation","high",A,
                "Trustee recommendation approved in April 1937; funding documented January 1938; exact interval not established.",EARLY,
                "The Institute of Current World Affairs funded Howard M. Wiedemann's research on the organization of science and technology in the late 1930s.",
                "Trustee approval was followed by a funding statement in January 1938. These letters do not describe an employment contract or an immediate transfer to OSS.",
                ("icwa37","icwa38"),("icwa43",)),
            result("harvard","Harvard Department of Philosophy","Graduate student in philosophy","student","high",A,
                "Preliminary PhD examination passed by May 1940; no degree or departure date is documented here.",EARLY,
                "Wiedemann undertook graduate study in philosophy at Harvard and had passed his preliminary doctoral examination by May 1940.",
                "The contemporary letter and Buffalo's departmental notice support graduate study, not a Harvard employment or completed PhD claim.",
                ("icwa40","buffalo"),("icwa43",),location=("Cambridge","Massachusetts","United States")),
        ],
    }
    refs={(502,38):("irondequoit",),(502,41):("icwa43",)}
    batches=[]
    for page in (502,503):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Howard M Wiedemann"] if (page,r)==(502,41) else None,v[5],v[6],
            (("army","tech","codes") if (page,r) in {*PINS,*LITERALS,*MISSES} else ())+
            refs.get((page,r),()),careers.get((page,r),[])) for (p,r),v in ROWS.items() if p==page}
        prefix=P+f"p{page}-"
        b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE,
                   reviewer="Before OSS: Box 835 contemporary correspondence, military training and occupation observations")
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            if (page,r) in ((502,39),(502,42),(502,46),(503,3),(503,5)):
                u["archival_review_priority"]="high"
            a.update(key=prefix+f"attempt-{r}",query_variant_type="box835_documentary_review",
                query_text=f'"{cases[r][0]}": printed p. {page} row {r}; Army comparisons, exact and variant wartime names, earlier work and institutional records.',
                rejection_reasons=ROWS[page,r][5],
                candidate_sources_rejected=LITERALS.get((page,r),0) if cases[r][5]==ARCHIVE else int((page,r) in {(502,38),(503,5)}))
        batches.append(b)
    b=batches[0]
    b["person_updates"].extend(batches[1]["person_updates"])
    b["research_attempts"].extend(batches[1]["research_attempts"])

    def amend(table,key,**fields):
        b[table].append(dict(prior_item(old,table,key),**fields))

    for r,key,description in (
        (27,"charles-f-wible-jr","student"),(29,"frank-j-wicichowski","unskilled nonprocess manufacturing worker, not elsewhere classified"),
        (33,"george-a-wickes","student"),(38,"donald-r-widman","author, editor or reporter"),
        (40,"dean-r-widrig","telegraph, telephone or power lineman or serviceman"),
    ):
        _,date,code,layout=PINS[502,r]
        intake="Enlisted Reserve Corps intake" if layout==RES else "Army enlistment"
        timing=f"The {date} {intake} dates the category observation, not the end of a job, education, or a first OSS appointment."
        amend("affiliations",f"{key}-army-occupation-row{r}-b1012",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[502,r][5])
        statement=f"The {date} {intake} records the civilian category {description}; the card identifies no employer or school."
        amend("claims",f"occupation-{key}-row{r}-b1012",claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=ROWS[502,r][5],identity_match_assessment=ROWS[502,r][5],temporal_assessment=timing,
              sources=[dict(source_key=P+"army",locator_override=f"{date} {intake}; protected field withheld"),
                       dict(source_key=P+"codes",locator_override=f"Historical code {code[0]}-{code[1:]}"),
                       dict(source_key=P+"tech",support_type="context_only")])
    statement="The indexed protected field points to a materially different name on a post-OSS Army card."
    amend("claims","henry-w-wieringa-army-identifier-conflict-b1013",claim_text=statement,evidence_paraphrase=statement,
          evidence_excerpt=None,identity_match_assessment=HENRY,match_notes=HENRY,
          temporal_assessment="The April 1946 observation is outside OSS service and cannot date pre-OSS work.",
          sources=[dict(source_key=P+"index",locator_override="Page 503 row 5"),dict(source_key=P+"army",locator_override="April 1946 card; protected field withheld")])
    howard_id=b["person_updates"][list(r for p,r in ROWS if p==502).index(41)]["person_id"]
    b["claims"].append(dict(key=P+"howard-identity",person_id=howard_id,claim_type="identity",
        claim_text="Howard Wiedemann, indexed with a naval grade, is a high-confidence match to Howard M. Wiedemann, then a Navy ensign with OSS in June 1943.",
        evidence_paraphrase="A June 1943 letter names Wiedemann and establishes his naval branch and OSS service; earlier Institute letters link him to his graduate studies and supported research.",
        identity_match_assessment=HOWARD,match_notes=HOWARD,
        temporal_assessment="June 1943 establishes he was already with OSS, not when he joined the Navy, transferred, or attained the rank printed in the index.",
        source_quality=A,claim_confidence="high",publication_status="published",
        sources=[dict(source_key=P+k) for k in ("index","icwa43","icwa38","icwa40","buffalo")]))
    return EvidenceBundle.model_validate(b)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(bundle.model_dump_json(exclude_none=True,indent=2)+"\n",encoding="utf-8")
