"""Adjudicate the three active in-progress cases without promoting employment leads."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OUT = ROOT / f"research/evidence-active-followup_batch-1265_{DATE}.json"
ARCHIVAL = "requires_archival_review"
TEMPORAL = "needs_temporal_review"
PRINCETON = "https://paw.princeton.edu/memorial/lorenz-e-eitner-52"
STANFORD = "https://stanfordmag.org/contents/obituaries-5523"
DART_OCT = "https://archive.dartmouthalumnimagazine.com/article/1946/10/1/faculty-appointments"
DART_NOV = "https://archive.dartmouthalumnimagazine.com/article/1946/11/1/with-the-faculty"
UNC = "https://www.unco.edu/alumni/about/traditions/"
SOU = "https://lagen.nu/sou/1947:14"
RIKSDAG = "https://www.riksdagen.se/sv/dokument-och-lagar/dokument/utlatande/forsta-kammarens-andra-tillfalliga-utskotts_e61ctfua14/html/"
FRASER = "https://fraser.stlouisfed.org/title/federal-reserve-bank-new-york-circulars-466/45-42-foreign-funds-control-press-release-regarding-general-license-32a-amended-17830/fulltext"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("The follow-up end precedes its beginning.")
    idx, *_ = official()
    parts = []

    def add(page, row, box, docs, orgs, case, query, rejected, reviewed):
        prefix = f"b1265-p{page}-follow-"
        index = dict(idx, key=prefix+"index", stable_url=idx["stable_url"]+f"#page={page}",
                     archival_identifier=f"RG 226, Entry A1-224, Box {box}",
                     locator=f"Printed page {page}, body row {row}; protected fields withheld")
        parts.append(assemble(db, started, completed, [index]+[
            source(prefix+key, url, title, author, publisher, date, locator, quality)
            for key, url, title, author, publisher, date, locator, quality in docs
        ], [dict(org, key=prefix+org["key"]) for org in orgs], {row: case},
            prefix=prefix, page=page, reviewer="Before OSS: adjudicate active in-progress reviews"))
        attempt, = parts[-1]["research_attempts"]
        update, = parts[-1]["person_updates"]
        attempt.update(query_text=query, rejection_reasons=rejected, research_notes=reviewed)
        update["archival_review_priority"] = "high"
        for d in parts[-1]["sources"]:
            d["access_date"] = DATE

    duke = dict(supplied_organization(db, "duke", "9b16d4bc-f90d-511c-b531-b39122733efe", "Duke University"), key="duke")
    add(133, 28, 215, [
        ("princeton", PRINCETON, "Lorenz E. A. Eitner *52", "Association of Princeton Graduate Alumni",
         "Princeton Alumni Weekly", "2009-07-15", "Opening career chronology: Duke graduation in 1940, then Princeton, departure for Army and OSS in 1943", B),
        ("stanford", STANFORD, "Obituaries, July/August 2009", None, "Stanford magazine", "2009-07",
         "Faculty and Staff; Eitner entry identifies Duke as his undergraduate institution before wartime intelligence work", B),
    ], [duke], (
        "Lorenz E.A. Eitner", 215, "in_progress", 3, "high_confidence", ARCHIVAL, None,
        "The distinctive full name and E.A. initials match the Box 215 index. Princeton gives the Army and OSS connection explicitly; Stanford corroborates the earlier Duke education. The index’s second lieutenant grade does not fix the entry date or initial military unit.",
        "Box 215: inspect commission and first assignment orders, and the signed civilian chronology. Duke and Princeton are documented schools, not verified employers.",
        (), [
            result("duke", "Duke", "Undergraduate student", "student", "high", B,
                   "Degree completed in 1940; enrollment start not established", "documented_prewar",
                   "Eitner completed his undergraduate studies at Duke in 1940, before graduate enrollment at Princeton and wartime service.",
                   "Princeton supplies the degree year and sequence. Stanford corroborates Duke study before intelligence work, but neither source supplies a Duke employer or an intervening Army unit.",
                   ("princeton", "stanford"), end="1940", location=("Durham", "North Carolina", "United States")),
        ]),
        "Lorenz E. A. Eitner / Lorenz Eitner: Duke undergraduate education and Army-to-OSS chronology.",
        "No paid university position, editorial employment, or specific intervening Army assignment is established by the cited sources.",
        "Compared the preserved index row, Princeton memorial, and Stanford notice. Their shared Duke attribution supports student status, not work.")

    clark = dict(supplied_organization(db, "clark", "340698d7-b22b-5bc1-9bb7-c76f949fa36e", "Clark University"), key="clark")
    colorado = dict(key="colorado", canonical_name="Colorado State College of Education",
                    historical_name="Colorado State College of Education", organization_type="college",
                    sector="academia_and_research", city="Greeley", state_or_region="Colorado",
                    country="United States", active_dates="1935–1957 (under this name)",
                    normalization_notes="Renamed Colorado State College in 1957 and University of Northern Colorado in 1970, according to the university's institutional history. This is not Colorado State University.")
    add(136, 42, 220, [
        ("oct", DART_OCT, "Faculty Appointments", None, "Dartmouth Alumni Magazine", "1946-10",
         "Paragraph on English: Colorado graduation reported in 1936; Clark Ph.D. undated; Army captain", B),
        ("nov", DART_NOV, "With the Faculty", None, "Dartmouth Alumni Magazine", "1946-11",
         "English appointment paragraph: Colorado graduation reported in 1939, Clark graduate geography and OSS work in 1942–45", B),
        ("unc", UNC, "History and Traditions", "University of Northern Colorado Alumni Association",
         "University of Northern Colorado", None, "Our History: the historical institutional name and subsequent renamings", B),
    ], [colorado, clark], (
        "Van Harvey English", 220, "in_progress", 2, "high_confidence", ARCHIVAL, None,
        "The printed uncommon full name and captain grade match Dartmouth’s November account, which names his OSS geography and cartography work. The notices agree on both earlier academic institutions, but say 1936 and 1939 respectively for the Colorado graduation.",
        "Box 220: seek signed pre-service work history and dated entry or transfer papers. Compare both Colorado commencement years and Clark registrar or thesis records to date the education. Neither institution nor Dartmouth is established as a pre-OSS employer.",
        (), [
            result("colorado", "Colorado State College of Education", "Undergraduate student", "student", "high", B,
                   "Before 1942; graduation year disputed: 1936 or 1939", "documented_prewar",
                   "English studied at the Colorado State College of Education before his reported OSS service. October and November 1946 notices disagree on when he graduated.",
                   "Both reported years precede the November notice’s 1942 start of OSS service. No specific graduation year or paid position is assigned.",
                   ("oct", "nov"), ("unc",), location=("Greeley", "Colorado", "United States")),
            result("clark", "Clark University", "Graduate student in geography", "student", "medium", B,
                   "Chronology suggests pre-OSS graduate study; no enrollment date located", "temporal_relation_uncertain",
                   "Dartmouth reports graduate study in geography at Clark University and a Clark doctorate. The timing of his initial enrollment relative to OSS is not established.",
                   "The November account places the study before the narrative of OSS service but gives no enrollment or degree date. This is a qualified affiliation, not employment.",
                   ("nov", "oct"), location=("Worcester", "Massachusetts", "United States")),
        ]),
        "Van Harvey English / Van H. English: 1936 and 1939 Colorado education, Clark geography, and OSS/Army chronology.",
        "Neither year can be selected from the two notices; the 1946 Dartmouth appointment and post-OSS State Department work are not earlier employment.",
        "Read both consecutive Dartmouth notices and the University of Northern Colorado name history. Digital UNC yearbook collection returned HTTP 403; no yearbook page is counted as reviewed.")

    add(137, 18, 221, [
        ("sou", SOU, "Handeln med olja: betänkande med förslag", "1945 års oljeutredning",
         "Statens offentliga utredningar, SOU 1947:14; digital copy at lagen.nu", "1947",
         "Historical account of Bilägarnas Inköpscentral: separate Pennco and Nordbensin import facilities in the later 1930s", A),
        ("riksdag", RIKSDAG, "Första kammarens andra tillfälliga utskotts utlåtande nr 14",
         "Första kammarens andra tillfälliga utskott", "Sveriges riksdag", "1945",
         "Printed p. 1: Bensinaktiebolaget Pennco was invited to comment and did not submit an opinion", A),
        ("fraser", FRASER, "45-42: Foreign Funds Control, Press Release Regarding General License No. 32A",
         "Federal Reserve Bank of New York", "FRASER, Federal Reserve Bank of St. Louis", "1945",
         "Sweden list: four separately listed Norrköping entities, Pennco Bensin, Bilkol, Cistern and Garage", A),
    ], [], (
        "Eric S Erickson", 221, "in_progress", 2, "high_confidence", TEMPORAL, None,
        "Prior review links the indexed Swedish Eric S Erickson to CIA's account of OSS work and an exact-name Pennco director listing. Swedish government sources establish a Pennco fuel importer and separate Nordbensin in the later 1930s; the 1945 federal list distinguishes four Pennco companies. These company-level records do not establish which legal entity employed him or the timing of any transfer.",
        "Box 221 and Swedish pre-1942 corporate registrations: obtain dated evidence naming his exact role and company, and distinguish recruitment from later formal OSS assignment.",
        ("sou", "riksdag", "fraser"), []),
        "Eric S Erickson / Eric Siegfried Erickson / Edelt Siegfried Erickson: Nordbensin, Bensinaktiebolaget Pennco, distinct Pennco entries and early role dates.",
        "Corporate existence is not proof of a personal office, ownership, common ownership or the immediate pre-OSS predecessor. No new employer or expanded corporate alias is assigned.",
        f"Inspected Swedish petroleum report ({SOU}), Swedish Parliament committee report ({RIKSDAG}), and the New York Fed circular ({FRASER}). The existing medium-confidence Pennco own-business claim is neither replaced nor upgraded.")

    bundle = dict(bundle_version="b1265-active-followup-v1", reviewer="Before OSS: active in-progress follow-up")
    for field in ("sources", "organizations", "affiliations", "claims", "person_updates", "research_attempts"):
        bundle[field] = [item for part in parts for item in part[field]]
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
