"""Reconcile Box 770 Army cards, study, and British service against the printed index."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 770, "230/86/41/07", "2026-12-07", "b1506-box770-"
OUT = ROOT / f"research/evidence-box770-closeout_batch-1506_{DATE}.json"
OLD = (
    "evidence-page463-henry-w-terrett-to-erika-teutsch-review_batch-946_2026-10-28.json",
    "evidence-page464-marcelen-j-tezak-to-milton-theaman-review_batch-947_2026-10-28.json",
)
AMB, CON, CF, TIME = "ambiguous", "conflicting", "conflicting_sources", "needs_temporal_review"
PIN = {
    (463,28):("name_agrees","1942-07-28","108",RES), (463,30):("name_agrees","1941-04-19","105",ENTRY),
    (463,31):("name_conflict","1943-07-29","685",ENTRY), (463,34):("name_agrees","1942-11-21","732",ENTRY),
    (463,37):("name_agrees","1942-12-05","717",ENTRY), (463,39):("name_agrees","1941-09-05","619",ENTRY),
    (463,40):("name_agrees","1942-12-15","685",ENTRY), (463,43):("name_agrees","1942-10-02","992",RES),
    (463,45):("name_conflict","1943-01-19","138",ENTRY), (464,1):("name_agrees","1940-09-19","999",ENTRY),
    (464,6):("name_agrees","1943-02-23","306",ENTRY), (464,7):("name_agrees","1943-08-31","513",ENTRY),
    (464,8):("name_agrees","1943-06-08","992",ENTRY), (464,11):("name_agrees","1943-02-13","097",ENTRY),
}
HITS = dict.fromkeys(((463,28),(463,29),(463,30),(463,34),(463,37),(463,39),(463,40),
                      (463,43),(463,44),(464,1),(464,2),(464,6),(464,7),(464,8),(464,9),(464,10),(464,11)),1)
OCCS = {
    (463,28):("rollin-e-terry","Insurance clerks, not elsewhere classified"),
    (463,30):("alexander-j-terzaghi","General office clerks"),
    (463,34):("william-g-tesi","Semiskilled construction occupations, not elsewhere classified"),
    (463,37):("joseph-j-tesoriere","Pattern and model makers, except paper"),
    (463,39):("john-tessitore","Semiskilled textile manufacturing occupations, not elsewhere classified"),
    (463,40):("frank-c-test","Welders and flame cutters"),
    (463,43):("joseph-testo","Student"),
    (464,6):("travis-h-thames-row6","General farmers"),
    (464,7):("spiro-thanas-row7","Skilled occupations in manufacture of miscellaneous products"),
    (464,8):("william-j-thanos-row8","Student"),
    (464,11):("melvin-e-tharp-row11","Managers and officials, not elsewhere classified"),
}
TERZIAN = ("The protected field selects an Army card in the name Adrian Terzen, not Adrian Terzian. "
           "A later listing under Terzen neither bridges the two spellings nor verifies a legal name change. "
           "The prior occupational attribution is withdrawn.")
TETREALT = ("The protected field selects a Leo P Tetrault card; that spelling matches the separate index "
            "row 44 and conflicts with Tetrealt printed in row 45. The later Korean War namesake cannot be "
            "substituted for the WWII candidate. Neither file is merged or assigned the card’s earlier occupation.")
TEUTSCH = ("The 2021 college memorial records the class of 1944 and subsequent federal work, and the "
           "published obituary names her economics degree and later OSS service. Education probably preceded "
           "her OSS appointment directly, but the exact sequence is not proven. The college was not a documented employer.")
THACK = ("The 1940 Gazette names Henry Hopkinson Augustus Thackthwaite as a second lieutenant effective "
         "30 March 1940. The 1947 Gazette confirms the same full name and Royal Army Service Corps. "
         "His later work with OSS personnel was through British SOE; no separate OSS employment or transfer date is established.")


def comparison_note(pos):
    _, date, _, layout = PIN[pos]
    date_basis = "reserve accession (not activation)" if layout == RES else "Army accession"
    if pos not in OCCS:
        return (f"The exact concordant card dates {date_basis} to {date}. It supplies no reliable "
                "named civilian workplace, occupation, OSS transfer date or first posting.")
    return (f"The exact concordant card dates {date_basis} to {date} and records the civilian category "
            f"{OCCS[pos][1]}. It supplies no employer, school, civilian end date or OSS transfer.")


ROWS = {
    (463,28):("Rollin E Terry",H,OCC,H,OCC,None,"Identify the insurer or actual clerical employer and document any later activation."),
    (463,29):("Harry J Terwilliger",U,ARCHIVE,U,ID,"The padded comparison missed. One literal Army lead does not establish this initialized identity.","Compare the signed name and protected field, and seek a dated civilian work statement."),
    (463,30):("Alexander J Terzaghi",H,OCC,H,OCC,None,"Find the office, employer and tenure."),
    (463,31):("Adrian Terzian",H,OCC,CON,CF,TERZIAN,"Inspect signed index-file records for a contemporary Terzian–Terzen bridge."),
    (463,32):("Fred Teschner",U,ARCHIVE,U,ID,"The padded field comparison missed; no corroborated first posting or earlier work.","Verify the signed full name and the field in the actual file."),
    (463,33):("Edward Tesdorff",U,ARCHIVE,U,ARCHIVE,"No corroborated career or independent name variant is established.","Find original employment or assignment history."),
    (463,34):("William G Tesi",H,OCC,H,OCC,None,"Find the contractor and actual role."),
    (463,35):("John R Teske",AMB,ID,AMB,ID,"Two separately indexed filings share the name. Neither a corroborated Army card nor a signed bridge was located.","Compare signed names and work evidence for both entries."),
    (463,36):("John R Teske",AMB,ID,AMB,ID,"The exact protected-field comparison did not find a card. A same-name filing alone does not bridge row 35.","Check field type, signature and independent dates before any merge."),
    (463,37):("Joseph J Tesoriere",H,OCC,H,OCC,None,"Find the employer and actual material or trade."),
    (463,38):("Emil Tessari",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier workplace. The given name is preserved as printed.","Seek signed employment and assignment history."),
    (463,39):("John Tessitore",H,OCC,H,OCC,None,"Identify the mill or other employer and duties."),
    (463,40):("Frank C Test",H,OCC,H,OCC,None,"Identify the establishment and actual trade duties."),
    (463,41):("Janet Testerman",U,ARCHIVE,U,ARCHIVE,"The index gives no rank or middle initial. Later name mentions do not supply a wartime identity bridge.","Find a signed historical name and earlier employer in the indexed folder."),
    (463,42):("* Testi",AMB,ID,AMB,ID,"An asterisk is printed in the first-name field and the notes say review. A surname-only Army match cannot establish identity.","Read the original folder for the first name, possible cross-reference and prior work."),
    (463,43):("Joseph Testo",H,OCC,H,OCC,None,"Find the school and document any activation or civilian work."),
    (463,44):("Leo P Tetrault",AMB,ID,AMB,ID,"The literal Army card matches this spelling but was reached by row 45’s protected field. No independent signed bridge selects this filing.","Compare both signatures; do not assign the Army card by spelling alone."),
    (463,45):("Leo P Tetrealt",H,OCC,CON,CF,TETREALT,"Locate separate signed documents for rows 44 and 45 and resolve the Tetrault spelling."),
    (463,46):("Erika Teutsch",H,TIME,H,TIME,TEUTSCH,"Locate first appointment and graduation records to test immediacy and seek any intervening employer."),
    (464,1):("Marcelen J Tezak",H,ARCHIVE,H,ARCHIVE,None,"Inspect the accession and personnel history for actual prior work; do not reconstruct an occupation from the category."),
    (464,2):("William M Thabit",U,ARCHIVE,U,ID,"One literal Army hit does not identify this index filing or its prewar workplace.","Require corroboration of the full name and two identifying details."),
    (464,3):("Vera L Thacher",U,ARCHIVE,U,ARCHIVE,"No documented earlier employer linked to this initialized filing.","Find a full signed name and appointment history without substituting Thatcher."),
    (464,4):("Henry H Thackthwaite",H,TIME,H,TIME,THACK,"Find signed British service or Allied-liaison records and documents naming any school or translation employer."),
    (464,5):("Shelby Thames",U,ARCHIVE,U,ARCHIVE,"No verified earlier workplace. Adjacent Travis H Thames’s card does not apply.","Find full name and dated history from the indexed folder."),
    (464,6):("Travis H Thames",H,OCC,H,OCC,None,"Identify a farm or employer; the category does not establish ownership."),
    (464,7):("Spiro Thanas",H,OCC,H,OCC,None,"Identify the manufacturer and actual role."),
    (464,8):("William J Thanos",H,OCC,H,OCC,None,"Find the school and evidence distinguishing the other William Thanos filing."),
    (464,9):("William Thanos",AMB,ID,AMB,ID,"The name without a middle initial matches a literal lead but does not independently link to William J Thanos.","Compare signatures, full middle name and dated work; do not transfer the student category."),
    (464,10):("Melvin E Tharp",AMB,ID,AMB,ID,"The protected field did not match after padding. The literal lead does not link the other row to this filing.","Resolve the field against the signed original and distinguish the two records."),
    (464,11):("Melvin E Tharp",H,OCC,H,OCC,None,"Identify the organization and exact role for the concordant filing only."),
}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=463",archival_identifier="RG 226, Entry A1-224, Box 770",
             locator="Printed p. 463 rows 28–46 and p. 464 rows 1–11; visually checked."),
        dict(idx,key=P+"index464",stable_url=idx["stable_url"]+"#page=464",archival_identifier="RG 226, Entry A1-224, Box 770",
             locator="Printed p. 464 rows 1–11; visually checked."),
        dict(army,key=P+"army",locator="Box 770 exact and padded comparisons and bounded Army literal leads."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army accession and civilian-category fields."),
        dict(codes,key=P+"codes",locator="Historical occupational groups, not specific employers or civilian end dates."),
        source(P+"obituary","https://www.dignitymemorial.com/obituaries/hackensack-nj/erika-teutsch-9965475",
               "Erika Teutsch obituary",None,"Gutterman and Musicant / Dignity Memorial",None,
               "Opening biographical paragraphs, Teaneck High School, Swarthmore economics degree and later OSS service.",C),
        source(P+"gazette1940","https://www.thegazette.co.uk/London/issue/34841/supplement/2621/data.pdf",
               "Supplement to the London Gazette, 3 May 1940",None,"The London Gazette","1940-05-03",
               "Issue 34841, p. 2621; dated 30 March second lieutenant appointments.",A),
        source(P+"later-tetrault","https://riveterangravesflags.ri.gov/media/5536/download?language=en#page=298",
               "Rhode Island Veterans Memorial Cemetery register",None,"Rhode Island Office of Veterans Services",None,
               "PDF image 298; distinguish the later serviceman from the wartime candidate.",A),
    ]
    for k, orig in (
        ("college-memorial","swarthmore-memorial-teutsch-b946"),("college-profile","swarthmore-profile-teutsch-b946"),
        ("gazette1947","london-gazette-thackthwaite-b947"),("museum","resistance-museum-thackthwaite-b947"),
        ("museum-person","resistance-museum-person-thackthwaite-b947"),("memory","mvr-thackthwaite-b947"),
        ("terzen","va-cemetery-terzen-b946"),
    ):
        docs.append(dict(prior_item(old,"sources",orig),key=P+k))
    orgs = [prior_item(old,"organizations",k) for k in (
        "swarthmore-college-b946","special-operations-executive-b947","royal-army-service-corps-b947")]
    for key,name,kind,city,region,country in (
        ("teaneck","Teaneck High School","high school","Teaneck","New Jersey","United States"),
        ("stpauls","St Paul’s School (Hammersmith)","school","London",None,"United Kingdom"),
        ("corpus","Corpus Christi College (Oxford)","college","Oxford",None,"United Kingdom"),
        ("british-army","British Army","military service",None,None,"United Kingdom"),
        ("army-org","United States Army","military service",None,None,"United States"),
    ):
        match = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,match[0]) if match else dict(key=P+key,canonical_name=name,historical_name=name,
            organization_type=kind,sector="military" if kind=="military service" else "academia_and_research",
            city=city,state_or_region=region,country=country,normalization_notes="Historical identity as named in the cited sources."))
    refs = {(463,31):("terzen",),(463,44):("later-tetrault",),(463,45):("later-tetrault",),
            (463,46):("college-memorial","college-profile","obituary"),
            (464,4):("gazette1940","gazette1947","memory","museum","museum-person")}
    b = None
    for page in (463,464):
        cases = {}
        for pos,(name,_,before,identity,status,note,follow) in ROWS.items():
            p,r = pos
            if p != page:
                continue
            roles = []
            if pos in PIN and PIN[pos][0] == "name_agrees":
                date = PIN[pos][1]
                role = "Army reserve accession; activation unknown" if PIN[pos][3] == RES else "Army accession; first posting unknown"
                roles.append(result("army-org","U.S. Army",role,"military_assignment","medium",A,
                    "Recorded military accession only; no earlier civilian end date or OSS transfer",OPEN,
                    f"The concordant Army card dates this accession to {date}.",comparison_note(pos),("army","tech"),start=date))
            if pos == (463,46):
                roles.append(result("teaneck","Teaneck High School","High school student and graduate","student","medium",C,
                    "Graduated in 1940; start date not established",EARLY,
                    "The published obituary reports Teutsch graduated from Teaneck High School in 1940.",
                    "The school is a documented educational affiliation, not an employer.",("obituary",),end="1940"))
            if pos == (464,4):
                roles.append(result("british-army","British Army","Second lieutenant","military_assignment","high",A,
                    "Commission effective 30 March 1940; not the date of first enlistment or assignment to SOE",EARLY,
                    "The London Gazette lists the full name among second lieutenant appointments effective 30 March 1940.",
                    "The commission precedes documented Allied cooperation; it does not date entry into OSS.",("gazette1940",),
                    ("gazette1947",),start="1940-03-30"))
                for key,label in (("stpauls","St Paul’s School"),("corpus","Corpus Christi College")):
                    roles.append(result(key,label,"Student","student","medium",C,
                        "Earlier study; individual enrollment dates unestablished",EARLY,
                        f"The historical association’s biographical account reports study at {label}.",
                        "Attendance does not make the school an employer.",("memory",),("gazette1947",)))
            cases[r] = (name,BOX,before,1,identity,status,[] if identity==CON else None,
                        note or comparison_note(pos),"Box 770: "+follow,
                        ("army",)+refs.get(pos,())+(("tech","codes") if pos in PIN else ()),roles)
        part = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                        reviewer="Before OSS: Box 770 directory, Army, educational and British government records")
        if b is None:
            b = part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for pos,(key,label) in OCCS.items():
        batch, index = (946,"index") if pos[0]==463 else (947,"index464")
        note = comparison_note(pos)
        amend("affiliations",f"{key}-occupation-b{batch}",relationship_type="student" if label=="Student" else "unknown",
              role_title=label,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Category reported at military accession; civilian tenure or enrollment dates unknown.",research_notes=note)
        base, sep, row = key.partition("-row")
        identity_key = f"identity-{base}{sep}{row}-army-b{batch}"
        recite(f"occupation-{base}{sep}{row}-army-b{batch}",note,"The primary record dates a military accession, not a civilian job.",
               "army","codes",context=("tech",),claim_text=note)
        recite(identity_key,note,"The card does not date entry into OSS.",index,"army",context=("tech",))
    recite("identity-marcelen-j-tezak-row1-army-b947",comparison_note((464,1)),
           "The card supplies a military date only.","index464","army",context=("tech",))
    for person,note,extra in (("adrian-terzian",TERZIAN,"terzen"),("leo-p-tetrealt",TETREALT,"later-tetrault")):
        amend("affiliations",f"{person}-occupation-b946",publication_status="withheld_low_confidence",
              claim_confidence="low",identity_confidence=CON,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              research_notes=note)
        recite(f"occupation-{person}-army-b946",note,"No earlier job or dates safely attributed.","army",context=(extra,),
               claim_text=note,claim_confidence="low",publication_status="withheld_low_confidence")
        recite(f"identity-{person}-army-b946",note,"No wartime chronology assigned across the disputed spelling.",
               "index","army",context=(extra,),claim_text=note,claim_confidence="conflicting",publication_status="conflicting")

    amend("affiliations","erika-teutsch-swarthmore-b946",
          date_precision="Class of 1944; timing of the initial OSS appointment and any intervening work unknown.",research_notes=TEUTSCH)
    recite("immediate-erika-teutsch-swarthmore-b946",TEUTSCH,"Probable student predecessor, not an explicit immediate transfer.",
           "college-memorial","obituary",context=("college-profile",),claim_text=TEUTSCH)
    recite("identity-erika-teutsch-b946",TEUTSCH,"College and wartime service are supported; first appointment date unknown.",
           "index","college-memorial","obituary",context=("college-profile",))
    amend("affiliations","henry-thackthwaite-soe-b947",role_title="British SOE Section RF assignment",
          immediate_pre_oss=False,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
          date_precision="SOE capacity documented during 1944 cooperation; tenure and any OSS appointment are not established.",
          research_notes=THACK)
    recite("immediate-henry-thackthwaite-soe-b947",THACK,"The dates of inter-Allied work are not dates of a transfer or SOE tenure.",
           "museum","museum-person",context=("memory",),claim_type="other_pre_oss_affiliation",
           claim_text="Thackthwaite served with British SOE Section RF and collaborated with OSS during the war.")
    amend("affiliations","henry-thackthwaite-rasc-b947",role_title="British Army officer in the Royal Army Service Corps",
          start_date=None,date_precision="1947 official corps identification; earlier corps start not dated by that record.",
          research_notes=THACK)
    recite("military-henry-thackthwaite-rasc-b947",THACK,"Separate dated Army commission from the official later corps identification.",
           "gazette1947","memory",context=("gazette1940",),
           claim_text="The Gazette identifies Thackthwaite with the Royal Army Service Corps; its 1947 notice does not date his initial posting.")
    amend("affiliations","henry-thackthwaite-occupation-b947",relationship_type="unknown",end_date=None,
          date_precision="Retrospective description of prewar activity; no workplace or cessation date.",
          research_notes="The biographical account describes teaching and translation without naming an employing institution.")
    recite("occupation-henry-thackthwaite-b947","The biographical account describes prewar teaching and translation, without identifying employers.",
           "Prewar occupations only; no exact cessation or employer named.","memory",context=("gazette1940",))
    recite("identity-henry-thackthwaite-b947",THACK,"Contemporary gazettes and institutional account corroborate the identity, not OSS transfer.",
           "index464","gazette1940","gazette1947","museum-person")
    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        page,row = pos
        name,_,_,identity,status,note,_ = ROWS[pos]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if status in {ID,CF,TIME} else priority
        u["replace_name_variants"] = identity==CON
        a.update(query_text=f'"{name}": Box 770 p. {page}/{row}; index, bounded Army comparison and cited sources.',
                 query_variant_type="box770_documentary_review",rejection_reasons=note or comparison_note(pos),
                 candidate_sources_rejected=int(status in {ID,CF} and pos in HITS.keys() | {(463,31),(463,45)}))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(row[0],row[1],notes="review" if pos==(463,42) else "") for pos,row in ROWS.items()},
        pinned=PIN,literal=HITS,padded_misses=frozenset({(463,29),(463,32),(464,10)}),
        exact_misses=frozenset({(463,36)}),
        spelling_checks={(463,31):("TERZEN","ADRIAN"),(463,45):("TETRAULT","LEO","P")})
    EvidenceBundle.model_validate(b)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
