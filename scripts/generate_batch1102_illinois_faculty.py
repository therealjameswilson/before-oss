"""Apply named Illinois faculty evidence and retain a candidate for further review."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1102-ui-"
VERSION = "before-oss-b1102-illinois-faculty-v1"
OUTPUT = ROOT / "research/evidence-illinois-faculty-and-hans_batch-1102_2026-11-29.json"
HANKS = "9523831c-d421-5565-b568-4998d17e33ad"
COZZENS = "0e7f7cad-745a-5e37-a9bf-b1b794b38576"
HANS = "70b5486a-4c88-5ef9-86a2-de398541a67a"
HANKS_MATCH = (
    "The official University of Illinois faculty register and resignation use Lucien Mason Hanks Jr.; the OSS filing "
    "agrees on M, surname, suffix and civilian designation but prints Lucian. Sharon Irish and Charles Keyes "
    "identify the academic with the OSS; Irish explicitly identifies his civilian role. Retain both spellings."
)
COZZENS_MATCH = (
    "The 1940–41 University of Illinois register gives Arthur Bertrand Cozzens in Geography. The trustees describe A. B. "
    "Cozzens in the same university department proceeding to the named OSS position, matching the indexed Arthur B. "
    "The neighboring James W. Cozzens is not this person."
)
HANS_MATCH = (
    "A National Park Service history based on an oral history names OSS employee Barbara Hans; it does not give "
    "the distinctive indexed middle name Steua. A period news photograph identifies another possible Barbara Hans "
    "in a different school setting. Do not substitute an unverified spelling or educational history."
)


def build():
    def src(slug, url, title, author, repository, date, locus, quality=A, **extra):
        return dict(source(P + slug, url, title, author, repository, date, locus, quality), access_date=DATE, **extra)

    index = official()[0]
    sources = [
        dict(index, key=P + "index-p192", access_date=DATE, locator="Printed p. 192, Box 311; original spelled names",
             archival_identifier="RG 226, Entry A1-224, Box 311"),
        dict(index, key=P + "index-p96", access_date=DATE, locator="Printed p. 96, row 40, Arthur B Cozzens",
             archival_identifier="RG 226, Entry A1-224, Box 151"),
        src("trustees", "https://www.trustees.uillinois.edu/trustees/minutes/1942/1942-08-29-uibot.pdf",
            "Minutes of the Board of Trustees of the University of Illinois, August 29, 1942", "Board of Trustees",
            "University of Illinois System", "1942-08-29",
            "Printed pp. 62 (Cozzens) and 94 (Hanks); physical PDF pp. 6 and 38"),
        src("register-1939", "https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister193940univ/annualregister193940univ.pdf",
            "University of Illinois Annual Register, 1939–1940", "University of Illinois", "University of Illinois Library", "1939",
            "Printed p. 28, Lucien Mason Hanks Jr., Associate in Psychology"),
        src("register-1940", "https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister194041univ/annualregister194041univ.pdf",
            "University of Illinois Annual Register, 1940–1941", "University of Illinois", "University of Illinois Library", "1940",
            "Printed p. 30, Arthur Bertrand Cozzens, Instructor in Geography"),
        src("irish", "https://www.aclu-cu.org/irish.pdf", "The Creation of the Champaign County ACLU in 1940",
            "Sharon Irish", "Champaign County ACLU", None, "Faculty discussion, Lucien M. Hanks Jr., civilian OSS service", C),
        src("keyes", "https://so04.tci-thaijo.org/index.php/jss/article/download/165309/119708/460373",
            "Thai Studies in the United States", "Charles F. Keyes", "Journal of Social Sciences, volume 29 no. 1",
            "2017", "Early academic careers section, Lucien Hanks and his wartime OSS service; identity only", C),
        src("nps", "https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm",
            "A Wartime Organization for Unconventional Warfare", "John Whiteclay Chambers II", "National Park Service", None,
            "Recruitment account and notes 17–19; Barbara Hans Waller interview, 19 March 2005", C),
        src("ap", "https://www.ctinsider.com/living/article/ThrowbackThursday-Welcome-back-to-school-14410536.php",
            "AP photograph of Dalton School students at New Milford", "Murray Becker, Associated Press", "CT Insider photo archive",
            "1941-03-18", "Caption naming Barbara Hans; not linked to the OSS filing", C),
    ]
    org = dict(key=P + "university", organization_id="190e4f75-64f8-5ea9-aac2-b620b3a8f195",
               canonical_name="University of Illinois", historical_name="University of Illinois",
               organization_type="university", sector="academia_and_research", city="Urbana",
               state_or_region="Illinois", country="United States")

    def ref(slug, locus=None, support="supports"):
        return dict(source_key=P + slug, locator_override=locus, support_type=support)

    def site_row(page, row, box):
        return ref("index-p" + str(page), f"Printed PDF p. {page}, row {row}, Box {box}", "context_only")

    people, attempts, affiliations, claims = [], [], [], []

    def employment(pid, slug, role, statement, evidence, timing, match, refs, *, basis, start,
                   end=None, precision, immediate, confidence):
        k = P + slug
        affiliations.append(dict(key=k, person_id=pid, organization_key=P + "university",
                                 organization_name_as_found="University of Illinois", relationship_type="employment",
                                 employer_name_status="named", role_title=role, start_date=start, end_date=end,
                                 date_precision=precision, city="Urbana", state_or_region="Illinois", country="United States",
                                 immediate_pre_oss=immediate, last_civilian_pre_service=False, pre_oss_temporal_basis=basis,
                                 identity_confidence="confirmed" if pid == COZZENS else "high_confidence",
                                 claim_confidence=confidence, source_quality=A, publication_status="published",
                                 research_notes=timing))
        claims.append(dict(key=k, person_id=pid, affiliation_key=k, claim_text=statement,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           evidence_paraphrase=evidence, identity_match_assessment=match, match_notes=match,
                           temporal_assessment=timing, source_quality=A, claim_confidence=confidence,
                           publication_status="published", sources=refs))

    def record(pid, loc, name, status, identity, match, number, search, reviewed, note, action, variants=None):
        people.append(dict(person_id=pid, research_status=status, identity_status=identity, identity_evidence=match,
                           name_variants=variants, manual_review_required=status in {"needs_identity_review", "documented_prewar_employer_found"},
                           archival_review_priority="high" if pid != COZZENS else "medium", next_action=action))
        attempts.append(dict(key=P + "attempt-" + loc, person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index {loc}: "{name}"; {search}.', query_variant_type="university_register_and_wartime_leave",
                             started_at=DATE + "T13:15:00-05:00", completed_at=DATE + "T13:23:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, research_notes=note, next_action=action,
                             research_agent_version=VERSION, attempt_number=number))

    employment(HANKS, "hanks-faculty", "Associate in Psychology",
               "Lucien Mason Hanks Jr. held a University of Illinois psychology appointment before his wartime OSS work.",
               "The annual register lists him as Associate in Psychology. The trustees recorded his resignation effective September 1, 1942.",
               "The 1939–40 register supplies a documented observation, not a hire day. Although the resignation has an exact date, "
               "the minutes give no reason for it or date of first OSS employment.",
               HANKS_MATCH, [site_row(192, 10, 311), ref("register-1939"), ref("trustees", "Printed p. 94, physical PDF p. 38"),
                             ref("irish", support="context_only"), ref("keyes", support="context_only")],
               basis="documented_prewar", start="1939", end="1942-09-01",
               precision="Listed in 1939–40; end is effective resignation date", immediate=False, confidence="high")
    record(HANKS, "p192-r10", "Lucian M. Hanks Jr.", "documented_prewar_employer_found", "high_confidence",
           HANKS_MATCH, 1, "printed spelling, university register, resignation and historical OSS corroboration", 5,
           "Named university employment is supported. The records do not establish his exact first OSS day or all intervening work.",
           "Inspect Box 311 for hiring paperwork to establish when OSS work began and whether anything intervened.",
           ["Lucien Mason Hanks Jr.", "Lucien M. Hanks Jr."])

    employment(COZZENS, "cozzens-faculty", "Associate in Geography",
               "University of Illinois geographer Arthur Bertrand Cozzens was granted unpaid leave to work for OSS.",
               "The faculty register names him as a geography instructor. The Board then authorized the geography associate "
               "one year of unpaid leave expressly to work as an OSS geographer.",
               "Leave was effective September 1, 1942. The university appointment is the expressly documented immediate affiliation, "
               "not a resignation. The planned leave start is not independently dated OSS first duty.",
               COZZENS_MATCH, [site_row(96, 40, 151), ref("register-1940"), ref("trustees", "Printed p. 62, physical PDF p. 6")],
               basis="explicit_immediate", start="1940",
               precision="Documented as instructor in 1940–41; leave effective September 1, 1942", immediate=True, confidence="confirmed")
    record(COZZENS, "p96-r40", "Arthur B. Cozzens", "verified_employer_found", "confirmed",
           COZZENS_MATCH, 4, "same-board-minute follow-up, University of Illinois register and explicit leave for OSS", 3,
           "An earlier no-employer disposition is superseded by the contemporary leave evidence. Retain the original disposition and both separate Cozzens filings.",
           "Inspect Box 151 or the first OSS hiring record to confirm the first day of service; do not treat unpaid leave as resignation.",
           ["Arthur Bertrand Cozzens", "A. B. Cozzens"])

    claims.append(dict(key=P + "hans-candidate", person_id=HANS, claim_type="identity",
                       claim_text="A Barbara Hans recollection is retained for comparison, not assigned as education or employment.",
                       evidence_paraphrase="The NPS account describes Smith College and wartime recruitment. It uses Barbara Hans only. "
                       "An AP image caption uses the same short name for a Dalton School student in 1941, without a link to the archivally indexed middle name.",
                       match_notes=HANS_MATCH, identity_match_assessment=HANS_MATCH,
                       temporal_assessment="No prior role is assigned without resolving the competing short-name evidence.",
                       publication_status="withheld_low_confidence", claim_confidence="low", source_quality=C,
                       sources=[site_row(192, 24, 311), ref("nps", support="context_only"), ref("ap", support="context_only")]))
    record(HANS, "p192-r24", "Barbara Steua Hans", "needs_identity_review", "probable", HANS_MATCH, 1,
           "exact indexed spelling, short name, NPS history and Smith College versus contemporary photo context", 3,
           "The National Park Service finding is a concrete candidate. No school, surname change, or employment is attributed to the indexed person yet.",
           "Consult Box 311 and Smith College archival student records for the distinctive middle name or other independent identifier.")
    return dict(bundle_version=VERSION, reviewer="Before OSS University of Illinois faculty reviewer", sources=sources,
                organizations=[org], affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
