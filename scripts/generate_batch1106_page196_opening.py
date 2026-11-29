"""Record a documented education and three identity reviews, not inferred employers."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1106-p196-open-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page196-opening_batch-1106_2026-11-29.json"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
HARRIET = "6a56a9de-ce52-5584-a97e-71ca22291445"
JAMES_CIVILIAN = "d8ec3b3e-6488-5198-9c3a-999eb13c826c"
JAMES_BLANK = "562ac73f-833e-5ff0-a54e-05fc7fa53343"
HARSTEDT = "1eaaf34a-9aa5-5213-813f-fcdd8a6208b5"


def build():
    sources = [dict(official()[0], key=P + "index", access_date=DATE, locator="Printed p. 196, Box 317",
                    archival_identifier="RG 226, Entry A1-224, Box 317")]

    def src(k, url, title, publisher, date, locator, quality):
        sources.append(dict(source(P + k, url, title, None, publisher, date, locator, quality), access_date=DATE))

    src("iowan", "https://dailyiowan.lib.uiowa.edu/DI/1945/di1945-02-16.pdf", "Admiral Hart Is New Senator",
        "The Daily Iowan, via University of Iowa Libraries", "1945-02-16", "Printed p. 6, photograph caption; gives the full indexed name", C)
    src("post", "https://www.washingtonpost.com/archive/local/2003/09/12/harriet-hart-sayre-board-me/0511c516-8ea3-492c-bd8d-9157b5e21a94/",
        "Harriet Hart Sayre: Board Member", "The Washington Post", "2003-09-12",
        "Harriet Hart Sayre notice; education and wartime OSS work", C)
    src("chewonki", "https://chewonki.org/wp-content/uploads/2017/02/Chronicle-Fall-2003.pdf", "Harriet Hart Sayre",
        "The Chewonki Foundation, Chronicle", "2003", "Fall issue, PDF p. 23, memorial notice; education and wartime OSS work", B)
    src("aas", "https://www.americanantiquarian.org/proceedings/44517742.pdf", "James David Hart",
        "Proceedings of the American Antiquarian Society", None,
        "Printed p. 345 (PDF p. 3), opening paragraphs of the memorial; 1936 Berkeley appointment", B)
    src("maritime", "https://www.guardianspies.com/research.html", "Guardian Spies: archival research and Coast Guard roster",
        "Guardian Spies project", None,
        "O.S.S. Maritime Unit Special Operations (non-swimmers), Richard H. Harstedt entry", D)

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P + k, locator_override=locator, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 196/{row}, Box 317")

    match = ("The distinct full name in the index matches a contemporary 1945 newspaper caption. "
             "The two later notices connect the Harriet Hart Sayre name to her wartime OSS service and agree on her Vassar education.")
    timing = ("Both later notices place her Vassar graduation before her wartime OSS work, but do not give calendar dates for "
              "graduation or recruitment or establish the immediate predecessor. No employment by Vassar is documented.")
    school = dict(key=P + "vassar", organization_id="7e20f55b-66aa-5e95-968d-39c338c86193",
                  canonical_name="Vassar College", historical_name="Vassar College", organization_type="college",
                  sector="academia_and_research", city="Poughkeepsie", state_or_region="New York", country="United States",
                  normalization_notes="Existing canonical organization reused. Sarah Sillcocks's class-of-1935 relationship is student status, not employment.")
    affiliation = dict(key=P + "education", person_id=HARRIET, organization_key=school["key"],
                       organization_name_as_found="Vassar College", role_title="Student; later graduated",
                       relationship_type="student", pre_oss_temporal_basis="documented_prewar",
                       city="Poughkeepsie", state_or_region="New York", country="United States",
                       date_precision="Graduation preceded OSS; calendar dates not independently established",
                       identity_confidence="high_confidence", claim_confidence="high", source_quality=B,
                       publication_status="published", research_notes=timing)
    claim_text = "Harriet Taft Hart attended and graduated from Vassar College before her wartime OSS work."
    claims = [dict(key=P + "education-claim", person_id=HARRIET, affiliation_key=affiliation["key"],
                   claim_type="other_pre_oss_affiliation", claim_text=claim_text, evidence_paraphrase=claim_text,
                   identity_match_assessment=match, temporal_assessment=timing, source_quality=B, claim_confidence="high",
                   publication_status="published", match_notes=match,
                   sources=[index(21), ref("iowan"), ref("post", support="supports"), ref("chewonki", support="supports")])]
    people, attempts = [], []

    def record(row, pid, name, status, identity, public, notes, queries, count, action, rejection=None):
        update = dict(person_id=pid, identity_status=identity, identity_evidence=public, research_status=status,
                      manual_review_required=True, archival_review_priority="high", next_action=action)
        if pid == HARRIET:
            update["name_variants"] = ["Harriet Hart Sayre"]
        people.append(update)
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 196/{row}, Box 317: "{name}". {queries}',
                             query_variant_type="page196_education_and_identity", attempt_number=1,
                             started_at=DATE + "T15:32:00-05:00", completed_at=DATE + "T15:43:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection, research_notes=notes, next_action=action, research_agent_version=VERSION))

    record(21, HARRIET, "Harriet Taft Hart", "requires_archival_review", "high_confidence", match,
           timing + " The chronology does not justify dating China travel or construing it as employment. "
           "A discovery-only transcription is insufficient for the graduation year; the Vassar newspaper search service returned 403.",
           'Exact indexed name and "Harriet Hart Sayre"; OSS, Vassar, wartime employment and contemporary notices.',
           4, "Request the Box 317 personnel file for the joining date and immediately preceding affiliation; check the Vassar commencement register for a graduation date.")

    for row, pid, grade in ((23, JAMES_CIVILIAN, "printed grade Civilian"), (24, JAMES_BLANK, "no printed grade")):
        public = (f"This filing ({grade}) is kept separate from the neighboring James D. Hart record. "
                  "The reviewed evidence does not identify which, if either, is the documented Berkeley instructor.")
        private = ("The AAS memorial gives James David Hart a Berkeley English appointment in 1936. "
                   "It does not connect that person with OSS, distinguish two adjacent Box 317 filings, or establish their duplication.")
        record(row, pid, "James D. Hart", "needs_identity_review", "ambiguous", public, private,
               'Compared both index lines and searched "James D Hart" and "James David Hart" with OSS, wartime occupation and Berkeley.',
               2, "Compare both Box 317 personnel folders and independent dated Berkeley personnel or wartime records before attributing or merging.",
               "Did not attribute the Berkeley employer candidate: no corroborating OSS identifier links him to this filing.")
        claims.append(dict(key=P + f"identity-{row}", person_id=pid, claim_type="identity", claim_text=public,
                           evidence_paraphrase=private, identity_match_assessment=private, match_notes=private,
                           temporal_assessment="The 1936 appointment establishes the candidate's job only, not the indexed person's chronology.",
                           source_quality=B, claim_confidence="low", publication_status="withheld_low_confidence",
                           sources=[index(row), ref("aas")]))

    public = "A published Coast Guard roster offers a plausible wartime name match; it does not establish an assignment before OSS."
    private = ("The specialist roster lists Richard H. Harstedt with the Coast Guard Reserve in the OSS Maritime Unit's "
               "non-swimmer special operations group. The indexed grade is blank and no individual service order or transfer date was inspected.")
    record(15, HARSTEDT, "Richard H. Harstedt", "needs_identity_review", "probable", public, private,
           'Exact and no-initial name variants with OSS, Coast Guard, wartime civilian work and local newspaper checks.',
           2, "Compare Box 317 with wartime Coast Guard muster or transfer records and verify the last posting before OSS.")
    claims.append(dict(key=P + "identity-15", person_id=HARSTEDT, claim_type="identity", claim_text=public,
                       evidence_paraphrase=private, identity_match_assessment=private, match_notes=private,
                       temporal_assessment="The roster describes an OSS assignment and does not date earlier service.",
                       source_quality=D, claim_confidence="low", publication_status="withheld_low_confidence",
                       sources=[index(15), ref("maritime")]))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 196 education and identity reviewer",
                sources=sources, organizations=[school], affiliations=[affiliation], claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
