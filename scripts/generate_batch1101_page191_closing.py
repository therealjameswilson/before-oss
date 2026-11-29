"""Rebuild the remaining 30 reviewed dispositions for printed OSS index page 191."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1101-p191-close-"
VERSION = "before-oss-b1101-p191-close-v1"
OUTPUT = ROOT / "research/evidence-page191-closing_batch-1101_2026-11-29.json"
HAMLISCH = "2b7e7e08-81d5-522d-8053-3b63b00784c7"
HAMLISCH_IDENTITY = (
    "The distinctive full name and nonshared protected comparison field agree between the OSS index and the North Dakota "
    "veterans roster. The 1940 campus newspaper and the Jewish Museum in Prague independently describe a Robert Hamlisch "
    "of the same generation in the United States after leaving Czechoslovakia."
)

# A is archival follow-up; I requires a stronger identity bridge; P is a
# probable namesake candidate without enough evidence to publish an attribution.
OTHER = """2|f4e72c97-5f41-5d1d-9ba0-940da50c0b7f|William Graha Hamilton|309|I|William Graha and William Graham Hamilton, W. G. Hamilton, captain, military gazettes and civilian occupation|The PDF reads Graha. Full Graham is a search variant, not a correction. Allied and American Hamilton listings do not match the indexed captain by two additional identifiers; do not infer branch or employer.|
3|132c5be3-cbb7-535e-a7b6-f861dea9dca6|Jean Renee Hamion|309|I|Jean Renée, Jean René, Jean-René and Jean Hamion; French resistance file index and earlier work|The French defense archive index has a Charles Hamion file, a differing given name. Period returns include Hamon and Hamig, not an independent match to Jean Renee. Nationality and earlier work are unassigned.|french-files
5|8e2da00f-b321-5b56-a07b-89f49ad7b832|Paul Kirby Hamlin|309|A|Paul Kirby, Paul K. and P. K. Hamlin; wartime service and period directory or employment search|Other Paul Hamlins and institutional place-name results do not independently corroborate the indexed middle name. No civilian employer is attributed.|
7|9d07eec3-7453-5d85-9317-3819f4907694|Edward B. Hamm|309|I|Edward B., E. B. and Edward Barton Hamm; Georgia Tech, period sport pages and wartime service|Georgia Tech's yearbook identifies an Edward Barton Hamm. The yearbook proves a student candidate, not his correspondence to this filing or any employer. The corpus has no independent wartime bridge to the athlete.|hamm-yearbook,hamm-hall
8|416bf15f-eab0-53ca-b953-af22c9f48748|Paul R. Hamm Jr.|309|I|Paul R., P. R., and Paul Hamm with and without Junior, regional wartime and period occupation sources|The results include an Army artillery veteran with a different given name and several other Hamm military records. The posted employers are later or do not belong to this initial and suffix.|
10|69a8535b-2555-56e7-90d7-87b0027c640d|Henry Hammar|309|I|Henry Hammar, H. Hammar and Henry Wollmar Hammar, US and Swedish occupational and wartime lookup|A historical Swedish-American candidate adds the names Wollmar or Wolmar. There is no independent file link. The civilian index designation is not a job title; neither the engineer label nor national origin is assigned.|
12|ceea974b-e521-5ef9-8d79-7ca939fa5bf4|Robert Eugen Hammer|309|A|Robert Eugen and Robert Eugene Hammer, R. E. Hammer, earlier work and civilian or wartime records|Searches return differently initialed, truncated, or later Robert Hammer names. The printed Eugen remains unchanged; no occupational attribution follows from a similar name.|
14|843406d6-bff1-50aa-983b-14ecec54be41|Paul Hammershoi|309|I|Paul, Poul and P. Hammershoi, Hammershøi and Hammershøj, wartime type of captaincy and period work|Danish reference results largely concern different Hammershøi and Hammershøj names or a place. The diacritic and given-name forms are search variants only. Captain does not by itself establish the person's country or branch.|
15|29b9f82d-d973-5fb1-ad64-4faf4d8936bc|Bessie Hammet|309|A|Bessie Hammet, Hammett and B. Hammet, wartime employment and period civic directories|Regional directories and surname variants yield other Hammetts or family-name occurrences without another identifying detail. A specific prewar role is unassigned.|
16|3cd87aac-9347-548c-ae97-19a4ab3f009e|James C. Hammet|309|I|James C., J. C., Hammet and Hammett, military service and 1940–44 occupational sources|Other period directories and military records with similar names do not corroborate C and the indexed person independently. Do not borrow the nearby James T. candidate or occupation.|
19|2c09d8a6-feab-5c5f-89d9-2e564324b8bf|Bernard Hammon|309|I|Bernard, B. Hammon and Hammond; WWII records and earlier civilian occupation|Searches with Hammond returned other service and family records; neither an independent link nor an extra D in the index can be established. No former employer is attributable.|
20|958e35ac-e430-5df5-b89d-a946d4e7683e|Carl L. Hammond|309|I|Carl L., C. L. Hammond, Army or other service and earlier work, 1941 regional directory comparison|Period results on other Carl and Hammond combinations do not supply the second identity clues needed for this name. Similar service listings are not job evidence.|
21|69415b1e-55ef-557d-b7d4-f72d21d4ce02|George F. Hammond|309|I|George F., G. F., George Hammond; early occupational directories, wartime OSS and presidential-library discovery|An uninitialed Hammond in later political correspondence and different-initialed period candidates do not link this F filing. No transfer or employer follows.|hammond-nixon
22|1432645c-a5f1-56b2-8e01-4d04f35b34ee|Hampton B. Hammond Jr.|309|A|Hampton B., H. B. and Hampton Hammond with and without Junior; wartime and period business sources|Hampton street, locality, and surnames are not corroboration of the given-name element. Similar Hammond listings do not establish both B and the suffix.|
25|7bf15748-5373-5aea-abab-8eae67ac0d06|Edith Hammonds|310|I|Edith and E. Hammonds or Hammond, WWII civilian work and regional records|The longer-surname variant occurs in family discovery without a dated institutional bridge. Other Edith Hammond records do not independently link to Box 310.|
28|1137e288-df33-5f90-a6ea-c7cda2662015|Reynold Marvi Hamrin|310|I|Reynold Marvi, Reynold Marvin and Reynold M. Hamrin, wartime enlistment and earlier occupation|The index visibly reads Marvi. Genealogical results suggest Marvin, but provide no independently documented wartime linkage and employer. Preserve Marvi as printed.|
29|8f9254bd-fc7c-51b9-8e8a-6c9d7cca10f4|Clara G.P. Han|310|A|Clara G.P., Clara G. P., C. G. P. and Clara Han, wartime personnel and earlier occupational searches|Press and archive hits separate the Han and Clara elements or fail to corroborate the two initials. No nationality, military classification, or prior work is inferred from the name.|
30|7878d213-55d0-515e-ae50-309bdd6b1194|Harold Milton Hanaford|310|I|Harold Milton, Harold M. and Harold Hanaford, period Army and employment discovery|A sports-history namesake uses a different middle initial and concerns a later career. Regional surname sources do not tie Harold Milton to a period employer.|hanaford-racing
35|311f9f39-b9c9-57d0-b6af-857833a98cc6|Adele V.A. Hancock|310|A|Adele V.A., Adele V. A., A. V. A. and Adele Hancock, period directories or wartime occupation|Unrelated Hancock County and uninitialed records do not reproduce the indexed initials or provide independent wartime evidence. No expansion or employer is assigned.|
36|c83d7606-1cbb-5475-b441-eec5ea80a81f|Caroline Hancock|310|I|Caroline, C. and Caroline E. Hancock, wartime civilian employment and archival records|Candidates include a recent curator and an earlier namesake from before the OSS generation. The unclear indexed identity bars transfer of either role or a middle initial.|hancock-curator
37|1dd91369-a235-515f-a19b-aa878ceb09c7|Carolyn E. Hancock|310|A|Carolyn E., C. E. and Carolyn Hancock, agency publications and 1940–42 employment|Other Carolyn and Caroline entries and unrelated official documents do not reproduce the E initial with a reliable matching role. The two adjacent personnel rows remain separate.|
38|7982acd0-e356-5e4f-9d69-4e64f64d2dc0|Jeanie R. Hancock|310|A|Jeanie R., Jean R. and J. R. Hancock, wartime Federal sources and period work|Official-collection and other period returns did not corroborate the R initial and a dated role. Jean is a discovery variant, not a correction.|
40|1d0d251b-6846-5c05-bb4f-b728d0d75c8e|Stoddard Hancock|310|I|Stoddard and S. Hancock; Darien municipal history, wartime personnel and prior occupation|A 1935 Darien history names a Stoddard Hancock as a property owner. It does not establish his occupation or a bridge to the index. The nearby newspaper ownership in that source belongs to another person.|hancock-darien
41|987a8fd0-3a95-5cd3-a73c-413b4b77e0ba|Louis A. Hancotte|310|I|Louis A., L. A. Hancotte and Louis Hancotte, French and Belgian period military and occupational resources|The local-press business figure has a different middle name and was a child during the war. The Belgian military listings involve different full names. Neither the later employer nor a country is assigned.|hancotte-obit
42|01594d74-34e1-509c-8a06-2c726ad04787|Chester C. Hand Jr.|310|I|Chester C., C. C. Hand and expanded given-name variants, with and without Junior, military and period records|A 1950s newspaper identifies a minister by this name and suffix, but it is too late to establish pre-OSS work and lacks another identity link. No religious employment is attributed.|hand-1957
43|a9bff3a6-616b-56a6-a6a9-aebb082f56d6|Edward Smith Handy|310|P|Edward Smith or Edward Smith Craighill Handy, E. S. Craighill Handy, Bishop Museum records and earlier work|The museum attributes 1920s fieldwork to E. S. Craighill Handy. An obituary links the fuller name to museum work, Yale teaching and later farming, but neither source bridges Craighill or a contemporaneous service clue to the Box 310 filing. Earlier appointments remain unassigned.|handy-museum,handy-obit
44|29501891-4aeb-5b43-816e-e30e7aee269b|Frank G. Handy|310|I|Frank G., F. G. and Frank Handy, wartime context, Navy and earlier employment|Military and occupational results include other Frank Handy names but no independent match to G and the protected comparison field. No relation to the nearby Handys is assumed.|
45|972cf20b-4ed8-5884-b0af-9632d4d574b1|John T. Handy Jr.|310|I|John T., J. T. and John Thomas Handy with and without Junior, major, dates of earlier military service|The Army's published senior commands list Thomas T. Handy, not this John T. Handy Jr. Differing given names or rank are not identity proof. No earlier military position transfers.|handy-army
46|7db3a2c4-ce1f-5180-9193-603b0d792d5e|Rachel J. Handy|310|A|Rachel J., R. J. and Rachel Handy, historical occupation and official archive lookup|Returns with different initials or modern people are not wartime identity evidence. No occupation or expansion of J is inferred from an unrelated surname entry.|"""


def build():
    def citation(slug, url, title, creator, repository, date, locator, quality=B, **attrs):
        return dict(source(P + slug, url, title, creator, repository, date, locator, quality), access_date=DATE, **attrs)

    sources = [
        dict(official()[0], key=P + "index", access_date=DATE, locator="Printed PDF p. 191; name, rank and box columns",
             archival_identifier="RG 226, Entry A1-224, Boxes 309–310"),
        citation("nd-roster", "https://www.veterans.nd.gov/sites/www/files/documents/resource/H.pdf#page=21",
                 "WWII and Korea Book of ND Veterans: H", "State of North Dakota", "North Dakota Department of Veterans Affairs",
                 None, "Physical PDF p. 21, Robert Hamlisch; entry date and AUS read from page image; protected number omitted", A),
        citation("spectrum-1940", "https://digitalcommons.ndsu.edu/may-1940/5/", "The Spectrum, May 31, 1940",
                 "The Spectrum", "North Dakota Agricultural College; North Dakota State University Libraries",
                 "1940-05-31", "Front page, Plan Assistance for Czech War Refugee; original issue record and checked University Libraries scan transcription", C,
                 archival_identifier="Handle 10365/19935"),
        citation("spectrum-1940-copy", "https://www.yumpu.com/en/document/view/10195020/may-31-1940-ndsu-libraries",
                 "The Spectrum, May 31, 1940, University Libraries scan and transcription", "The Spectrum",
                 "North Dakota State University Libraries, digitized issue hosted on Yumpu", "1940-05-31",
                 "Front page, Plan Assistance for Czech War Refugee; read as published", C),
        citation("spectrum-1941", "https://digitalcommons.ndsu.edu/may-1941/2/", "The Spectrum, May 9, 1941",
                 "The Spectrum", "North Dakota Agricultural College; North Dakota State University Libraries", "1941-05-09",
                 "University item record; possible student honor listing awaits inspection of the issue", C,
                 archival_identifier="Handle 10365/19906"),
        citation("prague", "https://collections.jewishmuseum.cz/index.php/simpleGallery/Show/displaySet/set_id/736",
                 "Hamlisch family collection", "Jewish Museum in Prague", "Jewish Museum in Prague", None,
                 "Curatorial introduction and catalogue entries to Robert Hamlisch in the USA in 1940–41; identity context only"),
        citation("french-files", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_H.pdf",
                 "Inventaire des dossiers individuels de résistants: H", "Service historique de la Défense", "Musée de la Résistance en ligne",
                 None, "GR 16 P 284604, Charles Hamion; unlinked different given name", A),
        citation("hamm-yearbook", "https://repository.gatech.edu/bitstreams/01e13987-2d91-4c2f-9dbd-60ee87ba722f/download",
                 "Georgia Tech yearbook, Senior Representatives", "Georgia Tech yearbook staff", "Georgia Tech Library",
                 None, "Senior Representatives, Edward Barton Hamm; namesake not identified as the filer", C),
        citation("hamm-hall", "https://ramblinwreck.com/georgia-tech-sports-hall-of-fame",
                 "Georgia Tech Sports Hall of Fame", "Georgia Tech Athletics", "Georgia Tech Athletics",
                 None, "Athletics honoree index; no OSS filing correlation"),
        citation("hammond-nixon", "https://www.nixonlibrary.gov/finding-aids/pre-presidential-papers-richard-m-nixon-correspondence-series-320",
                 "Pre-Presidential Papers: Correspondence, Series 320", "Richard Nixon Presidential Library", "National Archives",
                 None, "H correspondence sequence, Hammond, George without F; not attributed", A),
        citation("hanaford-racing", "https://newenglandautoracers.com/harold-hanaford/",
                 "Harold Hanaford", "New England Auto Racers", "New England Auto Racers", None, "Later racing career; not attributed",
                 "D_correlative_or_secondary"),
        citation("hancock-curator", "https://www.carolinehancock.com/carolineHancock/pdf/IndependenceLR.pdf",
                 "Independence, curatorial publication", "Caroline Hancock and contributors", "Publication copy hosted by the curator",
                 None, "Curator byline from a later generation; not attributed", C),
        citation("hancock-darien", "https://ldsgenealogy.com/books3/townofdarienfoun00case.pdf",
                 "Town of Darien, 1641–1935", None, "Town history digitized copy", "1935",
                 "Printed p. 24, Hancock Lane; property ownership, not a named employer", C),
        citation("hancotte-obit", "https://bellevilleareaindependent.com/wp-content/uploads/6-1-17.pdf",
                 "Louis Lloyd Hancotte, obituary", None, "Belleville Area Independent", "2017-06-01",
                 "Printed p. 8; different middle name and wartime age, not attributed", C),
        citation("hand-1957", "https://www.digifind-it.com/elizabeth/data/newspapers/Daily%20Journal/dj1936-1965/1957/1957-08-26.pdf",
                 "Daily Journal, August 26, 1957", None, "The Daily Journal; local newspaper archive", "1957-08-26",
                 "Local announcements; namesake only, no wartime corroboration", C),
        citation("handy-museum", "https://hbs.bishopmuseum.org/pubs-online/bpbm-memoirs.html", "Bishop Museum Memoirs",
                 "Bishop Museum", "Bishop Museum", None, "Vol. 9 no. 2 (1923), credited field research by E. S. Craighill Handy"),
        citation("handy-obit", "https://www.washingtonpost.com/archive/local/1980/12/28/edward-smith-craighill-handy-ethnologist-anthropologist/7791d44b-2c17-44c9-bdc4-24c9c1c11ec3/",
                 "Edward Smith Craighill Handy, Ethnologist, Anthropologist", None, "The Washington Post", "1980-12-28",
                 "Biographical paragraphs on Bishop Museum, Yale and farming; not attributed to the index filing", C),
        citation("handy-army", "https://webdoc.sub.gwdg.de/ebook/p/2005/CMH_2/www.army.mil/cmh-pg/books/root/appb.htm",
                 "Appendix B: Army commanders and staff assignments", "U.S. Army Center of Military History",
                 "Army historical publication, digitized mirror", None, "General Staff and Operations Division tables, Thomas T. Handy; not the indexed name", A),
    ]
    organizations = [
        dict(key=P + "brno", canonical_name="Czech Polytechnic Institute at Brunn",
             historical_name="Czech Polytechnic Institute at Brunn", organization_type="technical institute",
             sector="academia_and_research", city="Brno", country="Czechoslovakia",
             normalization_notes="Uses the English description in the contemporary newspaper. No modern successor is assumed."),
        dict(key=P + "army", canonical_name="United States Army", historical_name="U.S. Army",
             organization_type="military service", sector="military", country="United States",
             organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4"),
    ]
    people, affiliations, claims, attempts = [], [], [], []
    quality_by_key = {entry["key"]: entry["source_quality"] for entry in sources}

    def ref(slug, locator=None, support="context_only"):
        return dict(source_key=P + slug, locator_override=locator, support_type=support)

    def idx(row, box):
        return ref("index", f"Printed PDF p. 191, row {row}, Box {box}; protected field omitted")

    def record(row, pid, name, box, status, identity, match, queries, note, count, followup="", reject=False):
        action = f"Consult RG 226 Entry A1-224 Box {box} for identity corroboration, first OSS service and earlier work."
        if followup:
            action += " " + followup
        people.append(dict(person_id=pid, research_status=status, identity_status=identity, identity_evidence=match,
                           archival_review_priority="high", manual_review_required=True, next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 191/{row}, Box {box}: "{name}"; {queries}.',
                             query_variant_type="contextual_index_earlier_affiliation_and_identity_review",
                             attempt_number=1, started_at=DATE + "T13:03:00-05:00", completed_at=DATE + "T13:14:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note,
                             candidate_sources_rejected=int(reject), rejection_reasons=note if reject else None,
                             next_action=action, research_agent_version=VERSION))

    for line in OTHER.splitlines():
        row, pid, name, box, tier, queries, note, refs = line.split("|")
        keys = [slug for slug in refs.split(",") if slug]
        match = "No source independently links this filing to a prior employer or role."
        action = ""
        if row == "43":
            match = "The distinctive name and relevant generation support a probable candidate; the physical filing is needed to link it securely."
            action = "Compare the museum's staff record with the personnel file; do not assign the curator, teaching or farming history yet."
        if keys:
            claims.append(dict(key=P + f"comparison-{row}", person_id=pid, claim_type="identity",
                               claim_text="Candidate sources retained for identity review, with no employment attribution.",
                               evidence_paraphrase=note, identity_match_assessment=match, match_notes=match,
                               temporal_assessment="A period or later reference to a candidate does not establish a prior role for this filing.",
                               source_quality=quality_by_key[P + keys[0]], claim_confidence="low",
                               publication_status="withheld_low_confidence",
                               sources=[idx(row, box), *[ref(key) for key in keys]]))
        record(row, pid, name, box, "requires_archival_review" if tier == "A" else "needs_identity_review",
               {"A": "unresolved", "I": "ambiguous", "P": "probable"}[tier], match, queries, note, len(keys) + 1, action, reject=tier == "I")

    def affiliation(slug, org, label, role, kind, timing, basis, evidence, statement, refs, *, quality, confidence, start=None,
                    precision=None, country=None, city=None, region=None):
        key = P + slug
        pub = "published" if confidence in {"confirmed", "high"} else "publish_qualified"
        affiliations.append(dict(key=key, person_id=HAMLISCH, organization_key=P + org, organization_name_as_found=label,
                                 role_title=role, relationship_type=kind, start_date=start, date_precision=precision,
                                 city=city, state_or_region=region, country=country, immediate_pre_oss=False,
                                 last_civilian_pre_service=False, pre_oss_temporal_basis=basis, identity_confidence="confirmed",
                                 claim_confidence=confidence, source_quality=quality, publication_status=pub, research_notes=timing))
        claims.append(dict(key=key, affiliation_key=key, person_id=HAMLISCH, claim_type="other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=HAMLISCH_IDENTITY,
                           temporal_assessment=timing, match_notes=HAMLISCH_IDENTITY, publication_status=pub,
                           claim_confidence=confidence, source_quality=quality, sources=[idx(6, 309), *refs]))

    affiliation("hamlisch-brno", "brno", "Czech Polytechnic Institute at Brunn", "agriculture student", "student",
                "The May 1940 issue discusses earlier studies before relocation. Enrollment dates and degree status are unknown.",
                "documented_prewar", "The college newspaper reports that Hamlisch had studied agriculture at the Czech Polytechnic Institute before relocation.",
                "Robert Hamlisch studied agriculture in Brno before moving to the United States.",
                [ref("spectrum-1940-copy", support="supports"), ref("spectrum-1940"), ref("prague"), ref("nd-roster")],
                quality=C, confidence="high", precision="Earlier studies documented by May 1940; no enrollment dates",
                country="Czechoslovakia", city="Brno")
    affiliation("hamlisch-army", "army", "AUS", "Army service", "military_assignment",
                "The state roster dates Army entry, but does not identify the exact start of OSS duty or the immediately preceding unit.",
                "temporal_relation_uncertain", "The dated roster reads AUS, Army of the United States, at Fort Snelling.",
                "The state veterans roster records Hamlisch's U.S. Army entry at Fort Snelling in November 1942.",
                [ref("nd-roster", support="supports"), ref("prague")], quality=A, confidence="medium",
                start="1942-11-04", precision="Army entry date only", country="United States", city="Fort Snelling", region="Minnesota")
    record(6, HAMLISCH, "Robert Hamlisch", 309, "occupation_only_found", "confirmed", HAMLISCH_IDENTITY,
           "official state service roster, campus newspaper, Czech museum and period earlier work",
           "The 1940 article documents prior Brno study and a conditional North Dakota offer, not a job. The May 1941 issue is a follow-up lead; its archival record was found but the issue could not be independently verified in full. Prior payroll and OSS transfer remain unknown.",
           5, "Inspect the May 9, 1941 issue of The Spectrum (handle 10365/19906), and seek enrollment dates or any separate pay record.")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 191 closing evidence reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
