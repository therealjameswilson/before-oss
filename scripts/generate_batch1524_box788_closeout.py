"""Review all Box 788 filings without conflating bylines, employers or shared fields."""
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

BOX, LOCATION, DATE, P = 788, "230/86/42/03", "2026-12-07", "b1524-box788-"
OUT = ROOT / f"research/evidence-box788-closeout_batch-1524_{DATE}.json"
OLD = (
    "evidence-page474-michalis-tsirmulas-to-margaret-tugas-review_batch-968_2026-10-30.json",
    "evidence-page475-gaston-tuggle-to-euclide-turcotte-review_batch-969_2026-10-30.json",
)
DONE, F, Q, AMB, CON, CON_STATUS = (
    "completed", "confirmed", "probable", "ambiguous", "conflicting", "conflicting_sources"
)
ISOTA = (
    "The obituary gives Isota Ashe Tucker's full name and wartime research work in Washington, and "
    "the Skidmore newspaper and Vogue agree on her identity and the 1940 prize. The May 1941 byline "
    "establishes writing for the magazine. The contest notice describes a feature-writing appointment "
    "for the named prize in its new round, but does not document Tucker's acceptance or payroll. "
    "The obituary's Washington date does not establish the original agency or when that year she began."
)
ROBERT = (
    "Princeton and the obituary name the Harvard-trained scholar and directly document his OSS work. "
    "The obituary describes intensive Russian study before the wartime research role, without naming "
    "a program, employer, or exact handoff date. Same-name Army literals do not establish his branch."
)
LAURA = (
    "The obituary identifies Laura Wolcott Tuckerman, confirms wartime service and reports paid dress-shop "
    "work during the Depression. The shop, dates and any intervening job are unknown. A 1992 interview "
    "is cited by Montgomery History, but the published article does not name the shop. The Capital Gazette "
    "specifically identifies her library work at the Coordinator of Information before OSS. The original "
    "appointment and individual transition date remain unverified."
)
TULKA = (
    "The protected Army field and exact initialized name identify the April 1946 intake, not a wartime "
    "workplace. Pacific Electric Magazine separately names Charles O. Tulka as a former Prague press-agency "
    "employee and Czechoslovak artillery member at a 1941 Los Angeles event. The article supplies no "
    "matching U.S. service or nativity marker. This is a candidate career, not an accepted employment match."
)
TULKA_INDEX = (
    "The protected Army intake field agrees with the exact initialized name, but dates to April 1946. "
    "An earlier-work candidate lacks an independent identity link and is not assigned to this profile."
)


def row(name, note, follow, *, prior=U, old=ARCHIVE, identity=None, status=None):
    return name, prior, old, identity or prior, status or old, note, follow


def coded(name, note, follow, *, prior=H):
    return row(name, note, follow, prior=prior, old=OCC)


ROWS = {
    (474, 30): row("Frances M Tuchscher", "A 1951 congressional reference records an editor-writer of this exact initialized name. It establishes neither pre-OSS work nor a second identity link.", "Find a dated federal appointment or signed earlier work statement; do not use the surrounding allegations as evidence."),
    (474, 31): row("Emily Tuck", "The unnumbered OSS filing has no independent dated work link. Same-name directory and genealogy results do not establish identity.", "Check signed middle name, earlier occupations and recruitment date."),
    (474, 32): row("G L Tucker", "Initials and a common surname leave too many possible name expansions. No dated earlier role links to this filing.", "Recover the full signature and corroborating service or civilian details."),
    (474, 33): row("Gertrude G Tucker", "The initialized name did not yield a substantiated archival-to-employment link; similar civilian names lack the wartime bridge.", "Check signature and two identifiers before assigning civilian work."),
    (474, 34): row("Isota A Tucker", ISOTA, "Check prize correspondence, hiring records, and earliest signed Washington appointment before asserting staff work or transfer.", identity=H, status=DONE),
    (474, 35): coded("James R Tucker", "The concordant November 1942 reserve record supplies the firemen category, excluding process firemen. The many literal cards are not interchangeable, and a reserve record does not date a job.", "Find the signed civilian employer and date of entry on active duty."),
    (474, 36): row("Lula E Tucker", "Civilian same-name census leads do not supply sufficient evidence linking to the unnumbered filing.", "Recover signed full name, wartime unit, and pre-service work."),
    (474, 37): row("Robert C Tucker", ROBERT, "Find the dated training enrollment and any subsequent appointment before OSS; do not use the neighboring Robert W biographies.", prior=H, old=OCC, status=DONE),
    (474, 38): row("Robert W Tucker", "Several literal Army leads and other initialized biographies do not independently link to the unnumbered filing. Robert C Tucker and Robert W Tufts are separate.", "Require two identity corroborators and proof of the dated earlier role.", status=ID),
    (474, 39): coded("Roger S Tucker", "The concordant June 1942 Army intake records a stenographers and typists category. It does not name a firm or date that work.", "Find the earlier signed employment and first-posting record."),
    (474, 40): coded("William R Tucker", "The concordant June 1943 record codes civilian status as student. Its date is Army intake, not a school departure, and the other literal candidates are not the matched person.", "Find the school, actual enrollment interval and any intervening occupation."),
    (474, 41): row("Laura W Tuckerman", LAURA, "Follow the oral-history and signed 1942 appointment leads for the shop name and exact pre-OSS sequence.", prior=H, old=OCC, status=DONE),
    (474, 42): row("Margaret C Tuckerman", "The local history gives a same-surname family lead but does not connect an earlier occupation to this filing. Laura's dress-shop work is hers alone.", "Check the signed middle name and role before making any family or work assignment."),
    (474, 43): row("Bert A Tueling", "One December 1942 Army reserve literal is a possible match. Its student code is not a dated school or job record, and a derivative draft listing is not independent OSS evidence.", "Compare the signed draft and personnel files, then identify any school or job.", status=ID),
    (474, 44): row("Lois R Tufts", "No dated earlier job is independently linked to the unnumbered filing. Institutional results about Tufts University are not evidence about her.", "Check original file for full name, service assignment and previous occupation."),
    (474, 45): coded("Robert W Tufts", "The exact December 1944 Army record supplies a professional category, not an employer or dated appointment. Similar economist and Tucker references are not assigned.", "Verify the signed work statement and dated transition; keep the Tucker filings separate."),
    (474, 46): row("Margaret E Tugas", "Searches by initialized and variant spellings did not substantiate an independently linked earlier employer.", "Find the full signature and original recruitment or previous work statement."),
    (475, 1): coded("Gaston E Tuggle", "The concordant August 1942 Army card records a dairy-processing category. The March 1945 Detachment 101 roster corroborates wartime identity but is not a creamery or employment record.", "Find the signed dairy employer and pre-OSS assignment.", prior=F),
    (475, 2): coded("Donald G Tuinstra", "The concordant January 1943 Army card records a warehousing and handling category. A derivative transcription is not independent evidence or a named workplace.", "Find a wartime directory, signed employer statement or duty history."),
    (475, 3): row("Nicholas Tukalo", "The concordant June 1942 Army entry does not provide a usable civilian occupation. A same-name Pennsylvania vital index records a later event but no employer.", "Check signed Army work history before assigning a civilian occupation.", prior=H),
    (475, 4): row("Sam Tularak", "A 1943 diplomatic record documents Sanguan Tularaksa's wartime Free Thai role. The separate study's Thai tobacco administration lead does not establish that the unnumbered Sam filing is his or date an immediate transition.", "Keep the literal clipped note; seek a signed U.S. or Thai cross-reference that explicitly connects Sam and Sanguan.", prior=AMB, status=ID),
    (475, 5): row("Murray A Tulis", "A single November 1943 Army literal provides a lead, without an independent bridge to the unnumbered OSS filing or a dated job.", "Require corroborating service or civil records before using the intake category.", status=ID),
    (475, 6): row("Charles O Tulka", TULKA_INDEX, "Seek the signed personnel chronology and an independent link to earlier work.", prior=H, status=ID),
    (475, 7): row("Robt E Tullen", "The protected field is printed here and on Robert E Tulley's separate filing. The reviewed July 1943 card agrees with Tulley's name, not Tullen's. It is not an independent identity match for Tullen.", "Look for a signed cross-reference or assignment correction; preserve both records and spellings.", prior=CON, old=CON_STATUS),
    (475, 8): coded("Robert E Tulley", "The July 1943 Army card agrees with Tulley's printed name and returns a driver category. Tullen shares the protected field but not the spelling, and the category is not a named employer.", "Require a signed bridge before consolidation; find the actual pre-service workplace."),
    (475, 9): row("Dorothy G Tully", "No independently matched dated work or appointment links to the unnumbered filing. The SSU correspondent named Susan Tully is not evidence about Dorothy.", "Check the original signed name, branch and pre-service work records."),
    (475, 10): row("Jack A Tully", "A single November 1945 Army literal does not link to the unnumbered OSS filing and cannot date work before OSS.", "Look for wartime records with two independent identifiers and an actual work history.", status=ID),
    (475, 11): coded("Joseph J Tully", "The matched July 1943 Army card records student status, not a school or departure date. The National Park Service documents wartime OSS training, not pre-OSS enrollment.", "Find signed earlier education and any named job or intervening unit."),
    (475, 12): row("Susan Tully", "NARA's microfilm subject list identifies a Susan Tully in the SSU Iberian Desk in May 1946. It is successor-agency context only: it neither dates her first OSS assignment nor identifies earlier work.", "Verify a signed OSS-to-SSU bridge and earlier employer; do not project the 1946 duty backwards."),
}

PINS = {(p,r):(a,d,c,layout) for p,r,a,d,c,layout in (
    (474,35,"name_agrees","1942-11-10","770",RES), (474,39,"name_agrees","1942-06-13","137",ENTRY),
    (474,40,"name_agrees","1943-06-08","992",ENTRY), (474,45,"name_agrees","1944-12-11","039",ENTRY),
    (475,1,"name_agrees","1942-08-24","606",ENTRY), (475,2,"name_agrees","1943-01-28","788",ENTRY),
    (475,3,"name_agrees","1942-06-27","999",ENTRY), (475,6,"name_agrees","1946-04-02","274",ENTRY),
    (475,7,"name_conflict","1943-07-13","736",ENTRY), (475,8,"name_agrees","1943-07-13","736",ENTRY),
    (475,11,"name_agrees","1943-07-22","992",ENTRY),
)}
LITERALS = {
    (474,35):24, (474,37):10, (474,38):10, (474,39):1, (474,40):20, (474,43):1, (474,45):1,
    (475,1):1, (475,2):1, (475,3):1, (475,5):1, (475,6):1, (475,8):1, (475,10):1, (475,11):7,
}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(n) for n in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=474",
             archival_identifier="RG 226, Entry A1-224, Box 788",
             locator="Printed p. 474 rows 30–46 and p. 475 rows 1–12; both Tullen/Tulley filings are preserved."),
        dict(army, key=P+"army", locator="Box 788 scoped Army and reserve comparisons; no protected fields reproduced."),
        dict(tech, key=P+"tech", locator="Army and reserve field layout, entry date, nativity and occupation; not a work history."),
        dict(codes, key=P+"codes", locator="Civilian occupational codes have no named employer, school or enrollment dates."),
    ]
    for k, key in {
        "princeton":"princeton-robert-tucker-b968", "robert-obit":"wapo-robert-tucker-b968",
        "laura":"wapo-laura-tuckerman-b968", "tuggle":"det101-tuggle-b969", "joseph":"nps-joseph-tully-b969",
    }.items():
        docs.append(dict(prior_item(old,"sources",key), key=P+k))
    for k,url,title,creator,repository,date,locator,quality in (
        ("isota-obit","https://www.washingtonpost.com/archive/local/2009/06/11/obituaries/f18afa0e-4f90-4150-8154-46207ae924d6/",
         "Obituaries: Isota T. Epes","Joe Holley","The Washington Post","2009-06-11",
         "Isota Epes entry; full birth name, 1940 degree and wartime research, with imprecise 1941 agency chronology.",C),
        ("vogue","https://archive.vogue.com/issue/19410501","Vogue: Young and Successful","Isota Ashe Tucker",
         "Vogue","1941-05-01","Printed pp. 72–73; issue contents credit the byline and 1940 award.",C),
        ("skidmore","https://digitalcoll.skidmore.edu/record/357/files/0_complete_object.pdf#page=3",
         "The Skidmore News: Vogue's Prix de Paris contest",None,"Skidmore College Digital Collections","1940-10-16",
         "Printed p. 3; new contest terms and separate report that Isota Tucker won the previous Vanity Fair prize.",C),
        ("montgomery","https://montgomeryhistory.org/wp-content/uploads/2016/09/Vol50No4_MCStory.pdf#page=10",
         "The Montgomery County Story: Tuckerman family history",None,"Montgomery History",None,
         "PDF image 10, note 1; cites a 1992 interview with Laura Triest. No dress shop identified.",B),
        ("laura-coi","https://www.legacy.com/us/obituaries/capitalgazette/name/laura-triest-obituary?id=21308706",
         "Laura Triest obituary",None,"The Capital Gazette, hosted by Legacy","2012",
         "Career paragraph; explicitly names the 1942 Coordinator of Information library position before OSS.",C),
        ("coi-order","https://www.presidency.ucsb.edu/documents/order-establishing-the-office-strategic-services",
         "Order Establishing the Office of Strategic Services","Franklin D. Roosevelt","The American Presidency Project","1942-06-13",
         "Opening paragraph; Office of the Coordinator of Information redesignation, with an exception for foreign-information functions.",A),
        ("tulka","https://libraryarchives.metro.net/dpgtl/employeenews/PE_Mag_1941_Dec.pdf#page=5",
         "Pacific Electric Magazine: American Legion post news",None,"Pacific Electric Railway / Metro Library & Archive",
         "1941-12","PDF image 5, printed pp. 8–9; reports the speaker's Prague employer, dates and artillery background.",C),
        ("tuchscher","https://www.govinfo.gov/content/pkg/GPO-CRECB-1951-pt7/pdf/GPO-CRECB-1951-pt7-13.pdf#page=42",
         "Congressional Record—Senate, August 9, 1951","United States Senate","Government Publishing Office",
         "1951-08-09","PDF image 42, printed p. 9708; occupational reference only. Does not corroborate allegations or pre-OSS work.",A),
        ("tularak","https://history.state.gov/historicaldocuments/frus1943v03/d986",
         "Foreign Relations of the United States, 1943, vol. III, document 986","United States Department of State",
         "Office of the Historian","1943","Diplomatic correspondence naming Sanguan Tularaksa; no verified Sam alias.",A),
        ("thai-study","https://ora.ox.ac.uk/objects/uuid%3A623a2d48-a892-49e4-842d-0ea1758a72c2/files/dmk61rg95c#page=130",
         "Oxford thesis: Thai wartime political and administrative history",None,"Oxford University Research Archive",None,
         "PDF image 130; separate lead to Sanguan Tularaksa's Thai tobacco administration work, not an identity bridge.",C),
        ("susan","https://www.archives.gov/files/research/holocaust/microfilm-publications/m1934-subject-list.pdf#page=187",
         "OSS Washington Secret Intelligence/Special Funds Records: subject list","National Archives and Records Administration",
         "National Archives and Records Administration","1946-05-08","M1934, roll 16, document 0005130; source lists a Susan Tully, SSU Iberian Desk.",A),
        ("tukalo","https://www.pa.gov/content/dam/copapwp-pagov/en/phmc/documents/archives/research-online/documents/D-74_T-U-V.pdf#page=79",
         "Pennsylvania 1974 death index, T–V","Pennsylvania Department of Health","Pennsylvania State Archives",
         "1974","PDF image 79; candidate context only, not an employment or service record.",A),
    ):
        docs.append(source(P+k,url,title,creator,repository,date,locator,quality))

    orgs = [
        existing_org(db,P+"bryn-mawr","242079a5-4289-5105-83e6-51898d6cb032"),
        existing_org(db,P+"vogue-org","6f1e87f8-5018-579f-9fd2-69cf9921d735"),
        existing_org(db,P+"coi","0b83aa42-d805-5c8a-bf39-fdf29c36b719"),
        existing_org(db,P+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
    ]
    refs = {
        (474,30):("tuchscher",),(474,34):("isota-obit","vogue","skidmore"),
        (474,37):("princeton","robert-obit"),(474,41):("laura","laura-coi","coi-order","montgomery"),
        (474,42):("montgomery",),
        (475,1):("tuggle",),(475,3):("tukalo",),(475,4):("tularak","thai-study"),(475,6):("tulka",),
        (475,9):("susan",),(475,11):("joseph",),(475,12):("susan",),
    }
    additions = {(474,34): [
        result("bryn-mawr","Bryn Mawr College","Undergraduate student","student","high",C,
               "Senior in the 1940 contest report; undergraduate degree in 1940. Earlier enrollment dates are not supplied.",
               EARLY,"The contemporary student newspaper identifies Tucker with Bryn Mawr, and the obituary dates her degree to 1940.",
               "This records education before her reported wartime work, not a college job.",("isota-obit","skidmore"),
               end="1940",location=("Bryn Mawr","Pennsylvania","United States")),
        result("vogue-org","Vogue","Bylined contributor; 1940 prize recipient","professional_affiliation","medium",C,
               "Byline dated May 1, 1941; date of assignment and any employment term unknown.",OPEN,
               "The May 1941 issue credits Isota Ashe Tucker as the author and as a 1940 contest winner.",
               "The college paper names her specific prize, but neither source verifies staff status, pay, or the timing relative to her first Washington appointment.",
               ("vogue",),("skidmore","isota-obit")),
    ],(474,41): [
        result("coi","COI (Coordinator of Information)","Library work","government_assignment","medium",C,
               "Joined the predecessor office in 1942 according to the obituary; dates of individual appointment and transition are unknown.",
               "probable_immediate","The Capital Gazette describes Tuckerman's library work at the Coordinator of Information before her OSS duties.",
               "The contemporary order dates the institutional change, not her specific personnel action. The older dress-shop job is separate.",
               ("laura-coi",),("coi-order","laura"),start="1942",immediate=True),
    ]}
    parts = []
    for page in (474,475):
        cases = {
            r:(v[0],BOX,v[2],1,v[3],v[4],["Isota Ashe Tucker","Isota T. Epes"] if (pg,r)==(474,34) else None,
               v[5],f"Box 788: {v[6]}",(("army","tech","codes") if (pg,r) in PINS or (pg,r) in LITERALS else ())+refs.get((pg,r),()),
               additions.get((pg,r),[]))
            for (pg,r),v in ROWS.items() if pg==page
        }
        parts.append(assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                              reviewer="Before OSS: Box 788 civilian work, publication credits and identity conflicts"))
    batch = parts[0]
    for k in ("affiliations","claims","person_updates","research_attempts"):
        batch[k].extend(parts[1][k])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key, text, timing, support, context=(), **kw):
        amend("claims",key,claim_text=text,evidence_excerpt=None,evidence_paraphrase=text,
              identity_match_assessment=text,match_notes=text,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    dated_codes = ((474,35),(474,39),(474,40),(474,45),(475,1),(475,2),(475,8),(475,11))
    for pos in dated_codes:
        name,_,_,_,_,note,_ = ROWS[pos]
        label = name.casefold().replace(" ","-")
        b = 968 if pos[0]==474 else 969
        timing = "The intake date is an observation date, not an end date for work or school."
        amend("affiliations",f"{label}-occupation-b{b}",end_date=None,start_date=None,
              relationship_type="unknown",pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=note)
        cite(f"occupation-{label}-b{b}",note,timing,("army","codes"),("tech",)+refs.get(pos,()),
             claim_type="occupation")

    amend("affiliations","robert-c-tucker-language-training-b968",end_date=None,
          pre_oss_temporal_basis="probable_immediate",research_notes=ROBERT,
          date_precision="Intensive Russian study reported between the Harvard degrees and wartime research; start, end and program unknown.")
    amend("affiliations","robert-c-tucker-harvard-b968",organization_key=P+"harvard",start_date=None,
          role_title="Undergraduate and graduate student",
          date_precision="Bachelor's and master's degrees precede 1942 OSS service; no enrollment start asserted.")
    cite("identity-robert-c-tucker-b968",ROBERT,"The institutional memorial dates OSS service, not intervening appointments.",
         ("index","princeton","robert-obit"))
    cite("immediate-robert-c-tucker-language-training-b968",
         "The obituary reports intensive Russian study after Harvard and before the documented OSS position.",
         "The program and exact sequence between coursework and appointment are not proven.",("robert-obit",),("princeton",))
    amend("affiliations","laura-tuckerman-dress-shop-b968",employer_name_status="unnamed",
          end_date=None,state_or_region=None,date_precision="During the Depression; no exact dates, store name, or location established.",
          research_notes=LAURA)
    cite("prewar-laura-tuckerman-dress-shop-b968","Her obituary reports earlier paid work at an unnamed dress shop.",
         "The work is described as during the Depression; its order relative to other civilian jobs is not known.",
         ("laura",),("montgomery",))
    for key,pos in (("identity-charles-o-tulka-b969",(475,6)),("identity-conflict-robt-tullen-b969",(475,7))):
        cite(key,ROWS[pos][5],"The protected intake comparison is not independent employment evidence.",
             ("index","army"))
    for pos, u, a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        p,r=pos
        name,_,_,_,status,note,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(474,30),(474,34),(474,37),(474,41),(475,4),(475,6),(475,7),(475,8),(475,12)} else priority
        a.update(key=f"{P}attempt-{p}-{r}", query_variant_type="box788_documentary_review",
                 query_text=f'"{name}": exact and variant name, Box 788 p. {p}/{r}; occupation and wartime documentary comparison.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or pos in {(474,30),(474,34),(475,3),(475,12)}))
        if pos==(474,34):
            batch["claims"].append(dict(key=P+"identity-isota",person_id=u["person_id"],claim_type="identity",
                claim_text=ISOTA,evidence_paraphrase=ISOTA,identity_match_assessment=ISOTA,match_notes=ISOTA,
                temporal_assessment="Contemporary education and publication records are distinct from employment and wartime intake.",
                source_quality=C,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","isota-obit","vogue","skidmore")]))
        if pos==(475,6):
            a["rejection_reasons"] = TULKA
            batch["claims"].append(dict(key=P+"tulka-candidate",person_id=u["person_id"],claim_type="other_pre_oss_affiliation",
                claim_text="A 1941 trade journal reports employment for a same-name candidate with the Press Service News Agency in Prague, 1928–1938.",
                evidence_paraphrase="Pacific Electric Magazine names the speaker's earlier Prague news-agency employment and Czechoslovak artillery service.",
                identity_match_assessment=TULKA,match_notes=TULKA,temporal_assessment="Earlier dates are clear for the speaker, but transfer and identity are not.",
                source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",
                sources=[dict(source_key=P+"tulka"),dict(source_key=P+"army",support_type="context_only")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],notes="docume" if pos==(475,4) else "") for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,shared_matches=frozenset({(475,7),(475,8)}))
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
