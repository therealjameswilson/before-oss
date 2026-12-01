"""Reconcile page 278 first reviews without joining separately printed dossiers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1188-p278-close-"
OUT = ROOT / "research/evidence-page278-closeout_batch-1188_2026-12-01.json"
I, R = "needs_identity_review","requires_archival_review"

# Printed name, literal-name counts, disposition, research focus, finding, next document.
OUTCOMES = {
    1: ("John M Lindbeck",(2,0),I,"John M. Lindbeck / John M. H. Lindbeck; naval service and education",
        "A University of Zurich chronology names John M. H. Lindbeck, including prewar college and wartime naval service. A contemporary Willamette alumni note corroborates the service context for a John Lindbeck. Neither provides a signed link to the OSS index or establishes that its generic lieutenant notation is a naval grade.",
        "Obtain the signed full middle names, commissioning and first OSS record before attaching a wartime appointment or definite last civilian job."),
    2: ("Ruth S Lindberg",(0,0),R,"Ruth S. Lindberg / Ruth Lindberg; wartime civilian grade and earlier work",
        "No literal Army name appeared. Civilian, regional and alternate spelling results do not establish the complete S., wartime hiring office or dated prior work.",
        "Check signed full S., hiring locality and a dated previous work statement."),
    3: ("Sigfrid R Lindblad",(0,0),I,"Sigfrid R. Lindblad / Sigfrid Lindblad; wartime service, exact field and Scandinavian variants",
        "No exact or literal Army result. Scandinavian lookups include different years and incomplete names without an independent link to the indexed PVT or a dated job.",
        "Verify full R., written unit and first dated civilian job before choosing a namesake."),
    4: ("William C Lindblad",(1,0),I,"William C. Lindblad; ungraded Box 453 filing, separate Box 454 name",
        "The one literal Army name does not corroborate C. This ungraded original and the technician filing in Box 454 are individually preserved. The match does not prove a shared identity or previous workplace.",
        "Compare full C., dates and signatures in both boxes before linking service or earlier work."),
    5: ("William C Lindblad",(1,0),I,"William C. Lindblad; Box 454 Army technician filing and exact comparison",
        "The exact field returned no result and the one literal Army name lacks a matching C. The other Box 453 original neither supplies a first appointment nor corroborates earlier work.",
        "Read the signed protected field, complete C., first unit and work record independently of Box 453."),
    7: ("Helen T Linde",(0,0),R,"Helen T. Linde / Helen Linde; civilian employment and period sources",
        "No literal Army match. A later Helen Linde listing and other, differently initialized Linde biographies do not supply work for the original CAF-5 filing.",
        "Verify full T. and the first dated appointment, and do not apply Allen Linde’s record to this profile."),
    9: ("Katherine K Lindenburger",(0,0),I,"Katherine K. Lindenburger / Catherine Lindenburger / Lindenberger; civilian records",
        "No literal Army name. Surname and given-name variants do not prove this K., earlier work or the first CAF appointment.",
        "Read signed spelling and complete K., and verify the locality and prior work separately."),
    10: ("Camille Linder",(0,0),I,"Camille Linder; French-language wartime service and civil work",
         "No literal Army match. French surname and wartime archival leads do not independently identify the complete name and the printed S/LT filing’s earlier employer or first dated duty.",
         "Read the signed service and nationality context and first posting; compare independent French orders before attaching a career."),
    11: ("Joseph A Linder",(3,1),I,"Joseph A. Linder / Joe Linder; wartime identity and early work",
         "One of three literal Army names agrees on A.; without an independent unit or locality there is no defensible link to any candidate employer.",
         "Verify full A., initial unit or civilian hiring office and a separately dated work source."),
    12: ("Marjorie P Linder",(0,0),R,"Marjorie P. Linder / Marjorie Linder; civilian wartime records and earlier employment",
         "No literal Army result. Same-surname period or later records have not shown a dated work history for the original P. and CAF-4 appointment.",
         "Check signed full P., original hiring office and dated work declaration."),
    16: ("Axel E Lindgren",(4,0),I,"Axel E. Lindgren; earlier employer and US/Scandinavian wartime sources",
         "None of four literal Army names agrees on E. Uninitialized Scandinavian records cannot establish this complete name, a wartime link or earlier work.",
         "Read signed full E., place of first appointment and a separate dated civilian or military record."),
    17: ("Erik A Lindgren",(0,0),I,"Erik A. Lindgren / Eric A. Lindgren; earlier civilian grade and Nordic variants",
         "No literal Army name matched. Nordic namesakes and a possible given-name spelling variant do not date a workplace for this CAF-12 identity.",
         "Compare full A., signed spellings and initial locality with contemporary working records."),
    18: ("Irja E Lindgren",(0,0),R,"Irja E. Lindgren / Irja Lindgren; Finnish and US records, earlier civilian work",
         "No literal Army match. A Finnish surname lead does not corroborate complete E., the CAF-7 appointment or an earlier employer. The other Lindgren filings are independent profiles.",
         "Check signed full E., language or location evidence where relevant, and a dated earlier appointment."),
    20: ("Edmund F Lindner",(0,0),I,"Edmund F. Lindner / Edmund Lindner; civilian work and wartime archives",
         "No literal Army match. The similar surname and professional leads do not document full F., first wartime duty or a previous job.",
         "Verify full F., surname and wartime locality before matching dated previous work."),
    21: ("Betty J Lindsay",(0,0),R,"Betty J. Lindsay / Betty Lindsay; CAF-4 record and previous civilian work",
         "No literal Army match. Other Lindsay entries and later same-name results offer no independent dated job for the indexed J.",
         "Read the signed complete middle name and hiring locality; seek the earlier employer without linking other Lindsay histories."),
    22: ("Frank Lindsay",(9,0),R,"Frank Lindsay / Franklin Lindsay; major, memoir author and separate lieutenant-colonel original",
         "The National Park Service names Major Frank Lindsay and cites the Franklin Lindsay memoir. A separately authored Slovenian historical study uses Major Franklin Lindsay in the same wartime context. The shared protected field warrants a duplicate lead, but these sources supply neither signed grade succession for both originals nor a verified pre-OSS employer.",
         "Compare the signed Major and Lt. Col. filings and complete grade chronology; consult early employment or appointment records before merging."),
    24: ("Sally Lindsay",(0,0),R,"Sally Lindsay; SP 8 original and earlier civil work",
         "No literal Army name. Recent writers and professionals with the same name do not fit the wartime chronology, and no verified record identifies earlier work for the indexed person.",
         "Check signed given name and initial locality and recover the original grade context and work history."),
    26: ("Fanshawe Lindsley",(0,0),I,"Fanshawe Lindsley; advertisements, 1930s publishing and World's Fair archives",
         "The Kansas library dates a publication by Fanshawe Lindsley Company to 1936, and the NYPL inventory separately names a personal folder and a company folder. Neither establishes the individual's ownership, job, company payroll or a World's Fair appointment. Later correspondence about advertising cannot establish an earlier employer.",
         "Read the 1939 contractual or letterhead records, signed duties and OSS appointment to resolve the company relationship."),
    29: ("Seigfried E Lindstrom",(0,0),I,"Seigfried E. Lindstrom / Siegfried E. Lindstrom; wartime spelling and earlier employer",
         "The visual original prints Seigfried. The literal Army search is negative and the differently spelled career leads do not independently match the complete E. or the dated earlier work.",
         "Recover signed first-name spelling, full E., locality and earliest duty; treat alternate spelling as search only."),
    30: ("Robert M Lindvall",(0,0),"occupation_only_found","Robert Marcus Lindvall; geology studies, US Army artillery and OSS assignment",
         "The Geological Society memorial expands the printed name and documents the subject’s 1941 education, initial Army artillery and later detail to the OSS. The distinctive initialized name, Army context and explicit OSS history corroborate the indexed technician. The Army file's exact nonhit is not proof of no service.",
         "Request the Army detail order and the signed earlier work declaration. Do not date his Geological Survey career or his 1948 graduate degree backward."),
    32: ("Vee T Ling",(0,0),I,"Vee T. Ling / Vee Ling; wartime work, possible romanizations and civilian sources",
         "No literal Army result. Searches with different surname or given-name forms do not attest to the original T., first civilian assignment or earlier work.",
         "Confirm signed complete name, any documented original-script form, appointment and earlier job."),
    35: ("John A Link",(50,2),I,"John A. Link; civilian index, earlier employer and namesake service leads",
         "Two of fifty literal Army names agree on A.; broad same-name WWII results do not independently confirm this CIV original or an earlier employer.",
         "Verify full A., signed civilian appointment and locale before selecting a dated employment record."),
    38: ("Wilma D Linkins",(0,0),R,"Wilma D. Linkins; CAF-4 wartime civil records and earlier employment",
         "No literal Army result. Local and archival surname leads do not independently tie the original full D. and employment dates to a workplace.",
         "Read the signed full D., first appointment and prior-work statement."),
    39: ("Ruby M Linkletter",(1,1),I,"Ruby M. Linkletter; civilian grade, archival and earlier work",
         "The one Army name agrees on M., but it is not an exact field match or a separate confirmation of the indexed CAF-5 identity and an earlier employer.",
         "Confirm signed full M., locality and original civilian office with an independent early work record."),
    41: ("Bettina Linn",(0,0),I,"Bettina Linn; documentary authorship, 1936 copyright and exact earlier work",
         "The copyright register and the institutional literary award list document an author Bettina Linn. The uncommon exact name supports a candidate, but no appointment establishes the link to the indexed P-4 person. The close Linne spelling in another row is not treated as an alias.",
         "Compare the signed civilian appointment to authorship documents. Find a separate record of actual employment rather than treating a publisher as employer."),
    42: ("Betty J Linne",(0,0),I,"Betty J. Linne; exact civilian filing, variants and separate Bettina Linn",
         "No literal Army result. The Linne spelling, given name and middle initial differ from the nearby Bettina Linn entry. Authorship and other work cannot be transferred between them.",
         "Verify signed full J., the terminal e in the surname and a separately dated workplace."),
}


def validate(db,comparison,census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,278):
        raise ValueError("Recheck the pinned page 278 comparison and name census.")
    pending = {row for row, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=278 AND p.research_status='not_started'
    """)}
    if pending != OUTCOMES.keys():
        raise ValueError("Recheck the page 278 first-review population.")
    for row,(_,counts,*_) in OUTCOMES.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck same-name counts at 278/{row}.")
    exact,short = "exact_eight_digit","seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"] == 278 and (r["row"] in pending or r["row"] == 23)} != {
            (3,exact,False,0),(5,exact,False,0),(30,exact,False,0),(22,short,True,0),(23,short,True,0)
    }:
        raise ValueError("Recheck the short shared field and exact nonhits.")
    for group,wanted in (
        ("p278-william-c-lindblad-b620",[(4,453),(5,454)]),
        ("p278-pertti-j-c-lindfors-b620",[(14,454),(15,454)]),
        ("p278-frank-franklin-a-lindsay-b620",[(22,454),(23,454)]),
    ):
        pair = db.execute("""
            SELECT s.source_row_number,s.box_number,p.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.source_page=278 AND p.possible_duplicate_group=? ORDER BY 1
        """,(group,)).fetchall()
        if [r[:2] for r in pair] != wanted or len({r[2] for r in pair}) != 2:
            raise ValueError(f"Recheck preserved page 278 originals {group}.")


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census)
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=278",
             archival_identifier="RG 226, Entry A1-224, Boxes 453–455",locator="Printed p. 278; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal-name census, selected exact and padded nonhits; absence does not preclude military or civilian service"),
        source(P+"zurich","https://www.e-aoi.uzh.ch/apps/china-west/entities/9360","Lindbeck, John M. H.",None,
               "University of Zurich, China and the West database",None,
               "Entries 2–4: 1940 B.A. and approximate dates for U.S. Navy service",B),
        source(P+"willamette","https://digitalcollections.willamette.edu/server/api/core/bitstreams/7ed32e6b-919a-4dbf-b0c9-2f1099c5ff4e/content#page=3",
               "The Alumnus: notes on wartime alumni",None,"Willamette University",None,
               "Printed p. 3: naval rank and later dated context for John Lindbeck; no OSS appointment or prewar employment",C),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters",None,"National Park Service",None,
               "Yugoslavia section and companion note: Major Frank Lindsay; refers to Franklin Lindsay’s memoir",A),
        source(P+"slovenia","https://www.sistory.si/media/legacy/publikacije/20001-21000/20499/Prispevki_za_novejso_zgodovino_2010-1.pdf#page=119",
               "Prispevki za novejšo zgodovino, vol. 50, no. 1",None,"Institute of Contemporary History, Slovenia","2010",
               "PDF image 119, article’s introductory paragraph: Major Franklin Lindsay in the same US mission context",C),
        source(P+"awm","https://www.awm.gov.au/collection/LIB41966",
               "Beacons in the Night: With the OSS and Tito's Partisans in Wartime Yugoslavia","Franklin Lindsay",
               "Australian War Memorial, catalogue of Stanford University Press edition","1993",
               "Author information and work title; no earlier civilian occupation established",B),
        source(P+"ku","https://archives.lib.ku.edu/repositories/3/archival_objects/526795",
               "The National Golf Review. New York: Fanshawe Lindsley Company, 1936",None,
               "Kenneth Spencer Research Library, University of Kansas","1936",
               "Gilbert D688; the business is named as publisher, not its workers",B),
        dict(source(P+"nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/nywf39fa.pdf#page=23",
                    "Guide to the New York World's Fair 1939 and 1940 Incorporated records",None,
                    "New York Public Library",None,"PDF images 23 and 480; separate headings for the company and the person",B),
             archival_identifier="NYPL, Box 24, Folder 5; Box 1420, Folder 7"),
        source(P+"jackson","https://www.eisenhowerlibrary.gov/sites/default/files/research/finding-aids/pdf/jackson-cd-papers.pdf#page=53",
               "C. D. Jackson Papers, 1931–1967",None,"Dwight D. Eisenhower Presidential Library",None,
               "PDF image 53; Lindsley advertising correspondence, not evidence of a 1930s job",B),
        source(P+"lindvall","https://rock.geosociety.org/net/documents/gsa/memorials/v18/Lindvall-RM.pdf",
               "Memorial to Robert M. Lindvall","Edwin B. Eckel","Geological Society of America",None,
               "PDF image 1: 1941 Augustana B.A., initial Army artillery and subsequent OSS detail",B),
        source(P+"copy","https://redlectern.com/read/u-s-copyright-renewals-1963-january-june",
               "U.S. Copyright Renewals, January–June 1963","United States Copyright Office",
               "U.S. Copyright Office (public transcription)","1963",
               "Entry under Linn, Bettina: original copyright for Flea Circus dated March 9, 1936",A),
        source(P+"athenaeum","https://philaathenaeum.org/literary-award-books/",
               "Literary Award – Books",None,"The Athenæum of Philadelphia",None,
               "Entry by Bettina Linn; later authorship corroboration only",B),
    ]
    known = {
        "army-org":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "navy":("3960fa8e-a551-56cf-8305-b2b9e4961b9d","United States Navy"),
    }
    orgs = [dict(supplied_organization(db,k,*item),key=P+k) for k,item in known.items()]
    orgs.extend([
        dict(key=P+"gustavus",canonical_name="Gustavus Adolphus College",historical_name="Gustavus Adolphus College",
             organization_type="college",sector="academia_and_research",city="St. Peter",state_or_region="Minnesota",
             country="United States",normalization_notes="An undergraduate degree is not employment."),
        dict(key=P+"augustana",canonical_name="Augustana College (Rock Island)",historical_name="Augustana College",
             organization_type="college",sector="academia_and_research",city="Rock Island",state_or_region="Illinois",
             country="United States",normalization_notes="Rock Island college, kept distinct from same-name institutions."),
    ])
    refs = {1:("zurich","willamette"),22:("nps","slovenia","awm"),26:("ku","nypl","jackson"),
            30:("lindvall",),41:("copy","athenaeum")}
    precedents = {
        1: [
            result("gustavus","Gustavus Adolphus College","Undergraduate student","student","medium",B,
                   "B.A. dated 1940; actual continuous enrollment not independently verified","documented_prewar",
                   "The University of Zurich chronology lists John M. H. Lindbeck’s undergraduate degree at Gustavus Adolphus College in 1940.",
                   "This is earlier student status for the plausible identity, not college employment or an independently verified OSS link.",
                   ("zurich",),("willamette",),end="1940",location=("St. Peter","Minnesota","United States")),
            result("navy","American Navy","Naval lieutenant (possible identity)","military_assignment","medium",B,
                   "Approximately 1941–1944; first OSS contact unknown","temporal_relation_uncertain",
                   "The Zurich chronology identifies John M. H. Lindbeck as a U.S. Navy lieutenant during World War II.",
                   "The Willamette record mentions a naval officer with the same given and family names. Neither source dates an OSS transfer or identifies a confirmed immediate assignment.",
                   ("zurich",),("willamette",)),
        ],
        30: [
            result("augustana","Augustana College","Geology undergraduate","student","high",B,
                   "B.A. in 1941; start date unstated","documented_prewar",
                   "The Geological Society memorial traces Lindvall’s geology education to Augustana College and his B.A. in 1941.",
                   "The degree is not employment. The 1948 Iowa degree and later Geological Survey career are distinct.",
                   ("lindvall",),end="1941",location=("Rock Island","Illinois","United States")),
            result("army-org","Army","Artillery soldier","military_assignment","high",B,
                   "Army artillery followed soon by OSS detail; order dates unspecified","explicit_immediate",
                   "Edwin Eckel’s memorial places Lindvall in Army artillery before he was detailed to OSS.",
                   "The memorial describes the sequence without naming a battery, regiment, exact effective date, or civilian employer.",
                   ("lindvall",),immediate=True),
        ],
        41: [
            result(None,None,"Novelist","unknown","medium",A,
                   "Copyright for Flea Circus dated March 9, 1936","documented_prewar",
                   "The copyright register credits Bettina Linn with Flea Circus, originally copyrighted in March 1936.",
                   "The entry supports authorship, not salaries, self-employment, an employing publisher, or a verified wartime appointment.",
                   ("copy",),("athenaeum",)),
        ],
    }
    cases = {}
    for row,(name,_,status,query,reason,action) in OUTCOMES.items():
        box = 453 if row in {1,2,4} else 454 if row <= 32 else 455
        identity = ("high_confidence" if row==30 else "probable" if row in {1,22,26,41} else
                    "unresolved" if status==R else "ambiguous")
        cases[row] = (name,box,"not_started",0,identity,{30:"occupation_only_found"}.get(row,status),
                      {1:["John M. H. Lindbeck"],30:["Robert Marcus Lindvall"]}.get(row),
                      reason,f"Box {box}: {action}",("army",)+refs.get(row,()),precedents.get(row,[]))
    cases[23] = ("Franklin A Lindsay",454,"requires_archival_review",1,"probable",R,None,
        "A separately authored study calls the major Franklin Lindsay and NPS calls him Frank Lindsay. The two original short protected values refer to the same Box 454 location, but both printed grades remain attached to their original names. Neither source is a signed progression document or establishes a prior occupation.",
        "Box 454: check signed orders for the complete name, early civilian work and grade sequence before linking this LT COL filing to the Major’s history.",
        ("army","nps","slovenia","awm"),[])
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,
                 reviewer="Before OSS: individual page 278 review, institutional sources and rank chronology",page=278)
    for d in b["sources"]:
        d["access_date"] = "2026-12-01"
    urls = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        if row == 23:
            a.update(query_text="Printed p. 278/23: Franklin A. Lindsay, Major Frank and same protected field; separate grade chronology.",
                     query_variant_type="archival_research_and_disambiguation")
            a["research_notes"] += " Reviewed context: "+ "; ".join(urls[k] for k in refs[22]) + "."
        else:
            _,_,_,query,reason,_ = OUTCOMES[row]
            a.update(query_text=f"Printed p. 278/{row}: {query}; original index and applicable bounded Army check.",
                     query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
            if row in refs:
                a["research_notes"] += " Reviewed context: " + "; ".join(urls[k] for k in refs[row]) + "."
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        p.add_argument("--"+option,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
