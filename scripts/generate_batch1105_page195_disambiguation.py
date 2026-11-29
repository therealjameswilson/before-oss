"""Preserve independent name checks without promoting unsupported biographies."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1105-p195-name-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page195-disambiguation_batch-1105_2026-11-29.json"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"

# Keep private comparison details separate from profile identity text.
ROWS = """9|682f65a2-eb78-5ca1-8cdc-e2a33b74aa66|Dorothy D. Harris|315|Exact middle initial, reversals, period directories, official OSS and institutional discovery|A local burial index has the exact forename and initial but no independent wartime identifier or dated employment. Later census discovery also did not bridge to the index. Do not transfer the lead to Dorothy O. Harris.|A same-name record does not provide an independent wartime identifier or date an earlier job. The two Dorothy Harris filings remain distinct.|denton
10|9e6ac34d-11fe-5c26-b05e-9d3e320620a5|Dorothy O. Harris|315|Exact middle initial O, reversed order and unsuffixed discovery; wartime rolls, period directories and LoC|Results under the unsuffixed name do not substantiate the printed O, an independent match, or a dated earlier role. The distinct Dorothy D. filing does not share an attributed role or a protected field.|No independent record establishes the identity or names an earlier employer. Keep this filing separate from Dorothy D. Harris.|-
20|699d050d-75de-55c1-9734-ae7b725320dd|Holton E. Harris|315|Exact initial and full name, WWII Signal Corps, Army Register, inventor records and Georgia Tech materials|Georgia Tech's student roster and a 2016 obituary independently give the unusual full name Holton Edwin Harris and agree on an earlier Louisiana connection. The obituary dates MIT graduation to 1944 and reports wartime Signal Corps service, but does not mention OSS. The 1972 patent corroborates the candidate's name and later field only. The official OSS row carries a shorter protected field not linked by these sources. Later positions cannot be treated as earlier employers.|Two sources identify a plausible same-name candidate. Neither links the candidate to the protected field or establishes the sequence of this filing's OSS assignment.|tech,obit,patent
24|0246fda4-41b2-5f07-bc50-f2e3ff6a71b8|John O. Harris|315|Initial O, Otto as a search variant only; indexed variants, international military sources and civilian directories|The adjacent John Otto Harris filing supplies a full middle name, whereas this one supplies an initial only and no protected comparison field. The same Box 315 does not establish duplication. Do not give this profile the other filing's pilot-register lead.|The initial and adjacent filing do not establish a duplicate. No earlier assignment or dated employment is attributed.|-
26|de82156c-9397-51f5-8cfe-57678285b044|John Otto Harris|315|Distinctive full middle name, initial variant, official catalog and WWII personnel sources in English and Danish|An external Danish wartime-aviation directory carries the exact full name but supplies a stub rather than a documented biography or underlying roster. It does not tie rank or service to this OSS filing or date an earlier job. Do not merge the adjacent John O. Harris.|An exact-name lead lacks an independent wartime corroborator. The John Otto and John O. filings remain separate.|danish
37|e95e8c11-9e5e-55e5-aac7-433a410568f8|Ted Harris|316|Ted, Theodore and Ted as a nickname; OSS source discovery, wartime biographical and archival collections|The British wartime testimony identifies a Ted Harris as Esmond Julian Lewis Harris and documents a different wartime pathway. No official identifier or dated sequence links either that person or postwar same-name references to the OSS filing. No earlier civilian work is assigned.|Ted may be a familiar form, but the wartime sources do not establish a full name or earlier role for this filing.|ted"""


def build():
    sources = [dict(official()[0], key=P + "index", access_date=DATE, locator="Printed p. 195, Boxes 315–316; original names retained",
                    archival_identifier="RG 226, Entry A1-224, Boxes 315–316",
                    rights_notes="The source row remains separate. Protected fields are withheld.")]

    def src(k, url, title, creator, repository, date, locator, quality, **fields):
        sources.append(dict(source(P + k, url, title, creator, repository, date, locator, quality), access_date=DATE, **fields))

    src("denton", "https://www.dentonpl.com/public/sc/cemetery/roselawn/garden_of_prayer.pdf", "Roselawn Garden of Prayer cemetery index",
        None, "Denton Public Library", None, "Physical p. 11, Dorothy D Harris name in an index entry; chronology and identity unlinked", D)
    src("tech", "https://repository.gatech.edu/server/api/core/bitstreams/0395600d-e909-42ed-9bad-ca176ace159c/content",
        "Georgia Tech student roster (digitized yearbook section)", None, "Georgia Tech Repository", None,
        "Physical p. 38, Holton Edwin Harris; student record for candidate, not an OSS match", B)
    src("obit", "https://dailyvoice.com/article/holton-harris-92-westport-resident/", "Holton Harris, 92, Westport Resident",
        None, "Daily Voice", "2016-04-07", "Biography and paragraph distinguishing schooling, military service and later employers", C)
    src("patent", "https://patentimages.storage.googleapis.com/e6/4c/4d/9bed6a772b773c/US3636540.pdf", "Temperature control alarm system",
        "Holton E. Harris", "United States Patent Office", "1972-01-18", "Printed p. 1, inventor name; postwar identity comparison only", A,
        archival_identifier="U.S. Patent 3,636,540")
    src("danish", "https://www.danishww2pilots.dk/profiles/?id=547", "Pvt. John Otto Harris",
        None, "Danish WW2 Pilots directory", None, "Profile 547; biography not supplied; discovery only", "E_discovery_only")
    src("ted", "https://www.conscienceww2.uk/stories-from-the-records/harris-ted", "Harris, Ted",
        None, "Conscientious Objection in WWII project", None, "Family memoir transcript identifies a distinct wartime candidate, not an index match", D)

    people, claims, attempts = [], [], []
    for line in ROWS.splitlines():
        row, person, name, box, query, finding, note, refs = line.split("|")
        citation = dict(source_key=P + "index", locator_override=f"Printed p. 195/{row}, Box {box}", support_type="context_only")
        links = [citation, *[dict(source_key=P + k, support_type="context_only") for k in refs.split(",") if k != "-"]]
        task = f"Use Box {box} to compare an independent wartime identifier and a dated earlier civilian or military role."
        if row in {"9", "10"}:
            task = "Read both Box 315 Dorothy Harris folders separately and corroborate a dated role without transferring information between them."
        if row in {"24", "26"}:
            task = "Compare both Box 315 filings and an original wartime roster before assigning the full middle name or an assignment."
        if row == "20":
            task = "Compare Box 315 with a wartime officer register and the candidate's education records before assigning the candidate's chronology."
        people.append(dict(person_id=person, identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                           archival_review_priority="high", manual_review_required=True, next_action=task))
        attempts.append(dict(key=P + "attempt-" + row, person_id=person, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 195/{row}, Box {box}, "{name}": {query}.',
                             query_variant_type="page195_ambiguous_name_review", attempt_number=1,
                             started_at=DATE + "T15:10:00-05:00", completed_at=DATE + "T15:19:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len(links), research_notes=finding, next_action=task, research_agent_version=VERSION))
        if refs != "-":
            claims.append(dict(key=P + "comparison-" + row, person_id=person, claim_type="identity",
                               claim_text="The comparison is not a supported attribution of an earlier role.", evidence_paraphrase=finding,
                               identity_match_assessment=note, match_notes=finding, temporal_assessment="The earlier employer or assignment and its place in the OSS chronology are not established.",
                               source_quality=B if row == "20" else "E_discovery_only" if row == "26" else D,
                               claim_confidence="low", publication_status="withheld_low_confidence", sources=links))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 195 source and namesake reviewer", sources=sources, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
