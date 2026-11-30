"""Attach independently inspected documentary evidence to printed pages 254–255."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result

P = "b1164-p254-doc-"
OUT = ROOT / "research/evidence-page254-documentary_batch-1164_2026-11-30.json"
REVIEWER = "Before OSS evidence review: earlier work, Army transitions and the Knox/Kohn identity"
SLO = "https://www.slovenska-biografija.si/oseba/sbi1014470/"
DISS = ("https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/"
        "sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=155")
OH = "https://discovernikkei.org/en/resources/military/220/"
JAVA = "https://javadc.org/media/document/java-advocate/JAVA-Advocate-Winter-2015.pdf#page=5"
MIS = "https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=76"
DENSHO = "https://encyclopedia.densho.org/Paul_S._Kochi/"
K_ALIAS = "https://traficantes.net/sites/default/files/pdfs/a-cada-cual-su-exilio.pdf#page=41"
K_STUDY = "https://dchsny.org/wp-content/uploads/2020/07/DCHS-YB-2019-V98.pdf#page=64"
DUP = "b1164-knox-kohn-wartime-name"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=254",
             archival_identifier="RG 226, Entry A1-224, Boxes 413–414", locator="Printed p. 254"),
        dict(idx, key=P+"index-next", stable_url=idx["stable_url"]+"#page=255",
             archival_identifier="RG 226, Entry A1-224, Box 415", locator="Printed p. 255, row 27"),
        dict(army, key=P+"army-card", locator="Dated entry using the indexed wartime form of the name; civilian category is Student"),
        source(P+"slo", SLO, "Kobal, Andrej (1899–1988)", None, "Slovenska biografija / ZRC SAZU", None,
               "Biographical entry: Prosveta, employment at Colt in Hartford, and the wartime work transition", B),
        dict(source(P+"torkar", DISS, "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji (1943–1945)",
                    "Blaž Torkar", "University of Primorska, Faculty of Humanities (digitized copy)", "2010",
                    "Printed pp. 143–145; PDF images 155–157. Kobal’s Colt personnel work and G-2 assignment; archival notes 267–268", C),
             archival_identifier="Dissertation, University of Primorska; URN:NBN:SI:DOC-WQ6DMHJB"),
        source(P+"columbia-article", "https://journals.lib.washington.edu/index.php/ssj/article/download/3656/3068",
               "Slovene Language and Literature at Columbia University", "Rado L. Lencek", "Slovene Studies", "1986",
               "Vol. 8, no. 2, pp. 101–103, especially the 1936–37 lectureship", C),
        source(P+"colt-name", "https://guides.loc.gov/american-firearms/gunmakers/colt",
               "American Firearms and Their Makers: Colt", None, "Library of Congress", None,
               "Opening historical note and contemporary company name", B),
        source(P+"kobal-obit", "https://www.washingtonpost.com/archive/local/1988/03/22/obituaries/5ae2581f-ba5f-4f60-bce6-e0159391ca78/",
               "Obituaries: Andrew Kobal", None, "The Washington Post", "1988-03-22",
               "Andrew Kobal entry; earlier editing and wartime OSS service", C),
        source(P+"densho", DENSHO, "Paul S. Kochi", "Ben Kobashigawa", "Densho Encyclopedia", "2024-09-12",
               "Early Life and Work; World War II section, wartime employment chronology and April 1944 OSS point", B),
        source(P+"oh", OH, "Japanese American Military Experience Database: George Kobayashi", "George Kobayashi",
               "Discover Nikkei / Japanese American National Museum", None,
               "Induction and served-units entries: 1942 Army entry and Army language training before later OSS duty", B),
        source(P+"yempuku", JAVA, "OSS Detachment 101, China, Burma, India Theater", "Ralph Yempuku",
               "Japanese American Veterans Association", "2015", "JAVA Advocate, winter edition, p. 5; George Kobayashi among the Army men and his unit chronology", C),
        source(P+"mis", MIS, "Military Intelligence Service (MIS) Registry Merged", None,
               "Japanese American Veterans Association", None, "PDF image 76; Calvin Takeshi Kobata and December 1942 Camp Savage class; protected field not reproduced", B),
        source(P+"kobata", "https://www.100thbattalion.org/history/japanese-american-units/military-intelligence-service/2/",
               "Military Intelligence Service: Merrill’s Marauders", None, "100th Infantry Battalion Veterans", None,
               "Named interpreters; Calvin Kobata of the mainland in later Army service, no explicit OSS transfer there", B),
        source(P+"alias", K_ALIAS, "A cada cual su exilio: Itinerario de un militante libertario español",
               "Enric Mèlich", "Virus Editorial / Traficantes de Sueños (digital copy)", "2016-03",
               "Printed p. 78 (PDF image 41), identifies Jean Kohn by the name John Knox; index provides independent corroboration", C),
        source(P+"study", K_STUDY, "Immigrant Farmer in the OSS", "Julian Strauss", "Dutchess County Historical Society Yearbook", "2019",
               "Vol. 98, printed p. 39 (PDF image 64): college in Syracuse at draft, T/5 grade and OSS Group PEG", C),
        source(P+"memoir", "https://anglophone-direct.com/resistance-in-wartime-languedoc-france/",
               "Resistance in Wartime Languedoc, France: excerpt from A Civilian in Uniform", "Jean Kohn",
               "P-O Life (reprint of memoir extract)", None, "Chapters 4 and 5 extract, verifies first-person wartime account, not a named college", C),
    ]
    supplied = {
        "army": ("28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"),
        "columbia": ("87e3d52a-9ace-512a-9677-e966b7fbd5e5", "Columbia University"),
        "school": ("505260bf-425e-56b6-add8-af85df816a81", "Military Intelligence Service Language School"),
    }
    orgs = [dict(supplied_organization(db,k,*v), key=P+k) for k,v in supplied.items()]
    for k, name, aliases, typ, sector, city, region, notes in (
        ("g2", "Military Intelligence Division (G-2), United States Army", ["U.S. Army G-2", "Army Military Intelligence Division"],
         "military staff division", "military", None, None, "Treat the War Department’s Army G-2 as the sending organization; do not conflate with an OSS assignment."),
        ("colt", "Colt’s Patent Fire Arms Manufacturing Company", ["Colt’s", "Colt Amunition Factory"],
         "manufacturer", "business_and_industry", "Hartford", "Connecticut", "Historical corporate name verified with the Library of Congress; the dissertation’s spelling is retained as an alias."),
        ("prosveta", "Prosveta", [], "newspaper", "journalism_and_media", "Chicago", "Illinois",
         "The Slovene-language newspaper of Slovenska narodna podporna jednota; the name refers to the newspaper, not all work for its publisher."),
        ("omaha", "Omaha Sheep Company", [], "agricultural company", "business_and_industry", "Cozad", "Nebraska",
         "Retain the employer’s printed name, separately record the Cozad job site, and do not infer an Omaha workplace from the name."),
        ("hokubei", "Hokubei Jiji", ["Hokubei jiji"], "newspaper", "journalism_and_media", "New York", "New York",
         "Densho names the paper as the publication venue before April 1944; his contributions do not establish payroll employment."),
    ):
        orgs.append(dict(key=P+k, canonical_name=name, historical_name=name, aliases=aliases, organization_type=typ,
                         sector=sector, city=city, state_or_region=region, country="United States", normalization_notes=notes))
    affiliations, claims, attempts, updates = [], [], [], []
    cases = {
        (254,20): ("John J Knox", "conflicting_sources", 1, "high_confidence", "needs_identity_review", ["Jean Kohn", "John Knox"],
            "The same protected field and T-5 grade appear under John J. Knox and Jean Kohn. A participant’s published account explicitly identifies OSS member John Knox as Jean Kohn; Strauss independently confirms Jean Kohn and his grade. Both index rows and profiles remain visible pending the signed files.",
            "Compare signed identities and cross-reference both dossiers, Box 413 and Box 415. The college and Army evidence is attached to Jean Kohn only to prevent double counting.",
            ("alias", "study", "index-next"), []),
        (254,27): ("Andrew Kobal", "not_started", 0, "high_confidence", "verified_employer_found", ["Andrej Kobal"],
            "The lexicon gives Andrej and his Anglicized Andrew form; Torkar’s records independently identify his OSS entry, military assignment, last named civilian workplace and the earlier university career.",
            "Request Box 414 orders for the first OSS day and compare the original Colt appointment and separation dates. The archival study gives inconsistent sequence dates for later travel, not used here.",
            ("kobal-obit", "colt-name"), [
            result("g2","obveščevalno službo ameriške vojske (G-2)","Psychologist carrying out military personnel testing",
                "military_assignment","high",C,"Wartime assignment after Pearl Harbor and before OSS; exact loan date open",
                "explicit_immediate","Kobal went from Army G-2 work in psychological testing to an OSS assignment, documented as a loan from G-2.",
                "Torkar cites Army intelligence as the sending unit; the lexicon independently puts testing for the wartime military before OSS. No formal transfer day is given.",
                ("torkar","slo"), immediate=True),
            result("colt","Colt's","Industrial psychologist, later personnel director","employment","high",B,
                "Began in 1940 according to the lexicon; left for wartime work after Pearl Harbor","documented_prewar",
                "Kobal worked in industrial psychology for Colt in Hartford and advanced to lead its personnel work before wartime government service.",
                "The lexicon supplies the 1940 start and historical context. Torkar corroborates the company, personnel role and military transition without fixing the final employment day.",
                ("slo","torkar"),("colt-name",),start="1940",last=True,field="named", location=("Hartford","Connecticut","United States")),
            result("columbia","Columbia University","Lecturer in Slovene in University Extension","employment","high",C,
                "Documented for the 1936–37 offering","documented_prewar",
                "Kobal taught Slovene in Columbia’s University Extension program in 1936–37.",
                "The historian of the department documents the course in 1936–37. The lexicon describes a wider period but its exact start is not adopted.",
                ("columbia-article","slo"),start="1936",end="1937",field="named"),
            result("prosveta","Prosveta","Assistant editor","employment","high",B,"By the 1920s, through 1927","documented_prewar",
                "Kobal was an assistant editor at the Chicago newspaper Prosveta through 1927.",
                "The lexicon names the newspaper and end year, while the obituary confirms earlier editorial work more generally.",
                ("slo",),("kobal-obit",),end="1927",field="named",location=("Chicago","Illinois","United States")),
        ]),
        (254,28): ("Calvin T Kobata", "not_started", 0, "probable", "needs_identity_review", ["Calvin Takeshi Kobata"],
            "The Army census has one agreeing name and the MIS registry expands T. to Takeshi. A veterans’ history independently places Calvin Kobata among Army interpreters. Neither names his actual OSS appointment or confirms the indexed master sergeant grade.",
            "Box 414: confirm middle name, grade and the beginning and nature of any formal OSS liaison or assignment.",
            ("kobata",), [
            result("school","Military Intelligence Service","Army language-school trainee","military_assignment","medium",B,
                "December 1942 Camp Savage roster; first OSS day unknown","temporal_relation_uncertain",
                "The registry records Calvin Takeshi Kobata in the December 1942 Camp Savage class.",
                "Military training for the probable match. The roster does not identify the date of an OSS attachment.",
                ("mis",),("kobata",),end="1942-12",location=("Savage","Minnesota","United States")),
        ]),
        (254,30): ("George Kobayashi", "not_started", 0, "high_confidence", "completed", None,
            "Kobayashi’s Japanese American National Museum service account and fellow veteran Ralph Yempuku independently tie George Kobayashi to Camp Savage and the same later OSS cohort. An Army field match under zero-padding was not found and is not asserted.",
            "Box 414: check the original service field, master sergeant grade, formal OSS attachment orders and a signed civilian employment history.",
            (), [
            result("army","Army","Inducted soldier","military_assignment","high",B,"Induction in February 1942","documented_prewar",
                "Kobayashi’s service account records his U.S. Army induction at Fort MacArthur in February 1942.",
                "This is earlier military service, before OSS formation; the record does not identify a civilian employer or establish the exact posting immediately before attachment.",
                ("oh",),("yempuku",),start="1942-02",location=("San Pedro","California","United States")),
            result("school","MISLS","Army language-school trainee (Camp Savage)","military_assignment","medium",B,
                "February 1944 graduation, before later overseas OSS duty; initial recruitment date not fixed","documented_prewar",
                "Kobayashi reports graduating from the Army’s language school at Camp Savage in February 1944.",
                "Yempuku independently identifies him among the men at Camp Savage before the overseas deployment. Selection for the mission may have preceded graduation, so this is not labeled the immediate pre-recruitment post.",
                ("oh","yempuku"),end="1944-02",location=("Savage","Minnesota","United States")),
        ]),
        (254,45): ("Shinsei P Kochi", "not_started", 0, "high_confidence", "documented_prewar_employer_found",
            ["Paul Shinsei Kochi", "Paul S. Kochi"],
            "Densho’s detailed scholarly biography gives both uncommon names, Paul and Shinsei, and explicitly confirms his April 1944 OSS work. Their reversed order in the index is retained rather than silently corrected.",
            "Box 414: establish the exact recruitment date, whether later New York writing was paid, and whether another job intervened after the Cozad placement.",
            (), [
            result("omaha","Omaha Sheep Company","Worker placed in Cozad after release from Heart Mountain","employment","high",B,
                "Beginning May 1943; relocated to New York by October 1943","documented_prewar",
                "Densho documents Kochi’s release to work for Omaha Sheep Company in Cozad, Nebraska, in May 1943.",
                "This named work predates his documented April 1944 OSS duties. Relocation and publishing intervene, so the job is not marked immediate or necessarily the final civilian employer.",
                ("densho",),start="1943-05",field="named",location=("Cozad","Nebraska","United States")),
            result("hokubei","Hokubei Jiji","Contributing writer","professional_affiliation","high",B,
                "After moving to New York by October 1943 and before documented April 1944 OSS duties","documented_prewar",
                "Kochi published articles in Hokubei Jiji after moving to New York in 1943.",
                "The named paper is a venue for his writing, not evidence of paid newspaper employment.",
                ("densho",),location=("New York","New York","United States")),
            result(None,None,"Migrant farmworker","unknown","high",B,"Earlier work in California, before the wartime move","documented_prewar",
                "Kochi did migrant farmwork in Fresno and elsewhere in California’s Central Valley.",
                "The source does not identify a farm employer or dates, and the prewar occupation is separate from the later Cozad job.",
                ("densho",),location=(None,"California","United States")),
        ]),
        (255,27): ("Jean Kohn", "not_started", 0, "high_confidence", "completed", ["John Knox", "John J Knox"],
            "Strauss describes Jean Kohn’s Army grade, college before induction and OSS group; a wartime participant identifies John Knox as Jean Kohn. The original index shares the protected field and same T-5 grade across the two named entries. The Army data under the wartime name is consistent with the student account but is not needed to establish the college claim.",
            "Box 415: retrieve the signed name and induction papers and confirm the exact college and training dates. Link back to Box 413 without deleting either printed row.",
            ("alias","memoir","index","army-card"), [
            result(None,None,"College student in Syracuse","student","high",C,"At Army draft, before OSS; institution not named","documented_prewar",
                "Strauss records that Jean Kohn was a college student in Syracuse when he was drafted.",
                "The Army card and index support the identity and broad student category. The source names the city, not the college; Syracuse University is not inferred.",
                ("study",),("alias","army-card"),location=("Syracuse","New York","United States")),
        ]),
    }
    for (page,r),(name,before,n,identity,status,variants,match,action,context,records) in cases.items():
        pid,nm,rst,prior,box = db.execute("""
            SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.box_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.source_row_number=?
        """, (page,r)).fetchone()
        if (nm,rst,prior,box)!=(name,before,n,415 if page==255 else 413 if r<=26 else 414):
            raise ValueError(f"Recheck documentary baseline at {page}/{r}.")
        keys = set(context) | {"index" if page==254 else "index-next"}
        for j,d in enumerate(records,1):
            key = P+f"{page}-{r}-{j}"
            keys.update((*d["support"],*d["context"]))
            city,region,country = d["location"]
            pub = "published" if d["grade"]=="high" else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+d["org"] if d["org"] else None,
                organization_name_as_found=d["as_found"],employer_name_status=d["field"],role_title=d["role"],
                relationship_type=d["kind"],start_date=d["start"],end_date=d["end"],date_precision=d["precision"],
                city=city,state_or_region=region,country=country,immediate_pre_oss=d["immediate"],last_civilian_pre_service=d["last"],
                pre_oss_temporal_basis=d["basis"],identity_confidence=identity,claim_confidence=d["grade"],
                source_quality=d["quality"],publication_status=pub,research_notes=d["timing"]))
            kind = "immediate_pre_oss_affiliation" if d["immediate"] else "last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation"
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type=kind,claim_text=d["statement"],
                evidence_paraphrase=d["statement"],identity_match_assessment=match,match_notes=match,temporal_assessment=d["timing"],
                source_quality=d["quality"],claim_confidence=d["grade"],publication_status=pub,
                sources=[dict(source_key=P+k) for k in d["support"]]+[dict(source_key=P+k,support_type="context_only") for k in d["context"]]))
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=match,name_variants=variants,research_status=status,
            manual_review_required=True,archival_review_priority="high" if r==20 or page==255 else "medium",next_action=action,
            possible_duplicate_group=DUP if (page,r) in ((254,20),(255,27)) else None))
        trace = "; ".join(d["stable_url"] for d in docs if d["key"] in {P+k for k in keys})
        attempts.append(dict(key=P+f"attempt-{page}-{r}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=n+1,
            started_at=started,completed_at=completed,query_text=f"{name}: exact and variant names, named pre-OSS employment, Army and institutional history.",
            query_variant_type="institutional_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=match+" Reviewed: "+trace,rejection_reasons="An assumed final employer, unnamed school, or uncorroborated service chronology was not promoted.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
