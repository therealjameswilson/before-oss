"""Save the remaining 24 review outcomes and Isaku Kida's earlier work and study."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1158-p248-closing-"
OUT = ROOT / "research/evidence-page248-closing_batch-1158_2026-11-30.json"
I,R = "needs_identity_review","requires_archival_review"
NYU = "https://findingaids.library.nyu.edu/tamwag/tam_165/"
KIDA_MUSEUM = "https://www.historyofjapaneseinny.org/unforgotten-stories/"
KIDA_FEDERAL_SCAN = "https://www.historyofjapaneseinny.org/wp-content/uploads/2024/05/OFFICE-OF-STRATEGIC-SERVICES-1.pdf"
MUSTER = ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/"
          "27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
          "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k")
NDL = "https://www.ndl.go.jp/en/jikihitsu/references"
DIRECTORY_POINTER = "https://www.sandiego.gov/sites/default/files/1940_city_directory_part_3.pdf#page=52"
YEARBOOK_POINTER = "https://digital.lib.ecu.edu/encore/ncgre000/00000016/00015347/00015347.pdf#page=50"

# Printed name; Army agreeing-initial and total counts; disposition; actual
# discovery paths; reason for holding work/identity; next document to obtain.
CASES = {
    2: ("Cecil R Ketchum",0,1,I,"Cecil R. Ketchum / Cecil Ketchum; early city directory and historical work",
        "The one same given/surname Army record differs on R. Period directory discovery did not verify an entry in context; later or differently initialized names cannot establish identity.",
        "Find the full R. and prewar locality in Box 402, then check the local city directory or original employment statement."),
    3: ("Matthew Keufler",0,0,R,"Matthew Keufler / Keuffler, WWII and historical employment",
        "The source spells Keufler and puts the row in Box 423 even though nearby rows are in Box 402. No exact Army name hit or dated corroborating occupation.",
        "Use the printed Box 423, not the surrounding box. Check the filing signature and work locality before adopting a spelling variant."),
    5: ("Cornelia Keuzenkamp",0,0,I,"Cornelia Keuzenkamp / Keuzekamp; Dutch national, local and period record discovery",
        "Dutch catalog discovery surfaced different given-name combinations, with no bridging wartime identifier. No literal Army name result and no attributable dated job.",
        "Use the original signed name and locality from Box 402 to choose an official Dutch or U.S. employment record; do not equate spelling variants."),
    7: ("Kathleen M Keville",0,0,R,"Kathleen M. Keville / Kathleen Keville; historical archive and school yearbook discovery",
        "No exact Army given/surname match. The yearbook pointer was not inspectable, and a same-name educational entry would not establish a payroll job.",
        "Find the original full M. and work or hiring office in Box 402 before attaching a school, civilian employer or alternate spelling."),
    8: ("Edmarie A Key",0,0,R,"Edmarie A. Key / Edmarie Key; wartime official sources, directory and period occupation discovery",
        "The unusual given name is preserved; no exact Army given/surname result or independently dated previous role under the printed spelling.",
        "Read the original given name, full A. and hiring office in Box 402 before searching any more common spelling."),
    10: ("Henry M Keyes",1,8,I,"Henry M. Keyes / Henry Keyes; wartime Army, Veterans and New York mobilization-roll discovery",
        "One of eight Army entries uses M.; the other seven differ. The public mobilization roll and same-name memorial discovery do not establish the unnumbered filing's identity or a prior job.",
        "Find a signed full middle name, birth or service year and first unit in Box 402 before selecting a Henry Keyes record."),
    11: ("Julia L Keys",0,0,I,"Julia L. Keys / Julia Keys; period work directory, institutional and wartime sources",
        "No exact Army entry. Some same-surname institutional and vital-record leads differ in middle name, era or relation and cannot supply this person's occupation.",
        "Compare the full L. and prior employer or locality in Box 402 with an actual dated directory or institution entry."),
    16: ("Ali K Khan",0,0,I,"Ali K. Khan and Ali Khan; British India, United States and wartime archive and study discovery",
        "No given/surname Army result. Broad search returns nonunique Khan careers, and the index does not expand the K. or identify nationality, service or occupation.",
        "Find the complete signed name, jurisdiction and first service office in Box 402; compare another independent identifier before linking any career."),
    19: ("Ng T Kiat",0,0,R,"Ng T. Kiat, Ng T Kiat; Singapore institutional and national archival discovery",
        "No literal Army name result or dated employer under the printed form. The segmented spelling and initial do not establish an expanded name or name order beyond what is printed.",
        "Check Box 403 for the original signature, full name in relevant scripts if present, locality and prior organization."),
    20: ("Howard P Kibble",1,3,I,"Howard P. Kibble / Howard Kibble; wartime Army roster, employer and historical press",
        "One of three Army names agrees with P., one is uninitialized and one differs. A wartime roster or news hit cannot distinguish the unnumbered filing without a second marker.",
        "Read the original full P., prior assignment or civilian locality in Box 403 before choosing a candidate."),
    21: ("Godfrey L Kibler",0,0,R,"Godfrey L. Kibler / Godfrey Kibler; historical employer and period newspaper discovery",
        "No Army given/surname result. Newspaper and directory discovery did not give a corroborated Godfrey L. in a dated work role.",
        "Get the signature, full L. and employer location from Box 403 before applying a directory or trade lead."),
    22: ("Mary R Kiblerm",0,0,I,"Mary R. Kiblerm / Mary Kiblerm; Kibler as a search-only variant; wartime directory and press",
        "The original printed image ends in m. No literal Army candidate; searching without the final letter returned uncorroborated names, not evidence of a typo or employer.",
        "Compare the Box 403 signature, cover and full middle name before correcting or attributing a career."),
    24: ("Isaku Kida",0,0,R,"Isaku Kida / Nobuyuki Kawase / 木田伊作; NYU papers, museum and targeted personnel-scan employment review",
        "The museum explicitly identifies the distinctive Isaku Kida as a wartime OSS instructor. NYU supplies the earlier name and study and teaching chronology. The digitized federal documents screened for work evidence did not settle the immediate civilian job.",
        "Consult Box 403 and the relevant papers under both names for a dated employer after his 1932 move to New York; do not attach his postwar newspaper as pre-OSS."),
    26: ("Marguerite L Kidd",0,0,R,"Marguerite L. Kidd / Marguerite Kidd; wartime archive, directory and employment",
        "No literal Army hit and no dated independent work record. Uninitialized, differently initialized and postwar same-surname results do not link this filing.",
        "Find the original L., work location and first OSS office in Box 403; keep the other Kidd files separate."),
    28: ("Robert M Kidder",1,11,I,"Robert M. Kidder / Robert Kidder; Army, wartime periodical and work discovery",
        "One Army given/surname entry uses M.; ten use a different initial. The unnumbered filing lacks the unit or locality needed to link the candidate.",
        "Get the full M. and a dated unit or civilian employer from Box 403 before choosing the Army or a newspaper record."),
    31: ("Daniel Kiddon",0,0,R,"Daniel Kiddon and Kiddon; official records, wartime newspaper and work",
        "No literal Army hit. Surname-only genealogy and later local press do not identify a wartime Daniel Kiddon or his workplace.",
        "Read the full name and earlier occupational declaration in Box 403; confirm the historical locality before returning to directories."),
    33: ("Matsuko Kido",0,0,I,"Matsuko Kido / Kido Matsuko; period Japanese-language and Japanese American discovery",
        "The six-character field was not treated as an ordinary Army identifier. No verbatim Army name result. The unlinked Matsuko namesakes cannot establish nationality, relationship to the other Kido filings or employment.",
        "Check field type and signed name in relevant scripts, and look for a dated prior affiliation in Box 403."),
    34: ("Toshiniro Kido",0,0,I,"Toshiniro Kido / Toshihiro Kido as a search-only alternative; Army language school and period sources",
        "The original page gives Toshiniro; there is no literal Army entry. Similar names in language school discovery do not authorize a spelling correction or link to another Kido.",
        "Transcribe the Box 403 signed name and unit; require separate confirmation before adopting a name variant or work claim."),
    36: ("Helen N Kiecolt",0,0,R,"Helen N. Kiecolt / Helen Kiecolt; historical newspaper and wartime occupation",
        "No literal Army name hit, and present and historical surname discovery does not establish a dated job for this initialized filing.",
        "Use the original full N., locality and pre-service work statement in Box 403 to resolve identity and chronology."),
    37: ("Marguerite M Kiel",0,0,R,"Marguerite M. Kiel / Marguerite Kiel; period civilian and institutional work discovery",
        "No literal Army name match. Period surname hits and similar French or German names do not establish identity or an earlier employer.",
        "Read the full M., locality and signed previous-affiliation entry in Box 403 before choosing a directory or organization."),
    39: ("Jena Kientzler",0,0,R,"Jena Kientzler / Jeanne Kientzler as a search hypothesis; French archival and historical work discovery",
        "The index gives Jena and the short French note. No exact Army name hit. Same-surname French wartime records do not prove a variant, unit or dated employment for this person.",
        "Check the original signed spelling, sergeant source and prior national assignment or civilian job in Box 403."),
    41: ("Barbara G Kiernan",0,0,R,"Barbara G. Kiernan / Barbara Kiernan; wartime newspaper, official and work discovery",
        "No literal Army name result and no pre-OSS work record. Later or uninitialized same-name results are insufficient to identify the original filing.",
        "Ask for the full G., locality and earlier work or hiring statement in Box 403 before checking period newspapers."),
    43: ("Peter Kievenaar",0,0,I,"Peter Kievenaar / Pieter or Petrus as search-only possibilities; Dutch institutional and wartime records",
        "No literal Army result. Dutch registration pointers use differently formed names and give no independent connection to this filing or a dated earlier job.",
        "Compare the signed given name, prior locality, branch or employer in Box 403 before selecting a Dutch record."),
    45: ("Harry Kikuchi",0,0,I,"Harry Kikuchi / Kikuchi, Harry; Japanese American historical military and archival discovery",
        "No literal Army given/surname match. Same-surname wartime records and different forenames do not substantiate a known alias, previous unit or work history.",
        "Check Box 403 for full given names, any documented alternate Japanese name, and a dated prior employer or unit."),
}
INSPECTED = {10:(MUSTER,),24:(NYU,KIDA_MUSEUM,KIDA_FEDERAL_SCAN),33:(NDL,)}
POINTERS = {2:DIRECTORY_POINTER,7:YEARBOOK_POINTER}


def build(db, census, started, completed):
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS,248):
        raise ValueError("Use the pinned page 248 census.")
    rows = db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,length(coalesce(r.serial_number_normalized,'')),
               coalesce(r.rank_raw,''),coalesce(r.notes_raw,'')
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=248 AND p.research_status='not_started'
        ORDER BY r.source_row_number
    """).fetchall()
    if {r[0] for r in rows} != set(CASES):
        raise ValueError("Outstanding page 248 cohort changed.")
    index, army, *_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=248",locator="Printed p. 248, Boxes 402, 403 and 423"),
        dict(army,key=P+"army",locator="Pinned given-name/surname comparison; protected fields not reproduced"),
        source(P+"nyu",NYU,"Guide to the Isaku and Emi Kida Papers (TAM 165)",None,"NYU Tamiment Library and Robert F. Wagner Labor Archives",None,
               "Biographical Note; Japan teaching, Oberlin study, and entry into newspaper work in December 1945",B),
        source(P+"kida",KIDA_MUSEUM,"Unforgotten Stories",None,"Digital Museum of the History of Japanese in NY",None,
               "Section ‘Isaku Kida: Newspapers, Relief, and Community Memory’; OSS teaching and postwar newspaper chronology",B),
        source(P+"muster",MUSTER,"27th Infantry Division World War Two Men Who Were Federalized in 1940: K",None,
               "New York State Military Museum",None,"Henry Keyes discovery; no indexed identity assigned",B),
        source(P+"ndl",NDL,"Reference: Digital Exhibitions",None,"National Diet Library",None,
               "Kido surname discovery only; no identity or occupation credited",C),
    ]
    affiliations,claims,updates,attempts = [],[],[],[]
    for n,pid,display,box,length,rank,note in rows:
        name,initial,total,status,queries,detail,action = CASES[n]
        hits=census["counts_by_printed_row"][str(n)]
        expected = (name,423 if n==3 else 402 if n<=18 else 403,6 if n==33 else 0,
                    "Sgt" if n==39 else "","French" if n==39 else "",initial,total)
        if (display,box,length,rank,note,hits.get("middle_agrees",0),sum(hits.values())) != expected:
            raise ValueError(f"Printed fields or census changed on row {n}.")
        identity="high_confidence" if n==24 else "ambiguous" if status==I else "unresolved"
        if n==24:
            history = [
                ("english","Junior-high-school English teacher","employment",None,"1928","1930","Years approximate; school unnamed",
                 "NYU records that Kida taught English at a junior high school in Japan after completing his degree and before emigrating in 1930.",
                 "The finding aid reports about two years of teaching after 1928. It does not name the employing school or identify this as Kida’s final civilian job."),
                ("oberlin","Theology student","student",P+"oberlin","1930","1932","Years in the NYU account; graduation not established",
                 "NYU records that Kida went to the United States in 1930 to study theology at Oberlin College and left for New York in 1932.",
                 "The finding aid dates this before OSS and describes enrollment, not employment or graduation. Hokubei Shimpo dates to December 1945 for Kida."),
            ]
            for tag,role,relation,key,start,end,precision,statement,timing in history:
                grade = "high" if tag=="oberlin" else "medium"
                visibility = "published" if grade=="high" else "publish_qualified"
                idkey=P+tag+"-role"
                org=dict(organization_key=key,organization_name_as_found="Oberlin College") if key else {}
                affiliations.append(dict(key=idkey,person_id=pid,relationship_type=relation,role_title=role,occupation=role,
                    start_date=start,end_date=end,date_precision=precision,pre_oss_temporal_basis="documented_prewar",
                    identity_confidence=identity,claim_confidence=grade,source_quality=B,publication_status=visibility,**org))
                claims.append(dict(key=idkey+"-claim",affiliation_key=idkey,person_id=pid,claim_type="other_pre_oss_affiliation",
                    claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=detail,match_notes=detail,
                    temporal_assessment=timing,claim_confidence=grade,source_quality=B,publication_status=visibility,sources=[
                        dict(source_key=P+"nyu"),dict(source_key=P+"kida",support_type="context_only"),
                        dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 248, row 24, Box 403")]))
        put = " Inspected context: "+"; ".join(INSPECTED[n])+"." if n in INSPECTED else ""
        discovery = f" Discovery pointer only, not inspected: {POINTERS[n]}." if n in POINTERS else ""
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=detail,research_status=status,
            manual_review_required=True,archival_review_priority="high" if status==I or n in (3,19,39) else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{n}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"Printed p. 248/{n}, Box {box}: {queries}; pinned Army census.",
            query_variant_type="first_source_context_work_and_name_search",outcome="source_reviewed",
            sources_reviewed=2+len(INSPECTED.get(n,())),research_notes=detail+put+discovery,
            rejection_reasons="No reliably named pre-OSS employer established; school attendance is not employment." if n==24 else detail,
            next_action=action,research_agent_version=P+"v1"))
    org = dict(key=P+"oberlin",canonical_name="Oberlin College",historical_name="Oberlin College",
               organization_type="college",sector="academia_and_research",city="Oberlin",state_or_region="Ohio",country="United States")
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 248 closeout and Kida affiliation",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=[org],affiliations=affiliations,claims=claims,
        person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--name-census",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
