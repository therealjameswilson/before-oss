"""Review page 145's exact Army candidates and dated Henry Field records."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 145, "2026-12-01", "b1256-p145-open-"
REVIEWER = "Before OSS: p. 145 opening, Henry Field and wartime identity holds"
OUT = ROOT / "research/evidence-page145-opening_batch-1256_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1256_page145_opening.csv"
I, W, F = "needs_identity_review", "in_progress", "candidate_found"
PRESS = {6:3,13:5,16:1,19:5,23:1}
MIAMI = "https://atom.library.miami.edu/downloads/asm0072.pdf#page=3"
FDR = "https://www.fdrlibrary.org/documents/356632/390886/findingaid_field.pdf/a843f8f4-6d81-477c-b50c-b2c8b0e7e56e#page=4"
FRUS = "https://history.state.gov/historicaldocuments/frus1945-50Intel/d75"
CIA = "https://www.cia.gov/stories/story/julia-child-and-the-oss-recipe-for-shark-repellent/"
MUSEUM_NEWS = ("https://libsysdigi.library.illinois.edu/oca/Books2008-08/"
               "fieldmuseumnews/fieldmuseumnews09fiel/fieldmuseumnews09fiel.pdf#page=32")
MUSEUM_ROSTER = ("https://cajs.no/wp-content/uploads/2021/02/"
                 "cajs-stephen-nash-Curators_Collections_and_Contexts_Anthropology-at-the-field-museum.pdf#page=274")
OXFORD = "https://web.prm.ox.ac.uk/sma/index.php/articles/article-index/344-oxford-diploma-students-1921-1945.html"
USDIN = ("https://www.cia.gov/resources/csi/static/dbabc60e695d9312aa9901f464c8d765/"
         "StudiesVol65-No2-June-2021-UNCLASS-EXTRACTS.pdf#page=32")
FEURIG = "https://www.muehlboettcher.com/obituaries/don-feurig"
FFOULKE = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=133"
ROSTER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=7"
NYER = "https://www.newyorker.com/magazine/1968/01/06/templex-frankness"
FIALA = "https://www.loc.gov/item/mp76000367/"
THESIS = "https://kclpure.kcl.ac.uk/ws/portalfiles/portal/393093608/2026_de_Wit_Daniel_19080222_ethesis.pdf#page=165"

EXACT = {
    5:Case("Jean-Jerome Ffoulke",233,"190443","006",occupation="Authors, editors, and reporters",image=170,
           extra="NARA Entry 210 documents the full distinctive name; the file span begins before this Army entry but does not date his first duty. The Hoover civilian listing describes a wartime status. Neither fixes earlier work, identifies a named publisher, or links the neighboring Gene filing."),
    7:Case("Harry C Fick",233,"101045","291",
           extra="This October 1945 card postdates the closure of OSS. Its civilian code is withheld; it is not evidence of an earlier job."),
    8:Case("Grover W Fickle",233,"230443","072",occupation="Retail managers",image=171,
           extra="The sole literal name agrees. April 1943 private is an entry grade, not a dated appointment to the printed second lieutenant rank."),
    15:Case("Richard M Fielder",233,"160243","992",layout=RESERVE,occupation="Student",image=304,
            extra="The Army Reserve entry names no school, attendance dates or first OSS duty."),
    18:Case("Glenn D Fields Sr.",234,"300345","266",occupation="Policemen and detectives, public service",image=172,
            extra="The same D. and Sr. suffix appear on the one agreeing literal-name card. No public agency, specific duty or actual employment dates are given."),
    19:Case("Harold B Fields",234,"230942","011",
            extra="Two of forty literal Army names give B. The guarded comparison does not establish a particular school or the first OSS assignment."),
    23:Case("Miles D Fiend",252,"251142","448",alignment="name_conflict",
            extra="Neither a revised surname nor a civilian occupation is assigned from the exact-field conflict; Box 252 is preserved as printed."),
    25:Case("Bernard J Figlewski",234,"150341","627",occupation="Textile-products fabrication occupations, not elsewhere classified",image=173,
            extra="The distinctive exact name and field agree. The category does not establish a named mill or which process he performed."),
    26:Case("Fred Figueroa",234,"191140","999",
            extra="The November 1940 Army card agrees in name and field, but the residual code gives no occupation. It cannot distinguish what paid work he did."),
    28:Case("Leonard J Figura",234,"040144","992",occupation="Student",image=304,
            extra="No specific educational institution or first OSS date is established."),
    32:Case("Raymond J Filipkoski",234,"190443","685",alignment="name_conflict",
            extra="The OSS Navy radioman notation is preserved; a card for a different literal Army name does not provide a naval assignment or employer."),
    35:Case("Myron A Filippone",234,"050345","056",occupation="Photographers",image=171,
            extra="The Army card does not identify a studio or establish a photographic specialty."),
    41:Case("Eugene G Finch",234,"150143","721",occupation="Miners and mining-machine operators",image=174,
            extra="One of ten literal Army names gives G.; the exact field also agrees. The 7-21 category is distinct from petroleum production (7-20); no commodity, firm or oil employment is inferred."),
}
DOCUMENTARY = {1,4,6,13,16}


def documents(db,b,started,completed):
    docs=list(b["sources"])
    for key,url,title,author,publisher,date,locator,quality,identifier in (
        ("field-miami",MIAMI,"Henry Field papers","University of Miami Special Collections",
         "University of Miami Special Collections",None,"P. 3, biographical sketch: Oxford, Field Museum roles and 1941 presidential staff",B,"ASM0072"),
        ("field-oxford",OXFORD,"Oxford Diploma Students 1921–1945",None,"Pitt Rivers Museum, University of Oxford",None,
         "Henry Field, New College, Michaelmas term 1925; alumni association, not employment or a graduation date",B,None),
        ("field-museum-news",MUSEUM_NEWS,"Field Museum News, August 1938: Staff Notes",
         "Field Museum of Natural History","Field Museum of Natural History; University of Illinois digitization","1938-08",
         "Image 32, printed p. 4; the institution calls Henry Field its Curator of Physical Anthropology",B,None),
        ("field-museum-roster",MUSEUM_ROSTER,"Curators, Collections, and Contexts: Anthropology at the Field Museum, 1893–2002",
         "Stephen E. Nash and Gary M. Feinman, editors","Field Museum of Natural History, Fieldiana Anthropology, new series 36","2003",
         "Printed p. 259, staff roster: 1926–35 assistant curator, 1936–41 curator; chapter 10 opening instead compresses 1926–41 under assistant curator",
         B,None),
        ("field-fdr",FDR,"Papers of Henry Field, 1941–1962","Franklin D. Roosevelt Presidential Library",
         "Franklin D. Roosevelt Presidential Library and Museum",None,"Inventory, box 44: separate files on the Coordinator of Information and OSS. Their titles do not certify his appointment date.",A,None),
        ("field-frus",FRUS,"Memorandum From the Assistant Secretary of State for Administration (McCarthy) to the Secretary of State’s Special Assistant for Research and Intelligence (McCormack)",
         "Frank McCarthy","Office of the Historian, Foreign Relations of the United States","1945-10-04",
         "Document 75, first two paragraphs, wartime presidential work and State Department funding attachment",
         A,"RG 59, Decimal File 1945–49, 101.5/10–445"),
        ("field-cia",CIA,"Julia Child and the OSS Recipe for Shark Repellent","Central Intelligence Agency",
         "Central Intelligence Agency",None,"Career identifiers only: names the museum curator Henry Field in the OSS wartime research division",B,None),
        ("field-usdin",USDIN,"Stranger than Fiction: John Franklin Carter’s Career as FDR’s Private Intelligence Operative",
         "Steve Usdin","Studies in Intelligence, vol. 65, no. 2","2021-06","Image 32, printed p. 24: Carter recruits Henry Field in March 1941; independent accounts distinguish Carter’s team from COI",C,None),
        ("feurig-obit",FEURIG,"Don Feurig obituary",None,"Muehl-Boettcher Funeral Home","2019-10-15",
         "Career paragraph: Seymour High School class of 1939, Army–OSS service and specifically post-service plumbing",C,None),
        ("ffoulke-entry210",FFOULKE,"Records of the Office of Strategic Services, 1940–1946: Entry 210",
         "National Archives and Records Administration","National Archives and Records Administration",None,
         "Image 133, Box 396, WN#12695, Jean Jerome Ffoulke file contents ca. 1942–46; exact entry and prior employment not established",
         A,"RG 226, Entry 210, Box 396, WN#12695"),
        ("ffoulke-roster",ROSTER,"Index of Personnel Interviewed in the North African Theater of Operations",
         "Office of Strategic Services","Hoover Institution Library & Archives",None,
         "Image 7, no. 184; Jean Jerome Foulke, civilian, Algiers, interview reference p. 17, section IV",
         A,"HIA-GOODFELLOW-4-A-9-10-7"),
        ("fiala-film",FIALA,"The River of Doubt. [No. 2]",None,"Library of Congress",None,
         "Item summary: Anthony Fiala as a photographer for part of Roosevelt’s 1913 expedition; does not identify the OSS original",
         B,"mp76000367"),
        ("fielding-mcphee",NYER,"Templex","John McPhee","The New Yorker","1968-01-06",
         "Fielding’s reported 1941 Army guide and later OSS service; biographical candidate not linked to the R. filing",
         C,None),
        ("fielding-thesis",THESIS,"Fake News for the Resistance: The Office of Strategic Services and the Nexus of Psychological and Unconventional Warfare During World War II",
         "Dan de Wit","King’s College London","2026",
         "Thesis PDF image 165, chapter on wartime work; Captain Temple Fielding’s writing background and OSS role, not a crosswalk to the indexed middle initial",
         C,None),
    ):
        docs.append(dict(source(P+key,url,title,author,publisher,date,locator,quality),archival_identifier=identifier))
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("oxford","2541747c-7e73-57f7-9369-83da5b0abfac","University of Oxford"),
        ("field-museum","34f0b784-e740-56ea-aa08-2bc0f41a722f","Field Museum of Natural History"),
        ("white-house","ccae7e9f-b011-5489-b021-e237b2b24de8","The White House"),
    )]
    orgs.append(dict(key=P+"seymour",canonical_name="Seymour High School (Seymour, Wisconsin)",historical_name="Seymour High School",
        organization_type="secondary school",sector="academia_and_research",city="Seymour",state_or_region="Wisconsin",
        country="United States",normalization_notes="The city distinguishes other schools with this name. Student status only."))
    cases = {
        1:("Don Y Feurig",233,W,1,"high_confidence","occupation_only_found",None,
           "The obituary gives the distinctive full indexed name and explicitly identifies Army–OSS service. The exact-field Army search did not retrieve an enlisted card. It is not evidence for an earlier Army posting or civilian employer.",
           "Box 233: verify dated induction and first assignment, then find 1939–1942 records for any intervening paid work. The obituary explicitly places the plumbing business after service.",
           ("army","feurig-obit"),[
               result("seymour","Seymour High School","Secondary-school student","student","medium",C,
                      "Graduation reported in 1939","documented_prewar",
                      "Don Y. Feurig’s obituary reports that he graduated from Seymour High School in 1939.",
                      "The obituary reports Army service on OSS assignment separately. No employment or school start date is inferred.",
                      ("feurig-obit",),location=("Seymour","Wisconsin","United States")),
           ]),
        4:("Gene J Ffoulke",233,W,1,"ambiguous",I,None,
           "No literal Gene Army card. NARA Entry 210 and the wartime interview index identify Jean Jerome under similar spellings, not Gene J. on a signed form. The adjacent Private filing is not merged with this ungraded row.",
           "Box 233: compare both signed forms and cross-reference Entry 210, Box 396 only if it supplies Gene’s signed name or identifiers. Do not copy Jean’s career across.",
           ("army","ffoulke-entry210","ffoulke-roster"),[]),
        6:("Anthony Fiala",233,F,1,"ambiguous",I,None,
           "No literal Army match. The Library of Congress identifies a photographer and Arctic explorer by the same name; neither this film record nor the uninspected newspaper pointers identify that person with the OSS filing.",
           "Box 233: confirm full signature, occupational statement, birthplace or earlier role and first appointment before attaching an explorer’s biography.",
           ("army","fiala-film"),[]),
        16:("Temple R Fielding",234,F,1,"conflicting","conflicting_sources",None,
            "The printed middle character is visually R. The rare Temple Fielding name occurs in OSS studies about the travel writer, who is documented as Temple Hornaday Fielding, but no independent identifier connects those biographical sources to this short-field filing. The conflict is not silently corrected.",
            "Box 234: compare full signature and field type with the travel writer’s original commission or transfer file. Do not attribute his 1940 Reader’s Digest contribution or artillery work before resolution.",
            ("army","fielding-mcphee","fielding-thesis"),[]),
    }
    cases[13]=("Henry Field",233,F,1,"high_confidence","documented_prewar_employer_found",None,
        "The CIA identifies the Field Museum anthropologist Henry Field in the wartime OSS research division. The University of Miami papers, presidential library and October 1945 State Department memorandum independently connect this Henry Field to the same presidential work; the nine enlisted first-and-family-name candidates do not identify the curator. None is used.",
        "Box 233 and Roosevelt Library Box 44: compare the first dated OSS appointment, earlier museum appointment and Carter team records. Preserve overlapping White House and OSS work; do not mistake State Department funding for the operative employer.",
        ("field-miami","field-fdr","field-frus","field-cia","field-usdin","army"),[
            result("oxford","Oxford University","University student","student","high",B,
                   "Mid-1920s; the Oxford student list records Michaelmas term 1925","documented_prewar",
                   "Henry Field studied at Oxford in the mid-1920s and appears in the university’s anthropology diploma student list.",
                   "The finding aid dates graduation to 1925, but the student list does not date its award and the museum history is less precise. This is education, not work.",
                   ("field-oxford","field-miami"),("field-usdin","field-museum-roster"),location=("Oxford",None,"United Kingdom")),
            result("field-museum","Field Museum of Natural History","Assistant curator and then curator of physical anthropology",
                   "employment","high",B,"Museum staff 1926–1941 in staff roster; curator directly attested in 1938; promotion year disputed","documented_prewar",
                   "Field worked in physical anthropology at Chicago’s Field Museum, first as an assistant curator and then as a curator.",
                   "The collection biography and museum staff roster agree on the employer but differ on the change of title. The August 1938 staff bulletin attests curator by then; no exact promotion or resignation day is known.",
                   ("field-miami","field-museum-roster","field-museum-news"),("field-cia","field-usdin"),location=("Chicago","Illinois","United States"),field="named"),
            result("white-house","President Roosevelt’s staff, with J. Franklin Carter","Anthropologist and adviser",
                   "government_assignment","high",B,"Entered presidential work in 1941; Carter recruitment dated to March by Usdin","documented_prewar",
                   "In 1941 Henry Field took on anthropological and advisory work for President Roosevelt and joined J. Franklin Carter’s team.",
                   "The wartime records distinguish the presidential project from the route through which it was funded. They do not establish that presidential work ended immediately before OSS or that Field transferred formally from the Coordinator of Information.",
                   ("field-miami","field-usdin"),("field-frus","field-fdr","field-cia"),location=("Washington","District of Columbia","United States")),
        ])
    supplement=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    museum,=[a for a in supplement["affiliations"] if a["organization_key"]==P+"field-museum"]
    dispute=("The university finding aid dates Field’s curatorship from 1934. The museum’s retrospective staff roster instead starts it in 1936, "
             "and the narrative chapter uses assistant curator for the whole tenure. A contemporary museum bulletin identifies Field as curator by August 1938.")
    supplement["claims"].append(dict(key=P+"13-museum-title-conflict",person_id=museum["person_id"],affiliation_key=museum["key"],
        claim_type="other_pre_oss_affiliation",claim_text=dispute,evidence_paraphrase=dispute,
        identity_match_assessment="All sources identify the same Field Museum physical anthropologist.",
        temporal_assessment="No exact promotion year chosen; the disagreement does not concern the employer.",
        match_notes="University archival biography compared with the museum’s retrospective roster and its contemporary staff bulletin.",
        source_quality=B,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+k) for k in ("field-miami","field-museum-roster","field-museum-news")]))
    b["sources"]=supplement.pop("sources")
    for key,items in supplement.items():
        if isinstance(items,list):
            b.setdefault(key,[]).extend(items)
    return b


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck pinned literal context.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=46 or not (EXACT.keys()|DOCUMENTARY)<={x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck first-inspection population.")
    counts=census["counts_by_printed_row"]
    groups=context["matches_by_printed_row"]
    if {int(k) for k in groups}!={6,7,8,13,15,18,19,25,26,28,35,41} or any(
        len(v)!=sum(counts[k].values()) for k,v in groups.items()) or (
        len(groups["13"]),len(groups["19"]),counts["19"].get("middle_agrees"),len(groups["41"]),
        counts["41"].get("middle_agrees"),counts["4"],counts["16"])!=(9,40,2,10,1,{},{}):
        raise ValueError("Recheck literal Army names; missing census inputs do not default to zero.")
    if [v["name"] for v in groups["18"] if v["name"].startswith("FIELDS GLENN D")]!=["FIELDS GLENN D SR"]:
        raise ValueError("Recheck the indexed suffix.")
    if [len(row["matches"]) for row in compare["rows"] if row["row"]==1]!=[0]:
        raise ValueError("Recheck Feurig's exact lookup.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=145 AND source_row_number IN (6,13,16,19,23)
        AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if press!=PRESS:
        raise ValueError("Recheck saved press leads; they are not inspections.")
    distinct=db.execute("""SELECT COUNT(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
        WHERE source_page=145 AND source_row_number IN (4,5)""").fetchone()[0]
    if distinct!=2:
        raise ValueError("Keep the two Ffoulke originals distinct.")
    b,decisions=build_exact_page(db,comparison=compare,census=census,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    hold=sorted(EXACT).index(19)
    notes="Two of forty literal Army names give B. The exact field agrees, but there is no corroborating wartime locality or earlier institution. No teaching category or date is attributed to the OSS filing."
    action="Box 234: verify signed full B., earliest duty and independent pre-service institution or locality; check uninspected newspaper leads."
    decisions[hold]=(decisions[hold][0],"plausible",notes)
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        if r==19:
            u,=[u for u in b["person_updates"] if u["person_id"]==attempt["person_id"]]
            u.update(identity_status="ambiguous",identity_evidence=notes,research_status=I,archival_review_priority="high",next_action=action)
            attempt.update(research_notes=notes,rejection_reasons="No work category published from this namesake comparison.",next_action=action)
        if r==5:
            attempt["sources_reviewed"]+=2
            attempt["research_notes"]+=" Also checked NARA Entry 210, Box 396 and Hoover interview index image 7; the latter's wartime civilian listing is not an earlier employer."
    b=documents(db,b,started,completed)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        if r in PRESS:
            attempt["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(18,13,13):
        raise ValueError("Recheck reviewed rows, claim count and Army decisions.")
    return b,decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,status,note,REVIEWER,b["bundle_version"]) for cid,status,note in decisions)
