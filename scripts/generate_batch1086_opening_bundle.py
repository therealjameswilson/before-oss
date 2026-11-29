"""Preserve the first reviewed evidence for OSS personnel index page 176."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE
from scripts.generate_batch1083_opening_bundle import MATCH

P = "b1086-p176-opening-"
REVIEWER = "Before OSS page 176 opening reviewer"
OUTPUT = ROOT / "research/evidence-page176-gorman-goubillon-opening_batch-1086_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1086_opening.csv"
GOUBILLON = "155e505f-6678-59be-8fe5-1d5c03c4077b"
G_MATCH = ("The index's unusual surname plus Madame honorific match the wartime civilian participant named Madame Andrée Goubillon "
           "in the Free French and SAS memorial and the resistance plaque inventory. Both directly connect her café to the joint Sussex effort, "
           "rather than attributing work based only on a surname.")
ARMY = (
    (1, "00ff0c04-7e02-559f-b233-db81177f2894", "Howard L. Gorman", 284, "2948ecf1-0494-51ee-86ae-57fc9bc38d3d", "1943-03-24", "024", 171,
     "musician or music teacher", "The Army category does not identify an ensemble, school or named employer. Local and music-trade discovery did not establish an engagement."),
    (7, "fdfb86ab-78a6-533f-ab3d-483a80e99a26", "Robert T. Gorman", 284, "9de9e50c-3681-5019-909d-ca0cc3111bf4", "1941-09-15", "684", 174,
     "structural or ornamental metal worker", "Neither a metalworking plant nor job specialty is named. Uninitialed military and civil leads do not independently identify his earlier employer."),
    (14, "215cfe67-1a56-5c63-a06d-8519e07353f7", "Kazimer N. Gorski", 284, "ae336afd-f7aa-566e-b4a7-8bb7e04451e7", "1942-11-21", "678", 174,
     "machine-shop or related work, not elsewhere classified", "Other Gorski leads did not corroborate the N-initial filing. The Army category does not establish a specific trade, shop or firm."),
    (16, "66d81a5b-7abd-5615-97e7-9bec7c786368", "John J. Gorth", 284, "83699fa0-8027-5b03-982d-5a05624681c5", "1943-04-23", "736", 174,
     "chauffeur or bus, taxi, truck or tractor driver", "The category identifies neither the vehicle nor an employer. A Wisconsin discovery lead headed John G. Gorth does not corroborate the J-initial filing."),
    (19, "8a2a679c-7613-5d59-9efe-608ecfe91294", "Frederick J. Goshe", 285, "13f2b015-09d0-5cbf-a9ff-41222e9499ae", "1943-01-12", "007", 170,
     "chemist, assayer or metallurgist", "The code is a composite, not evidence of any exact specialty. The Canton service-newspaper lead does not give him a named pre-OSS workplace."),
    (22, "21f0294e-5552-5e35-9300-0d5740e33534", "Glenn T. Goss", 285, "2085ffa0-21bd-5b50-a717-a3b269d1163b", "1943-01-05", "788", 175,
     "warehousing, storekeeping, loading or related work", "The Army category supplies no named warehouse, company or duties. Modern or uninitialed namesake discovery is not wartime work evidence."),
    (25, "b43cf946-0174-5158-a3de-b583d9a384f7", "Hector J. Gosselin", 285, "1c2beaf0-0f72-51d5-9939-b42b1db8f722", "1942-11-12", "736", 174,
     "chauffeur or bus, taxi, truck or tractor driver", "No vehicle or firm is named. The similarly spelled Gosselin wartime and later civil results are not assigned to him."),
    (27, "b8f5aaa7-19a4-58b8-8bb8-15b5d86c74f1", "Maurice J. Gosselin", 285, "8a5cc59d-c2af-5c67-91c1-0d9f173f4579", "1940-09-24", "286", 172,
     "porter, not elsewhere classified", "The general porter code does not identify a railroad, building or other employer. The Hector J. Gosselin listing remains separate."),
    (29, "0b6945c9-8eb7-5682-a970-6eeed2f266ae", "Samuel Gotch", 285, "17aee763-04b9-5df6-934f-548c05f7887c", "1943-04-23", "992", 304,
     "student", "The Army category does not identify a school. Wartime names and education searches did not establish a specific institution."),
    (42, "681e044c-78c6-5cdb-bdd1-d9654f341f9d", "Clyde L. Gould Jr.", 285, "50f14e56-91ed-52bc-8fcf-c73535147c69", "1942-11-24", "050", 171,
     "laboratory technician or assistant", "Neither a discipline nor a laboratory is named. Period education and science leads do not independently establish an institution or workplace."),
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 284–285", locator="Printed PDF p. 176")
    sources[1].update(locator="ASNEF.FIN.DAT; protected matches and dates compared privately")
    sources[3].update(locator="Code No. 30 and amended student category, physical PDF pp. 170–175 and 304")
    sources += [dict(source(P + k, *args), access_date=DATE) for k, *args in (
        ("memorial", "https://www.parachutistesfflsas.fr/article591.html", "Un plan très particulier : SUSSEX - PROUST",
         "Mémorial des Parachutistes FFL et SAS", "Mémorial des Parachutistes FFL et SAS", None,
         "Le Café du Réseau Sussex section; wartime proprietor and the later commemorative café name", B),
        ("plaques", "https://www.libreresistance.com/wp-content/uploads/2018/05/LA-R%C3%89SISTANCE-%C3%80-PARIS.pdf#page=155",
         "La Résistance à Paris: plaque inventory", None, "Libre Résistance",
         None, "Physical PDF p. 155; listing of the commemoration of Goubillon and the 1943–44 activity", C),
    )]
    acts, claims, updates, attempts = [], [], [], []

    def ref(k, locator=None, context=False):
        return dict(source_key=P + k, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, status, identity, match_note, note, query, count, action, variants=None):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match_note,
                            research_status=status, manual_review_required=pid == GOUBILLON,
                            archival_review_priority="high", next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 176/{row}: "{name}" with WWII OSS and prior work; {query}.',
                             query_variant_type="named_period_and_archival_employment_review", started_at=DATE + "T06:12:05-05:00",
                             completed_at=DATE + "T06:16:15-05:00", outcome="source_reviewed", sources_reviewed=count,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1086-page176-opening-v1"))

    for row, pid, name, box, _cid, date, code, page, role, note in ARMY:
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
        student = role == "student"
        timing = "The Army observation date does not define a work or school interval or establish the affiliation immediately preceding OSS."
        acts.append(dict(common, identity_confidence="high_confidence", relationship_type="student" if student else "unknown",
                         role_title=role, occupation=role, start_date=date, end_date=date, date_precision="Army-entry observation only",
                         pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
        claims.append(dict(common, affiliation_key=key, claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The {date} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"Army occupation group {code}. {note}", identity_match_assessment=MATCH, match_notes=MATCH,
                           temporal_assessment=timing, sources=[
                               ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, category {code}"),
                               ref("tech", context=True), ref("index", f"Printed PDF p. 176 row {row}, Box {box}", context=True)]))
        record(row, pid, name, "occupation_only_found", "high_confidence", MATCH, note,
               f"{role}, name variants, official Army and codebook comparison", 3,
               f"Compare Box {box} with an independently dated {'school' if student else 'employment'} record and earlier OSS assignment chronology.")

    common = dict(key=P + "cafe", person_id=GOUBILLON, source_quality=B, claim_confidence="medium", publication_status="publish_qualified")
    timing = ("The wartime sources place the café and Sussex assistance in the same period, 1943–44. They do not date her acquisition or opening of the café, "
              "or the beginning of the aid, so the job's precedence is not established. The Café Sussex name dates from the liberation, not the prewar business.")
    acts.append(dict(common, identity_confidence="high_confidence", organization_name_as_found="Café de Mme Andrée Goubillon",
                     relationship_type="self_employment", role_title="café proprietor", occupation="café proprietor",
                     city="Paris", country="France", date_precision="Documented during the 1943–44 Sussex activity; opening and closing dates unknown",
                     pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
    claims.append(dict(common, affiliation_key=common["key"], claim_type="occupation",
                       claim_text="Andrée Goubillon ran a Paris café during the occupation; whether she ran it before her work with the Sussex network is unestablished.",
                       evidence_paraphrase="The Free French and SAS memorial identifies her as the wartime café proprietor. The plaque inventory connects the café to assistance for Sussex participants in 1943–44.",
                       identity_match_assessment=G_MATCH, match_notes=G_MATCH, temporal_assessment=timing,
                       sources=[ref("memorial"), ref("plaques"), ref("index", "Printed PDF p. 176 row 34, Box 285", context=True)]))
    record(34, GOUBILLON, "Madame Goubillon", "needs_temporal_review", "high_confidence", G_MATCH,
           "Dates of the civilian business and Sussex assistance overlap in the documented period. Civilian help does not establish wages or an OSS appointment.",
           "Andrée Goubillon, wartime café ownership, memorial account and plaque inventory", 3,
           "Review Box 285 and contemporary Paris trade directories for the original café business name, opening date and chronology of her wartime assistance.",
           variants=["Andrée Goubillon"])

    return dict(bundle_version="batch-1086-page176-opening-v1", reviewer=REVIEWER, sources=sources, affiliations=acts,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", MATCH, REVIEWER, "army-page176-opening-v1"))
