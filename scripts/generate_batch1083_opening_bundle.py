"""Preserve the first independently reviewed cases from personnel index page 173."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1083-p173-opening-"
REVIEWER = "Before OSS page 173 opening reviewer"
OUTPUT = ROOT / "research/evidence-page173-goldman-goldsborough-opening_batch-1083_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1083_opening.csv"
IRVING = "424d63ba-e03f-5b2b-b80b-36dbff288bab"
RICHARD = "f85b29cc-b319-5e65-9714-aa3500ae1394"
LAIRD = "c4151f0f-66df-576e-b7bb-b992551e5859"
ARMY = (
    (2, "c64f4f4f-5e22-5e85-b4f3-25bcebf5bd03", "Felix Goldberg", 279, "972ca643-25c8-5443-b0a7-59ab9792d8d8", "1943-10-11", "558", 174,
     "meatcutter outside slaughtering and packing houses", "The civilian group gives no butcher shop, wholesale business or employer. Do not assign the separately documented Holocaust survivor's biography on name alone."),
    (3, "bb83a32a-afe2-55cc-981e-68697bc1ef6f", "Frederick Goldberg", 279, "6261502e-e830-5e32-a223-795f1f32263c", "1942-08-22", "657", 173,
     "rubber goods manufacturing work", "The Army record names an occupational group, not a company or product. Other Goldberg records and archives do not identify his earlier workplace."),
    (8, "2dfc4601-5d89-5507-b759-f2249b7b231d", "Morton L. Goldberg", 279, "755c6cc4-eb92-54a9-8f32-f2b3550a93ae", "1942-08-17", "402", 173,
     "bakery products production work, not elsewhere classified", "The category does not give the precise trade or name a bakery. Do not merge with Morton M. Goldberg on the next line."),
    (9, "df9b578e-b16e-5f8c-82ff-ac9fcc142c7d", "Morton M. Goldberg", 279, "2496c424-82f1-51a0-b81b-72f33e999adc", "1944-01-26", "031", 171,
     "secondary school teacher or principal", "Marriage, grave and veteran references do not name an earlier school. This protected field and M initial distinguish him from Morton L. Goldberg."),
    (11, "d59a92e1-9aad-59f6-bceb-8fd64df4d3ca", "Samuel S. Goldberg", 280, "429ec213-bc13-50c6-86c7-d97fd9c89b7b", "1942-12-31", "022", 171,
     "lawyer or judge", "The sources did not establish a firm, court or whether he was in private practice. Common surname records and an unverified local military lead do not name an employer."),
    (13, "1da67e6c-f698-5e67-a2ae-ce9ba3d50295", "Maurice L. Goldberger", 280, "c2e03882-4a2c-5905-9cac-147af3f78479", "1944-05-02", "992", 304,
     "student", "Local history and period searches did not identify a named school. Keep distinct from other Goldberger names."),
    (19, "d27194bf-4e22-5a88-b105-fedd6a06f8cf", "Irwin Goldenberg", 279, "b51a80b2-4e5b-5384-8114-f5ebb6d8a72f", "1944-01-04", "992", 304,
     "student", "Later clergy references are not verified as this person's school or as pre-OSS employment. The Army category does not name an institution."),
    (25, "4cf18f00-eb8f-5b9f-9f0d-e14ffb48ca85", "Emanuel Goldmacher", 280, "e60a2861-7d08-5727-b389-3196766ee87c", "1942-09-05", "662", 173,
     "leather products manufacturing work other than boots and shoes", "The code does not name a shop or product. Foreign surname results do not provide a verified earlier occupation for this filing."),
    (42, "5c2b94f6-b920-5722-a77e-4cdb59ebd46a", "Fred B. Goldstein", 281, "5acd394e-cede-58e4-abef-4f2b264e9f20", "1943-04-08", "992", 304,
     "student", "The original Army category supplies no school. Other unit-list and burial leads do not substantiate an earlier institution or civilian employer."),
)
MATCH = "The indexed name and a nonshared protected field agree with the Army entry. The protected field stays private."
IRVING_MATCH = ("The nonshared protected Army record matches the indexed name, the Smithsonian's 1911 birth year, and the 1943 Army period. The named Smithsonian papers explicitly place anthropologist Irving Goldman in OSS after the inter-American affairs job.")
RICHARD_MATCH = ("The Army entry agrees on a nonshared protected field, name, the 1910 birth year and a civilian music category. A contemporary profile and the U.S. Army Field Band history independently corroborate Richard Franko Goldman's prewar conducting appointment.")
LAIRD_MATCH = ("Yale's institutional graduate record gives the distinctive complete name and specifically identifies wartime OSS work. The same full name and an earlier job title appear in a contemporary Time item.")


def ref(slug, context=False, locator=None):
    return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)


def attempt(row, pid, query, note, action, count, rejected=0):
    return dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review", query_text=query,
                query_variant_type="named_period_and_archival_employment_review", started_at=DATE + "T05:19:15-05:00",
                completed_at=DATE + "T05:25:40-05:00", outcome="source_reviewed", sources_reviewed=count,
                candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None, research_notes=note,
                next_action=action, attempt_number=1, research_agent_version="before-oss-b1083-page173-opening-v1")


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 279–281", locator="Printed PDF p. 173, selected preserved entries",
                      rights_notes="Full protected fields do not enter public artifacts.")
    sources[1].update(locator="ASNEF.FIN.DAT; selected matching fields and dates compared privately")
    sources[3].update(locator="Code No. 30 and amended students category, physical PDF pp. 171, 173–174, 304")
    sources += [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("smithsonian", "https://sirismm.si.edu/EADpdfs/NAA.2003-11.pdf", "Guide to the Irving Goldman papers",
         "National Anthropological Archives", "Smithsonian Institution", None, "NAA.2003-11, biographical note, physical PDF p. 4; Columbia, Coordinator and OSS chronology", A),
        ("newyorker", "https://www.newyorker.com/magazine/1941/07/12/bolero", "Bolero!", None, "The New Yorker", "1941-07-12",
         "Print issue, contemporary Richard Franko Goldman profile and Goldman Band appointment", C),
        ("armyband", "https://www.armyfieldband.com/assets/albums/The-Legacy-of-Edwin-Franko-Goldman/Goldman_Booklet.pdf",
         "The Legacy of Edwin Franko Goldman", "The United States Army Field Band", "The United States Army Field Band", None,
         "Physical PDF p. 24, Richard's associate-conductor appointment in 1937", A),
        ("yale", "https://doczz.net/doc/4300983/1949-1950-obituary-record-of-graduates-of-yale-university", "1949–1950 Obituary Record of Graduates of Yale University",
         "Yale University", "Yale University; public mirror of the printed alumni record", "1950", "Yale College, p. 113, Laird Shields Goldsborough; business chronology and OSS service", C),
        ("time", "https://time.com/archive/6662941/milestones-jun-24-1929/", "Milestones: Jun. 24, 1929", None, "Time", "1929-06-24",
         "Contemporary note names Laird Shields Goldsborough as associate editor for foreign news", C),
        ("fortune-launch", "https://findingaids.library.nyu.edu/nyhs/timeinc_ms3009_rg25/", "Time Inc. Fortune Publishing and Business Records",
         "New-York Historical Society", "New-York Historical Society; NYU Special Collections Finding Aids", None,
         "Historical note on the 1929 proposal and February 1930 first issue. Context only, not a person-specific appointment source", A),
    )]
    organizations = [
        dict(key="oci", organization_id="3bf9d6ab-3240-5baf-adeb-677f8009c57f", canonical_name="Office of the Coordinator of Inter-American Affairs",
             historical_name="Office of Coordinator of Inter-American Affairs", aliases=["OCIAA", "Coordinator of Inter-American Affairs"],
             organization_type="federal government office", sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States",
             active_dates="1941-1945 under this name", normalization_notes="Existing organization reused. The finding aid's Coordinator's office wording is preserved in the affiliation."),
        dict(key="columbia", organization_id="87e3d52a-9ace-512a-9677-e966b7fbd5e5", canonical_name="Columbia University", historical_name="Columbia University",
             organization_type="university", sector="academia_and_research", city="New York", state_or_region="New York", country="United States",
             normalization_notes="Existing historical institution reused."),
        dict(key="band", canonical_name="Goldman Band", historical_name="Goldman Band", organization_type="concert band", sector="arts_and_culture",
             city="New York", state_or_region="New York", country="United States",
             normalization_notes="The named associate-conductor appointment is documented; contract and legal employer are not established."),
        dict(key="time", organization_id="a33daa04-06e0-5837-86e2-daf4909b1e45", canonical_name="Time, Inc.", historical_name="Time, Inc.", aliases=["Time Inc."],
             organization_type="magazine publisher", sector="journalism_and_media", country="United States",
             normalization_notes="Existing canonical publisher reused. Source wording such as Time magazine remains on each affiliation; magazine titles are not silently substituted for the employer."),
        dict(key="fortune", organization_id="84be7b81-cb63-5fef-bb56-6d8289d3126d", canonical_name="Fortune magazine", historical_name="Fortune magazine", aliases=["Fortune"],
             organization_type="magazine", sector="journalism_and_media", city="New York", state_or_region="New York", country="United States",
             normalization_notes="The magazine is retained as the role and institution named by the source. Concurrent roles at publications need not imply separate legal employers."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def add(row, pid, box, slug, kind, conf, quality, wording, evidence, timing, match, refs, **aff):
        key = P + slug
        details = dict(key=key, person_id=pid, claim_confidence=conf, source_quality=quality,
                       publication_status="publish_qualified" if conf == "medium" else "published")
        affiliations.append(dict(details, identity_confidence="high_confidence", research_notes=timing, **aff))
        claims.append(dict(details, affiliation_key=key, claim_type=kind, claim_text=wording, evidence_paraphrase=evidence, temporal_assessment=timing,
                           identity_match_assessment=match, match_notes=match, sources=[*refs, ref("index", True, f"Printed PDF p. 173 row {row}, Box {box}")]))

    add(29, IRVING, 280, "irving-ociaa", "immediate_pre_oss_affiliation", "high", A,
        "Irving Goldman worked as a research analyst for the Coordinator of Inter-American Affairs in 1942–43 and was reassigned to OSS.",
        "The Smithsonian finding aid explicitly dates his analyst role and directly describes reassignment from that role to OSS.",
        "The immediate government predecessor is stated. Exact dates and his last civilian employer before that government work are not established.",
        IRVING_MATCH, [ref("smithsonian"), ref("army", True), ref("tech", True)], organization_key="oci", organization_name_as_found="Coordinator of InterAmerican Affairs",
        relationship_type="government_assignment", role_title="research analyst", start_date="1942", end_date="1943", date_precision="Appointment years, not exact days",
        pre_oss_temporal_basis="explicit_immediate", immediate_pre_oss=True)
    add(29, IRVING, 280, "irving-columbia", "other_pre_oss_affiliation", "high", A, "Goldman completed graduate studies at Columbia University before his wartime assignments.",
        "The Smithsonian's account describes graduate anthropological research and the Columbia doctorate in 1941.",
        "The Ph.D. predates his wartime government work; research as a student is not university employment.", IRVING_MATCH, [ref("smithsonian")],
        organization_key="columbia", organization_name_as_found="Columbia University", relationship_type="student", role_title="graduate student in anthropology",
        end_date="1941", date_precision="Ph.D. awarded in 1941", pre_oss_temporal_basis="documented_prewar")
    add(31, RICHARD, 280, "richard-band", "other_pre_oss_affiliation", "high", C,
        "Richard Franko Goldman joined the Goldman Band as associate conductor in 1937 and was conducting with it in 1941.",
        "The 1941 contemporary profile and Army Field Band history independently describe the 1937 appointment.",
        "The appointment predates his documented Army entry. The exact end of the engagement, contract, and transition to OSS are not established.",
        RICHARD_MATCH, [ref("newyorker"), ref("armyband"), ref("army", True)], organization_key="band", organization_name_as_found="Goldman Band",
        relationship_type="professional_affiliation", role_title="associate conductor", start_date="1937", date_precision="Began in 1937; contemporary corroboration in 1941",
        pre_oss_temporal_basis="documented_prewar")
    for slug, org, name, role, start, end, wording, text, refs in (
        ("time-editor", "time", "Time magazine", "foreign news editor", "1925", "1940", "Laird Goldsborough edited foreign news for Time before OSS.",
         "Yale dates the work to 1925–40; a 1929 Time article identifies him with the exact full name as associate foreign news editor.", [ref("yale"), ref("time")]),
        ("time-assistant", "time", "Time", "special assistant to the chairman of the board", "1941", None,
         "In 1941, Goldsborough was special assistant to the chairman of the board of Time.",
         "Yale's chronology gives the 1941 role followed by separately described wartime OSS service.", [ref("yale"), ref("time", True)]),
        ("fortune-editor", "fortune", "Fortune", "associate editor", "1929", "1934", "Goldsborough also served as an associate editor of Fortune before OSS.",
         "Yale dates the role to 1929–34, overlapping the Time chronology. The Time Inc. finding aid dates the first Fortune issue to February 1930; the exact effective appointment date is unverified.",
         [ref("yale"), ref("time", True), ref("fortune-launch", True)]),
    ):
        add(34, LAIRD, 280, "laird-" + slug, "other_pre_oss_affiliation", "high", C, wording, text,
            "The civilian role is documented before OSS. The date of OSS entry and any intervening work are not established.", LAIRD_MATCH, refs,
            organization_key=org, organization_name_as_found=name, relationship_type="employment", employer_name_status="named",
            role_title=role, start_date=start, end_date=end, date_precision="Years are reported in the Yale chronology", pre_oss_temporal_basis="documented_prewar")

    for row, pid, box, name, identity, status, query, note, action, checked, rejected in (
        (29, IRVING, 280, None, IRVING_MATCH, "requires_archival_review",
         '"Irving Goldman" with Smithsonian biography, Columbia doctorate, research analyst, inter-American affairs and WWII OSS.',
         "The Smithsonian identifies the government-to-OSS sequence. Later Sarah Lawrence and New School positions are not pre-OSS evidence.",
         "Check Box 280 and the original reassignment papers for precise dates and any civilian employer before federal service.", 3, 1),
        (31, RICHARD, 280, ["Richard Franko Goldman"], RICHARD_MATCH, "requires_archival_review",
         '"Richard F. Goldman" and "Richard Franko Goldman" with 1937 conducting, Army entry, civilian music and OSS.',
         "The band appointment and musician identity are corroborated. No paid contract or immediate OSS predecessor is established.",
         "Check Box 280, Army orders and the Franko Goldman papers for the contract and OSS attachment date.", 4, 0),
        (34, LAIRD, 280, ["Laird Shields Goldsborough"], LAIRD_MATCH, "documented_prewar_employer_found",
         '"Laird Goldsborough" and "Laird Shields Goldsborough" with prewar Time and Fortune, Yale alumni record and wartime OSS.',
         "Contemporary and institutional records substantiate his earlier work and his OSS identity, but do not date a direct transfer from Time or a last employer before government service.",
         "Check Box 280, original appointment or separation records and the Time archive for the date sequence.", 4, 0),
    ):
        updates.append(dict(person_id=pid, name_variants=name, identity_status="high_confidence", identity_evidence=identity,
                            research_status=status, manual_review_required=False, archival_review_priority="high", next_action=action))
        attempts.append(attempt(row, pid, query, note, action, checked, rejected))

    for row, pid, name, box, _cid, day, code, page, role, note in ARMY:
        student = role == "student"
        action = f"Review Box {box} for a named {'school' if student else 'employer'}, a date and prior wartime chronology."
        add(row, pid, box, f"army-{row}", "other_pre_oss_affiliation" if student else "occupation", "medium", A,
            f"The {day} Army entry records the civilian category: {role}.", f"The Army entry gives category {code}. {note}",
            "An Army entry date is an observation, not a work or enrollment interval or proof of the preceding OSS posting.", MATCH,
            [ref("army", locator=f"Army entry date {day}; protected field withheld"), ref("tech", True), ref("code", locator=f"Physical PDF p. {page}, category {code}")],
            relationship_type="student" if student else "unknown", role_title=role, occupation=role, start_date=day, end_date=day,
            date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=MATCH, research_status="occupation_only_found",
                            archival_review_priority="high", manual_review_required=False, next_action=action))
        attempts.append(attempt(row, pid, f'"{name}" with OSS, wartime Army and {role}; private Army entry and codebook.', note, action, 3))
    return dict(bundle_version="batch-1083-page173-opening-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid, detail in ([(row[4], MATCH) for row in ARMY] + [("ab371773-1a1c-50f2-9b45-e9392dddca5b", IRVING_MATCH),
                            ("2da6095f-aa9b-58c5-812c-b274cbed0708", RICHARD_MATCH)]):
            writer.writerow(("candidate_match", cid, "accepted", detail, REVIEWER, "army-page173-opening-v1"))
