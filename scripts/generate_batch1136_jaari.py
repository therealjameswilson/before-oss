"""Replay Sender Jaari's documented schooling and earlier business occupation."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source

DATE = "2026-11-30"
P = "b1136-p226-jaari-"
OUTPUT = ROOT / "research/evidence-page226-jaari_batch-1136_2026-11-30.json"
PERSON = "5ccc7ce6-3faf-5a41-bc84-3b8976d3c40e"
MATCH = (
    "The full and distinctive name in the OSS index agrees with the Sorø alumni account. The account spells out the "
    "former surname Jankelow, the class year 1922 and later U.S. intelligence and Nuremberg service. The school "
    "annual independently lists the former name; its matching birth date is not reproduced. The 1972 reunion "
    "report and 1980 school reminiscences confirm the class and changed name."
)
ACTION = (
    "Review Box 366 for the first U.S. assignment, recruiting date, whether Army intelligence preceded OSS, "
    "and any employer or firm in Finland."
)


def build():
    index, _, _, _ = official()
    sources = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 366",
                    locator="Printed p. 226, row 29")]
    material = (
        ("annual", "https://skolehistorie.dk/701876.pdf#page=52",
         "Aarskrift fra Sorø Skole og Opdragelsesanstalt for Skoleaaret 1917–18",
         "Sorø Skole og Opdragelsesanstalt", "Dansk Skolehistorie / Danskernes Historie Online", "1918",
         "Physical p. 52, numbered student entry 40 under Sender Jankelow"),
        ("memorial", "https://slaegtsbibliotek.dk/2024/943276.pdf#page=17",
         "Soraner-bladet: Sender Jaari (S 1922)", None, "Soraner-bladet; Danskernes Historie Online",
         "1977", "Year 62, no. 7, printed p. 54 (physical p. 17); memorial in Danish"),
        ("reunion", "https://slaegtsbibliotek.dk/2024/943228.pdf#page=10",
         "Soraner-bladet: the 1922 class at its fiftieth reunion", None, "Soraner-bladet; Danskernes Historie Online",
         "1972", "Year 57, no. 8, printed p. 123 (physical p. 10); photo caption and reunion report"),
        ("recollection", "https://slaegtsbibliotek.dk/2024/943308.pdf#page=14",
         "Soraner-bladet: school reminiscences", None, "Soraner-bladet; Danskernes Historie Online",
         "1980", "Year 65, no. 9, printed p. 125 (physical p. 14); former surname printed Janckelow"),
    )
    sources.extend(dict(source(P+k, u, t, a, r, d, l, B), access_date=DATE) for k, u, t, a, r, d, l in material)
    school = dict(key=P+"academy", canonical_name="Sorø Akademis Skole", historical_name="Sorø Akademis Skole",
                  aliases=["Sorø Skole og Opdragelsesanstalt"], organization_type="school",
                  sector="academia_and_research", city="Sorø", country="Denmark",
                  normalization_notes="The memorial identifies the school as Sorø Akademis Skole. The earlier annual uses a longer school name; no claim about a successor is made.")
    school_timing = (
        "The 1917–18 annual lists him under his former surname and the alumni memorial reports his leaving "
        "examination in 1922. His exact starting date is unknown. The school was not an employer."
    )
    business_timing = (
        "The Danish memorial places most of his business activity in Finland through about 1940, before OSS was created. "
        "It does not name a business, say whether he was self-employed, or date his move into U.S. intelligence work."
    )
    common = dict(person_id=PERSON, pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                  claim_confidence="high", source_quality=B, publication_status="published")
    affiliations = [
        dict(common,key=P+"school",organization_key=school["key"],organization_name_as_found="Sorø Akademis Skole",
             relationship_type="student",role_title="Student",end_date="1922",
             date_precision="Listed in the 1917–18 school annual; leaving exam in 1922",city="Sorø",country="Denmark",
             research_notes=school_timing),
        dict(common,key=P+"business",relationship_type="unknown",occupation="Businessman",role_title="Businessman",
             end_date="1940",date_precision="Approximate endpoint in the retrospective memorial",country="Finland",
             research_notes=business_timing),
    ]
    claims = []
    for tag, kind, statement, paraphrase, timing, direct, context in (
        ("school", "other_pre_oss_affiliation",
         "Sender Jaari attended Sorø Akademis Skole in Denmark as Sender Jankelow and completed the school-leaving examination in 1922.",
         "The school annual lists his former name, and the alumni memorial reports the 1922 leaving examination.",
         school_timing, ("annual","memorial"), ("index","reunion","recollection")),
        ("business", "occupation",
         "An alumni memorial describes Sender Jaari as working mainly in business in Finland until about 1940.",
         "The memorial describes business work in Finland up to 1940 without naming a firm or employer.",
         business_timing, ("memorial",), ("index","annual","reunion")),
    ):
        claims.append(dict(key=P+tag+"-claim",person_id=PERSON,affiliation_key=P+tag,claim_type=kind,
                           claim_text=statement,evidence_paraphrase=paraphrase,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=MATCH,claim_confidence="high",source_quality=B,
                           publication_status="published",sources=[dict(source_key=P+s) for s in direct]+
                           [dict(source_key=P+s,support_type="context_only") for s in context]))
    update = dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=MATCH,
                  name_variants=["Sender Jankelow","Sender Janckelow"],research_status="occupation_only_found",
                  manual_review_required=True,archival_review_priority="medium",next_action=ACTION)
    attempt = dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
                   started_at=DATE+"T04:42:00-05:00",completed_at=DATE+"T04:44:00-05:00",
                   query_text="Printed p. 226/29: Sender Jaari, Sender Jankelow and Sender Janckelow; Danish school, business in Finland, and official OSS trail.",
                   query_variant_type="previous_surname_and_dated_institutional_sources",outcome="source_reviewed",
                   sources_reviewed=5,research_notes="Contemporary and later school documents establish the name change, education and earlier general business occupation.",
                   rejection_reasons="The alumni account does not date the first intelligence appointment, distinguish its agency, or name a pre-OSS employer. The separate NARA personnel lead was not accessible for verification.",
                   research_agent_version=P+"v1",next_action=ACTION)
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 226 documentary reviewer",sources=sources,
                organizations=[school],affiliations=affiliations,claims=claims,person_updates=[update],
                research_attempts=[attempt])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
