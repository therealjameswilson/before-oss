"""Rebuild six focused first reviews on printed OSS index page 188."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH
from scripts.generate_batch1097_page187_opening import C

P = "b1098-p188-open-"
REVIEWER = "Before OSS page 188 opening reviewer"
OUTPUT = ROOT / "research/evidence-page188-haiduc-through-hale-opening_batch-1098_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1098_opening.csv"
HAIDUC = ("The exact nonshared protected field and distinctive name agree in the index, the Army entry and "
          "the later 44th Infantry Division order. That order verifies wartime identity, not the date of joining OSS.")
HAIMSON = ("The exact name and nonshared protected field agree in the index and the Army entry. The Army history "
           "and Eisenhower Library interview guide independently place the same distinctive name in OSS Detachment 101.")
HALE = ("The matching protected field is not sufficient to adopt the Army comparator’s incompatible given-name "
        "field, transcribed US I, for Austin B. Hale. No date-bounded civic lead resolves this conflict.")
HALDERMAN = "053a2007-1902-5cd7-9576-2e0016ef5f6f"
ARMY = (
    (5, "691412c0-1e90-5602-9361-462cd75f53c3", "Samuel Haiduc", 304, "ccad37c7-2a7f-5182-8468-f74eeefa5757", "1943-02-16",
     "773", 175, "crane, derrick, hoist, or shovel operator", HAIDUC, "An earlier employer, particular machine and OSS entry sequence are not identified.", ("order",)),
    (8, "1f33bf8d-7d72-59c0-b72b-bd9b28961934", "Clarence J. Haight", 304, "dc0f254c-f973-56b4-b201-ae9d0ae7d20a", "1941-05-15",
     "106", 171, "financial institution clerk, not elsewhere classified", MATCH, "A bank or specific office is not named. Different initials and initials-free external entries do not identify an employer.", ()),
    (10, "153e1bb3-aa53-508f-8f0a-c3ae48030dd8", "Fima Haimson", 304, "b5008509-8095-5abb-8bfd-fe0f8506c0ae", "1941-09-22",
     "105", 171, "general office clerk", HAIMSON, "The entry does not name a company. The interview guide is not a transcript or evidence of employment in Lithuania or Oklahoma.", ("voh", "arsof")),
    (18, "4d4ff1c4-0859-5e49-a60b-545304bc95ee", "Johnny E. Hajek", 305, "9fb030d4-cb2f-5156-acc6-f9bb96816ea1", "1942-04-20",
     "316", 172, "general farm hand", MATCH, "The occupation group does not identify a farm, crop or employer. A different first name in a wartime obituary is not accepted.", ()),
    (20, HALDERMAN, "John W. Halderman", 305, "cbb89f98-14f8-5890-9388-9d5fbdc556d4", "1943-06-03",
     "022", 171, "lawyer or judge", MATCH, "A contemporary Oregon notice is a promising legal-practice lead, but another corroborating field is needed to assign it to this index filing. No firm is named.", ("old-oregon",)),
)
HALE_PID = "9b0aef72-1c1a-53a3-ada4-fd79c7023f82"
HALE_CANDIDATE = "c55356a8-ce54-534d-adfc-b32bde3e9af2"


def build():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 304–305", locator="Printed PDF p. 188")
    sources[3].update(locator="Physical PDF pp. 171, 172 and 175; civilian occupation groups")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "order", "https://worldwartwoveterans.org/wp-content/uploads/2024/10/44th-INFANTRY-DIVISION-General-Order-Part-2-of-5.pdf",
               "44th Infantry Division general orders, archival scan", "Headquarters, 44th Infantry Division, United States Army",
               "World War Two Veterans, digitized originals", "1945", "Part 2, Samuel Haiduc individual entry identifying 29 December 1944 service; compare protected field privately", A),
        dict(source(P + "voh", "https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Video%20Oral%20History%20WWII%20finding%20aid.pdf",
                    "World War II video oral histories finding aid", "Dwight D. Eisenhower Presidential Library",
                    "National Archives and Records Administration", None, "EL-VOH-WWII-105, Fima Haimson, interviewed by Joe Todd on May 31, 2001; catalog summary only", A),
             archival_identifier="EL-VOH-WWII-105"),
        source(P + "arsof", "https://arsof-history.org/articles/v4n1_evolution_arsof_communications_page_1.html",
               "Evolution of U.S. Army Special Operations Forces Communications", "Kenneth Finlayson",
               "U.S. Army Special Operations Command History Office, Veritas", "2008",
               "Detachment 101 passage and caption identifying Sergeant Fima Haimson; identity context only", B),
        source(P + "old-oregon", "https://scholarsbank.uoregon.edu//bitstreams/664abd5b-5900-43e5-af44-f166d47717ec/download",
               "Old Oregon, December 1934", "University of Oregon Alumni Association", "University of Oregon Libraries, Scholars’ Bank",
               "1934-12", "Vol. 16, no. 5, class notes for 1931: John W. Halderman’s Astoria legal practice", C),
        source(P + "un", "https://digitallibrary.un.org/record/1300969/files/UNIO-Volume-2-E-F.pdf",
               "Documents of the United Nations Conference on International Organization, Volume II", "United Nations Conference on International Organization",
               "United Nations Digital Library", "1945", "Commission IV, Committee 1 secretariat listing; not a statement of prewar employment", A),
        source(P + "geneva", "https://nyheritage.contentdm.oclc.org/digital/api/collection/JSY/id/13806/download",
               "Geneva Directory 1940", None, "New York Heritage Digital Collections", "1940",
               "Printed p. 224, city street directory; Austin Hale reference omits the middle initial and cannot resolve the Army comparison", C),
    ))
    affiliations, claims, people, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def update(row, pid, name, box, status, identity, match, query, note, count, action, reject=None, **fields):
        people.append(dict(person_id=pid, research_status=status, identity_status=identity, identity_evidence=match,
                           archival_review_priority="high", manual_review_required=status != "occupation_only_found" or pid == HALDERMAN,
                           next_action=action, **fields))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 188/{row}, Box {box}: "{name}"; {query}.', query_variant_type="official_comparison_and_earlier_work",
                             attempt_number=1, started_at=DATE + "T11:18:00-05:00", completed_at=DATE + "T11:22:00-05:00",
                             outcome="source_reviewed", research_notes=note, sources_reviewed=count,
                             candidate_sources_rejected=int(bool(reject)), rejection_reasons=reject,
                             next_action=action, research_agent_version="before-oss-b1098-p188-open-v1"))

    def claim(row, pid, box, slug, match, statement, evidence, timing, cites, conf="medium", publish="publish_qualified", quality=A, aff=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=aff, claim_type="occupation" if aff else "identity",
                           claim_text=statement, evidence_paraphrase=evidence, temporal_assessment=timing,
                           identity_match_assessment=match, match_notes=match, claim_confidence=conf, publication_status=publish,
                           source_quality=quality, sources=[*cites, ref("index", f"Printed PDF p. 188, row {row}, Box {box}", True)]))

    for row, pid, name, box, _, date, code, page, role, match, note, refs in ARMY:
        has_independent_bridge = row in {5, 10}
        identity = "confirmed" if has_independent_bridge else "high_confidence"
        key = P + f"army-{row}"
        time = "The date is an Army-entry civilian observation, not a full work interval or an OSS assignment date."
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role,
                                 identity_confidence=identity, start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 claim_confidence="medium", publication_status="publish_qualified", source_quality=A, research_notes=time))
        cites = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}; group {code}"),
                 ref("tech", context=True), *(ref(item, context=True) for item in refs if item != "old-oregon")]
        claim(row, pid, box, f"army-{row}", match, f"The {date} Army entry records this civilian category: {role}.",
              f"Official category {code}. {note if row != 20 else 'The classification does not name an office, client, or firm.'}",
              time, cites, aff=key)
        action = f"Check original Box {box} papers for named civilian work and the pre-OSS service chronology."
        if row == 10:
            action = "Read Box 304 and request the oral history or personal reminiscences in EL-VOH-WWII-105; establish earlier work and Fort Monmouth chronology."
        if row == 20:
            action = "Compare Box 305 with the 1931 degree, 1934 Astoria practice and 1945 conference listing; do not infer self-employment or a law-firm name."
        update(row, pid, name, box, "occupation_only_found", identity, match,
               f"full name and variants, WWII and OSS context, Army comparison and {role} sources", note,
               4 + len(refs), action,
               **({"personnel_category": "enlisted_army_personnel", "commissioned_officer": False} if has_independent_bridge else {}))

    john = ("The Oregon Alumni Association reports that the exact W-initial law graduate practiced with another lawyer in Astoria in 1934. "
            "The indexed person’s Army code agrees in general profession, and a 1945 UN roster names a John W. Halderman. No public item ties the 1931 degree or Astoria practice to the Army person.")
    claim(20, HALDERMAN, 305, "astoria-lead", john, "An Astoria legal practice is an earlier-work lead, not verified for this filing.",
          "The dated notice does not specify an employed, partner or self-employed relationship. The lead’s identity and work interval remain open.",
          "The notice is prewar; neither the final civilian employer nor sequence into OSS is proved.",
          [ref("old-oregon"), ref("un", context=True)], conf="low", publish="withheld_low_confidence", quality=C)
    claim(21, HALE_PID, 305, "hale-conflict", HALE, "An Army comparison conflicts on Austin B. Hale’s given name.",
          HALE, "The 1940 directory and 1942 comparator do not establish an earlier role for this filing.",
          [ref("army", "13 April 1942 comparison; protected field withheld"), ref("geneva", context=True)], conf="conflicting", publish="conflicting")
    update(21, HALE_PID, "Austin B. Hale", 305, "conflicting_sources", "conflicting", HALE,
           "Austin B., Austin Hale and name-order variants, prewar work, period city directory and Army comparison", HALE, 3,
           "Compare the original Box 305 papers with a wartime document carrying a second matching identity marker; do not adopt the occupation code.", reject=HALE)

    decisions = [(item[4], "accepted", item[9]) for item in ARMY] + [(HALE_CANDIDATE, "conflicting", HALE)]
    bundle = dict(bundle_version="batch-1098-p188-open-v1", reviewer=REVIEWER, sources=sources, organizations=[],
                  affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)
    return bundle, decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, decision, rationale, REVIEWER, 1) for candidate, decision, rationale in decisions)
