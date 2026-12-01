"""Record page 127 Army comparisons and dated civilian education or wartime roles."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1222-p127-open-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 127 Army cards and independent educational and autobiographical evidence"
OUT = ROOT / "research/evidence-page127-opening_batch-1222_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1222_page127_opening.csv"
ACCEPTED = "accepted"
I, R = "needs_identity_review", "requires_archival_review"

CASES = {
    2: Case("Lyle E Dulgar",203,"240942","760",occupation="Filling-station or parking-lot attendant",image=174,
            prior_candidate_assessment=ACCEPTED,
            extra="The combined occupation code does not distinguish filling stations from parking lots or identify any oil company."),
    10: Case("James H Dummer",203,"111142","106",layout="enlisted_reserve_corps",
             occupation="Financial institution clerk, not elsewhere classified",image=171,prior_candidate_assessment=ACCEPTED,
             extra="Use the reserve-entry layout. No specific bank, firm or employment duration is established."),
    15: Case("John C Dumont",204,"180843","992",alignment="name_conflict",spacing_only=True,
             prior_candidate_assessment=ACCEPTED,
             extra="The other form is Du Mont; the record agreement does not independently establish its use as a signed variant."),
    17: Case("Philip H Dunaway",204,"180144","006",occupation="Authors, editors, and reporters",image=170,
             prior_candidate_assessment=ACCEPTED,
             extra="The source does not distinguish authorship, editing and reporting or establish employment by a publisher."),
    19: Case("Donald S Dunbar",204,"310842","992",layout="enlisted_reserve_corps",prior_candidate_assessment=ACCEPTED),
    24: Case("James F Duncan",204,"060641","736",prior_candidate_assessment=ACCEPTED),
    25: Case("Joe B Duncan",204,"010742","316",prior_candidate_assessment=ACCEPTED),
    27: Case("Otis D Duncan",204,"230942","992",prior_candidate_assessment=ACCEPTED),
    33: Case("Joseph P Dunckley",204,"011042","705",layout="enlisted_reserve_corps",prior_candidate_assessment=ACCEPTED,
             extra="No verified interpretation of the occupation code for this reserve card. It does not transfer to the unnumbered Dunkley filing on this page."),
    36: Case("Alvin F Dunham",204,"230143","992",preserve_status=I,prior_attempts=1,
             prior_candidate_assessment="probable",extra="The card appends an unexplained X token. Retain the earlier probable, not accepted, match."),
    37: Case("Frank E Dunham",204,"310741","530",prior_candidate_assessment=ACCEPTED),
    45: Case("Howard L Dunlap",205,"170144","992",alignment="surname_given_only",preserve_status=I,
             prior_attempts=1,prior_candidate_assessment="probable"),
}

# Total literal given/surname matches, matching middle tokens, no middle token.
CENSUS = {1:(0,0,0),2:(1,1,0),10:(1,1,0),15:(6,0,0),17:(1,1,0),19:(11,1,0),24:(283,13,19),
          25:(28,2,3),27:(7,1,1),33:(2,1,0),36:(3,1,0),37:(13,1,0),40:(0,0,0),45:(19,3,4)}

HOLDS = {
    19: ("One of eleven Army names gives S. The nonshared field is useful but independent locality and an actual school record have not been established.",
         "Verify signed full S., an independently dated locality and school or employer, and first duty. Do not attribute a school from the code."),
    24: ("Thirteen of 283 Army names give F. and 19 have no middle token. The exact field is one corroboration, but the earlier newspaper pointer does not securely match a locality and first duty.",
         "Find the signed name, locality and first posting, then verify the particular civilian trade in a contemporary record."),
    25: ("There are two Army names with B. and two separately printed Joe B. Duncan profiles. The exact field selects an Army candidate for row 25 alone; the second original is blank in that column.",
         "Compare each signed dossier with independent locality and service records. Do not transfer occupations or merge the two originals."),
    37: ("One of thirteen literal Army names gives E. The exact field is useful; the independent city-directory and military namesakes do not corroborate the particular locality or civilian trade.",
         "Verify signed full E., locality, and a separate dated employer or unit source before assigning the broad trade category."),
}


def build(db, comparison, census, started, completed):
    pending=select_gaps(db,page=127,limit=50)
    if pending["people_matching"]!=43 or not CENSUS.keys()<={p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the source-inspection gap population.")
    for row,count in CENSUS.items():
        d=census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count:
            raise ValueError(f"Recheck the literal Army census at 127/{row}.")
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=127,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==127}
    if rows[27]["matches"][0]["private_card_context"]["birth_year_code"]!="21":
        raise ValueError("Recheck the birth-year alignment for Otis Dudley Duncan.")
    for row in (1,40):
        if row in rows or db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed
          FROM source_records s JOIN person_source_links USING(source_record_id)
          JOIN research_attempts a USING(person_id) WHERE s.source_page=127 AND s.source_row_number=?""",(row,)).fetchall()!=[
          ("loc","no_result",0)]:
            raise ValueError(f"Recheck the documentary-only original at 127/{row}.")
    docs=[
        source(P+"duncan-autobio","https://yuxie.scholar.princeton.edu/sites/g/files/toruqf4021/files/yuxie/files/autobio1974.pdf#page=3",
               "Autobiographical Statement","Otis Dudley Duncan","Yu Xie / Princeton University","1974",
               "Printed pp. 2–5, Oklahoma A&M, Louisiana State, Minnesota, Army personnel psychology, and subsequent OSS training",B),
        source(P+"duncan-aps","https://www.amphilsoc.org/sites/default/files/2020-03/attachments/Duncan.pdf#page=35",
               "Biographical Memoir: Otis Dudley Duncan","Leo A. Goodman, Robert M. Hauser and Yu Xie",
               "American Philosophical Society",None,"Printed pp. 190–191, 210–211: dated college study, wartime Army service, and OSS training",B),
        source(P+"duncan-interview","https://higherlogicdownload.s3.amazonaws.com/POPULATIONASSOCIATION/3e04a602-09fe-49d8-93e4-1dd0069a7f14/UploadedImages/Past_President_Interviews/32_Otis_Dudley_Duncan.pdf#page=3",
               "Otis Dudley Duncan interview","Otis Dudley Duncan and interviewer","Population Association of America",None,
               "Early-career portion reports October 1942 service entry; differs from Army card and APS chronology",B),
        source(P+"dulac-obituary","https://www.rattermanbrothers.com/obituaries/Elizabeth-Marie-Betty-Dulac-Bergner?obId=18364822",
               "Elizabeth Marie Dulac Bergner obituary",None,"Ratterman Brothers Funeral Home","2020",
               "Career paragraphs in published tribute: schooling, mathematics honors, then European Division of OSS",C),
        source(P+"mather","https://case.edu/ech/articles/m/mather-flora-stone",
               "Mather, Flora Stone","Encyclopedia of Cleveland History","Case Western Reserve University",None,
               "Institutional name and 1931 renaming; context only, not an individual enrollment source",B),
        source(P+"dunham-rr","https://russianreview.ku.edu/rereading-soviet-cultures-what-sex-soviet-union",
               "Rereading Soviet Cultures: What Sex in the Soviet Union?","Alexey Golubev","The Russian Review / University of Kansas",None,
               "Biographical paragraph gives full name and OSS 1944–45; the 1935 Bielefeld attribution is contradicted by university and bibliography evidence",B),
        source(P+"dunham-biblio","https://www.isc.meiji.ac.jp/~mmandel/recherche/moerike_bibliographie.html",
               "Mörike-Bibliographie",None,"Meiji University faculty research page",None,
               "Numbered bibliography entry for Vera Sandomirsky’s Eduard Mörike dissertation, Erlangen 1935",C),
        source(P+"dunham-helikon","https://real-j.mtak.hu/1219/1/HELIKON_1991.pdf#page=73",
               "Helikon Világirodalmi Figyelő, 37: Biedermeier bibliography",None,
               "Helikon / Library and Information Centre of the Hungarian Academy of Sciences","1991",
               "Printed p. 67, entry 83 gives the same dissertation, author, place and 1935 date",C),
        source(P+"bielefeld","https://chronik.uni-bielefeld.de/chronik/no-robe-but-mao-jacket-and-sandals/?lang=en",
               "No robe, but Mao jacket and sandals: opening of Bielefeld University",None,
               "Bielefeld University Archives",None,"University chronology, November 17, 1969 opening; contextual rebuttal, not personal evidence",B),
        dict(source(P+"dunham-nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=118",
                    "Emergency Committee in Aid of Displaced Foreign Scholars records",None,"New York Public Library",None,
                    "Box 110, folder 47: Sandomirsky, Vera, 1940–1941, filed among non-grantees; not evidence of employment",B),
             archival_identifier="NYPL mss922, b. 110 f. 47"),
    ]
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("lsu","a9337ffb-4551-532c-94a5-43c18ca5078e","Louisiana State University"),
        ("umn","a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1","University of Minnesota"),
    )]
    for k,n,city,region,country,note in (
        ("okam","Oklahoma Agricultural and Mechanical College","Stillwater","Oklahoma","United States",
         "Historical college name; later Oklahoma State University. Attendance is not employment."),
        ("mather-org","Flora Stone Mather College, Western Reserve University","Cleveland","Ohio","United States",
         "1940s historical college of Western Reserve University, not the later federated institution’s name."),
        ("erlangen","University of Erlangen","Erlangen",None,"Germany",
         "Historical institution associated with the Erlangen dissertation; not Bielefeld or its modern successor naming."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type="higher education institution",
                         sector="academia_and_research",city=city,state_or_region=region,country=country,normalization_notes=note))
    cases={
        1: ("Elizabeth M Dulac",203,"in_progress",1,"high_confidence","occupation_only_found",
            ["Elizabeth Marie Dulac","Elizabeth Marie Dulac Bergner"],
            "The published tribute identifies Elizabeth Marie Dulac by her distinctive prewar name and explicitly places her in the wartime OSS. The indexed M. accords with Marie. The institutional history corroborates the historical college name, not her particular dates.",
            "Box 203: obtain the original dated appointment and compare the Flora Stone Mather transcript or commencement program to establish her graduation date and any intervening employer.",
            ("army","mather"),[
              result("mather-org","Flora Stone Mather Women's College","Mathematics student; degree with honors reported",
                     "student","medium",C,"In college by 1941; graduation reported before OSS; exact year not independently verified",
                     "documented_prewar",
                     "The published tribute records Elizabeth Dulac as a student at Flora Stone Mather College and says she entered OSS after graduating with honors in mathematics.",
                     "This is documented education, not employment. The tribute gives chronology but no exact graduation or OSS appointment date or intervening employment details.",
                     ("dulac-obituary",),("index","mather"),location=("Cleveland","Ohio","United States")),
        ]),
        27: ("Otis D Duncan",204,"candidate_found",1,"high_confidence","occupation_only_found",
             ["Otis Dudley Duncan"],
             "The nonshared exact field, literal initialized name and Army birth-year code agree with the person profiled by the APS. His own memoir independently names his later OSS training. Do not substitute the differently named senior academic or treat the Army-record date as his exact first duty date.",
             "Box 204: check first active duty and OSS orders. The Army card records September 1942, the interview recalls October, and the APS chronology begins military service in November; do not infer which date was induction versus reporting.",
             ("army","duncan-interview"),[
               result("army-org","Army","Army clinical psychology work before OSS training","military_assignment","high",B,
                      "Wartime Army work preceding OSS training; last specific unit and dates unverified","strongly_date_bounded",
                      "Duncan’s autobiography places his Army clinical psychology work after personnel-psychology training and before his final period of OSS training. The APS memoir corroborates the Army role.",
                      "The Army is the last documented institutional affiliation before OSS. The memoir does not identify a transfer order or establish the precise last unit.",
                      ("duncan-autobio","duncan-aps"),("index","army","duncan-interview"),immediate=True),
               result("umn","University of Minnesota","Graduate student; M.A. in 1942","student","high",B,
                      "In attendance 1941; M.A. in 1942 before Army service","documented_prewar",
                      "Duncan recalls completing the Minnesota master’s degree before his draft; the APS dates the degree to 1942.",
                      "This is pre-service student status. No university job or salary is established.",
                      ("duncan-autobio","duncan-aps"),("army",),start="1941",end="1942"),
               result("lsu","Louisiana State University","Undergraduate; B.A. in 1941","student","high",B,
                      "Final undergraduate year; B.A. in 1941","documented_prewar",
                      "Duncan's autobiography describes his transfer to Louisiana State for the final undergraduate year; the APS dates his B.A. to 1941.",
                      "Earlier schooling, not a workplace. Publishing in the student newspaper does not establish employment.",
                      ("duncan-autobio","duncan-aps"),end="1941",location=("Baton Rouge","Louisiana","United States")),
               result("okam","Oklahoma A&M College","Undergraduate before transfer to Louisiana State","student","high",B,
                      "Entered in 1938; transferred for senior year before 1941 graduation","documented_prewar",
                      "The APS memoir dates his matriculation at Oklahoma A&M to 1938. The autobiography reports transferring to Louisiana State for the final undergraduate year.",
                      "Coursework supports student status only; the exact transfer day is unknown.",
                      ("duncan-aps","duncan-autobio"),start="1938",location=("Stillwater","Oklahoma","United States")),
        ]),
        40: ("Vera Dunham",205,"in_progress",1,"high_confidence","occupation_only_found",
             ["Vera Sandomirsky","Vera Sandomirsky Dunham"],
             "The Russian Review names the same scholar and explicitly dates her OSS service to 1944–45. Two independent bibliographies identify the earlier dissertation under Sandomirsky. The journal’s claimed 1935 Bielefeld institution conflicts with its official 1969 opening and the dissertation references.",
             "Box 205 and NYPL mss922 b. 110 f. 47: request signed first appointment and examine the 1940–41 career material. Check the original Erlangen dissertation title page. Do not assign employment by the NYPL-described committee or by the postwar university.",
             ("army","dunham-nypl"),[
               result("erlangen","Erlangen","Doctoral researcher in literature","student","high",C,
                      "Dissertation listed in 1935; exact enrollment period unknown","documented_prewar",
                      "Two independent bibliographies identify Vera Sandomirsky as author of a 1935 Erlangen dissertation on Eduard Mörike.",
                      "This supports earlier doctoral study, not employment. The Russian Review identifies her OSS service but names Bielefeld for the 1935 doctorate; Bielefeld’s official chronology rules out that location.",
                      ("dunham-biblio","dunham-helikon"),("index","dunham-rr","bielefeld"),end="1935",location=("Erlangen",None,"Germany")),
        ]),
    }
    doc=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=127)
    for d in doc["sources"]:
        d["access_date"]=DATE
    otis=rows[27]["person_id"]
    bundle["person_updates"]=[u for u in bundle["person_updates"] if u["person_id"]!=otis]
    bundle["research_attempts"]=[a for a in bundle["research_attempts"] if a["person_id"]!=otis]
    for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(k,[]).extend(doc[k])
    for row in (*HOLDS,36,45):
        item=rows[row]
        pid=item["person_id"]
        key, prior=db.execute("""SELECT candidate_match_id,match_assessment FROM candidate_matches
         WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
         AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
         (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        attempt,=(a for a in bundle["research_attempts"] if a["person_id"]==pid)
        if any(a["person_id"]==pid for a in bundle["affiliations"]):
            raise ValueError("Do not publish an occupation from an unresolved identity match.")
        if row in HOLDS:
            reason,follow=HOLDS[row]
            update,=(u for u in bundle["person_updates"] if u["person_id"]==pid)
            action=f"Box {CASES[row].box}: {follow}"
            update.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,
                          next_action=action,archival_review_priority="high")
            attempt.update(research_notes=reason,rejection_reasons="No occupational category transferred from this held candidate.",
                           next_action=action)
            decisions=[(k,"plausible",reason) if k==key else (k,d,n) for k,d,n in decisions]
        else:
            if prior!="probable" or any(u["person_id"]==pid for u in bundle["person_updates"]):
                raise ValueError("Preserve the original unresolved review and candidate assessment.")
            decisions=[(k,d,n) for k,d,n in decisions if k!=key]
    if len(bundle["research_attempts"])!=14 or len(decisions)!=10:
        raise ValueError("Recheck individual review and decision totals.")
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
