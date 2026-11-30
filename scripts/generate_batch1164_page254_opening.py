"""Save documented immediate, civilian and earlier roles for Knollenberg and Knox."""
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

P = "b1164-p254-opening-"
OUT = ROOT / "research/evidence-page254-opening_batch-1164_2026-11-30.json"
REVIEWER = "Before OSS evidence review: Knollenberg’s government transition and Knox’s school and military roles"
AAS = "https://www.americanantiquarian.org/sites/default/files/proceedings/44517559.pdf#page=2"
YALE = "https://ead-pdfs.library.yale.edu/4101.pdf#page=5"
PAPERS = "https://ead-pdfs.library.yale.edu/3984.pdf#page=4"
RUTGERS = "https://dbcs.rutgers.edu/all-scholars/8850-knox-bernard-macgregor-walker"
SCS = "https://classicalstudies.org/summer-fall-2010-newsletter"
NPS = "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm"
KNIGHT = "https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004kni02/2004kni02.pdf#page=2"
FSJ = "https://afsa.org/sites/default/files/fsj-1942-12-december_0.pdf#page=8"
OBIT = "https://www.washingtonpost.com/archive/local/2001/09/13/longtime-ambassador-ridgway-knight-dies/52ab48c6-5426-45ac-b925-99671f7392b2/"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=254",locator="Printed p. 254, rows 3, 11 and 18",
             archival_identifier="RG 226, Entry A1-224, Box 413"),
        source(P+"aas",AAS,"Obituary: Bernhard Knollenberg",None,"Proceedings of the American Antiquarian Society",None,
               "Printed pp. 192–194, PDF images 1–3; law firm, Yale leave, Treasury and Lend-Lease chronology",B),
        source(P+"yale",YALE,"Guide to the Bernhard Knollenberg Collection",None,"Yale University Library",None,
               "PDF image 5, biographical note; Yale positions and dated government service",B),
        source(P+"papers",PAPERS,"Guide to the Bernhard Knollenberg Papers",None,"Beinecke Rare Book and Manuscript Library, Yale University",None,
               "PDF image 4, biographical note; law, Yale, Lend-Lease and next OSS appointment",B),
        source(P+"rutgers",RUTGERS,"Knox, Bernard, Macgregor Walker",None,"Database of Classical Scholars, Rutgers University",None,
               "Degrees and Professional Experience: named Edgewood School and 1939–42 teaching",B),
        source(P+"scs",SCS,"Summer–Fall 2010 Newsletter: Bernard MacGregor Walker Knox memorial",None,
               "American Philological Association / Society for Classical Studies","2010",
               "Memorial paragraphs on Cambridge, Edgewood, Army entry after the school year and later 1944 recruitment",B),
        source(P+"nps",NPS,"OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II",
               "National Park Service",None,"Jedburgh chapter and notes 138–139: Bernard Knox and Team Giles",B),
        dict(source(P+"knight",KNIGHT,"Interview with Ridgway B. Knight","Ridgway B. Knight, interviewed by Kirstin Hamblin",
                    "Association for Diplomatic Studies and Training / Library of Congress","1993-10-23",
                    "PDF images 1–3; Harvard, Bellows and Company, consular work and later military service",B),
             archival_identifier="mfdipbib000628"),
        source(P+"fsj",FSJ,"Foreign Service Journal, December 1942",None,"American Foreign Service Association","1942-12",
               "PDF images 8 and 10; non-career vice consuls and Knight’s Oran assignment",C),
        source(P+"knight-obit",OBIT,"Longtime Ambassador Ridgway Knight Dies",None,"The Washington Post","2001-09-13",
               "Biographical paragraphs; Bellows partnership and wartime Army rank",C),
    ]
    supplied={
        "yale":("918dedde-f9d1-5db1-8304-5c218a06b9b5","Yale University"),
        "lend":("701aa2f1-90c7-54a7-bdc4-dce24e146d82","Office of Lend-Lease Administration"),
        "treasury":("d2e4efe8-b2f7-557b-b653-d3f32d265c2c","United States Department of the Treasury"),
        "army":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "harvard":("45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        "law-school":("3d1888ab-d78e-5a6c-a6f9-b517448ae986","Harvard Law School"),
        "state":("4d2fbb5f-218d-5445-b7b3-4c2fd22f0286","United States Department of State"),
    }
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in supplied.items()]
    for k,n,kind,sector,city,region,country,note in (
        ("lord","Lord, Day & Lord","law firm","law","New York","New York","United States","Historical firm named by the American Antiquarian Society."),
        ("earlham","Earlham College","college","academia_and_research","Richmond","Indiana","United States","Degree affiliation, not work."),
        ("edgewood","Edgewood School","school","academia_and_research","Greenwich","Connecticut","United States","Preserve the historical Greenwich school, not a modern institution of the same name."),
        ("stjohn","St John’s College, Cambridge","college","academia_and_research","Cambridge",None,"United Kingdom","Historical constituent college of the University of Cambridge; evidence of study."),
        ("bellows","Bellows and Company","wine and spirits importer","business_and_industry","New York","New York","United States","As named by Knight; National Distillers bought the business and is not identified as his employer."),
        ("hbs","Harvard Business School","business school","academia_and_research","Boston","Massachusetts","United States","Student institution, not a civilian employer."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    affiliations,claims,updates,attempts=[],[],[],[]
    for i,pid,name in ((3,"57b5093e-a82e-5aca-bd18-00561a48ceae","Ridgeway Knight"),
                       (11,"80dcc75d-28d4-53e9-b0da-43c6c73ef515","Bernhard Knollenberg"),
                       (18,"542ba45a-8468-57fe-b63e-626ff231a9a4","Bernard M Knox")):
        row=db.execute("""
            SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.box_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=254 AND s.source_row_number=?
        """,(i,)).fetchone()
        if row!=(pid,name,"not_started",0,413):
            raise ValueError(f"Unexpected baseline record at {i}.")
        status="verified_employer_found"
        confidence="high_confidence"
        if i==3:
            confidence,status="probable","needs_identity_review"
            identity=("Ridgway Brewster Knight agrees in distinctive name and reported wartime Army major grade; the index spells "
                      "the given name Ridgeway. The interview and consular journal identify the diplomat but do not confirm a formal "
                      "OSS connection; the candidate remains probable.")
            action=("Box 413: confirm the variant spelling and first agency or liaison date. Establish whether the cited consular and "
                    "Army postings precede, overlap or are separate from the filing’s OSS relationship.")
            query="Ridgeway and Ridgway Knight; first-person oral history, period consular journal, private work chronology and rank"
            variants=None
            records=[
                result("bellows","Bellows and Company","Partner in wine and spirits importing","employment","medium",B,
                    "1930s; exact acquisition and sale dates not fixed","documented_prewar",
                    "The diplomat Ridgway B. Knight recalled co-owning the New York wine and spirits importer Bellows and Company in the 1930s.",
                    "His interview puts the business before his wartime public service. The 2001 obituary independently identifies the firm; linkage to the indexed spelling still needs confirmation.",
                    ("knight","knight-obit"),location=("New York","New York","United States"),field="named"),
                result("state","United States Department of State","Non-career vice consul","government_assignment","medium",C,
                    "Reported in the 1941–42 North African consular assignment","temporal_relation_uncertain",
                    "The December 1942 Foreign Service Journal lists Ridgway Brewster Knight among the non-career vice consuls in North Africa, including duty at Oran.",
                    "The original journal documents this government role but does not place it in sequence with a formal OSS appointment.",
                    ("fsj",),("knight","knight-obit")),
                result("hbs","Harvard Business School","Business student","student","medium",B,
                    "Graduated in 1931 according to his interview","documented_prewar",
                    "The interview identifies Harvard Business School and gives his graduation year as 1931.",
                    "Earlier study for this probable identity match; neither Harvard employment nor a degree title is inferred from the interview.",
                    ("knight",),("knight-obit",),end="1931"),
            ]
        elif i==11:
            identity=("Yale’s two finding aids and the American Antiquarian Society independently identify the uncommon indexed "
                      "name, named employers, acting dates and transition from Lend-Lease to an OSS divisional post.")
            action=("Box 413: verify the first OSS effective date and final Lend-Lease title after consolidation, and check the exact "
                    "dates of leave from Yale and part-time Treasury work.")
            query="Exact name; Yale Library, American Antiquarian Society and earlier law, university and government chronology"
            variants=None
            records=[
                result("lend","Lend-Lease Administration","Senior deputy administrator","government_assignment","high",B,
                    "1943–1944; exact last day and OSS effective date not located","explicit_immediate",
                    "Knollenberg served as senior deputy administrator for Lend-Lease immediately before his OSS divisional appointment.",
                    "Yale identifies a 1943–44 appointment followed by OSS. The AAS account says he left that work after its consolidation with the Foreign Economic Administration and then joined OSS.",
                    ("yale","papers","aas"),start="1943",end="1944",immediate=True),
                result("yale","Yale University","University librarian","employment","high",B,
                    "Appointed June 1938; subsequently on leave for wartime service","documented_prewar",
                    "Knollenberg left his law firm to become Yale University librarian in June 1938.",
                    "His last documented active civilian employment before entering full-time wartime government service was Yale; the finding aids differ in how they summarize the formal end of the librarianship.",
                    ("yale","aas"),("papers",),start="1938-06",last=True,field="named",location=("New Haven","Connecticut","United States")),
                result("yale","Yale University","Lecturer on the law of taxation","employment","high",B,
                    "Academic year 1941–1942","documented_prewar","Yale describes a separate 1941–42 lectureship in taxation law.",
                    "This post overlapped the librarianship and preceded his OSS appointment; no additional final employer is asserted.",
                    ("yale",),("aas",),start="1941",end="1942",location=("New Haven","Connecticut","United States")),
                result("treasury","Secretary of the Treasury","Part-time special assistant on tax legislation","government_assignment","medium",B,
                    "Part-time in the early war, before full-time Lend-Lease duties; exact dates unverified","documented_prewar",
                    "The AAS obituary records Knollenberg’s part-time Treasury advisory work on tax legislation.",
                    "The account places this before full-time Lend-Lease and describes it as part-time; no separate civilian employer or exact dates are established.",
                    ("aas",),("yale",)),
                result("lord","Lord, Day & Lord","Lawyer and firm member","employment","high",B,
                    "1929–June 1938","documented_prewar","The AAS obituary identifies Knollenberg as a member of Lord, Day & Lord from 1929 until he left for Yale in 1938.",
                    "Yale confirms the end of his earlier law practice and the start of the library career. No modern successor firm is inferred.",
                    ("aas",),("papers",),start="1929",end="1938-06",location=("New York","New York","United States")),
                result("earlham","Earlham College","Undergraduate","student","high",B,"Degree in 1912","documented_prewar",
                    "Yale and AAS identify Knollenberg’s Earlham degree in 1912.","Education, not employment.",("papers","aas"),end="1912"),
                result("harvard","Harvard University","Graduate student","student","high",B,"Master’s degree in 1914","documented_prewar",
                    "Yale and AAS identify Knollenberg’s Harvard master’s degree in 1914.","Education, not employment.",("papers","aas"),end="1914"),
                result("law-school","Harvard Law School","Law student","student","high",B,"Law degree in 1916","documented_prewar",
                    "Knollenberg received a Harvard law degree in 1916.","This degree is separate from later law practice.",("papers","aas"),end="1916"),
            ]
        else:
            identity=("Rutgers and the Society for Classical Studies identify the same full name Bernard MacGregor Walker Knox, "
                      "the Edgewood employment, and the wartime chronology; NPS independently links him to OSS Team Giles.")
            action=("Box 413: obtain the first OSS assignment orders and exact Army posting; check the Edgewood register for the signed employment dates.")
            query="Bernard M. and Bernard MacGregor Walker Knox; institutional career records, school and National Park Service OSS history"
            variants=["Bernard MacGregor Walker Knox"]
            records=[
                result("army","United States Army","Ground defense officer at a bomber base","military_assignment","high",B,
                    "Before March 1944 recruitment; original Army and OSS order dates unknown","strongly_date_bounded",
                    "Knox was serving as an Army ground-defense officer in England when he put his name forward for the 1944 posting that led to OSS service.",
                    "The professional memorial describes the Army-to-OSS path; NPS independently records the subsequent OSS assignment. No effective-day precision or extra intervening posting is inferred.",
                    ("scs",),("nps",),location=(None,"East Anglia","United Kingdom"),immediate=True),
                result("edgewood","Edgewood School","Latin teacher","employment","high",B,"1939–1942","documented_prewar",
                    "Knox taught Latin at Edgewood School in Greenwich from 1939 to 1942, before entering the U.S. Army.",
                    "Rutgers gives the employer and dates. The professional memorial says he entered the Army after the school year, before his later OSS assignment.",
                    ("rutgers","scs"),start="1939",end="1942",last=True,field="named",location=("Greenwich","Connecticut","United States")),
                result("stjohn","St. John’s College, Cambridge","Classics student","student","high",B,"1933–1936","documented_prewar",
                    "Knox studied at St John’s College and received his Cambridge degree in 1936.",
                    "The institutional references agree on timing; there is no claim of work by Knox for the college.",
                    ("scs","rutgers"),start="1933",end="1936",location=("Cambridge",None,"United Kingdom")),
            ]
        keys={"index"}
        for j,d in enumerate(records,1):
            key=P+f"{i}-{j}"
            keys.update((*d["support"],*d["context"]))
            city,region,country=d["location"]
            pub="published" if d["grade"]=="high" else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+d["org"],
                organization_name_as_found=d["as_found"],employer_name_status=d["field"],role_title=d["role"],
                relationship_type=d["kind"],start_date=d["start"],end_date=d["end"],date_precision=d["precision"],
                city=city,state_or_region=region,country=country,immediate_pre_oss=d["immediate"],last_civilian_pre_service=d["last"],
                pre_oss_temporal_basis=d["basis"],identity_confidence=confidence,
                claim_confidence=d["grade"],source_quality=d["quality"],publication_status=pub,research_notes=d["timing"]))
            kind="immediate_pre_oss_affiliation" if d["immediate"] else "last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation"
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type=kind,claim_text=d["statement"],
                evidence_paraphrase=d["statement"],identity_match_assessment=identity,match_notes=identity,temporal_assessment=d["timing"],
                source_quality=d["quality"],claim_confidence=d["grade"],publication_status=pub,
                sources=[dict(source_key=P+k) for k in d["support"]]+[dict(source_key=P+k,support_type="context_only") for k in d["context"]]))
        updates.append(dict(person_id=pid,identity_status=confidence,identity_evidence=identity,name_variants=variants,
            research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{i}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"{name}: {query}.",query_variant_type="institutional_and_temporal_review",
            outcome="source_reviewed",sources_reviewed=len(keys),research_notes=identity,
            rejection_reasons="Education is not counted as employment; exact dates not established by the sources remain open.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
