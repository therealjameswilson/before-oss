"""Reproduce the first 12 page 172 reviews without publishing the next batch."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1082-p172-opening-"
REVIEWER = "Before OSS page 172 opening reviewer"
OUTPUT = ROOT / "research/evidence-page172-glueck-goiran-army-opening_batch-1082_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1082_opening.csv"
ARMY = (
    (4, "cccaea88-e281-5b63-a9e5-ae8184dd20ea", "Edward J. Gluvna", 277, "2351dd90-6160-5594-92fa-4d73902f9a20", "1942-08-01", "105", 171,
     "general office clerk", "Ohio namesake indexing did not identify an employer or an actual office."),
    (11, "0fba8817-d38b-5936-8609-bda396a6496b", "Charles A. Gmoser", 277, "ac163912-4c45-5da2-b513-f441d009bd0c", "1943-01-07", "401", 173,
     "baker", "Burial and surname records did not identify a bakery; the category does not name a business or proprietorship."),
    (14, "090d063e-a232-572e-951c-b799bbf70bb4", "Robert L. Goad", 278, "585f37ac-bbf9-5af9-b460-2cfa67032f24", "1942-12-24", "861", 173,
     "boots and shoes manufacturing work, not elsewhere classified", "The protected record does not name a shoe company, workplace or job title. Same-name directory and burial leads are uncorroborated."),
    (24, "e26345a2-82e6-55ed-a9f8-d8f6ceae5ba1", "Roger M. Godin", 278, "2cdf924a-0862-5439-aba5-63a6728d8eca", "1943-03-26", "619", 173,
     "textile manufacturing work, not elsewhere classified", "The historical group does not name a mill or exact job. Later francophone namesakes are not a workplace link."),
    (27, "fdbe933f-6e77-5918-8945-1986595eab11", "Earl J. Goedde", 278, "9e0d39b2-addd-5a30-b308-dc7318fbadcd", "1942-11-24", "783", 175,
     "mechanic or repair worker, not elsewhere classified", "Military school and burial discovery did not substantiate a named earlier workplace. The group is not specific to a mechanical trade."),
    (30, "fb23d83a-4f16-5c06-ba17-9b91921f0071", "Clifford J. Goering", 278, "5712d023-f7fa-5db5-8674-31dc6fbca9e5", "1943-03-26", "001", 175,
     "accountant or auditor", "The code does not identify an accounting firm or employer. Do not infer one from later membership or surname records."),
    (33, "9785db1a-4730-5f12-8f46-61111ce792f0", "William E. Goewey", 278, "d6235ea9-3f7c-5524-83ba-1c4e2f5201db", "1942-08-19", "736", 174,
     "chauffeur or driver of a bus, taxi, truck, or tractor", "Later names and Air Forces casualty leads do not corroborate an employer. The code does not distinguish the vehicles or businesses involved."),
    (43, "b437b70e-eddd-548c-bb8c-e61bec9deea2", "Mitchell Gold", 279, "fef8e299-e87c-5457-9146-06b7f305474c", "1942-06-11", "157", 171,
     "insurance salesperson", "No insurer or agency is named by the code. Modern same-name businesses and another Gold in a historical collection are not linked."),
    (46, "e2909e20-252e-5c8b-a62f-68c7267f9b98", "John B. Goldbeck", 279, "16a92d20-6b52-5554-89d5-d31e34d45839", "1943-05-11", "983", 175,
     "mechanic or repair worker, not elsewhere classified", "No company, specific trade or shop is named. Other initialed Goldbeck entries do not establish his employment."),
)
MATCH = "The indexed name and a nonshared protected field agree with the Army entry. The field stays private."
ARMY_TIMING = "The date identifies an Army-entry observation, not the employment interval or the immediate predecessor to OSS."
GLUECK = "6c08c341-5284-5a89-bc32-c286cbe55fff"
GOILLOT = "c4106a68-1eac-57a7-b2d6-9adde8db8dfe"
GOIRAN = "5a21cbf5-5612-528c-8692-c1f34219643c"


def ref(key, context=False, locator=None):
    return dict(source_key=P + key, support_type="context_only" if context else "supports", locator_override=locator)


def attempt(row, person, query, note, action, checked, rejected=0):
    return dict(key=P + f"review-{row}", person_id=person, source_adapter="manual_primary_source_review", query_text=query,
                query_variant_type="official_index_and_documented_earlier_work_review", started_at=DATE + "T05:03:15-05:00",
                completed_at=DATE + "T05:08:30-05:00", outcome="source_reviewed", sources_reviewed=checked,
                candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None, research_notes=note, next_action=action,
                attempt_number=1, research_agent_version="before-oss-b1082-opening-v1")


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 277–279", locator="Printed PDF p. 172, selected separately preserved rows",
                      rights_notes="Original spelling is preserved; full identifiers do not enter public records.")
    sources[1].update(locator="ASNEF.FIN.DAT; name, field and entry date compared privately")
    sources[3].update(locator="Code No. 30; numerical and alphabetical listings, physical PDF pp. 171, 173–175")
    sources += [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("crimson", "https://www.thecrimson.com/article/1980/3/13/glueck-noted-professor-of-law-dies/", "Glueck, Noted Professor of Law, Dies at 83",
         None, "The Harvard Crimson", "1980-03-13", "Opening chronology of Harvard teaching from 1925; named chair begins in 1950", C),
        ("goiran", "https://www.washingtonpost.com/archive/local/1999/08/12/obituaries/63226e2e-1007-40f6-9f3f-ef7ba63ba8be/",
         "Obituaries: Roger Goiran", None, "The Washington Post", "1999-08-12", "Roger Goiran section; 1930s Wall Street work, U.S. Army and OSS", C),
        ("frus", "https://history.state.gov/historicaldocuments/frus1938v02/d273", "The French Ambassador (Bonnet) to the Secretary of State",
         "French Embassy in Washington", "U.S. Department of State, Office of the Historian", "1938-02-07", "FRUS 1938, vol. II, document 273, docket 130–Goiran de Trans, Jean Roger", A),
        ("goillot", "https://www.army.mil/article-amp/121984/miss_virginia_hall", "Miss Virginia Hall", "U.S. Army",
         "U.S. Army", "2014", "Closing service chronology names Paul Goillot's OSS service; does not give a preceding job", A),
    )]
    organizations = [dict(key="harvard", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941", canonical_name="Harvard University",
                          historical_name="Harvard University", organization_type="university", sector="academia_and_research", city="Cambridge",
                          state_or_region="Massachusetts", country="United States",
                          normalization_notes="Existing canonical organization reused; student and employment relationships remain separate.")]
    affiliations, claims, updates, attempts = [], [], [], []

    def add(row, person, box, slug, kind, confidence, identity, quality, text, evidence, match, timing, refs, **affiliation):
        key = P + slug
        common = dict(key=key, person_id=person, source_quality=quality, claim_confidence=confidence,
                      publication_status="publish_qualified" if confidence == "medium" else "published")
        if affiliation:
            affiliations.append(dict(common, identity_confidence=identity, research_notes=timing, **affiliation))
        claims.append(dict(common, claim_type=kind, affiliation_key=key if affiliation else None, claim_text=text, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           sources=[*refs, ref("index", True, f"Printed PDF p. 172 row {row}, Box {box}")]))

    note = ("The full uncommon name matches the Harvard legal scholar in the university's newspaper chronology. The accessible sources do not independently date his OSS contact or show if the indexed file is about an appointment or advisory contact. The neighboring Nelson Glueck is separate.")
    action = "Compare Box 277 and the Sheldon Glueck papers at Harvard Law School to establish the wartime relationship and its start date. Do not call his 1950 chair pre-OSS."
    add(1, GLUECK, 277, "glueck-harvard", "other_pre_oss_affiliation", "medium", "probable", C,
        "The likely match to this index entry, criminologist Sheldon Glueck, began teaching at Harvard in 1925.",
        "The university newspaper's retrospective chronology describes a Harvard teaching career beginning in 1925. His named Pound chair was a later appointment.",
        note, "Early Harvard teaching is documented. No source establishes a direct move from that position to OSS or identifies the date of his OSS relationship.",
        [ref("crimson")], organization_key="harvard", organization_name_as_found="Harvard", relationship_type="employment", employer_name_status="named",
        role_title="teacher of criminology and law", start_date="1925", date_precision="Teaching began in 1925; no direct transfer date", pre_oss_temporal_basis="documented_prewar")
    updates.append(dict(person_id=GLUECK, identity_status="probable", identity_evidence=note, research_status="needs_identity_review",
                        archival_review_priority="high", manual_review_required=True, next_action=action))
    attempts.append(attempt(1, GLUECK, '"Sheldon Glueck" with Harvard teaching, 1925 appointments, wartime war crimes work, Harvard archives and OSS.', note, action, 2, 1))

    note = ("The Washington Post gives the uncommon name, New York and international background, 1930s Wall Street work and explicit Army OSS service. An independent contemporary State Department record corroborates the full archival name and background, not an employer.")
    action = "Review Box 279, his 1997 Georgetown oral-history transcript and 1930s financial directories for the firm's name and exact Army-to-OSS sequence."
    add(41, GOIRAN, 279, "goiran-finance", "other_pre_oss_affiliation", "high", "high_confidence", C,
        "Roger Goiran worked in finance on Wall Street in the 1930s, before wartime Army OSS service.",
        "The obituary gives the sector, city and decade and then Army OSS service. It does not identify a bank, brokerage, employer or formal job title.",
        note, "The decade is documented; exact dates, last civilian employer and the immediate pre-OSS unit are not established.",
        [ref("goiran"), ref("frus", True)], relationship_type="employment", employer_name_status="unnamed", occupation="finance work",
        role_title="finance worker", city="New York", state_or_region="New York", country="United States",
        date_precision="1930s; exact dates unknown", pre_oss_temporal_basis="documented_prewar")
    updates.append(dict(person_id=GOIRAN, identity_status="high_confidence", identity_evidence=note, research_status="occupation_only_found",
                        archival_review_priority="high", manual_review_required=False, next_action=action))
    attempts.append(attempt(41, GOIRAN, '"Roger Goiran" and "Jean Roger Goiran" with Wall Street, finance, Army OSS, Georgetown oral history, and the 1938 diplomatic file.', note, action, 3))

    note = ("The U.S. Army public history names Paul Goillot as a fellow OSS member, agreeing with the indexed name. Neither the official history nor reviewed biographical leads documents the earlier unit or employer. Postwar restaurant accounts do not establish prewar restaurant work.")
    action = "Inspect Box 279 and U.S. Army commissioning or transfer orders to identify the earlier assignment and any civilian trade."
    add(39, GOILLOT, 279, "goillot-identity", "identity", "high", "high_confidence", A,
        "A U.S. Army history corroborates Paul Goillot's wartime OSS service.",
        "The historical account names him explicitly as an OSS member; no earlier role or employer is reported there.",
        note, "This is wartime identity context only, not documentation of pre-OSS work.", [ref("goillot")])
    updates.append(dict(person_id=GOILLOT, identity_status="high_confidence", identity_evidence=note, research_status="requires_archival_review",
                        archival_review_priority="high", manual_review_required=False, next_action=action))
    attempts.append(attempt(39, GOILLOT, '"Paul G. Goillot" and "Paul Goillot" with Brooklyn, U.S. Army, wartime OSS, earlier job and restaurant chronology.', note, action, 2, 1))

    for row, person, name, box, _cid, day, code, page, role, note in ARMY:
        action = f"Review Box {box} for a named civilian employer, start date, or prior Army unit."
        add(row, person, box, f"army-{row}", "occupation", "medium", "high_confidence", A,
            f"The Army record dated {day} gives the civilian category: {role}.", f"Civilian category {code}. {note}", MATCH, ARMY_TIMING,
            [ref("army", locator=f"Army-entry date {day}, protected field withheld"), ref("tech", True), ref("code", locator=f"Physical p. {page}, category {code}")],
            relationship_type="unknown", role_title=role, occupation=role, start_date=day, end_date=day,
            date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        updates.append(dict(person_id=person, identity_status="high_confidence", identity_evidence=MATCH,
                            research_status="occupation_only_found", archival_review_priority="high", manual_review_required=False, next_action=action))
        attempts.append(attempt(row, person, f'"{name}" with OSS, wartime Army, and {role}; private Army comparison and codebook.', note, action, 3))
    return dict(bundle_version="batch-1082-page172-opening-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for _row, _person, _name, _box, cid, *_ in ARMY:
            writer.writerow(("candidate_match", cid, "accepted", MATCH, REVIEWER, "army-page172-opening-v1"))
