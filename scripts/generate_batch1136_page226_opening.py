"""Replay Chito Isonaga's first page-226 documentary review."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source

DATE = "2026-11-30"
P = "b1136-p226-opening-"
OUTPUT = ROOT / "research/evidence-page226-opening_batch-1136_2026-11-30.json"
PERSON = "ed4f03ca-20c9-5612-8b08-61e5875fb47c"
MATCH = (
    "The printed exact name and nonshared short protected field agree with the numeric component of the "
    "Women's Army Corps entry in the merged language-school registry. The official Pacific Command tribute "
    "and the veterans' history independently corroborate her full name, Kauai connection and wartime Army service."
)
TIMING = (
    "The tribute places her schooling in Japan before she was back on Kauai at the start of the war. "
    "It names neither a school nor exact terms. Wartime Women's Army Corps service is separately documented; "
    "no source reviewed establishes a dated OSS appointment."
)


def build():
    index, _, _, _ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 365",
                    locator="Printed p. 226, row 1; protected field not reproduced")]
    material = (
        ("tribute","https://www.pacom.mil/Media/Speeches-Testimony/Article/1020637/commander-us-pacific-command-americans-of-japanese-ancestry-aja-nisei-veteran-t/",
         "Americans of Japanese Ancestry Nisei Veteran Tribute","Adm. Harry B. Harris Jr.",
         "U.S. Pacific Command","2016-12-05","As-delivered transcript, paragraph beginning with Chito Isonaga"),
        ("mis","https://java-us.org/wp-content/uploads/2023/09/7.pdf",
         "Military Intelligence Service (MIS) Registry Merged (alphabetical)","Japanese American Veterans Association",
         "Japanese American Veterans Association",None,"Physical p. 57, entry 2880; protected field not reproduced"),
        ("legacy","https://www.nvlchawaii.org/nisei-allowed-to-serve/",
         "Nisei Allowed to Serve","Nisei Veterans Legacy","Nisei Veterans Legacy",None,
         "The Nisei Women in the Military section; 1944 enlistment and language-school attendance"),
        ("java-photo","https://java-us.org/nisei-legacy/nisei-women-in-the-us-army/",
         "Nisei Women in the US Army","Japanese American Veterans Association; U.S. Army Signal Corps photograph",
         "Japanese American Veterans Association",None,"Army Signal Corps photograph caption identifies Chito Isonaga"),
    )
    sources.extend(dict(source(P+k,u,t,c,h,d,l,B),access_date=DATE) for k,u,t,c,h,d,l in material)
    key=P+"student"
    aff=dict(key=key,person_id=PERSON,relationship_type="student",role_title="Student in Japan",country="Japan",
             date_precision="Six years of schooling reported before return to Kauai; precise school and terms unknown",
             pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
             source_quality=B,publication_status="published",research_notes=TIMING)
    claim=dict(key=key+"-claim",person_id=PERSON,affiliation_key=key,claim_type="other_pre_oss_affiliation",
               claim_confidence="high",source_quality=B,publication_status="published",
               claim_text="Chito Isonaga attended school in Japan for six years before the war began.",
               evidence_paraphrase="The U.S. Pacific Command tribute says she studied in Japan for six years and was back on Kauai when the war began.",
               identity_match_assessment=MATCH,match_notes=MATCH,temporal_assessment=TIMING,
               sources=[dict(source_key=P+"tribute"),*(dict(source_key=P+s,support_type="context_only")
                                                     for s in ("index","mis","legacy","java-photo"))])
    action=("Review Box 365 for signed intake and the reason Isonaga is indexed in this series. "
            "Date any OSS connection separately from the Women's Army Corps and later CIA service, and look for a school or civilian employer.")
    update=dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=MATCH,
                research_status="needs_temporal_review",next_action=action,manual_review_required=True,archival_review_priority="medium")
    attempt=dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
                 started_at=DATE+"T04:30:00-05:00",completed_at=DATE+"T04:34:00-05:00",
                 query_text="Printed p. 226/1: Chito Isonaga, prewar school, Women's Army Corps, MIS language-school registry and possible OSS linkage.",
                 query_variant_type="firsthand_official_and_veterans_records",outcome="source_reviewed",sources_reviewed=5,
                 research_notes="Protected short-field comparison supports identity; official tribute names prewar student status, not an employer.",
                 rejection_reasons="Do not treat Army language training in 1945 or a later CIA career as OSS service, or name a school not identified in the source.",
                 next_action=action,research_agent_version=P+"v1")
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 226 opening reviewer",sources=sources,
                affiliations=[aff],claims=[claim],person_updates=[update],research_attempts=[attempt])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
