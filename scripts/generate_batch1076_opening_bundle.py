"""Build the reviewed George Gerbner and Jacob W. Getzels checkpoint."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

P = "b1076-opening-"
C = "C_reputable_contemporary_or_scholarly"
DATE = "2026-11-29"
OUTPUT = ROOT / "research/evidence-page166-gerbner-getzels-opening_batch-1076_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1076_opening.csv"
GERBNER = "87360d61-5427-5034-9bf5-94a235db09c6"
LT = "207a5f43-7147-5bd6-bc10-91be90a86485"
GETZELS = "b0cfbded-9f47-5c2e-816b-78363f34c3b2"
GERBNER_MATCH = ("The full indexed name and a nonshared protected field match the 1943 Army entry. Its civilian writing/editing category agrees with the archive biography, George Gerbner's own account, and his dated newspaper byline. The institutional biography independently identifies his OSS service.")
LT_MATCH = ("The two Box 268 entries carry the same name but different protected identifiers. A transcribed wartime recommendation proposes a commission for Sgt. George Gerbner, so the ranks may reflect one career; it does not connect the lieutenant row's separate field to that person.")
GETZELS_MATCH = ("The page 166 name and technician grade match the OSS Assessment Staff roster; the full initials and a nonshared protected field also match the 1942 Army entry. The Illinois House resolution names the same individual and independently identifies wartime assessment work.")
GERBNER_ACTION = "Review the Box 268 file and newspaper personnel records for the last civilian work date; seek the Army training and transfer orders and clarify the separate lieutenant index entry."
LT_ACTION = "Keep the Box 268 entries separate until the original folders, commission orders or a shared identifier establish a cross-reference."
GETZELS_ACTION = "Review Box 269 and New York school personnel records to identify the school, verify the specific occupation, and date any assignment immediately preceding OSS."


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator,
                support_type="context_only" if context else "supports")


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE, locator=locator)
               for item, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 166, rows 9 and 10 (Box 268) and row 46 (Box 269); original spelling and rank cells inspected",
                   "ASNEF.FIN.DAT; protected field comparisons for the July 1943 Gerbner and November 1942 Getzels records",
                   "PDF physical pp. 44–46; name, date and civilian occupation fields",
                   "Code No. 30; PDF physical pp. 170–171, occupational codes 006 and 031",
               ), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 268–269",
                      rights_notes="Original index spelling preserved. Protected identifiers withheld.")
    sources.extend(dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("annenberg", "https://gerbner.annenbergschool.org/sectionID-18.html", "Biography: George Gerbner Archive", "Annenberg School for Communication", "University of Pennsylvania", None, "Early Life & Path to America; Military Service", B),
        ("latimes", "https://www.latimes.com/archives/la-xpm-2005-dec-29-me-gerbner29-story.html", "George Gerbner, 86; Educator Researched the Influence of TV Viewing on Perceptions", "Myrna Oliver", "Los Angeles Times", "2005-12-29", "Early-career paragraphs; Berkeley, the San Francisco Chronicle, and wartime Army and OSS service", C),
        ("byline", "https://kgerbner.substack.com/p/the-san-francisco-chronicle", "The San Francisco Chronicle: Milk, Eggs, and Labor Politics", "Katharine Gerbner; reproduced material by George Gerbner", "Opapa Research", "2026-07-31", "Transcribed 2005 autobiography draft and reproduced Jan. 30, 1943 Chronicle byline; not a payroll record", C),
        ("commission", "https://kgerbner.substack.com/p/day-3-nara", "Day 3: NARA", "Katharine Gerbner; wartime recommendation transcribed", "Opapa Research", "2023-08-10", "Transcribed Army commission recommendation from the cited Gerbner folder; original and officer identifier not independently checked", "D_correlative_or_secondary"),
        ("illinois", "https://www.ilga.gov/Documents/legislation/legisnet92/hrgroups/hr/920HR0274LV.html", "House Resolution 0274, 92nd General Assembly", "Illinois House of Representatives", "Illinois General Assembly", "2001", "Resolution, p. 1, lines 10–17; degrees and wartime assessment work", A),
        ("getzels-obit", "https://www.washingtonpost.com/archive/local/2001/04/16/education-professor-jacob-getzels-89-dies/e77dc2a8-bc7d-43f5-b865-b17a70b26590/", "Education Professor Jacob Getzels, 89, Dies", None, "The Washington Post", "2001-04-16", "Biographical paragraph documenting Brooklyn College, Columbia and wartime Army service", C),
        ("staff", "https://wellcomecollection.org/works/z9va5p3c", "Assessment of Men: Selection of Personnel for the Office of Strategic Services", "OSS Assessment Staff", "Rinehart; scan held by Wellcome Collection", "1948", "Unnumbered staff roster, scan image 0012, Jacob W. Getzels, T/3; Wellcome K41420", A),
    ))
    organizations = [dict(key=slug, organization_id=oid, canonical_name=name, historical_name=historical,
                          aliases=aliases, organization_type=kind, sector=sector, city=city, state_or_region=state,
                          country="United States", normalization_notes=notes)
                     for slug, oid, name, historical, aliases, kind, sector, city, state, notes in (
        ("chronicle", "81f3b9a9-dcbf-5191-836e-1e2603ffab47", "San Francisco Chronicle", "The Chronicle", ["The Chronicle"], "newspaper", "journalism_and_media", "San Francisco", "California", "The historical source wording is preserved. The title is not merged with later employers or successor media companies."),
        ("berkeley", "dd5d0a44-0368-5e91-a5d3-074de36840ed", "University of California, Berkeley", "University of California, Berkeley", [], "university", "academia_and_research", "Berkeley", "California", "The Waseda chronology and official CIA history identify the Berkeley teaching role."),
        ("us-army", "28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army", "U.S. Army", ["Army", "Army Airborne"], "military service", "military", None, None, "Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
        ("brooklyn", "8f419f2a-9478-5d6d-944c-1949855cf8c5", "Brooklyn College", "Brooklyn College", ["Brooklyn College of the City of New York"], "college", "academia_and_research", "Brooklyn", "New York", "Student status is not classified as employment."),
        ("columbia", "87e3d52a-9ace-512a-9677-e966b7fbd5e5", "Columbia University", "Columbia University", [], "university", "academia_and_research", "New York", "New York", "Existing historical institution reused."),
    )]
    affiliations, claims = [], []

    def affiliation(slug, pid, organization, wording, role, kind, claim, paraphrase, timing, citations,
                    quality=B, confidence="high", basis="documented_prewar", immediate=False, year=None):
        match = GERBNER_MATCH if pid == GERBNER else GETZELS_MATCH
        common = dict(key=P + slug, person_id=pid, claim_confidence=confidence, source_quality=quality,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, organization_key=organization, organization_name_as_found=wording,
                                 role_title=role, relationship_type=kind, date_precision=timing, end_date=year,
                                 employer_name_status="named" if kind == "employment" else None,
                                 immediate_pre_oss=immediate, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence", research_notes=timing))
        claims.append(dict(common, affiliation_key=P + slug, claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=claim, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, sources=citations))

    gidx = ref("index", "PDF p. 166 row 9, Box 268; no rank printed", True)
    jidx = ref("index", "PDF p. 166 row 46, Box 269; Jacob W. Getzels, T-3", True)
    affiliation("chronicle", GERBNER, "chronicle", "San Francisco Chronicle", "reporter and editor", "employment",
                "George Gerbner worked as a reporter and editor for the San Francisco Chronicle before OSS.",
                "Gerbner recalled a series of newsroom posts after Berkeley. A reproduced January 1943 byline corroborates the work, and the Annenberg Archive places the job before Army service.",
                "Attested in January 1943, before the July 1943 Army entry. Exact employment dates and whether this was his final civilian post are not established.",
                [gidx, ref("annenberg"), ref("latimes"), ref("byline"), ref("army", "July 1943 entry; civilian occupation 006", True)])
    affiliation("army-transfer", GERBNER, "us-army", "U.S. Army", "paratrooper training", "military_assignment",
                "The University of Pennsylvania's Gerbner Archive describes a transfer from the U.S. Army into OSS after his paratrooper training at Fort Benning.",
                "The institutional account gives the sequence of Army service, training and transfer; the Army record independently documents his entry into that branch.",
                "The source gives an explicit transfer from the Army at branch level; the order date and immediately preceding unit are not established.",
                [gidx, ref("annenberg", "Military Service, first paragraph"), ref("army", "July 1943 Army entry", True), ref("latimes", "Paragraph on wartime service", True)],
                immediate=True, basis="explicit_immediate")
    affiliation("berkeley", GERBNER, "berkeley", "UC Berkeley", "journalism student", "student",
                "George Gerbner studied journalism at UC Berkeley before working for the Chronicle and serving in OSS.",
                "The archive biography and Los Angeles Times name Berkeley as his journalism school; this is a student relationship, not employment.",
                "The studies preceded the newspaper job attested in January 1943. Exact enrollment and graduation dates are not given in these citations.",
                [gidx, ref("annenberg"), ref("latimes"), ref("byline", context=True)])
    affiliation("brooklyn", GETZELS, "brooklyn", "Brooklyne College [as spelled in the resolution]", "English student", "student",
                "Jacob W. Getzels earned a bachelor's degree in English from Brooklyn College in 1935.",
                "The Illinois House resolution gives his 1935 degree and field; the Washington Post obituary confirms the institution and modern spelling.",
                "Degree awarded in 1935, before the wartime assessment work. Enrollment start and exact graduation date are not established.",
                [jidx, ref("illinois"), ref("getzels-obit"), ref("staff", context=True)], quality=A, year="1935")
    affiliation("columbia", GETZELS, "columbia", "Columbia University", "English and comparative literature student", "student",
                "Jacob W. Getzels earned a master's degree in English and comparative literature from Columbia University in 1939.",
                "The House resolution dates the graduate degree to 1939; the obituary independently confirms the university and field.",
                "Degree awarded in 1939, before the wartime assessment work. This record does not establish employment at Columbia.",
                [jidx, ref("illinois"), ref("getzels-obit"), ref("staff", context=True)], quality=A, year="1939")
    claims.append(dict(key=P + "school-occupation", person_id=GETZELS, claim_type="occupation",
                       claim_text="Jacob W. Getzels's 1942 Army entry records the civilian occupation category for secondary-school teachers and principals.",
                       evidence_paraphrase="Code 031 in the matched Army record covers secondary-school teachers and principals. It does not distinguish the two or name a school.",
                       identity_match_assessment=GETZELS_MATCH, match_notes=GETZELS_MATCH, source_quality=A,
                       temporal_assessment="Recorded November 30, 1942 as a civilian occupational classification, not a dated employment history or a transfer order. The precise timing of OSS intake is not established.",
                       claim_confidence="medium", publication_status="publish_qualified",
                       sources=[jidx, ref("army", "1942-11-30, civilian occupation 031"), ref("tech", context=True), ref("codes", "Code 031, PDF physical p. 171"), ref("staff", context=True)]))

    reviews = [
        (GERBNER, "high_confidence", GERBNER_MATCH, "verified_employer_found", False, GERBNER_ACTION, 7,
         '"George Gerbner" with OSS, Chronicle, biography, editor, Berkeley, Army transfer and wartime bylines; compare the matched Army row and adjacent lieutenant index entry.',
         "The July Army entry and dated bylines do not provide a newspaper departure date or prove the lieutenant row is the same person."),
        (LT, "ambiguous", LT_MATCH, "needs_identity_review", True, LT_ACTION, 5,
         '"George Gerbner" with OSS, lieutenant, promotion, Army officer and commission recommendation; compare both Box 268 entries and the wartime biography.',
         "An enlisted-to-officer career is plausible but the account and recommendation do not identify the separate officer field. No affiliations copied from the neighboring filing."),
        (GETZELS, "high_confidence", GETZELS_MATCH, "occupation_only_found", False, GETZELS_ACTION, 7,
         '"Jacob W. Getzels" and "Jacob Getzels" with OSS Assessment Staff, T/3, teacher, school, Columbia, Brooklyn College and 1942; review the matched Army occupation field.',
         "Education is not school employment; the Harvard degree (1951) and Chicago faculty work are postwar and excluded."),
    ]
    return dict(bundle_version="batch-1076-opening-v1", reviewer="Before OSS page 166 opening review", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status=conf, identity_evidence=match, research_status=status,
                                     manual_review_required=manual, archival_review_priority="high", next_action=action)
                                for pid, conf, match, status, manual, action, _, _, _ in reviews],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review", query_text=query,
                                        query_variant_type="dated_press_roster_and_identity_research", started_at=DATE + "T02:50:00-05:00",
                                        completed_at=DATE + "T02:57:00-05:00", outcome="source_reviewed", sources_reviewed=count,
                                        candidate_sources_rejected=1, rejection_reasons=rejection, research_notes=match,
                                        next_action=action, attempt_number=1, research_agent_version="before-oss-b1076-opening-v1")
                                   for pid, _, match, _, _, action, count, query, rejection in reviews])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", "e82e1fbe-20a0-5acb-aa88-a73e385e7c6c", "accepted", GERBNER_MATCH, "Before OSS page 166 reviewer", "army-page166-opening-v1"))
        writer.writerow(("candidate_match", "9c60e3cf-0ae3-55be-8e23-4aae598ad0e0", "accepted", GETZELS_MATCH, "Before OSS page 166 reviewer", "army-page166-opening-v1"))
