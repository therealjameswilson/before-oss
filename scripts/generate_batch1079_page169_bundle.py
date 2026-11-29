"""Replay the remaining 34 first reviews on OSS index page 169."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1079-p169-"
OUTPUT = ROOT / "research/evidence-page169-gilder-gilstrap-review_batch-1079_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1079.csv"
DATA = """1|49374a6b-e821-58e0-94a7-61b6fc2bd9a9|Jackson H Gilder|272|Exact Jackson H. Gilder and initial-free wartime searches did not identify a linked record. Jackson Gilmore elsewhere on the same page is a separate filing, not a confirmed alias.
2|95e3ec86-32f7-594e-8cc7-6c1151be4b29|Lee S Gileno|272|Lee S., Lee, and surname searches in wartime contexts did not identify an item linking an employer to the S-initial filing. Surname and geographic matches do not establish identity.
3|d8cbfedd-7ad8-598f-ad23-06d8b248e919|Virginia Gilespie|273|The original single-l spelling is retained. An 1880 same-name census entry is generations too early; other Virginia Gillespie entries do not corroborate the OSS filing.
4|f896b0e9-de79-560b-8ebf-b7b99cf59bb6|Curtenius Gilette|273|A period photograph names Curtenius Gillette Jr. among the American Volunteer Ambulance Corpsmen sailing for France in 1940. Archival mission research identifies the distinctive name and lieutenant rank during the OSS years. No appointed pre-OSS Army posting is documented by these sources.
5|fadd95bb-23ff-592d-adbc-856a650455e6|Priscilla Gilette|273|A sorority journal published in February 1946 names a Priscilla Gilette in connection with Alpha chapter. That later notice does not establish a pre-OSS school, job or wartime identity. No connection to Curtenius is assumed.
6|9fba2e07-bb36-5ed6-8579-bf0f49784ede|Tonnes Gilje|272|Tønnes and Tonnes searches included Norwegian wartime sources and the similar New York record. The location and birth-year lead is an unproven namesake; no maritime employer or ship is assigned.
8|54e3653a-f086-5402-a6a1-be76e821a860|Neal Gilkyson|272|An obituary gives Smith College in 1942 and wartime research work at the War Department and Time for Neal Gilkyson Stuart Thorpe. It does not mention OSS or establish whether any employer preceded OSS. The modern singer Eliza Gilkyson is not used.
10|a53c2b67-aaea-59fe-a071-160740f17235|Joan B Gill|272|The B initial and wartime dates were checked to avoid much younger Joan Gill records. No period employer or independently linked wartime identity was established.
11|aae08cbe-fe6f-5746-8fe7-3d07f4641de2|Robert J Gill|272|Potential wartime Gill results do not agree on the J initial and another identifying field. No role from another Robert Gill or Robert Gills has been applied to this filing.
12|8d3e240c-7036-5535-af74-9c2a8fb6cd93|Stanton W Gill|273|Later records have a plausible same-name Stanton W. Gill, but provide neither a period role nor a verified wartime cross-reference. The W initial is retained.
14|5314531c-4594-5669-9f46-da0ce12e6289|Woodrow L Gill|273|Exact and variant searches did not identify a wartime source that confirms this L-initial filing. Other Woodrow Gill records are not evidence of the same employment history.
15|2b6457f0-bf31-566c-865c-589f0021853d|Spencer G Gill Jr.|273|A 1937 fraternity issue names Spencer G. Gill Jr.; a 1939 issue names Spencer G. Gill in a legal fraternity context. Neither independently links the indexed captain to the student records or names a law practice or employer. The older Spencer G. Gill is a separate lead.
16|88ad5461-a4b0-5841-8810-726de6e895ab|S Gilland Jr.|273|The only printed given-name information is S and Junior. Wartime records for higher-ranking officers with the surname are not sufficient to expand the initial or establish an earlier assignment.
17|ac36d48f-277b-5f5e-9f63-3e86eb2fab56|Thomas H Gillaugh|273|The period Dartmouth degree announcement and obituary document a Thomas Hugh Gillaugh, but not his OSS membership. The National Cash Register job in the obituary appears after the college sequence and is not projected backward.
19|941ffcf4-2daa-529b-b898-c4b1cced7e71|John F Gillen|273|The J. F. and full-name searches returned other Gillen service and burial records without a protected match or dated civilian role relevant to this entry.
20|8aa77072-400e-58d3-b9bd-61de97c3595a|Jeanette M Gillerman|273|A published obituary explicitly links full-name Jeanette M. Gillerman Pepper Bello, Wellesley economics and OSS Research and Analysis. Princeton's provenance record confirms the name forms. The Committee of One Thousand listing is from 1948, not earlier employment.
22|ad891414-926d-5c40-90d3-ce2099f1a13b|John D Gillespie|273|No located wartime military entry both corroborates the D initial and links to this filing. No same-name biography or later appointment is attributed.
23|2506cd33-fc04-5402-891a-032a82e15ac2|Joseph R Gillespie|273|Wartime officer and POW-list searches did not link a Joseph R. Gillespie to the indexed person. Contemporary namesakes and modern business filings do not establish his prior work.
24|ab4a3f5b-163e-590d-96c6-caaffc77738a|Keith B Gillespie|273|The named wartime searches yielded other Gillespies but did not verify the B initial and T-5 filing. The technician grade itself does not establish a specialty or civilian occupation.
26|13321213-7653-5a79-b2d3-3581336145ce|Lewis C Gillette|273|The Michigan 1940 census index gives a compatible name and initial only; no independent wartime crosswalk or verified occupation was established. Do not copy information for Gilette or other members of the surname.
27|cda1efd8-17be-5b7c-b1e2-052bd95eb684|James N Gilliam|273|James A. and James M. Gilliam wartime results are different initials. No independently linked James N. Gilliam record establishes employment for the indexed person.
28|12e91fe4-19b0-5604-97d0-ccd30f13dd9f|Richard Gillilard|273|The unusual Gillilard is clear in the original PDF. Gilliard and Gillillard variants brought up different or unlinked people; neither variation is accepted as an alias.
29|e1a79891-f4ae-5394-b91b-e793c0b78e6d|Helena A Gillis|273|The A initial and Helena/Helen search forms did not identify a verified wartime role or earlier employer. Do not merge with other Gillis names or remove the final a from the indexed given name.
30|0ae05732-b68e-5088-98f1-1daeb754c744|Margaret K Gillis|273|The K initial gives a compatible later name lead only. No period source corroborates both the candidate's identity and an earlier employer or role.
33|f3a4c1ce-e5a0-5701-8c34-793f05efc5c8|Garland Gillum|273|Gillum, Gillam and wartime unit searches brought up other first names and spellings. No original record ties any candidate to the uninitialed filing or names earlier work.
34|1674ee8b-d828-52af-b9ed-1890554bf5c0|Arthur H Gilman|273|Arthur H. Gilman and Gilman/Gillman variants were checked. Estate and other geographic leads do not identify this individual or demonstrate a job. Keep apart from Lloyd C. Gillman.
35|1ff2cbc5-97b2-5caf-9eb0-52e891b47db5|Daniel C Gilmartin|273|Unit history results contain other Gilmartin and Daniel C. names, not the required full name. Thomas J. Gilmartin Jr.'s separately matched occupation must not be transferred.
37|60461353-56a4-5ee8-ae43-39e9652ad7d9|William K Gilmer|273|The Maryland Guard material gives a William Francis Gilmer, not the K-initial name. Gilmore variants and later name leads do not establish a linked employer.
38|9059e395-d941-5c35-8f87-b921bca78dcd|Adrian T Gilmore|274|Neither the T initial nor an intervening wartime assignment was independently verified outside the index. Do not apply the documented work of other Gilmore personnel.
40|11e3ea0c-40ee-506d-bda3-d1a8f23c41c0|Howard B Gilmore|274|The submarine commander in the Navy personnel and award records is Howard Walter Gilmore, not the B-initial person indexed here. No cross-reference supports copying his Naval career into this profile.
41|9a30df80-18a6-50a4-be6e-04c82f61eec3|Jackson Gilmore|274|Searches returned an Andrew Jackson Gilmore from the Civil War and modern namesakes, not a period work record linked to the uninitialed OSS filing.
44|3424e045-4dc2-5e9a-9d60-0f95e7bc32fb|Maynard Gilroy|274|The publicly reported Maynard Mitchell Gilroy Jr. was born after World War II; he is not this indexed person. The older uninitialed namesake remains unverified and no job is attributed.
45|71840feb-485b-56d6-8ff6-d5ab40e74155|Richard A Gilson|274|Pennsylvania vital indexing and the slide-rule-industry lead do not provide a wartime identity bridge. Neither the name lead nor later technical authorship supports an earlier employer.
46|43bf7ca7-bc3c-5b2f-ba6d-171949f216df|Harold E Gilstrap|274|The nonshared Army match names Harold E. N. Gilstrap. Several same-name records concern later generations or later service. The E. N. crosswalk remains plausible rather than proven; no postal occupation is attributed."""
ROWS = {int(n): (pid, name, int(box), note) for n, pid, name, box, note in
        (line.split("|", 4) for line in DATA.splitlines())}
MATCH = {
    4: "The rare given name and same-sounding surname, the 1940 newspaper under Gillette Jr., and the archival table under Lieutenant Curtenius Gillette connect the volunteer and OSS entries. The printed original uses Gilette; no other Curtenius is merged.",
    8: "The uncommon pair of names and wartime research background make the obituary a plausible match, but no document ties her War Department work specifically to OSS or to Box 272.",
    20: "The obituary gives the same full initialed name and expressly names her wartime OSS division. An independent museum provenance record confirms the name forms.",
}
SEARCH_FORMS = {
    3: "Virginia Gillespie", 4: "Curtenius Gillette Jr.; American Volunteer Ambulance Corps; Glover; HS 9/584/7",
    5: "Priscilla Gillette; Gamma Phi Beta Alpha chapter", 6: "Tønnes Gilje; Norwegian wartime seamen",
    8: "Neal Gilkyson Stuart Thorpe; Smith College; War Department; Time", 15: "Spencer G. Gill, Jr.; legal fraternity; University of Virginia",
    16: "S. Gilland, Jr.; Gilland without initial", 17: "Thomas Hugh Gillaugh; Dartmouth College; wartime",
    20: "Jeanette M. Gillerman Pepper Bello; Wellesley economics; OSS Research and Analysis",
    26: "Lewis C. Gillette; Commerce Township 1940", 28: "Richard Gilliard; Richard Gillillard",
    29: "Helen A. Gillis", 34: "Arthur H. Gillman", 37: "William K. Gilmore",
    40: "Howard B. Gilmore; Howard Walter Gilmore; Navy personnel and medal records",
    44: "Maynard Gilroy; Maynard Mitchell Gilroy Jr.", 46: "Harold E. N. Gilstrap; wartime U.S. Army; postal occupation",
}
ACTION = {
    4: "Compare Box 273 with the 1940 Ambulance Corps roster, Army commissioning orders, and British SOE personnel file HS 9/584/7 for the timing and any intervening role.",
    5: "Compare Box 273 with dated chapter registers and earlier school or appointment records. Do not infer a relationship to the other Gilette filing.",
    6: "Verify Box 272 and original maritime crew lists under Tonnes and Tønnes before assigning a ship, shipping company or occupational status.",
    8: "Check Box 272 and wartime work appointment or transfer records for the chronology of Smith, the War Department and Time.",
    15: "Compare Box 273 rank and Army orders with the original law-school register. No civilian appointment or law employment has been identified.",
    17: "Compare Box 273 and Dartmouth wartime student records for the indexed identity and any placement before beginning the postwar business career.",
    20: "Check Box 273 and Wellesley's contemporary commencement register for exact dates; check university and federal hiring files for any appointment before OSS.",
    40: "Request Box 274 and match the protected field to a contemporary service record. Do not conflate Howard B. with Howard Walter Gilmore.",
    46: "Compare Box 274 with the original Army card and wartime postal personnel rosters before assigning a postal occupation or confirming the extra initial.",
}


def build_bundle():
    index = dict(official_sources()[0], key=P + "index", access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Boxes 272–274",
                 locator="PDF p. 169, selected printed rows, protected fields withheld")
    sources = [index] + [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("daily", "https://dai.mun.ca/PDFs/dailynews/DailyNews19400403.pdf", "The Daily News, April 3, 1940",
         None, "The Daily News, St. John's; Memorial University of Newfoundland Digital Archives Initiative",
         "1940-04-03", "Printed p. 11; press photograph caption identifies the four American Volunteer Ambulance Corpsmen sailing for France", C),
        ("glover", "https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf",
         "Historique 2ième GM: Infiltrations/exfiltrations en/de France (1940 à 1945)", "Marcel Treville",
         "Résistance Brest", "2024-12-31", "Table under September 11, 1944; Glover, Lieutenant Curtenius Gillette; includes a reference to NARA M1623, roll 6, vol. 3", C),
        ("gilkyson", "https://www.legacy.com/us/obituaries/legacyremembers/neal-thorpe-obituary?id=12993577",
         "Neal Gilkyson Stuart Thorpe obituary", None, "Legacy.com obituary archive", "2018",
         "Biographical paragraphs on Smith College and wartime research; no specific OSS appointment", C),
        ("gillerman", "https://www.legacy.com/us/obituaries/nytimes/name/jeanette-pepper-bello-obituary?id=51985045",
         "Jeanette M. Gillerman Pepper Bello obituary", None, "The New York Times; Legacy.com archive", "2017",
         "Opening biographical paragraphs; Wellesley economics, wartime OSS Research and Analysis and later career", C),
        ("princeton", "https://artmuseum.princeton.edu/art/collections/objects/44241", "Bead, object 2016-1295",
         "Princeton University Art Museum", "Princeton University Art Museum", None,
         "Provenance section; the full name is given in the 1970 transaction", B),
        ("gilmore", "https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/pers-us/uspers-g/h-glmore.htm",
         "Gilmore, Howard W., Commander, USN", "Naval History and Heritage Command", "U.S. Department of the Navy; HyperWar mirror", None,
         "Biographical text names Howard Walter Gilmore; different middle name from the indexed Howard B.", B),
    )]
    organizations = [
        dict(key="ambulance", canonical_name="American Volunteer Ambulance Corps",
             historical_name="American Volunteer Ambulance Corps", aliases=["AVAC"],
             organization_type="volunteer ambulance organization", sector="labor_nonprofit_and_religion",
             normalization_notes="This is the name printed in the 1940 caption; not a substitution for the separately documented British American Ambulance Corps."),
        dict(key="wellesley", organization_id="4d27bf23-407b-52dc-8d4a-5862f301b835", canonical_name="Wellesley College",
             historical_name="Wellesley College", aliases=["Wellesley"], organization_type="college", sector="academia_and_research",
             city="Wellesley", state_or_region="Massachusetts", country="United States",
             normalization_notes="Student attendance is kept separate from employment and does not make the college an employer."),
    ]
    affiliations, claims = [], []

    def link(slug, context=False, locator=None):
        return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)

    def add_claim(row, slug, claim_type, text, paraphrase, timing, conf, supports, context=(), aff=None):
        pid, _, box, note = ROWS[row]
        match = MATCH.get(row, note)
        pub = "published" if conf == "high" else "publish_qualified"
        key = P + slug
        if aff is not None:
            affiliations.append(dict(key=key, person_id=pid, identity_confidence="high_confidence",
                                     claim_confidence=conf, publication_status=pub, source_quality=C,
                                     research_notes=timing, **aff))
        claims.append(dict(key=key, person_id=pid, affiliation_key=key if aff else None, claim_type=claim_type, claim_text=text,
                           evidence_paraphrase=paraphrase, identity_match_assessment=match, temporal_assessment=timing,
                           source_quality=C, claim_confidence=conf, publication_status=pub, match_notes=match,
                           sources=[link("index", True, f"PDF p. 169 row {row}, Box {box}"),
                                    *[link(s) for s in supports], *[link(s, True) for s in context]]))

    add_claim(4, "gilette-ambulance", "other_pre_oss_affiliation",
              "In 1940 Curtenius Gillette Jr. sailed for France as a member of the American Volunteer Ambulance Corps.",
              "The period newspaper identifies him among the corpsmen about to sail for France. The later archive-based table records the lieutenant in wartime OSS work.",
              "The April 1940 newspaper establishes volunteer affiliation before OSS. It does not establish his next assignment or paid employment.",
              "high", ("daily",), ("glover",), dict(organization_key="ambulance", organization_name_as_found="American Volunteer Ambulance Corps",
                  relationship_type="volunteer", role_title="ambulance corps volunteer", date_precision="Documented April 1940; duration unknown",
                  pre_oss_temporal_basis="documented_prewar"))
    add_claim(8, "gilkyson-identity-lead", "identity",
              "The Smith graduate and wartime researcher Neal Gilkyson Stuart Thorpe is a plausible match.",
              "The obituary names Smith College and wartime research jobs, but it does not explicitly link her to OSS.",
              "The possible links must not establish an employer or dated affiliation for this index row before corroboration.",
              "medium", ("gilkyson",))
    add_claim(20, "gillerman-wellesley", "other_pre_oss_affiliation",
              "Jeanette M. Gillerman studied economics at Wellesley College before OSS.",
              "Her published obituary supplies the prewar education and explicitly records wartime OSS service. Princeton's museum records confirm the complete name.",
              "The obituary places the degree before her wartime OSS role. Exact attendance dates and a pre-OSS employer are not established.",
              "high", ("gillerman",), ("princeton",), dict(organization_key="wellesley", organization_name_as_found="Wellesley College",
                  relationship_type="student", role_title="economics student", date_precision="Degree before wartime service; exact year not independently verified",
                  pre_oss_temporal_basis="documented_prewar"))
    add_claim(40, "howard-gilmore-name-exclusion", "identity",
              "The Navy's biographical record concerns Howard Walter Gilmore, not an established match to this B-initial filing.",
              "The Navy biography supplies a different middle name. It is retained solely to document why the namesake was not used.",
              "The Navy chronology is not attributed to the indexed person.", "medium", ("gilmore",))

    updates, attempts = [], []
    for row, (pid, name, box, note) in ROWS.items():
        action = ACTION.get(row, f"Compare Box {box} with a dated military, employer or institutional record before assigning identity or a prior role.")
        confidence = "high_confidence" if row in (4, 20) else "probable" if row in (8, 46) else "ambiguous"
        updates.append(dict(person_id=pid, identity_status=confidence, identity_evidence=MATCH.get(row, note),
                            research_status="requires_archival_review" if row in (4, 20) else "needs_identity_review",
                            manual_review_required=confidence != "high_confidence", archival_review_priority="high", next_action=action,
                            name_variants=(["Curtenius Gillette Jr."] if row == 4 else ["Jeanette M. Gillerman Pepper Bello"] if row == 20 else None)))
        checked = {3: 2, 4: 3, 5: 2, 8: 2, 15: 3, 17: 3, 20: 4, 40: 2, 46: 2}
        rejected = {3, 5, 6, 8, 15, 16, 17, 20, 23, 26, 27, 37, 40, 41, 44, 46}
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index PDF p. 169/{row}: "{name}" with OSS, wartime, 1940–44, and occupation; searched variants/terms: {SEARCH_FORMS.get(row, name)}.',
                             query_variant_type="exact_name_wartime_archival_and_occupation_discovery",
                             started_at=DATE + "T04:13:29-05:00", completed_at=DATE + "T04:18:37-05:00",
                             outcome="source_reviewed", sources_reviewed=checked.get(row, 1),
                             candidate_sources_rejected=int(row in rejected), rejection_reasons=note if row in rejected else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1079-page169-v1"))
    return dict(bundle_version="batch-1079-page169-v1", reviewer="Before OSS page 169 reviewer", sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    results = build_bundle()
    EvidenceBundle.model_validate(results)
    OUTPUT.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", "284ca63f-67d6-561d-80b9-e36141ad9650", "plausible",
                         ROWS[46][3], "Before OSS page 169 reviewer", "army-page169-v1"))
