"""Audit Box 821, distinguishing freelance work, bylines and military entries."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOC, P = 821, "2026-12-07", "230/86/43/01", "b1558-box821-"
OUT = ROOT / f"research/evidence-box821-closeout_batch-1558_{DATE}.json"
OLD = (
    "evidence-page493-watterson-to-weber-review_batch-1003_2026-11-03.json",
    "evidence-page494-weber-to-weible-review_batch-1004_2026-11-03.json",
)
EMP, Q, CF = "verified_employer_found", "probable", "conflicting"
BOUNDED = "strongly_date_bounded"
JOSEPH = ("The nonshared protected field links the Wachsberg Army spelling to the Wechsberg OSS filing. "
          "The Army record's birth year and Czechoslovak nativity agree with the Library of Congress "
          "biography and its Moravian birthplace, and the recorded writing category corroborates. "
          "The card records November 1943; the museum says he was called earlier that year. "
          "The June 1943 byline proves contribution, not staff employment or his induction date. "
          "Wartime Army training and subsequent OSS association are documented separately.")
FRANCES = ("The Key identifies Frances Webb Leishman as a Northwestern Kappa member and reports wartime "
           "OSS in England. Northwestern's finding aid records her 1942 liberal arts graduation. "
           "This corroborates the candidate's education but supplies no additional wartime identifier "
           "linking her to this unnumbered filing and no named employer.")
HARTWICK = ("A wartime report reprinted by the Lake Mills Graphic gives an Albert Lea Hartwick Weberg's "
            "December 1942 service entry and December 1943 posting to England. A cemetery transcription "
            "gives the exact initialized name and WWII Army technician grade. The protected Army bulk "
            "comparison missed; no inspectable order links the newspaper's subject to the OSS filing.")
JOHN = ("Both printed John D Webster filings are preserved. Their name and protected field already "
        "support one person; only the Box 828 row supplies Major and a clipped move note. "
        "The enlisted literals are unlinked and are not evidence of this officer's assignments.")
FRANK = ("The unshared concordant Army card records April 1941 entry and laboratory technician or assistant. "
         "A July 1944 OSS order independently links the name and protected field. It does not give the "
         "original Army unit, a civilian laboratory employer or the first OSS assignment.")
ROWS = {
    (493,24):row("Jim R Weaver","The exact Army comparison missed. The clipped move note does not identify a file destination or authorize changing the printed box.",
                 "Check the original move notation and protected field, then the earlier service or work statement.",status=ID),
    (493,28):row("Leon H Weaver","No independently linked source dates earlier work; a same-name political science lead does not establish wartime identity.",
                 "Establish complete signed name and wartime appointment before adopting a career chronology."),
    (493,29):row("Margaret L Weaver","Initialized same-name leads do not independently tie a dated role to this unnumbered filing.",
                 "Find the signed full name and its first wartime appointment and dated work history."),
    (493,30):coded("Robert G Weaver","The concordant June 1942 reserve card gives actor without a production, theater or employer. Other literal leads are not linked.",
                   "Find the signed employment history, activation date and first military posting.",prior=F),
    (493,31):row("William Weaver","Seven literal Army leads and no protected field do not establish which William Weaver this filing covers.",
                 "Require the signed middle name, branch and two corroborators before assigning work.",status=ID),
    (493,33):row("Clinton Webb","OSS London correspondence mentions a wartime candidate with this name. Two literal Army leads and a padded miss do not link a unit or civilian employer to Box 821.",
                 "Seek signed middle name, an assignment order and a second corroborator before adopting a namesake's chronology.",prior=Q,status=ID),
    (493,34):row("Dorothy J Webb","Namesake leads do not establish a wartime bridge or an earlier job for this unnumbered filing.",
                 "Recover the signed middle name and a dated civilian or wartime appointment."),
    (493,35):row("Frances Webb",FRANCES,"Check Box 821 and the Northwestern archival correspondence for a signed wartime bridge and any prior appointment.",prior=Q,status=ID),
    (493,36):coded("Guy E Webb","The concordant April 1943 Army record gives student status without naming the school. The printed T/5 grade and later-generation namesakes are not earlier work evidence.",
                   "Compare an enrollment record and Army orders before naming a school or prior unit.",prior=F),
    (493,37):row("James H Webb Jr.","The padded Army comparison missed. The second lieutenant grade does not itself identify his branch or a preceding job; three literal leads are unlinked.",
                 "Use commissioned orders and signed full name and suffix for disambiguation.",status=ID),
    (493,38):row("John A Webb","The padded Army comparison missed; thirteen literal candidates cannot be assigned as this person's career.",
                 "Check the original protected field and require two additional identity markers.",status=ID),
    (493,39):coded("Kenneth W Webb","The concordant September 1942 record reports lithographer but does not name a printing firm. Conflicting generations of same-name candidates are not adopted.",
                   "Seek a named employer on the signed work statement and obtain the exact OSS detail order.",prior=F),
    (493,40):row("Thomas B Webb Jr.","A publicly listed Navy namesake and one literal Army lead cannot be assigned to the unnumbered filing.",
                 "Find signed full name and suffix, branch and a dated second corroborator.",status=ID),
    (493,41):row("Wesley D Webb","The eligible exact Army field missed. A later same-name cooperative record supplies neither wartime identity nor an earlier job.",
                 "Recheck the original protected field, wartime unit and dated employment.",status=ID),
    (493,42):row("M. V Webbert","The initials and surname do not reliably identify a full name or a dated earlier role.",
                 "Recover the signed given and middle names without assuming which initials they expand to."),
    (493,43):row("Dean Weber","The index does not distinguish a given name from incidental results about a person with the title dean. No earlier role is independently linked.",
                 "Check the signed recruiting file and a dated earlier job."),
    (493,44):coded("Frank R Weber",FRANK,"Find the first Army unit and named civilian laboratory; do not treat the 1944 order as the first OSS assignment.",prior=F),
    (493,45):coded("Harry Weber","The concordant November 1943 card gives the lawyer or judge category without a named firm, court or practice type. Multiple literal namesakes are not resolved by the category.",
                   "Check a signed name bridge and a contemporary bar or court directory; do not infer self-employment.",prior=F),
    (493,46):row("Jacob H Weber","Exact and initialized-name leads do not independently link a dated earlier role to the unnumbered index row.",
                 "Recover signed middle name, identity and work history from the jacket."),
    (494,1):row("Jeanette Weber","The printed category is civilian, not an occupation or workplace. Jeanette and Jeannette variants do not independently establish an earlier job.",
                "Find the signed spelling, earlier employer and appointment date."),
    (494,2):row("Richard H Weber","Nine literal Army leads are unlinked. They do not identify the person or a prior workplace for this unnumbered filing.",
                "Require the signed middle name and at least two corroborators beyond the name.",status=ID),
    (494,3):row("Hartwick E Weberg",HARTWICK,"Locate the original 1945 news item and dated orders naming the exact unit; do not label the England posting as OSS or assume a civilian job.",
                identity=Q,status=ID),
    (494,4):coded("Kenneth H Weberg","The concordant September 1942 reserve card codes general office clerk, not a named office. The protected-name match in an OSS roster confirms wartime identity, not the active-duty date.",
                  "Find activation, first unit and named civilian office; do not borrow Hartwick Weberg's postings.",prior=F),
    (494,5):row("Charles A Webster","Six Army literals and a same-name earlier-war lead do not supply a signed link between a career and this filing.",
                "Check signature, wartime unit and a second identifier before attributing a dated job.",status=ID),
    (494,6):row("David Webster Jr.","One literal Army lead does not establish the suffix, wartime identity or job.",
                "Compare signed suffix and a contemporaneous unit or employment source.",status=ID),
    (494,7):row("Donald E Webster","Six unlinked literal leads cannot establish a prior unit or workplace.",
                "Obtain full middle name and two dated identity corroborators.",status=ID),
    (494,8):row("Douglas Webster","An unlinked literal lead and common surname do not support attribution of a role or service unit.",
                "Find signed given and middle names and a dated unit or employment match.",status=ID),
    (494,9):row("George F Webster","The initialized unnumbered filing lacks an independently tied earlier work or unit source.",
                "Check signed full name, wartime branch and employment statement."),
    (494,10):row("James H Webster","Thirteen unlinked literal results cannot disambiguate the indexed individual or establish work history.",
                 "Require two matching identifiers outside the name and the dated career record.",status=ID),
    (494,11):row("John D Webster",JOHN,"Review both Box 821 and Box 828 jackets and seek a dated commission or earlier role.",prior=F),
    (494,13):row("Pauline E Webster","A same-name cemetery listing does not bridge this unnumbered index row to a dated civilian role.",
                 "Recover the signed name and early occupation or appointment from the original."),
    (494,14):row("Vera M Webster","No independently linked earlier work citation was found. A reference to Vera M Webb does not establish an alias.",
                 "Check the signed surname, earlier occupation and first appointment."),
    (494,15):row("Joseph Wechsberg",JOSEPH,"Verify induction and activation dates, earliest OSS detail and precise last civilian work from original orders.",prior=F,old=EMP),
    (494,16):row("Roland E Wechsberg","The separate Roland E Weschler filing shares a protected field. The comparison returned no matching Army card; no dated work or role can be assigned to either by surname similarity.",
                 "Compare the p. 494 and p. 498 jackets and their signed spellings. Keep both separate from Ronald E Wechsler and Joseph Wechsberg.",
                 prior=CF,old="conflicting_sources"),
    (494,17):row("Ronald E Wechsler","The printed sergeant is Ronald, not either Roland. No signed bridge connects the earlier career of a namesake to this filing.",
                 "Seek signed middle name, branch and dated pre-OSS orders without merging any of the Roland filings."),
}
PINS={pos:("name_agrees",date,code,layout) for pos,date,code,layout in (
    ((493,30),"1942-06-16","002",RES),((493,36),"1943-04-29","992",ENTRY),
    ((493,39),"1942-09-15","446",ENTRY),((493,44),"1941-04-23","050",ENTRY),
    ((493,45),"1943-11-03","022",ENTRY),((494,4),"1942-09-04","105",RES),
)}
PINS[494,15]=("name_conflict","1943-11-04","006",ENTRY)
LITERAL={
    **{(493,r):n for r,n in ((30,9),(31,7),(33,2),(36,1),(37,3),(38,13),(39,5),(40,1),(44,4),(45,9))},
    **{(494,r):n for r,n in ((2,9),(4,1),(5,6),(6,1),(7,6),(8,1),(10,13),(11,8))},
}
EXACT=frozenset({(493,24),(493,41),(494,3),(494,16)})
PADDED=frozenset({(493,33),(493,37),(493,38)})
FIELDS={(493,24):("","? Move t"),(493,36):("T/5",""),(493,37):("2nd Lt.",""),
        (493,44):("Sgt.",""),(494,1):("Civilian",""),(494,4):("T/4",""),(494,17):("Sgt.","")}


def verify_webster_link(db):
    # Never print or persist the compared protected value.
    rows=db.execute("""
        SELECT source_row_number,box_number,coalesce(rank_raw,''),coalesce(notes_raw,''),person_id,serial_number_normalized
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=494 AND source_row_number IN (11,12) ORDER BY source_row_number
    """).fetchall()
    if (len(rows)!=2 or [tuple(r[:4]) for r in rows]!=[(11,821,"",""),(12,828,"Major","? Move t")]
            or not rows[0][5] or rows[0][4:]!=rows[1][4:]):
        raise ValueError("John D Webster cross-box linkage differs from the audited pair.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_webster_link(db)
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED,
        shared_misses=frozenset({(494,16)}),spelling_checks={(494,15):("WACHSBERG","JOSEPH")},
        background_checks={(494,15):("N4","07")})
    old=[load_old(path) for path in OLD]
    idx,army,tech,codes=official()
    docs=[dict(army,key=P+"army",locator="Protected Box 821 comparisons; no service identifiers published."),
          dict(tech,key=P+"tech",locator="Army entry and reserve layouts and coding."),
          dict(codes,key=P+"codes",locator="Civilian occupational category codebook."),
          dict(codes,key=P+"nativity",stable_url=codes["stable_url"]+"#page=158",
               locator="PDF image 158; Code No. 70 lists N4 as Czechoslovakia."),
          dict(idx,key=P+"roland-other",stable_url=idx["stable_url"]+"#page=498",
               locator="Box 827, p. 498 row 11, distinct Roland E Weschler filing; protected field suppressed.")]
    for k,key in (("frances","kappa-key-frances-webb-b1003"),("clinton","nara-jfk-clinton-webb-b1003"),
                  ("frank","cia-frank-weber-b1003"),("kenneth","nara-jfk-kenneth-weberg-b1004")):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,publisher,date,locator,quality in (
        ("loc","https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2009/ms009303.pdf#page=3",
         "Joseph Wechsberg Papers: Finding Aid","T. Michael Womack et al.","Library of Congress, Manuscript Division",
         "2010-04","MSS56549, printed pp. 3–4, biographical chronology.",B),
        ("shawn","https://www.newyorker.com/magazine/1983/04/25/1983-04-25-157-tny-cards-000340150",
         "Joseph Wechsberg","William Shawn","The New Yorker","1983-04-25",
         "Printed issue, biographical paragraphs on legal practice, Prague reporting and 1943 Army service.",C),
        ("byline","https://www.newyorker.com/magazine/1943/06/19/the-corsican-express",
         "The Corsican Express","Joseph Wechsberg","The New Yorker","1943-06-19",
         "Print issue date and named byline; not evidence of staff status or exact Army call-up.",C),
        ("museum","https://www.ritchiemuseum.org/post/joseph-wechsberg-epicurean-master-of-cultural-commentary",
         "Joseph Wechsberg: Epicurean Master of Cultural Commentary","Beverley Eddy","Ritchie History Museum","2023-11-06",
         "Early legal and parliamentary work, freelance journalism, and Army training at Ritchie and Sharpe.",B),
        ("oss","https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/83/69/2020718369/2020718369.pdf#page=662",
         "Diskurse des Kalten Krieges: Eine andere österreichische Nachkriegsliteratur",None,
         "Böhlau Verlag / Library of Congress digital copy",None,
         "PDF image 662, biographical appendix; identifies his Army and OSS association, without a transfer date.",C),
        ("arco","https://www.arco-verlag.com/autoren/autor/51-.html","Joseph Wechsberg",None,
         "Arco Verlag",None,"Biographical paragraphs on earlier reporting for Prager Tagblatt and the 1938 trip.",C),
        ("northwestern","https://findingaids.library.northwestern.edu/repositories/6/resources/917",
         "Moody E. Prior Papers",None,"Northwestern University Archives",None,
         "Scope and Contents; correspondence with Frances Webb Leishman and 1942 College of Liberal Arts graduation.",B),
        ("northwestern1940","https://wiki.kkg.org/images/c/cb/THE_KEY_VOL_57_NO_1_FEB_1940.pdf#page=102",
         "The Key, February 1940",None,"Kappa Kappa Gamma","1940-02",
         "PDF image 102; Frances Webb and Northwestern chapter membership.",C),
        ("hartwick","https://lmgraphic.com/sites/default/files/April%201%2C%202020.pdf#page=3",
         "Lake Mills Graphic: The Way It Was",None,"Lake Mills Graphic","2020-04-01",
         "PDF image 3, reprinted 1945 notice on Hartwick Weberg's entry and England posting.",C),
        ("hartwick-cemetery","https://www.interment.net/united-states/minnesota/hennepin-county/minneapolis/fort-snelling-national-cemetery/records.php?page=118&sort=za",
         "Fort Snelling National Cemetery transcription",None,"Interment.net",None,
         "Hartwick E Weberg entry; corroborative grade and service only.", "D_correlative_or_secondary"),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,locator,quality))
    refs={(493,33):("clinton",),(493,35):("frances","northwestern","northwestern1940"),(493,44):("frank",),
          (494,3):("hartwick","hartwick-cemetery"),(494,4):("kenneth",),(494,15):("loc","nativity","museum","shawn","byline","oss"),
          (494,16):("roland-other",)}
    orgs=[existing_org(db,key,oid) for key,oid in (
        (P+"early-army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        (P+"czech-army","669b778e-847d-5570-8059-94a1ef566bed"),
        (P+"ritchie","5814a22a-715b-5dff-98a9-a3bdb6c8aa61"),
    )]
    for key in ("self-employed-b1004","new-yorker-b1004"):
        orgs.append(prior_item(old,"organizations",key))
    for k,name,kind,sector,city,country,note in (
        ("tagblatt","Prager Tagblatt","newspaper","journalism_and_media","Prague","Czechoslovakia",
         "Historical German-language Prague newspaper. Reporter or contributor status does not prove staff payroll."),
        ("czech-mission","Czechoslovak government delegation on the Sudeten crisis","government delegation",
         "federal_government",None,"Czechoslovakia","Descriptive name for the 1938 assignment; no separate employing agency asserted."),
        ("chamber","Czechoslovak Chamber of Deputies","legislative chamber","federal_government",
         "Prague","Czechoslovakia","Affiliation through a legislative member; the payroll office is not established."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,city=city,country=country,normalization_notes=note))
    career={
        (493,44):[result("early-army","U.S. Army","Enlisted Army service","military_assignment","high",A,
            "Army entry on April 23, 1941; first unit not named.",EARLY,
            "The concordant intake record dates Weber's Army entry to April 23, 1941.",
            "The July 1944 OSS order corroborates wartime identity but does not establish the first OSS posting or an intervening unit.",
            ("army",),("tech","frank"),start="1941-04-23",location=(None,None,"United States"))],
        (494,15):[
            result("tagblatt","Prager Tagblatt","Special correspondent and reporter","professional_affiliation","high",C,
                   "Early-to-mid 1930s, before leaving Czechoslovakia in 1938.",EARLY,
                   "Wechsberg reported and wrote travel articles for the Prager Tagblatt before his departure from Czechoslovakia.",
                   "The obituary calls him a reporter and the museum calls him a special correspondent. No staff contract or exact employment interval is stated.",
                   ("shawn","museum"),("arco",),location=("Prague",None,"Czechoslovakia")),
            result(None,None,"Legal apprentice in Ostrava and Prague","employment","high",B,
                   "Reported between 1930 and 1937; individual firm periods are unavailable.",EARLY,
                   "The Library of Congress finding aid records legal apprenticeships at law firms in Ostrava and Prague.",
                   "The finding aid names no firms. Other accounts give varying end dates, so the interval does not supply a separation date.",
                   ("loc",),("museum","shawn"),field="unnamed",start="1930",location=(None,None,"Czechoslovakia")),
            result("chamber","Chamber of Deputies, Prague","Parliamentary secretary to a member","government_assignment","medium",B,
                   "Beginning in summer 1935, reportedly about five months.",EARLY,
                   "The museum's biography describes brief work as a parliamentary secretary in Prague in 1935.",
                   "Sources agree on parliamentary work but describe the party affiliation differently. No exact end date or payroll is assigned.",
                   ("museum",),("arco",),start="1935",location=("Prague",None,"Czechoslovakia")),
            result("czech-army","Czechoslovak army","Lieutenant","military_assignment","high",B,
                   "Lieutenant in 1938; officer-candidate school separately dated 1929–1930.",EARLY,
                   "The Library of Congress finding aid records Wechsberg as a lieutenant in the Czechoslovak Army in 1938.",
                   "Earlier foreign military service, separate from the 1943 American service and later OSS association.",
                   ("loc",),("museum",),start="1938",location=(None,None,"Czechoslovakia")),
            result("czech-mission","Czechoslovak government","Secretary of a parliamentary commission","government_assignment","high",B,
                   "1938 trip to the United States; exact assignment dates not given.",EARLY,
                   "The Library of Congress finding aid records a government-sponsored assignment to the United States connected with the Sudeten crisis.",
                   "A 1938 government role; no continuing appointment in exile or separate salary inferred.",
                   ("loc",),("museum","arco"),start="1938",location=(None,None,"United States")),
            result("ritchie","Camp Ritchie","U.S. Army trainee, class 16","military_assignment","high",B,
                   "Wartime training after 1943 entry and before his European posting; enrollment dates not stated.",OPEN,
                   "The Ritchie History Museum places Wechsberg in Camp Ritchie's 16th class and describes subsequent training at Camp Sharpe.",
                   "The chronological relationship to Wechsberg's first OSS appointment is not established.",
                   ("museum",),("loc","oss"),location=(None,"Maryland","United States")),
        ],
    }
    scope=PINS.keys()|LITERAL.keys()|EXACT|PADDED
    batch=None
    for page in (493,494):
        index=dict(idx,key=P+("index" if page==493 else "index-494"),stable_url=idx["stable_url"]+f"#page={page}",
                   locator=f"Printed Box 821 filings on p. {page}; protected fields withheld. Page 494 also contains the Box 828 cross-reference.")
        cases={pos[1]:(v[0],BOX,v[2],1,v[3],v[4],
                       ["Joseph Wachsberg","Joseph S. Warren","J. A. Waxmont"] if pos==(494,15) else None,
                       v[5],v[6],(("army","tech","codes") if pos in scope else ())+refs.get(pos,()),career.get(pos,[]))
               for pos,v in ROWS.items() if pos[0]==page}
        part=assemble(db,started,completed,[index,*docs],orgs,cases,prefix=P,page=page,access_date=DATE,
            reviewer="Before OSS: Box 821 freelancing, military entry, protected spelling and cross-box linkage")
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box821_documentary_review",
                query_text=f'"{cases[r][0]}": p. {page}/{r}; exact/variant name, dated earlier work and wartime assignment checks.',
                rejection_reasons=cases[r][7],
                candidate_sources_rejected=int(cases[r][5] in {ID,"conflicting_sources"} or (page,r)==(494,11)))
        if batch is None:
            batch=part
        else:
            batch["sources"].append(dict(index,access_date=DATE))
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])
            hartwick=part["person_updates"][list(cases).index(3)]["person_id"]
            batch["claims"].append(dict(
                key=P+"hartwick-candidate",person_id=hartwick,claim_type="identity",
                claim_text="A wartime Army account for a possible Hartwick E Weberg match requires a personnel-file bridge.",
                evidence_paraphrase=HARTWICK,identity_match_assessment=HARTWICK,
                temporal_assessment="The notice reports 1942 entry and 1943 England service; neither is attributed to this filing without corroboration.",
                source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",
                match_notes="Do not use the namesake's military chronology as an established public fact.",
                sources=[dict(source_key=P+k,support_type=t) for k,t in (
                    ("hartwick","supports"),("hartwick-cemetery","context_only"),("index-494","context_only"))]))

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        links=[dict(source_key=P+k) for k in main]
        links.extend(dict(source_key=P+k,support_type="context_only") for k in context)
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=links,**fields)

    for pos,slug,category in (
        ((493,30),"robert-g-weaver","actor"),((493,36),"guy-e-webb","student"),
        ((493,39),"kenneth-w-webb","lithographer"),((493,44),"frank-r-weber","laboratory technician or assistant"),
        ((493,45),"harry-weber","lawyer or judge"),((494,4),"kenneth-h-weberg","general office clerk"),
        ((494,15),"joseph-wechsberg","author, editor or reporter"),
    ):
        suffix="b1003" if pos[0]==493 else "b1004"
        timing="Army entry or reserve observation date, not a civilian separation date, a named employer, or an OSS transfer."
        amend("affiliations",f"{slug}-army-occupation-{suffix}",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if pos==(493,44) else OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-{suffix}",
               f"The Army record dated {PINS[pos][1]} reports the occupational category: {category}.",
               ROWS[pos][5],timing,("army","codes"),("tech",))
    amend("affiliations","joseph-wechsberg-freelance-b1004",end_date=None,
          date_precision="Freelancing documented after 1938 relocation and before 1943 U.S. service; no cessation date.",
          research_notes=JOSEPH)
    amend("affiliations","joseph-wechsberg-new-yorker-b1004",start_date="1943-06-19",end_date=None,
          date_precision="First documented print byline June 19, 1943; no evidence of staff status then.",
          pre_oss_temporal_basis=OPEN,research_notes="A dated byline does not establish the Army/OSS handoff or the start of payroll employment.")
    revise("last-civilian-joseph-wechsberg-freelance-b1004","Wechsberg's last documented civilian work before U.S. Army service was freelance journalism.",
           JOSEPH,"Documented in the pre-entry period; freelance writing did not necessarily cease upon entry.",
           ("loc","museum"),("shawn","army"))
    revise("other-preoss-joseph-wechsberg-new-yorker-b1004","Wechsberg has a named byline in the June 19, 1943 print issue of The New Yorker. That is contribution, not staff employment.",
           JOSEPH,"The byline dates publication, not when a wartime assignment or employment began.",
           ("byline","loc"),("museum","shawn"))
    revise("identity-joseph-wechsberg-b1004","The indexed Wechsberg and Army Wachsberg records agree on the protected field; the birth data and writing occupation also fit the institutional biography.",
           JOSEPH,"The card date and retrospective call-up dates are not treated as the same event.",
           ("index-494","army","loc"),("nativity","museum","oss"))
    revise("lead-frances-webb-b1003","Northwestern documents Frances Webb Leishman's 1942 graduation; an institutional magazine reports her wartime OSS service in England.",
           FRANCES,"Candidate's graduation is dated. Neither the indexed person's identity nor a pre-OSS employer has been verified.",
           ("frances","northwestern"),("northwestern1940","index"))
    revise("identity-john-d-webster-b1004","The two printed John D Webster rows remain individually preserved and connected to one person by the existing protected-field match.",
           JOHN,"The clerical move note does not identify the initial or preceding assignment.",("index-494",),("army",))
    revise("conflict-roland-e-wechsberg-b1004","Two distinct indexed surnames share a protected field but are not merged; the similarly spelled Ronald filing remains separate.",
           ROWS[494,16][5],"Neither card nor index dates an earlier workplace or unit.",("index-494","roland-other"),("army",))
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
