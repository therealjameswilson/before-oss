"""Review page 214 leads without projecting unresolved employment claims."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1124-p214-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page214-closing_batch-1124_2026-11-30.json"
HOLTSMAN = "e0f44779-2c3c-5ca9-8e1b-ffdda830a0a3"
HOMBERGER = "a4f7b3ba-11dc-5383-9b21-349bbd031cb8"
HONDA = "7636fb35-78a1-5a04-9504-db66577e9773"

# Exact indexed name plus discovery variants; these are not published aliases.
ROWS = """4|344|3e030e0f-a3f8-5ffd-89b4-01253046abc2|Edgar A. Holt / Edgar Holt|ambiguous|Two Army name comparators have different dated entries and civilian codes; no protected linkage is established. Neither code is transferred.|-|Use the original jacket for an independent service or geographic identifier.
5|344|65a0832b-b9fe-59cc-9f53-f47e4e352d7c|Elizabeth M. Holt / Elizabeth Holt|unresolved|Discovery turned up a modern academic namesake. Shared initials and surname do not establish wartime identity or employment.|-|Confirm the expanded initial and appointment location before returning to directories.
6|344|bc3ba272-49fe-59fe-a7e8-167c11d3c012|Everett A. Holt / Everett Holt|unresolved|Exact and shortened wartime searches did not isolate a dated occupation with a second identifier that can be compared to this filing.|-|Extract branch, place and an additional identifier from the jacket.
8|345|ce5e1d0b-1764-50c9-8270-02ce0d151f0b|Hillery Holt / Hillery E. Holt|ambiguous|One expanded-name Army comparator is already consistent with the separate numbered Hillery E. Holt index row. This unnumbered line cannot inherit its civilian category.|-|Compare both Box 345 jackets and look for an original index cross-reference before merging.
9|345|e3c2b43c-ae8d-5576-9ad4-bd49f6e1110c|Lalia Holt / Lalia Holte / Lalia Holtz|unresolved|Exact and alternate discovery did not establish a dated occupation for the printed name; unrelated OCR co-occurrences were not treated as candidates.|-|Read the original signature and identify a locality before another newspaper search.
10|345|86a751fa-1d60-5e44-bc42-b7cdeb6a3b2e|Lamar Holt / L. Holt|ambiguous|The 1942 Branford Review names a Lamar Holt in a social item, not an occupation. Nothing in it links the person to this OSS filing.|branford|Check the first assignment and a wartime locality before using Connecticut directories.
11|345|05b9451a-7629-5488-b907-8888ab5fc3bd|Leila M. Holt / Leila Holt|unresolved|Wartime and obituary discovery did not provide a second identifier or a dated earlier employer for this filing.|-|Confirm the middle name and locality before matching directory listings.
12|345|32cf22d5-acca-53d9-a52a-c69b9f371180|Norwood C. Holt / Norwood Holt|unresolved|Wartime and occupation discovery returned unrelated Norwood place names and other Holt people, not a corroborated name and employer.|-|Locate an appointment or town keyed to the original jacket.
13|345|d1e90bb6-8ad4-5d9a-8c76-5cc10f71a359|Sgt. Melvin E. Holte / Melvin Holte|ambiguous|Enlisted Army comparisons did not confirm the protected index value. Results for Melvin D. Holte and unexpanded Melvin Holte do not corroborate the indexed E initial and grade.|-|Confirm the initial and enlistment in the original record before assigning any Army occupation.
17|345|07e8225c-25b8-5c2d-8fbd-b6ffa554ab39|Donald C. Holtz / Donald Holtz|ambiguous|The 1942 full-name Army entry lacks a protected match to the indexed line. Its clerical code cannot be assigned here.|-|Compare enlistment date, branch and a second identifier in the jacket.
18|345|27109990-e8cf-5a45-ae76-34e403a84813|Irving Holtz / Irving Holz|ambiguous|Two exact-name Army candidates have different birth-year fields and different entry dates. Neither agrees on the protected value; neither civilian category is used.|-|Compare the original military branch, prior assignment and identifier with both candidates.
19|345|ab77730b-d187-5740-bc3b-fb50a751cf7c|Mary C. Holtz / Mary Holtz|unresolved|Exact-initial and shortened searches produced no employer independently tied to this filing. Do not transfer results for the Mary R. Holtz row.|-|Establish full name and workplace locality from this jacket separately.
20|345|badd0296-b9aa-5874-b791-fbd4b93ead19|Mary R. Holtz / Mary Holtz|unresolved|Discovery supplied no wartime biographical bridge. Similar spelling and adjacent archive placement are not evidence for grouping with Mary C. Holtz.|-|Verify the initial and an independent identifier from this jacket.
22|345|e0658301-0347-55a1-8978-99d1c044efc7|Edward J. Holway / Edward J. Holway Jr. / Edward Holway|ambiguous|A Foreign Service list documents Edward J. Holway Jr. in the 1950s. The suffix and later appointment do not link him to the unsuffixed OSS line or identify earlier employment.|fsj55 congress54|Verify suffix and appointment chronology; check a contemporary register with a wartime service history.
23|345|045db4f8-e0e6-5257-94ee-41eef55de62c|T/3 Dusan Holy / Dušan Holý|ambiguous|The exact-name Army comparison dates to June 1946 and does not give a protected match. The later Czech ethnologist was born in 1933 and is not supported as the indexed wartime technician.|brno|Check earliest military assignment; do not backdate a 1946 Army category.
24|345|4bfd3cc2-f8c3-5233-8ea4-b502554d0ccd|Hans Holzer / Hans Holzman|ambiguous|The later author and parapsychologist is a namesake lead. No independent wartime record ties that biography or an earlier employment to the OSS entry.|-|Locate a wartime posting and original signature before checking the later author's career.
26|345|6547e580-2aae-516c-8e02-b49b95b88e5d|Adam Holzmiller / Adam Holzmüller / Adam Holzmuller|unresolved|Spelling expansions and wartime discovery did not establish a contemporary occupation or corroborating identifier.|-|Check the jacket for signed spelling, date and jurisdiction.
27|345|a3ba4b14-7e86-542f-86ba-ce56b7dd20e4|Sin T. Hom / Sin Hom / Hom Sin T.|ambiguous|The October 1942 Army name comparator lacks an independent linkage. No school or student assignment is inferred from its code.|-|Confirm name order and service linkage before a school or unit search.
29|345|f0918fe9-3536-5f2c-94c7-6f109a6f353c|Elizabeth B. Homberger / Elizabeth Homberger|unresolved|Discovery returned other same-surname records without the indexed middle initial and independent OSS linkage. No affiliation is borrowed from Ludwig M. Homberger.|-|Use this jacket to establish name and wartime locality independently.
31|345|5d50a04d-d3d8-5b50-874b-ae10ec228d7e|David Homer Jr. / David Homer / Homer, David Jr.|unresolved|Some discovery hits invert David and Homer; they are not evidence for this suffix-bearing filing. No independently linked occupation was found.|-|Confirm the suffix and locality in the archival jacket.
34|345|d9cec8d6-9bc8-52aa-8463-5d9c20154d5c|Stanley J. Honan / Stanley Honan / Stanley J. Homan|unresolved|No exact protected Army bridge was found. Similar military results with different surnames cannot establish his assignment or occupation.|-|Compare the original signature and branch with military records.
36|345|8d63845b-67c4-545a-95ab-8851e09c33e8|Rosaline Honerkamp / Rosalind Honerkamp / Rosaline Honercamp|unresolved|Spelling and given-name variants surfaced unrelated names, not a contemporary occupation independently connected to Rosaline.|-|Confirm the given name and locality in the jacket before expanding the directory search.
38|345|235ade2c-36ae-55ab-9e27-3c2b7910b7ed|Joseph Y. Honeycutt / Joseph Y. Huneycutt / Joseph Honeycutt|unresolved|This filing does not share the indexed initial or box of Joe B. Honeycutt. Broader Yancy and wartime discovery did not establish a second identifier.|-|Seek expanded middle name and local or service evidence; do not join the Joe B. filing.
41|345|faf5358a-338f-5639-9dbc-c972405b703a|Richard Y. Hong / Richard Hong / Hong Richard Y.|unresolved|Modern namesakes and different-initial military records do not establish a wartime match. No occupation is assigned.|-|Confirm the earliest assignment and a contemporaneous place or service identifier.
44|345|cc67950f-49e8-52cc-9271-632ae280697c|Vorda M. Honnold / Vorda Honnold|probable|The Foreign Service Journal identifies a new appointee from Nebraska in 1951. It does not date earlier work or say she served in OSS. A later Smithsonian donation is not employment.|fsj51 smithsonian|Seek a service chronology or biographic register tying the 1951 appointee to the wartime filing.
45|345|e4143557-9a58-52e8-ae6b-2a76e1eedddf|Robert C. Honomichl / Robert C. Honomichel|ambiguous|A legacy roster compilation lists the alternative surname in a 1946–49 entry. No protected Army bridge or signed wartime record was verified. The later association cannot establish his earlier work.|legacy|Check a contemporaneous roster and the OSS jacket for spelling and pre-service chronology.
46|345|5f2bab73-fe61-574c-927b-1e6c88b15e16|Gene A. Honor / Gene Honor|ambiguous|The full-name Army comparator is dated October 1945 after the OSS dissolution date and is not linked by the protected value. Its category is not backdated.|-|Check the original appointment and earlier military records before using the late Army entry."""

MATERIALS = (
    ("cia-draft", "https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0004.pdf",
     "CIA and Nazi War Criminals and Collaborators, draft working paper", "CIA History Staff", "CIA FOIA Electronic Reading Room", None,
     "Printed pp. 17–18, nn. 39–40: Holtsman biography, Army entry and OSS position form", B),
    ("cia-cold", "https://www.cia.gov/readingroom/docs/STUDIES%20IN%20INTELLIGENCE%20NAZI%20-%20RELATED%20ARTICLES_0015.pdf",
     "Cold War Allies: CIA's Relations with Ukrainian Nationalists", "Kevin C. Ruffner", "CIA FOIA Electronic Reading Room", None,
     "Printed p. 20, n. 3: Boleslav A. Holtsman personnel file and oral history", B),
    ("au", "https://www.american.edu/cas/news/how-au-aided-refugee-scholars-from-nazi-germany.cfm",
     "How AU Aided Refugee Scholars from Nazi Germany", "Patty Housman", "American University", "2023-05-04",
     "Ludwig Homberger section; AU archive-based account of railroad work and the 1939 lectureship", B),
    ("nypl", "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf",
     "Emergency Committee in Aid of Displaced Foreign Scholars records", "New York Public Library", "New York Public Library",
     None, "Box 74, folder 14, Ludwig M. Homberger, 1936–1941", A),
    ("transport", "https://www.bsb-muenchen.de/mikro/lit146.pdf",
     "Post World War II Foreign Policy Planning, 1939–1945: Bibliography of Documents", None, "Bavarian State Library digital collections",
     None, "Transport Memo 18, 463-18; Nov. 27, 1943 discussion; transcript dated Dec. 30, 1943", B),
    ("rail", "https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/december-19-1931-518541/fulltext",
     "Commercial and Financial Chronicle, vol. 133 no. 3469", None, "Federal Reserve Bank of St. Louis, FRASER",
     "1931-12-19", "Report on the Basle committee: identifies Ludwig Homberger as a German railways director", C),
    ("wra", "https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01311/pdfa/01311-00023.pdf",
     "War Relocation Authority occupational inventory", "War Relocation Authority", "Minnesota Historical Society", "1943-02-08",
     "Printed p. 54, entry 1272; earlier Railway Express employment, unrelated personal details omitted", A),
    ("mis", "https://java-us.org/wp-content/uploads/2023/09/7.pdf",
     "Military Intelligence Service Registry Merged (alphabetical)", None, "Japanese American Veterans Association", None,
     "Entry 2343, Kusuo Honda, civilian faculty; dates not established by the entry", B),
    ("fsj51", "https://afsa.org/sites/default/files/fsj-1951-04-april_0.pdf", "The Foreign Service Journal, April 1951",
     None, "American Foreign Service Association", "1951-04", "Zurich consular report, arrivals", C),
    ("fsj55", "https://afsa.org/sites/default/files/fsj-1955-01-january_0.pdf", "The Foreign Service Journal, January 1955",
     None, "American Foreign Service Association", "1955-01", "Foreign Service list, Edward J. Holway Jr.", C),
    ("congress54", "https://www.congress.gov/83/crecb/1954/12/02/GPO-CRECB-1954-pt12-15-1.pdf",
     "Congressional Record, Senate, December 2, 1954", "United States Senate", "Library of Congress", "1954-12-02",
     "Foreign Service appointments, Edward J. Holway Jr. of Ohio", A),
    ("smithsonian", "https://sova.si.edu/record/naa.ms364394", "Two volumes of Chinese stories", "National Anthropological Archives",
     "Smithsonian Institution", None, "NAA.MS364394, custodial history, later donor only", B),
    ("branford", "https://www.hagamanlibrary.org/wp-content/uploads/2017/02/1942-09-24.pdf",
     "The Branford Review, September 24, 1942", None, "Hagaman Memorial Library", "1942-09-24",
     "Social item mentioning Lamar Holt; no employer", C),
    ("brno", "https://encyklopedie.brna.cz/home-mmb/?acc=profil-osobnosti&load=25727",
     "Dušan Holý: Profil osobnosti", None, "Encyklopedie dějin města Brna", None,
     "Birth year and academic career of the younger namesake", B),
    ("legacy", "https://www.pwcva.gov/assets/2021-07/PWR_1-2003.pdf",
     "Prince William Reliquary, vol. 1", None, "Prince William Public Libraries", "2003",
     "Roster entry Honomichel/Honomichl, Robert C.; period 1946–1949, not a wartime affiliation", B),
)

HOLTSMAN_ID = ("The CIA history names Boleslav A. Holtsman and gives his OSS translator and case-officer roles. "
               "The institutional account identifies his OSS position form and personnel file. These together establish "
               "a strong bridge to the distinctive full indexed name without claiming a protected Army match.")
HOLTSMAN_ARMY = ("The CIA draft dates his Army entry to 1942 before describing his OSS work in Europe. "
                 "It does not give his first unit, date of transfer, or immediate predecessor posting.")
HOLTSMAN_CHURCH = ("The biography places the Lutheran ordination after his 1931 return and before describing his Army entry. "
                   "The precise ordination date, employing congregation and any actual paid ministry were not established.")
HONDA_ID = ("The occupational inventory and military-intelligence registry record the distinctive exact name. "
            "Neither independently identifies the unnumbered OSS filing; civilian language-school service is not itself OSS service.")
HONDA_TIME = ("The 1943 inventory names intermittent Railway Express work beginning in 1933. It does not state "
              "the end date or establish the relationship to OSS. The employment is held on the candidate, not the public profile.")
HOMBERGER_ID = ("American University's archival account gives the indexed name and rail expertise, corroborated by his "
                 "1943 transport discussion and the NYPL file. A later obituary search hit suggests OSS work but its "
                 "article was not inspectable here. An original wartime personnel or assignment record is still needed.")
HOMBERGER_TIME = ("The university account dates the lectureship offer to 1939 and reports that he taught there. The "
                   "earlier rail directorship is independently documented in December 1931. Neither is established as immediate.")


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 344–345",
             locator="Printed p. 214; protected fields withheld"),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; page 214 comparative search"),
    ]
    sources.extend(dict(source(P+k, u, t, a, r, d, l, q), access_date=DATE) for k,u,t,a,r,d,l,q in MATERIALS)
    people, attempts, affiliations, claims = [], [], [], []

    def review(row, box, pid, name, identity, note, extras, step, status=None, outcomes="source_reviewed"):
        action = f"Review Box {box}. {step}"
        if status is None:
            status = "requires_archival_review" if identity == "unresolved" else "needs_identity_review"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
                           manual_review_required=True, next_action=action,
                           archival_review_priority="medium" if identity == "unresolved" else "high"))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 214/{row}, Box {box}: {name}; exact/variant OSS, wartime and occupation discovery; '
                             f'index and Army comparison; additional reviewed sources: {", ".join(extras) if extras else "none"}.',
                             query_variant_type="page214_exact_variant_and_archival_referral", attempt_number=1,
                             started_at=DATE+"T00:33:27-05:00", completed_at=DATE+"T00:45:30-05:00",
                             outcome=outcomes, sources_reviewed=2+len(extras), research_notes=note,
                             next_action=action, research_agent_version=VERSION))
        if outcomes == "source_reviewed" and identity not in ("high_confidence", "confirmed"):
            attempts[-1].update(candidate_sources_rejected=0, rejection_reasons=note)

    for line in ROWS.splitlines():
        row,box,pid,name,identity,note,extras,step = line.split("|")
        review(row,box,pid,name,identity,note,tuple(extras.split()) if extras != "-" else (),step)

    review(16,345,HOLTSMAN,"Boleslav A. Holtsman / Bill Holtsman","high_confidence",
           HOLTSMAN_ID+" "+HOLTSMAN_ARMY+" "+HOLTSMAN_CHURCH,("cia-draft","cia-cold"),
           "Check first unit, OSS transfer date and any congregation or other civilian employer.", "requires_archival_review")
    review(30,345,HOMBERGER,"Ludwig M. Homberger / Ludwig Maximilian Homberger","probable",
           HOMBERGER_ID+" "+HOMBERGER_TIME,("au","nypl","transport","rail"),
           "Retrieve the OSS jacket; compare American University appointment files and the dated 1943 transport memo.", outcomes="candidate_found")
    review(35,345,HONDA,"Kusuo Honda / Kusuo Kay Honda","probable",HONDA_ID+" "+HONDA_TIME,("wra","mis"),
           "Verify the transition between earlier work, military language instruction and any OSS role.", outcomes="candidate_found")

    def record(key, pid, relationship, org, role, year, dates, identity, timing, refs, *,
               quality=B, published="needs_review", temporal="documented_prewar", organization_key=None):
        full_key = P+key
        high = pid == HOLTSMAN
        confidence = "high" if high else "medium"
        affiliations.append(dict(key=full_key, person_id=pid, relationship_type=relationship, organization_name_as_found=org,
                                role_title=role, start_date=year, date_precision=dates,
                                pre_oss_temporal_basis=temporal, identity_confidence="high_confidence" if high else "probable",
                                publication_status=published, claim_confidence=confidence, source_quality=quality,
                                research_notes=timing,
                                **({"employer_name_status":"named"} if relationship == "employment" else {}),
                                **({"organization_key":organization_key} if organization_key else {})))
        claims.append(dict(key=full_key+"-claim", affiliation_key=full_key, person_id=pid,
                           claim_type="other_pre_oss_affiliation", claim_text=f"{role} — {org}. {timing}",
                           evidence_paraphrase=timing, identity_match_assessment=identity, temporal_assessment=timing,
                           publication_status=published, claim_confidence=confidence, source_quality=quality,
                           match_notes=identity, sources=[dict(source_key=P+s, support_type="supports" if support else "context_only")
                                                         for s,support in refs]))

    record("holtsman-army", HOLTSMAN, "military_assignment", "Army", "Entered the United States Army", "1942",
           "Army entry year only; unit not stated", HOLTSMAN_ID, HOLTSMAN_ARMY,
           (("cia-draft",True),("cia-cold",False),("index",False)), published="published",
           organization_key=P+"army-org")
    record("holtsman-ordination", HOLTSMAN, "professional_affiliation", "Lutheran Church", "Ordained Lutheran minister", None,
           "Ordination not precisely dated", HOLTSMAN_ID, HOLTSMAN_CHURCH,
           (("cia-draft",True),("cia-cold",False),("index",False)), published="publish_qualified",
           temporal="temporal_relation_uncertain")
    record("homberger-au", HOMBERGER, "employment", "American University", "Lecturer", "1939",
           "Year of offer; no day or end date established", HOMBERGER_ID, HOMBERGER_TIME,
           (("au",True),("nypl",False),("transport",False),("index",False)))
    record("homberger-rail", HOMBERGER, "employment", "German National Railroad Company", "Railroad executive", None,
           "Observed as director in 1931; tenure not delimited here", HOMBERGER_ID, HOMBERGER_TIME,
           (("au",True),("rail",True),("transport",False),("index",False)))
    record("honda-railway", HONDA, "employment", "Railway Express", "Intermittent Railway Express work", "1933",
           "Earliest year reported; end date unknown", HONDA_ID, HONDA_TIME,
           (("wra",True),("mis",False),("index",False)), quality=A, temporal="temporal_relation_uncertain")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 214 closing reviewer", sources=sources,
                organizations=[dict(key=P+"army-org", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",
                                    canonical_name="United States Army", historical_name="United States Army",
                                    organization_type="military branch", aliases=["U.S. Army", "Army of the United States"],
                                    sector="military", country="United States",
                                    normalization_notes="Military assignment remains distinct from civilian employment.")],
                person_updates=people, research_attempts=attempts, affiliations=affiliations, claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
