"""Record bounded identity and chronology decisions for the rest of printed page 275."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1185-p275-close-"
OUT = ROOT / "research/evidence-page275-closeout_batch-1185_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
REVIEWER = "Before OSS: page 275 identity, earlier work, and archival follow-up"

# Row: original public name, literal-name count and agreeing middle count,
# result, search focus, decision basis, next dossier check.
REVIEWS = {
    1: ("Elmer A Levie", (0,0), I, "Elmer A. Levie / Elmer Lewie; earlier work and wartime index",
        "No literal Army result. The variant spelling does not establish the name, unusual grade, or a dated prior workplace.",
        "Read the signed surname, complete A., grade and appointment before using a spelling variant."),
    2: ("Alfred Levin", (8,0), I, "Alfred Levin / Alfred P. Levin; Slavic history and military OSS service",
        "The Slavic Review memorial places historian Alfred P. Levin in wartime military OSS service. With eight literal Army names and no printed middle, the memorial does not independently identify the T-4 filing or verify his first duty station.",
        "Compare signed middle name, grade and wartime research assignment. Request work history after his 1937 doctorate."),
    3: ("D Levin", None, I, "D. Levin; initial-only personnel filing, earlier work and service",
        "The initial-only given field is ineligible for the literal name census, not a negative result. Common surname and the first initial cannot distinguish careers.",
        "Recover the full given name, earlier occupation, signed grade and independent identity markers."),
    4: ("Gerhard Levin", (0,0), I, "Gerhard Levin / Gerhard Lewin; Army and German-language work records",
        "No literal Army result. A Lewin spelling variant and German-language name results do not establish the indexed PFC’s earlier assignment.",
        "Verify the signed surname, initial service and country or locality before attaching another record."),
    5: ("Harvey J Levin", (4,0), I, "Harvey J. Levin; federal employment, economist and early local work",
        "None of four literal Army names corroborates J. The economist lead does not independently verify this P-2 filing or a dated pre-OSS job; a later federal role cannot fill that gap.",
        "Find full J., initial civilian appointment and dated earlier employment on the same dossier."),
    6: ("Lawrence Levin", (5,0), I, "Lawrence Levin; Army corporal and earlier work",
        "Five literal Army names remain possible without a printed middle. The results do not connect a prior workplace independently to this corporal filing.",
        "Compare the full name, initial unit and locality to distinguish the Army candidates."),
    7: ("Michael I Levin", (2,1), I, "Michael I. Levin; Army PFC and dated work",
        "One of two literal Army candidates agrees on I.; no independent marker verifies that candidate or his earlier work.",
        "Verify the full middle name, written Army grade and pre-service employer with independent documentation."),
    8: ("Noah B Levin", (0,0), I, "Noah B. Levin; captain, commissioned service and earlier work",
        "No literal Army result. The available named leads do not tie the full B. to a dated captain’s posting and earlier job.",
        "Compare full B., branch, commission and employment chronology."),
    9: ("Paul Levin", (7,0), I, "Paul Levin; wartime and civilian employment without middle initial",
        "Seven literal Army names cannot be distinguished by the printed given name. The grade notation does not by itself identify a unit or civilian employer.",
        "Check signed full name, grade meaning and earliest place of assignment."),
    10: ("William Levin", (18,0), I, "William Levin; Army technician and earlier occupation",
         "There are eighteen literal Army names and no printed middle to select among them. The grade alone does not match an individual card or work history.",
         "Obtain full name and initial unit; compare a second period identity marker before using an occupation code."),
    11: ("Gordon M Levine", (1,1), I, "Gordon M. Levine; major, possible short field and pre-service employment",
         "The padded comparison did not find a candidate. One literal Army name agrees on M., but commissioning and earlier employment are not independently joined.",
         "Verify field type, complete M., commission and first posting."),
    12: ("Martin S Levine", (26,1), I, "Martin S. Levine; first lieutenant and prewar occupation",
         "The padded short-field comparison was negative. Twenty-six literal Army names include one agreeing on S.; that is not enough to join the first lieutenant dossier to a dated workplace.",
         "Recover full S., type of printed field and first commission before selecting a dated employment record."),
    14: ("Sara R Levine", None, R, "Sara R. Levine / Sarah R. Levine; civilian employment and period records",
         "The compound given field as parsed for the census is outside its literal matcher. Civilian and alternate spelling leads do not document a dated prior employer tied to the CAF-2 entry.",
         "Verify signed given and middle names, grade and earlier employer; do not silently change Sara to Sarah."),
    16: ("Stuart M Levine", (3,1), I, "Stuart M. Levine; second Box 449 filing and independent earlier work",
         "One of three literal Army names agrees on M., but the matched Army Reserve card supports row 15 only. The separate 2 CND L filing does not inherit that row’s student status.",
         "Compare both signed files and their protected fields and dates before adopting an alias or an early status."),
    17: ("Solomon Levinson", (4,0), I, "Solomon Levinson / Sol Levinson; service and local work",
         "Four literal Army names do not distinguish the printed record. The abbreviated given-name lead does not independently establish an earlier job.",
         "Verify the signed given name, locality and first appointment before adopting a directory entry."),
    19: ("George Levnaich", (1,0), I, "George Levnaich; spelling variants, wartime service and period employment",
         "One literal Army name, with no middle printed in the index, is not a direct match. Neither a distinct-looking spelling nor an Army record by itself establishes the earlier job.",
         "Compare signed spelling, first posting and earlier work history before linking the Army entry."),
    21: ("Charles M Levy", (30,2), I, "Charles M. Levy; Army and exact civilian work chronology",
         "Two of thirty literal Army names agree on M. Same-name work leads do not supply two independent identity markers for the original filing.",
         "Obtain complete M., locality and first duty before assigning a job or military branch."),
    22: ("David M Levy", (47,4), I, "David M. Levy / David Mordecai Levy; assessment staff and professional career",
         "Four of forty-seven literal Army names agree on M. A faculty teaching roster lists David Levy, not a signed full name. There is no sufficient link between the OSS original and the child-development specialist’s employment chronology.",
         "Find complete M. and an appointment or assessment roster that can be tied to this particular filed person."),
    23: ("Edwin Levy", (12,0), I, "Edwin Levy; early occupation, wartime context and period press",
         "Twelve literal Army names are not distinguished by a printed middle. Press results about similarly named students do not establish a dated relationship to OSS or earlier work.",
         "Verify full name, role and earliest locality before adopting a newspaper or Army lead."),
    26: ("Kurt Levy", (3,0), I, "Kurt Levy / Kurt Lévy; German and American wartime work, separate Kurt Lewin entry",
         "The protected-field comparison was negative. There are three literal Army names, and Levy is not the surname of the psychologist separately filed as Kurt Lewin.",
         "Compare signed surname, grade and duty dates. Do not transfer Kurt Lewin’s academic career here."),
    27: ("Marion Josep Levy", (2,0), I, "Marion Josep Levy / Marion Joseph Levy Jr.; wartime Navy and earlier academic record",
         "The original given field ends at Josep. Marion J. Levy Jr. is a plausible namesake with documented wartime Navy service, but the obituary does not tie him to the WAE filing or prove a pre-OSS role.",
         "Recover the signed full name, suffix, WAE appointment and wartime Navy orders before adopting the student or service lead."),
    28: ("Molly Levy", (0,0), R, "Molly Levy / Mollie Levy; civilian grade and period work",
         "No literal Army result. Variant names and later biographical matches do not attach dated earlier employment to this CAF-2 filing.",
         "Check the signed given-name form and first civilian hiring office, then locate the earlier work statement."),
    29: ("Phillip Levy", (6,0), I, "Phillip Levy / Philip Levy; short-field comparison and early work",
         "The padded search was negative and six literal Army names remain in the double-l spelling. The single-l search is an alias hypothesis, not an index correction.",
         "Check signed spelling and the meaning of the short field; identify an independent wartime marker."),
    30: ("Raymond H Levy", (12,2), I, "Raymond H. Levy; civilian grade and dated earlier work",
         "Two of twelve literal Army names agree on H.; neither is independently matched to the CAF-1 filing or a dated earlier workplace.",
         "Use the signed complete middle name, civilian appointment and locality to distinguish the candidates."),
    33: ("Roger Levy", (3,0), I, "Roger Lévy / Roger Levy-Laville / Incidence; Allied mission, rank and earlier work",
         "A French archival study calls Incidence Captain Roger Lévy, and a Resistance biography places him in Mission Union with OSS’s Peter Ortiz. This fits the printed captain and Allied context; the signed dossier has not been confirmed. The similarly named Free French lieutenant held a Ministry of Finance post after the war, not the earlier job documented for Incidence.",
         "Compare the signed name and alias and the first OSS or Allied liaison date; check the Ministry appointment and Frossard papers. Do not infer formal OSS employment from a joint mission."),
    36: ("Isabelle M Levy-Hawes", (0,0), I, "Isabelle M. Levy-Hawes / Levy Hawes / Hawes; earlier civilian work",
         "No literal Army result. Splitting the printed compound surname into presumed aliases did not independently identify a dated job or the P-1 appointment.",
         "Verify the intact signed surname, complete M. and appointment, without inferring a family relationship."),
    37: ("Ray S Lew", (1,1), I, "Ray S. Lew; civilian grade and earlier employer",
         "The one literal Army name agrees on S.; without a separate identity marker it cannot supply the career for the indexed CAF-1 person.",
         "Verify full S., hiring location and prior job against a separate dated source."),
    39: ("Felix E Lewandowski", (1,1), I, "Felix E. Lewandowski; Army, Polish spelling and earlier work",
         "The one literal Army candidate agrees on E.; neither a surname match nor the matching initial dates an assignment for this filing.",
         "Verify complete E., signed locality and dated service or work, keeping the Chester filing separate."),
    40: ("Hans W Lewenz", (0,0), I, "Hans W. Lewenz; German variants and first Army assignment",
         "Both the exact field and literal Army name comparisons were negative. A German surname mention does not establish full W., first duty or earlier work.",
         "Read signed full name and field, then compare an independently dated German or US record."),
    41: ("Eugene J Lewicki", (0,0), I, "Eugene J. Lewicki / Lewitski; Army technician and earlier work",
         "No exact field or literal Army name candidate. Alternate spellings are search leads only and cannot assign a service history or locale.",
         "Check the signed spelling, full J. and first posting before choosing a namesake."),
    42: ("Kurt Lewin", (2,0), "documented_prewar_employer_found", "Kurt Lewin; Iowa and Cornell appointments, Berlin faculty, and OSS-related specialist work",
         "Alden’s Columbia dissertation traces Lewin’s wartime OSS work to his collaborator Ronald Lippitt’s archival notes. Perlina’s Humboldt dissertation separately identifies Lewin’s OSS involvement in the context of his university research. The exact full name, specialized assignment, and concordant institutional history support the ungraded filing. This is not the Kurt Levy filing.",
         "Find the signed OSS appointment, consulting status and first date. The Iowa job overlapped wartime work and is not asserted to be an immediate predecessor."),
    44: ("Barbara H Lewis", (1,0), I, "Barbara H. Lewis; civilian employer and wartime directories",
         "The one literal Army name does not agree on H. Same-name civilian leads do not join the earlier job to the CAF-5 appointment.",
         "Verify the full H. and original hiring date, then check a separate source for earlier work."),
    45: ("Chadwick P Lewis", (0,0), R, "Chadwick P. Lewis / Chadwick Lewis; wartime affiliation and period employment",
         "No literal Army result. The distinctive given name did not yield an independently dated earlier employer with P. and wartime context.",
         "Find the complete P., first appointment and occupational declaration before attaching a namesake."),
    46: ("Clarence J Lewis", (135,11), I, "Clarence J. Lewis; first lieutenant and pre-service employment",
         "Eleven of 135 literal Army names agree on J. A philosopher named Clarence Irving Lewis has the wrong middle name, and the first lieutenant grade does not identify a unique prior career.",
         "Compare full J., commission and first unit with a separately corroborated work record."),
}


def validate(db, comparison, census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, 275):
        raise ValueError("Recheck pinned page 275 comparisons.")
    outstanding = {r for r, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=275 AND p.research_status='not_started'
    """)}
    if outstanding != set(REVIEWS):
        raise ValueError("Recheck page 275 pending cohort.")
    for row, (_, expected, *_rest) in REVIEWS.items():
        v = census["counts_by_printed_row"].get(str(row))
        if (None if v is None else (sum(v.values()), v.get("middle_agrees", 0))) != expected:
            raise ValueError(f"Recheck literal-name data for 275/{row}.")
    eligible = {"exact_eight_digit", "seven_digit_zero_padded_lead"}
    padded = "seven_digit_zero_padded_lead"
    exact = "exact_eight_digit"
    if {(r["row"], r["comparison_basis"], r["shared_identifier"], len(r["matches"]))
        for r in comparison["rows"] if r["page"] == 275 and r["row"] in outstanding
        and r["comparison_basis"] in eligible} != {
            (11,padded,False,0),(12,padded,False,0),(29,padded,False,0),
            (26,exact,False,0),(40,exact,False,0),(41,exact,False,0),
    }:
        raise ValueError("Recheck which bounded comparisons were negative.")
    for group, want, count in (
        ("p275-stuart-m-levine-b620", [(275,15,449),(275,16,449)], 2),
        ("auto:51cecbd1-e77d-5e6b-96a3-e9ff792ea96e", [(275,24,449),(275,25,449)], 1),
        ("p274-275-george-levetine-levitine-b620", [(274,46,448),(275,18,449)], 2),
    ):
        rows = db.execute("""
            SELECT s.source_page,s.source_row_number,s.box_number,p.person_id
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE p.possible_duplicate_group=?
            ORDER BY s.source_page,s.source_row_number
        """, (group,)).fetchall()
        if [r[:3] for r in rows] != want or len({r[3] for r in rows}) != count:
            raise ValueError(f"Recheck original filing relationships: {group}")


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db, comparison, census)
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=275",
             archival_identifier="RG 226, Entry A1-224, Boxes 448–450", locator="Printed p. 275; protected fields withheld"),
        dict(army, key=P+"army", locator="Page 275 literal-name census and six negative bounded comparisons"),
        dict(source(P+"alfred", "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/"
                    "9CD364C96FBD682D73AE76059F8F98D4/S003767790008414Xa.pdf/alfred-p-levin-19081984.pdf",
                    "Alfred P. Levin, 1908–1984", "David K. McQuilkin", "Slavic Review / Cambridge University Press", "1985",
                    "Vol. 44, Winter 1985; first and third paragraphs, education and wartime service", C),
             archival_identifier="doi:10.1017/S003767790008414X"),
        source(P+"faculty", "https://people.wku.edu/sally.kuhlenschmidt/whimsy/oss/oss.htm",
               "OSS Assessment", "Sally Kuhlenschmidt", "Western Kentucky University faculty website", None,
               "Assessment staff teaching list; David Levy listed without a middle name or employment chronology",
               "D_correlative_or_secondary"),
        source(P+"marion", "https://maskc.org/2002/05/26/marion-j-levy-jr/",
               "Marion J. Levy Jr.", None, "Komondor Club (obituary transcription)", "2002-05-26",
               "Wartime Navy service; no confirmation of the WAE filing", "D_correlative_or_secondary"),
        source(P+"affre", "https://cinumedpub.mmsh.fr/Provence-historique/Pdf/PH-2010-60-241_6.pdf#page=12",
               "Le Mot d’Ordre, un journal de « gauche » à Marseille, à l’époque de Vichy et sous l’Occupation",
               "Xavier Affre", "Provence historique / Maison méditerranéenne des sciences de l’homme", "2010",
               "No. 241, printed p. 306, note 46: Captain Roger Lévy, alias Incidence, and two earlier posts", C),
        source(P+"union", "https://mvr.asso.fr/monnier/", "André Monnier", None, "Mémoire vive de la Résistance", None,
               "Camarades de combat: Mission Union 1 names Roger Lévy (Incidence) and Peter Ortiz (OSS)", B),
        source(P+"liberation", "https://www.ordredelaliberation.fr/fr/compagnons/roger-levy",
               "Roger Lévy", None, "Ordre de la Libération", None,
               "Biography: different wartime postings, lieutenant, and Ministry of Finance work after the war", B),
        dict(source(P+"alden", "https://files.core.ac.uk/download/pdf/161442013.pdf#page=160",
                    "Bottom-Up Management: Participative Philosophy and Humanistic Psychology in American Organizational Culture, 1930–1970",
                    "Jenna Feltey Alden", "Columbia University dissertation (CORE copy)", "2012",
                    "Printed pp. 151–152, notes 19–20, Lewin’s OSS work in Ronald Lippitt’s account", C),
             archival_identifier="Archives of the History of American Psychology, Alfred J. Marrow papers, box M1938, folder 5"),
        source(P+"perlina", "https://edoc.hu-berlin.de/server/api/core/bitstreams/bf57abdc-35cb-4156-838a-49cac2f70c04/content#page=167",
               "Shaping the Field: Kurt Lewin and Experimental Psychology in the Interwar Period",
               "Anna Perlina", "Humboldt-Universität zu Berlin", None,
               "PDF image 167, discussion of American wartime government research, including OSS", C),
        source(P+"natorp", "https://www.deutsche-biographie.de/gnd118572431.html#ndbcontent",
               "Lewin, Kurt", "Elke Natorp", "Neue Deutsche Biographie / Bayerische Staatsbibliothek", "1985",
               "Vol. 14, pp. 413–415, faculty career in Berlin and Iowa appointment", B),
        source(P+"iowan", "https://dailyiowan.lib.uiowa.edu/DI/1947/di1947-02-13.pdf#page=4",
               "Kurt Lewin Dies at 56", None, "The Daily Iowan / University of Iowa Libraries", "1947-02-13",
               "PDF image 4, obituary and university career", C),
        source(P+"transatlantic", "https://www.transatlanticperspectives.org/entries/kurt-lewin/",
               "Kurt Lewin", None, "Transatlantic Perspectives", None,
               "Career summary, Cornell University 1933–35 and permanent appointment at the University of Iowa", C),
    ]
    existing = {
        "brown": ("dfc9e35b-88f9-593d-874e-01edd9a69d7a", "Brown University"),
        "yale": ("918dedde-f9d1-5db1-8304-5c218a06b9b5", "Yale University"),
        "berlin": ("3fecdf0a-1887-500d-bd71-c9cf6e3d1f84", "University of Berlin"),
        "cornell": ("d50003ea-4ae6-5e84-ab92-bcd22059fcdb", "Cornell University"),
        "iowa": ("d11dda68-4ed3-589c-a9b0-8ee1df622dbb", "University of Iowa"),
    }
    orgs = [dict(supplied_organization(db,k,*values),key=P+k) for k,values in existing.items()]
    orgs.append(dict(key=P+"finance",canonical_name="Ministry of Finance (France)",
                     historical_name="Ministère des Finances",organization_type="national government ministry",
                     sector="federal_government",country="France",
                     normalization_notes="Uses the ministry name in the French source, with English disambiguation for directory display."))
    cases = {}
    refs = {2:("alfred",),22:("faculty",),27:("marion",),33:("affre","union","liberation"),
            42:("alden","perlina","natorp","iowan","transatlantic")}
    work = {
        2: [
            result("brown","Brown University","Undergraduate student","student","medium",C,
                   "Before the 1937 doctorate; undergraduate dates not provided","documented_prewar",
                   "The Slavic Review memorial reports that Alfred P. Levin received his undergraduate education at Brown University.",
                   "The source does not show university employment or independently verify the index match.",
                   ("alfred",),location=("Providence","Rhode Island","United States")),
            result("yale","Yale University","Doctoral student in Russian history","student","medium",C,
                   "Doctorate awarded in 1937; matriculation date not given","documented_prewar",
                   "The memorial records that Alfred P. Levin earned a doctorate in Russian history at Yale in 1937.",
                   "A dated degree supports earlier student status; it is not employment or proof of the immediate predecessor to OSS.",
                   ("alfred",),end="1937",location=("New Haven","Connecticut","United States")),
        ],
        33: [
            result("finance","ministère des Finances","Ministry employee","employment","medium",C,
                   "Described as former in connection with a 1944 episode; dates unstated","temporal_relation_uncertain",
                   "Affre identifies Captain Roger Lévy, alias Incidence, as a former employee of the French Ministry of Finance.",
                   "The named job precedes the episode, but its end and first OSS contact are not dated. The joint Allied mission does not prove OSS employment.",
                   ("affre",),("union",),field="named",location=(None,None,"France")),
            result(None,None,"Parliamentary aide to Frossard","government_assignment","medium",C,
                   "Described as former in a 1944 account; exact dates and administrative employer unstated","temporal_relation_uncertain",
                   "Affre identifies Captain Roger Lévy, alias Incidence, as a former parliamentary aide to Ludovic-Oscar Frossard.",
                   "The source names the person assisted, not the legal employer; the chronology relative to first OSS contact is not given.",
                   ("affre",),("union",),location=(None,None,"France")),
        ],
        42: [
            result("berlin","Berliner Psychologisches Institut","Lecturer; professor from 1927","employment","high",B,
                   "Lecturer from 1921 and professor from 1927; emigrated to the United States in 1933","documented_prewar",
                   "Neue Deutsche Biographie places Lewin at the Berlin Psychological Institute as a Privatdozent from 1921 and associate professor from 1927.",
                   "The teaching roles precede his US war work. The account does not establish whether the earlier lecturer role was salaried.",
                   ("natorp",),("perlina","alden"),start="1921",location=("Berlin",None,"Germany"),field="named"),
            result("cornell","Cornell University","Psychology faculty member","employment","high",C,
                   "1933–1935 before his move to Iowa; exact employment dates unavailable","documented_prewar",
                   "The Transatlantic Perspectives chronology places Lewin at Cornell University from 1933 to 1935 before his Iowa appointment.",
                   "The Daily Iowan independently identifies Cornell as the institution he came from. This is a prewar job, not the last role before OSS.",
                   ("transatlantic","iowan"),("alden",),start="1933",end="1935",
                   location=("Ithaca","New York","United States"),field="named"),
            result("iowa","University of Iowa","Child psychology professor and researcher","employment","high",B,
                   "University appointment 1935–1944; began before and continued into his wartime work","documented_prewar",
                   "Neue Deutsche Biographie dates Lewin’s teaching and research at the University of Iowa to 1935–1944.",
                   "The contemporary obituary and academic chronology corroborate the appointment. It began before OSS existed but overlapped wartime research, so it is not marked as immediate.",
                   ("natorp","transatlantic"),("iowan","alden"),start="1935",end="1944",
                   location=("Iowa City","Iowa","United States"),field="named"),
        ],
    }
    variants = {2:["Alfred P. Levin"],33:["Roger Lévy","Roger Levy-Laville","Incidence"]}
    for row,(name,counts,status,query,decision,next_action) in REVIEWS.items():
        box = 448 if row in {1,2,4,5,6} else 449 if row < 33 else 450
        identity = "high_confidence" if row == 42 else "probable" if row in {2,27,33} else (
            "unresolved" if status == R else "ambiguous")
        context = (("army",) if counts is not None else ()) + refs.get(row,())
        cases[row] = (name,box,"not_started",0,identity,status,variants.get(row),decision,
                      f"Box {box}: {next_action}",context,work.get(row,[]))
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=275)
    for citation in b["sources"]:
        citation["access_date"] = "2026-12-01"
    urls = {s["key"][len(P):]:s["stable_url"] for s in docs}
    for attempt in b["research_attempts"]:
        row = int(attempt["key"].rsplit("-",1)[1])
        _,_,_,query,decision,_ = REVIEWS[row]
        attempt.update(query_text=f"Printed p. 275/{row}: {query}; original index and applicable bounded Army check.",
                       query_variant_type="archival_research_and_disambiguation",
                       rejection_reasons=decision)
        if row in refs:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(urls[k] for k in refs[row]) + "."
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
