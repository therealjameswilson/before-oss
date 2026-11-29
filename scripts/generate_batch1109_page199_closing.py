"""Complete first-pass archival routing for the remaining page 199 filings."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1109-p199-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page199-closing_batch-1109_2026-11-29.json"
JACK = "770be726-efca-554a-b457-29a6db11d52e"
C = "C_reputable_contemporary_or_scholarly"

# Cited namesakes have withheld claims. The other rows have index comparison
# and exact/variant discovery only, not an assertion of exhaustive searching.
HELD = """2|e5aea945-8773-5dda-b215-de35973c1c83|Mary Jane Hawley|Mary Jane and Mary J.; wartime office and archival discovery|Same-name death and surname indexes did not tie a wartime occupation to this filing. Neither a relative nor a partial directory name establishes a match.|
4|0b8e12f1-2a85-522d-a03d-0b651bbd6d98|George R. Hawthorne|George R. and George Hawthorne; military rosters, Library of Congress directories, archival discovery|Army and naval surname leads do not resolve the middle initial and protected field; a city directory cannot select the same person without another identifier.|
6|32af7a7f-4667-5dca-9790-393e0aed51b4|Marion J. Hay|Marion J., Marion Hay, and surname-first variation; prewar city directories and OSS context|The city directory discovery does not establish an exact match to a pre-OSS job; do not assume Marshall, Marian, or Hayes is a correction.|
10|9364efcf-1a5e-5c5b-b2aa-024003772b6b|Edward W. Hayden|Edward W. Hayden and E. W. Hayden; war records and memorials|Same-surname military results do not match this filing's abbreviated identifier and rank context. The seven-digit field is not augmented to manufacture an Army match.|
17|da958e84-21de-5df5-b0bf-c680a6cccf7b|Alfred Hayes|Sgt. Alfred Hayes; wartime Special Services, Army and publishing archives|An institutional publication discusses the writer Alfred Hayes's wartime Army Special Services work in Italy. It does not tie that writer or his press employment to this sergeant's OSS filing. Do not conflate Special Services with Strategic Services.|writer
18|b7f6e6b9-6005-570b-80b6-3fe910688511|Allen F. Hayes|Allen F. and Alan/Allan variations; veterans lists and wartime occupation|Local veterans lists and similar service names do not corroborate the original short field. Keep the printed Allen and request the indexed file.|
19|b133e800-8185-5716-a937-7e77f678c21b|Benjamin P. Hayes|Benjamin P., Ben P. and B. P.; wartime unit records and institutional finding aids|Unit and association collections did not establish the person. Do not confuse this filing with the neighboring Ben P. Haynes, or expand its short identifier to force an Army match.|
20|665a5b00-63c8-5701-b7f0-230c9a10119a|Beverly F. Hayes|Beverly F. and Beverly Hayes; wartime civic, institutional and military leads|Same-surname veterans and unrelated archival name registers lack another identifying detail. The index does not establish gender, branch, or prewar employment.|
22|b0e5592d-0bb2-5894-acbe-4c2ec9a538ef|Edward B. Hayes|Edward B. and E. B. Hayes; civilian grade, directories and veterans memorial discovery|A same-name Veterans Legacy Memorial entry does not establish the identity of this civilian filing or give earlier employment. Edward J. Hayes is a distinct filing.|
24|5ce9e4ca-b17a-5d51-b9ea-d9e96d43e6ee|Florence L. Hayes|Florence L. and Florence Hayes; archival discovery and period occupation|Name-only marriage and memorial leads do not establish Florence L.'s wartime identity. Do not attribute a workplace from family-name associations.|
25|233118bf-0f20-5454-a10d-da069c9ad6bc|Glenn Cecil Hayes|Glenn Cecil and Glenn C.; census references, wartime units and local press|Regional newspaper and census discovery produce partial names without tying Glenn Cecil to a precise pre-OSS occupation. Preserve Cecil as printed.|
26|37cc2de1-0ddb-5afb-90ce-764d74d39d4c|Helen J. Hayes|Helen J. and Helen Hayes; wartime office, directories and libraries|Famous performer and surname-only cemetery results are not matches on the middle initial and another identifier. Do not assign a media employer.|
28|a9a58196-9e72-5557-b75b-f49b33775940|John G. Hayes Jr.|Major, Jr.; John G. Hayes and John G. Hays; wartime officer lists and institutional records|The U.S. Air Force Academy Class of 1959 includes a later officer with this complete name and rank. That cohort is postwar and cannot be substituted. Dartmouth's 1943 partial-name line does not confirm this major's branch or employer.|usafa
29|26812a63-17c0-5c3a-b273-992dc808901a|Johnny O. Hayes|Johnny O., John O., and surname-first; wartime papers and state finding aids|State war-record guides do not provide a matching name and identifier for this person. Keep Johnny as indexed rather than assuming John.|
31|134b6288-247d-5a39-89a9-1b4cfb134d7d|Sterling Hayes|Sterling Hayes / Hays; draft and wartime reference discovery|The results do not connect an earlier role to this filing. The nearby Sterling W. Hayden is a different surname and must not be used.|
32|45d3e954-d771-5233-b2f1-09f0c83126d2|Vera K. Hayes|Vera K. and V. K.; Captain, Army and wartime institutional sources|Regional casualty and genealogical results lack both the middle initial and a corroborating appointment. Retain the printed rank without inferring assignment or occupation.|
34|66434f0b-0a72-5c02-a32b-f1d53578b4ac|Leslie F. Hayford|Leslie F. and Leslie Hayford; personnel sources and occupational directories|Broad publication results and nearby Hayford names do not establish a dated role or exact identity.|
35|e0b5041f-c3ab-51ed-9b07-66039b6511aa|Vivian F. Haymaker|Vivian F. and Vivian Haymaker; wartime city and paper searches|The separate Vivian King filing is not sufficient evidence of a variant. The index marks this file Out; retain that note rather than interpreting the file as lost. A Vivian B. cemetery entry does not resolve the initial.|
36|28ad46b8-5e24-54da-b8ad-f9186b6d01cd|Vivian King Haymaker|Vivian King and Vivian K.; institutional and wartime employment search|No contemporaneous source connected the complete indexed name to an earlier employer. Keep the adjacent Vivian F. filing separate pending comparison.|
38|973f8a1f-2c97-5534-b411-ab7e1e24e2ec|Warren N. Hayner|Warren N. and Warren Hayner; surveyor licenses and wartime records|The state surveyors' list supplies a same-name professional lead but not a corroborating wartime identifier or a dated pre-OSS surveying job. Preserve the seven-digit field as printed.|surveyor
39|b53910b4-19b6-5c0b-bad9-7943a97bfe61|Ann C. Haynes|Ann C., Anne C., and Ann Haynes; wartime and directory sources|Same-surname newspaper and directory hits did not tie an occupation to Ann C. Do not promote a spelling variant into the indexed name.|
40|1f0f2882-d1da-59e5-8f2a-018c9e152896|Ben P. Haynes|Ben P., Benjamin P., Haynes and similar Hayes discovery|Unrelated names and similar surnames do not provide an attributable career. The distinct Benjamin P. Hayes entry must remain separate.|
41|05ce5008-177b-5855-8eca-e420649fe573|James E. Haynes|James E. and J. E. Haynes; official military titles and wartime roster discovery|General Army histories and same-name records do not establish two corroborating identifiers. Do not adopt a rank from a namesake.|
42|4ea9a6fd-4c29-5a51-8a46-46c2ed33c5a1|Jewell G. Haynes|Jewell G., Jewel G., and Jewell Haynes; Army records and regional archival sources|Surname-only burial or civil register results do not connect the indexed short field to earlier work. Preserve Jewell and its variant as search terms only.|
43|7df14172-71fd-5009-902a-b9535c9f4803|Lewis M. Haynes|Lewis M., Louis M. and L. M.; military rosters and local occupational search|Military rolls contain many Haynes entries. An exact name with the same wartime field was not established; no serial padding, military branch, or employer is inferred.|
44|c376e133-e3f5-5696-9bee-b9df0311e0cf|Martha E. Haynes|Martha E. and Martha Haynes; wartime government and civil records|A genealogy lead gives the same name but does not identify the wartime filing. The original is Box 322, not the surrounding Box 321.|
46|a49daea4-03e1-5982-b5e1-0e8cc0530e27|Al B. Hays|Al B., A. B. Hays, and Hayes variant; wartime service and directory discovery|Source rows and directories did not establish the complete given name or earlier role. Keep Al as printed and Box 322 for retrieval.|"""

JACK_ID = ("The index gives Jack B. Hayes, captain, with a printed British note. The official Gazette gives "
           "the expanded name Jack Beresford Hayes and Royal Army Service Corps as an acting major in 1945. "
           "The British official history distinguishes J. B. Hayes from Charles Hayes and dates his earlier SOE service.")
JACK_NOTE = ("The British official history places J. B. Hayes in Section F of the Special Operations Executive "
             "by October 1941, before the OSS was created. The index supplies evidence of an Allied filing, not "
             "a U.S. appointment or direct transfer. The Gazette identifies his British Army corps in 1945 only.")


def build():
    source_rows = (
        ("index", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
         "OSS Personnel Files from Excel", "National Archives and Records Administration",
         "National Archives and Records Administration", "2010-12-23", "Printed page 199, Boxes 320–322", A),
        ("gazette", "https://www.thegazette.co.uk/London/issue/37138/supplement/3241/data.pdf",
         "Supplement to The London Gazette, 21 June 1945", "War Office",
         "The London Gazette", "1945-06-21", "Issue 37138, printed p. 3241; Jack Beresford Hayes, Royal Army Service Corps", A),
        ("soe-history", "https://www.generalstaff.org/WW2/Hist_UK/SOE-in-France_1940-44.pdf",
         "SOE in France: An Account of the Work of the British Special Operations Executive in France, 1940–1944",
         "M. R. D. Foot", "Her Majesty’s Stationery Office; official history, digitized reference copy",
         "1966", "Printed p. 173; October 1941 chronology and J. B. Hayes", A),
        ("mvr", "https://mvr.asso.fr/hayes-2/",
         "Hayes, Jack", None, "Mémoire Vive de la Résistance", None,
         "Biographical summary, 1941 chronology and Gazette linkage", "B_authoritative_institutional"),
        ("writer", "https://archives.stedwards.edu/digitalcollections/files/original/e6a0be43653e9d6bfa227eb741fa49d4.pdf",
         "Stars Over St. Edward’s", None, "St. Edward’s University Archives", None,
         "Printed p. 167, Alfred Hayes the writer; Special Services context only", C),
        ("usafa", "https://www.usafa59.com/classmate-date/hayes-john-g", "John G. Hayes",
         None, "U.S. Air Force Academy Class of 1959", None, "Honor roll entry for Major John G. Hayes Jr.; later namesake", C),
        ("surveyor", "https://www.bpelsg.ca.gov/pubs/num_land.pdf", "Land Surveyor’s Licenses Issued",
         "California Board for Professional Engineers, Land Surveyors, and Geologists",
         "California Board for Professional Engineers, Land Surveyors, and Geologists", None,
         "Physical p. 8, Warren N. Hayner; chronological roster does not establish an earlier job", A),
    )
    sources = [dict(source(P + k, url, title, creator, repo, date, loc, quality), access_date=DATE)
               for k, url, title, creator, repo, date, loc, quality in source_rows]
    sources[0]["archival_identifier"] = "RG 226, Entry A1-224, Boxes 320–322"
    quality_for = {row[0]: row[-1] for row in source_rows}
    organizations = [dict(key=P + "soe-f", canonical_name="Special Operations Executive, Section F",
         historical_name="Special Operations Executive, Section F", aliases=["SOE Section F", "F Section"],
         organization_type="British wartime government service", sector="military", country="United Kingdom",
         normalization_notes="Keep the British service and its French section separate from the American OSS. Historical role only.")]

    people, attempts, claims = [], [], []

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=support)

    def attempt(row, pid, name, task, topic, note, reviewed, rejected):
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            query_text=f'Printed p. 199/{row}: "{name}"; {topic}.', query_variant_type="page199_targeted_period_and_archive_discovery",
            attempt_number=1, started_at=DATE + "T17:18:00-05:00", completed_at=DATE + "T17:23:00-05:00",
            outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=rejected,
            rejection_reasons=note if rejected else None, research_notes=note, next_action=task,
            research_agent_version=VERSION))

    for line in HELD.splitlines():
        row, pid, name, topic, note, lead = line.split("|")
        row = int(row)
        box = 322 if row in (44, 46) else 320 if row <= 12 else 321
        task = f"Request Box {box}, printed p. 199/{row}; use the file’s dated biographical or service fields to corroborate a period source."
        people.append(dict(person_id=pid, identity_status="ambiguous" if lead or row in (22, 35, 36) else "unresolved",
            identity_evidence=("A same-name or adjacent filing is preserved as a lead, not as an independently confirmed person."
                               if lead or row in (22, 35, 36) else "The index filing remains separate; the examined sources do not verify earlier work."),
            research_status="needs_identity_review" if lead or row in (22, 35, 36) else "requires_archival_review",
            manual_review_required=True, archival_review_priority="high" if lead or row in (22, 28, 32, 35, 36) else "medium",
            next_action=task))
        attempt(row, pid, name, task, topic, note, 1 + bool(lead), int(bool(lead)))
        if lead:
            claims.append(dict(key=P + f"hold-{row}", person_id=pid, claim_type="identity",
                claim_text="Unverified candidate for further identity research", evidence_paraphrase=note,
                identity_match_assessment="No secure identity bridge between the secondary lead and the indexed file.",
                temporal_assessment="No verified pre-OSS occupation for this filing.", source_quality=quality_for[lead],
                claim_confidence="low", publication_status="withheld_low_confidence", match_notes=note,
                sources=[ref("index", f"Printed p. 199/{row}, Box {box}"), ref(lead)]))

    next_action = "Compare Box 321 with the original British personnel file for liaison, transfer, or another reason for the OSS index entry."
    people.append(dict(person_id=JACK, identity_status="high_confidence", identity_evidence=JACK_ID,
        name_variants=["Jack Beresford Hayes", "J. B. Hayes"], personnel_category="foreign_or_allied_military_personnel",
        commissioned_officer=True, allied_or_foreign_personnel=True, research_status="needs_temporal_review",
        manual_review_required=True, archival_review_priority="high", next_action=next_action))
    attempt(27, JACK, "Jack B. Hayes", next_action,
            "original Capt. and British note, Jack Beresford variant, Gazette and British official chronology",
            JACK_NOTE, 4, 0)
    status = dict(key=P + "aff-jack", person_id=JACK, organization_key=P + "soe-f",
        organization_name_as_found="Special Operations Executive, Section F", role_title="Section F officer",
        relationship_type="military_assignment", start_date=None, end_date=None, country="France",
        date_precision="Documented by October 1941; assignment start and end not established",
        pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
        source_quality=A, claim_confidence="high", publication_status="published", research_notes=JACK_NOTE)
    claims.append(dict(key=P + "claim-jack", person_id=JACK, affiliation_key=status["key"],
        claim_type="other_pre_oss_affiliation", claim_text="Jack Beresford Hayes was serving with the British Special Operations Executive by October 1941.",
        evidence_paraphrase=JACK_NOTE, identity_match_assessment=JACK_ID, temporal_assessment=JACK_NOTE,
        source_quality=A, claim_confidence="high", publication_status="published", match_notes=JACK_ID,
        sources=[ref("index", "Printed p. 199/27, Box 321, Capt. and British note"),
                 ref("gazette", "Issue 37138, p. 3241; full name and British military affiliation"),
                 ref("soe-history", "Printed p. 173, J. B. Hayes, October 1941", "supports"), ref("mvr")]))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 199 institutional and archival reviewer",
                sources=sources, organizations=organizations, affiliations=[status], claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    package = build()
    EvidenceBundle.model_validate(package)
    OUTPUT.write_text(json.dumps(package, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
