"""Document the Polish Army assignments behind the Stanislaw Gano index row."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page161-stanislaw-gano-opening_batch-1071_2026-11-29.json"
P = "b1071-gano-"
PID = "0a789e40-4766-54ba-aefb-bd54bedc669b"
C = "C_reputable_contemporary_or_scholarly"
MATCH = ("The printed Stanislaw Gano row specifies colonel and Polish Army. NARA's 1944 OSS cable description "
         "identifies Colonel Gano as the Polish intelligence director in London. The Polish archival scholarship "
         "gives his full name, earlier rank and dated appointments in the same staff organization.")
LOCATOR = "PDF p. 161, row 30, Box 261; Colonel, Polish Army note"


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator,
                support_type="context_only" if context else "supports")


def build_bundle():
    records = [dict(official_sources()[0], key=P + "index", access_date="2026-11-29",
                    archival_identifier="RG 226, Entry A1-224, Box 261",
                    locator=LOCATOR, rights_notes="Protected fields withheld.")]
    extras = [
        ("paduszek", "https://czasopisma.ipn.gov.pl/index.php/pa/article/download/2067/1864/2720",
         "„Kompromaty” mjr. Tadeusza Nowińskiego. Charakterystyki kadry i pracy polskiego wywiadu oraz kontrwywiadu w dwudziestoleciu międzywojennym i podczas II wojny światowej",
         "Konrad Paduszek", "Przegląd Archiwalny Instytutu Pamięci Narodowej", "2019",
         "Vol. 12, printed p. 240, entry 108 and editorial note 66; use the sourced assignment chronology, not the interviewee's character assessments", C),
        ("gajda", "https://dn-ihpan.edu.pl/images/DN2019-51-3/08_Gajda.pdf",
         "Antypolska działalność niemieckiej dyplomacji w Hiszpanii w latach 1939–1943",
         "Mateusz Gajda", "Dzieje Najnowsze, Institute of History of the Polish Academy of Sciences", "2019",
         "Vol. 51, no. 3, printed p. 164 and note 32; a June 24, 1941 report, Sikorski Institute archive, A.9.VI/10/1", C),
        ("cable", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-211.html",
         "Records of the Office of Strategic Services (RG 226): Entry 211",
         "National Archives and Records Administration", "National Archives and Records Administration", None,
         "Box 7, WN#23150, September 28, 1944 cable description; Colonel Gano, Polish General Staff in London", A),
    ]
    records.extend(dict(source(P + slug, *fields), access_date="2026-11-29") for slug, *fields in extras)
    organizations = [
        dict(key=P + "prewar-staff", canonical_name="Polish Army Main Staff, Second Department",
             historical_name="Oddział II Sztabu Głównego Wojska Polskiego", aliases=[],
             organization_type="interwar military staff department", sector="military", country="Poland",
             normalization_notes="Separate from the headquarters department of the wartime Commander-in-Chief in exile."),
        dict(key=P + "wartime-staff", canonical_name="Polish Commander-in-Chief's Staff, Second Department",
             historical_name="Oddział II Sztabu Naczelnego Wodza",
             aliases=["Oddział Informacyjno-Wywiadowczy Sztabu Naczelnego Wodza"],
             organization_type="wartime Allied military staff department", sector="military",
             normalization_notes="The archival study reports a 1942 renaming; NARA's 1944 description uses Polish General Staff. The staff remained Polish while based in exile."),
    ]
    roles = [
        ("technical", "prewar-staff", "Oddział II Sztabu Głównego WP",
         "head of the independent technical section", "1939", None, "Role attested in 1939; tenure not established",
         None, "Poland",
         "In 1939 Gano returned to the Second Department of the Polish Army Main Staff to head its independent technical section.",
         "The chronology predates the wartime exile assignment and the later OSS correspondence. The source gives a year, not exact tenure.",
         [ref("paduszek")]),
        ("deputy", "wartime-staff", "Oddział II Sztabu Naczelnego Wodza",
         "deputy head of the Second Department", None, None, "Documented June 24, 1941; tenure not established",
         None, None,
         "A June 24, 1941 report identifies Lieutenant Colonel Gano as deputy head of the Second Department of the Polish Commander-in-Chief's staff.",
         "The dated 1941 report precedes the later OSS contact. It documents the role on that date, not the start or span of his deputation.",
         [ref("gajda"), ref("paduszek")]),
        ("chief", "wartime-staff", "Oddział II Sztabu NW",
         "head of the Second Department", "1941-11-05", "1946-01", "Day of appointment and month of departure",
         "London", "United Kingdom",
         "Gano became head of the Second Department on November 5, 1941, and held the post through January 1946. A 1944 OSS cable identifies him in that Polish capacity in London.",
         "The Polish appointment predates OSS. The cable attests to London in September 1944, not his location for the whole tenure or a transfer into OSS.",
         [ref("paduszek"), ref("cable", "Box 7, WN#23150; September 28, 1944, identifies the contemporaneous Polish role")]),
    ]
    affiliations, claims = [], []
    for slug, org, raw, role, start, end, precision, city, country, assertion, timing, citations in roles:
        key = P + slug
        certainty = dict(source_quality=C, claim_confidence="high", publication_status="published")
        affiliations.append(dict(key=key, person_id=PID, organization_key=P + org,
                                 organization_name_as_found=raw, role_title=role, relationship_type="military_assignment",
                                 start_date=start, end_date=end, date_precision=precision, city=city, country=country,
                                 identity_confidence="high_confidence", immediate_pre_oss=False,
                                 last_civilian_pre_service=False, pre_oss_temporal_basis="documented_prewar",
                                 research_notes=timing, **certainty))
        context = [] if slug == "chief" else [ref("cable", context=True)]
        claims.append(dict(key=key, person_id=PID, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=assertion, evidence_paraphrase=assertion,
                           identity_match_assessment=MATCH, temporal_assessment=timing, match_notes=MATCH,
                           sources=[ref("index", context=True)] + citations + context, **certainty))
    action = ("Check Box 261 and the underlying OSS cable for whether the folder reflects Allied liaison or "
              "some additional documented relationship. Do not equate OSS correspondence with OSS employment.")
    return dict(bundle_version="batch-1071-opening-v1", reviewer="Before OSS page 161 records review",
                sources=records, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PID, identity_status="high_confidence", identity_evidence=MATCH,
                                     name_variants=["Stanisław Gano"], research_status="requires_archival_review",
                                     archival_review_priority="high", manual_review_required=False, next_action=action)],
                research_attempts=[dict(key=P + "research", person_id=PID, source_adapter="manual_primary_source_review",
                                        query_text='Index p. 161 row 30; "Stanislaw Gano" and "Stanisław Gano" with OSS, Colonel, Oddział II, 1939–1941, and Polish and U.S. archival sources.',
                                        query_variant_type="allied_service_dated_archival_disambiguation",
                                        started_at="2026-11-29T01:19:35-05:00", completed_at="2026-11-29T01:22:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=0,
                                        research_notes="Polish military assignments corroborated. The U.S. cable provides Allied contact only, not evidence of entering the OSS.",
                                        next_action=action, attempt_number=1, research_agent_version="before-oss-b1071-opening-v1")])


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
