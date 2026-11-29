"""Reviewed final first-pass dispositions for the remaining page 192 filings."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1102-p192-close-"
VERSION = "before-oss-b1102-p192-close-v1"
OUTPUT = ROOT / "research/evidence-page192-closing_batch-1102_2026-11-29.json"
BERNICE = "88b8426f-4bef-5c9a-9db7-f328990a8e28"
CECELIAS = {"a784a337-5a28-52f5-86e2-b2ea833b4d2a", "86fb8b2a-f262-5c47-b6c9-5fd7b6dee9f2"}
PAIR = "b1102-page192-cecelia-hansen-hanson-review"
HANS_MATCH = (
    "A university alumni notice and the county history give the exact full name Bernice Brown Hanson. "
    "Her prewar name and teaching trail agree with the contemporaneous Fenchow embassy report and later accounts. "
    "There is no second identifier on the OSS filing and no independently documented date or role in OSS, "
    "so the linkage to this index is probable rather than confirmed."
)
HANS_TIME = (
    "The placement is documented for 1935–36. Neither the telegram nor the later histories establishes her "
    "final civilian work, who paid her, or when she joined OSS."
)
CECELIA_NOTE = (
    "Two filings in Box 312 have the uncommon given-name spelling Cecelia and surnames Hansen and Hanson. "
    "The Hansen row alone includes M; neither carries a protected identifier. The same box does not justify a merge. "
    "Cecilia is a search variant, not an indexed correction."
)

# Row, exact filing, disposition, reviewed channel, individual result, institutional comparison(s).
ROWS = """3|c07f37c2-b27e-5489-9e83-b3c6ae50e836|Mack A. Haney|310|I|Exact name, rank candidates, veterans and discharges|The Bay Pines transcription records the rank of captain and service in both world wars for a Mack A. Haney. It does not supply a comparison field or confirm it is this filing, and gives no civilian job.|haney
5|4638c9de-87a9-55f3-a0ee-5ef4f36e4bc5|Albert J. Hanket|310|I|Hanket and Hankel; Army and school records|The similarly named Chicago directory clerk is from 1911, and the Cathedral Latin class list gives Arthur Hanket, not Albert J. Do not combine the two.|hanket
8|a0bbe797-8e89-5843-9548-053c26987f98|Phillip B. Hankins|311|A|Phillip and Philip spelling; naval and Marine rosters|Other Hankins military entries do not independently match the printed middle initial and comparison field. The index supplies no rank or branch; do not assign a Navy or Marine job.|
9|a00d4961-f025-51f9-bdb8-5ffcabdbde2e|John Hanko|311|I|Exact name, civilian job, and military-cemetery comparison|A military cemetery transcription and later newspaper names do not independently link the filing's John Hanko to a dated job. No age or rank corroborates the candidate.|
11|5d43c445-bbdd-5760-ad05-32a6c3a8fc17|Wade N. Hanks|311|A|Original middle initial, surname plus given-name reverse search, period and official holdings|A shortened Wade Hanks result does not fix the middle initial or identify a dated workplace. Other Hanks filings, including the nearby Lucian Hanks, are separate.|
13|a5193cc0-f69b-58fd-bfdc-fa55aaac2ee8|David E. Hanlon|311|I|Exact initial and wartime Army and Navy name comparison|Military listings with another initial or David Hanlon alone do not establish which person this is. No independent corroborator connects a civilian employer.|
15|5ffb122e-2667-5617-8a7c-a47aa822ac3d|Clyde James Hanna|311|A|Full middle name and initial forms; government and 1940 employer discovery|Shortened Clyde Hanna and Hanna war-history hits lack a matching middle name or another wartime identifier. No prior activity is established.|
16|c3404903-2c54-549d-a48c-50060e39694d|George Mark Hanna|311|I|Full name, WWI draft lead and WWII name comparison|A genealogy result points to WWI and census records, but no inspected primary record ties the candidate to this filing's protected field. Neither the name nor draft registration alone establishes a branch or workplace.|
17|a11e4ee2-e005-59a1-a65c-f06568dcacee|James C. Hanna|311|I|Middle-initial queries, 1940 records and OSS-context comparison|Multiple Hanna and Hannah names have similar initials. No matched suffix, locality, wartime unit or filing identifier connects the records. Do not select any one census biography.|
18|f02e8e4a-d86c-5241-b424-1007838e3962|Walter C. Hanna Jr.|311|I|Junior and unsuffixed forms; British SOE catalog reference and U.S. period searches|A secondary index points to The National Archives reference HS 9/654/2 under Walter C Hanna. The catalog item was not independently readable in this review; the reference does not give Junior or tie to the protected field. It remains a candidate, not a posting.|
20|b4597607-776d-59fa-8d15-563c78a0427c|Elizabeth Hannay|311|I|Full name, period employment, UK service and U.S. archival search|Results for people with expanded forenames or married surnames lack a bridge to the indexed name and protected field. Do not infer a country, a rank, or an employer.|
22|db9e7c9f-84b8-5a41-8fe7-89e1eff3773d|George F. Hannon|311|I|Middle-initial comparison; period newspaper and federal collection searches|Directory and banking hits do not establish the exact identity against the original field. Do not transfer an occupation from a George Hannon without an independent match.|
23|c6d898c4-bae7-5130-8db2-52d3b231cf64|John Hanrahan|311|I|Exact name, middle initials in period results, archival and military lists|Military results include other middle names and foreign service contexts. None supports this filing's protected field and an earlier civilian role.|
25|4c7c50df-735c-5141-8aec-1f82a0608771|Henry Hilckew Hans|311|A|Exact Hilckew and shortened or OCR-variant surname search|The rendered original reads Hilckew Hans. Broad Henry Hans and related spelling hits provide no independently corresponding middle name or wartime filing. Do not normalize the middle name to a guess.|
27|32df46e7-f209-52e0-bc31-891b6973b5e5|Alfred Hansen|311|I|Danish archival and resistance searches; U.S. military-roster cross-check|The original Danish wording is in the rank-or column. It gives no rank. A North Dakota roster has an Alfred Hansen but no bridge to the Danish filing, and broad Danish records name multiple people.|dakota
29|a784a337-5a28-52f5-86e2-b2ea833b4d2a|Cecelia M. Hansen|312|I|Hansen and Hanson filings; Cecelia and Cecilia search forms|The Hansen filing with M does not independently establish a relationship to the otherwise unqualified Cecelia Hanson. Keep both names and persons.|
32|73164e27-6ed0-5349-85de-482d27886b36|Edward L. Hansen|312|I|Period military-name search and 1959 Air Force register comparison|The 1959 Air Force register gives Edward L. Hansen, but its comparison field does not agree with the filing. A later rank or employment cannot be attached to this person.|air1959
35|be051269-8474-5c33-a332-72e026019289|Harry A. Hansen|312|I|Exact initial; service and namesake directory searches|Similar Harry Hansen biographies have incompatible or incomplete middle-name and service details. No matched primary record establishes a pre-OSS activity on the protected field.|
39|8d6a7d02-1e6f-5653-96c6-f58d42b2425d|Richard A. Hansen|312|I|Middle initial and wartime branch, census and employer discovery|Several military and civilian Richard Hansen results have no matching wartime identifier, and the index offers none. The repeated name is not enough to assign a biography.|
40|052e697f-18f0-556d-844e-ecc0754e48a4|Verner J. Hansen|312|A|Exact name and Verner versus Vernon; servicemen and period archives|A matching wartime roster and employer were not established. A Vernon or Werner result does not authorize a correction of the index or an imported biography.|
42|86fb8b2a-f262-5c47-b6c9-5fd7b6dee9f2|Cecelia Hanson|312|I|Hanson and Hansen filings; wartime and civilian contextual searches|The Hanson filing lacks a middle initial. Graveside indexes and later names do not link this filing to the Hansen row or to a civil occupation.|
43|ed5257a5-e418-5650-b9da-852ccc94c173|Daniel G. Hanson|312|A|Exact initials; period school, Army, and institutional archival discovery|The results do not yield a dated role with both the exact middle initial and independent wartime context. No school, worksite, or service branch is assigned.|
46|6b46c78b-d1e1-53ff-93e4-c5cfbf014d62|Joseph O. Hanson Jr.|312|I|Joseph O Hanson with and without suffix; war rosters and local period discovery|The returned surname or unsuffixed matches do not independently establish the indexed Junior identity. Neither service nor an earlier employer transfers from an unsuffixed name.|"""


def build():
    sources = [
        dict(official()[0], key=P + "index", access_date=DATE,
             locator="Printed p. 192; names, rank and boxes visually checked; protected fields not reproduced",
             archival_identifier="RG 226, Entry A1-224, Boxes 310–312")
    ]

    def src(slug, url, title, creator, repository, date, locator, quality):
        sources.append(dict(source(P + slug, url, title, creator, repository, date, locator, quality), access_date=DATE))

    src("haney", "https://www.interment.net/united-states/florida/pinellas-county/bay-pines/bay-pines-national-cemetery/transcription/105.php?page=166",
        "Bay Pines National Cemetery: Veterans Affairs Database transcription", None, "Interment.net",
        None, "Haney, Mack A.; namesake discovery only", "D_correlative_or_secondary")
    src("hanket", "https://www.clatin.com/class-list-1941-1942/", "Class List: 1941–1942",
        "Cathedral Latin Alumni Association", "Cathedral Latin Alumni Association", None,
        "Arthur Hanket, class of 1941; different given name", B)
    src("dakota", "https://www.veterans.nd.gov/sites/www/files/documents/resource/H.pdf",
        "North Dakota military roster, H", "North Dakota roster compiler",
        "North Dakota Department of Veterans Affairs", None, "Alfred Hansen; unlinked namesake", A)
    src("air1959", "https://www.ibiblio.org/hyperwar/AMH/USAF/AirForce_Registers/1959.pdf",
        "U.S. Air Force register, 1959", "Air Adjutant General", "HyperWar historical scan", "1959",
        "Edward L. Hansen; postwar register and different protected comparison field, not reproduced", A)
    src("frus", "https://history.state.gov/historicaldocuments/frus1936v04/d518",
        "The Counselor of Embassy in China (Lockhart) to the Secretary of State", "Frank P. Lockhart",
        "U.S. Department of State, Office of the Historian", "1936-03-04",
        "FRUS 1936, The Far East, vol. IV, doc. 518, pp. 506–507; Fenchow school and Bernice Brown", A)
    src("carleton", "https://divinity-adhoc.library.yale.edu/chinacollegesproject/colleges.html",
        "The American Context of China’s Christian Colleges: Participating Colleges", "Carleton College Archives",
        "Yale Divinity Library", None, "Carleton section; Fenchow mission and Ming I Middle School", B)
    src("rascholar", "https://ras-china.org/sites/default/files/2022-04/RAS.Journal2020.pdf",
        "‘Out There in the Middle of the Fun’: A History of Carleton College in China, 1900–1936",
        "Evan Taylor", "Journal of the Royal Asiatic Society China", "2020",
        "Printed pp. 240 and 246: Bea Brown's 1935 trip and connection to the Carleton-in-China program", C)
    src("photo", "https://photographyofchina.com/author/haldore-hanson",
        "Haldore Hanson", "Photography of China", "Photography of China", None,
        "Collection introduction; Bernice Brown Hanson's Fenyang English teaching", "D_correlative_or_secondary")
    src("chicago", "https://magazine.uchicago.edu/9706/9706BOBBooks.html", "Books by Alumni",
        "University of Chicago Magazine", "University of Chicago", "1997-06",
        "Bernice Brown Hanson, AM ’38; identifies memoir and prewar China context", B)

    ppl, attempts, claims, affs = [], [], [], []

    def ref(slug, locator=None, relation="context_only"):
        return dict(source_key=P + slug, locator_override=locator, support_type=relation)

    def original(row, box):
        locus = "Printed p. 192 rows 29 and 42, Box 312" if row in {"29", "42"} else f"Printed p. 192 row {row}, Box {box}"
        return ref("index", locus)

    def attempt(row, pid, name, box, inquiry, note, action, citations, reject):
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 192/{row}, Box {box}: "{name}"; {inquiry}.',
                             query_variant_type="page192_index_namesake_and_period_discovery",
                             started_at=DATE + "T13:39:00-05:00", completed_at=DATE + "T13:44:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(citations),
                             candidate_sources_rejected=int(reject), rejection_reasons=note if reject else None,
                             research_notes=note, next_action=action, attempt_number=1,
                             research_agent_version=VERSION))

    for line in ROWS.splitlines():
        row, pid, name, box, disposition, inquiry, note, src_key = line.split("|")
        pair = pid in CECELIAS
        identity = "ambiguous" if disposition == "I" else "unresolved"
        status = "needs_identity_review" if disposition == "I" else "requires_archival_review"
        details = (
            "Compare both Box 312 folders for independently matching identifiers before linking or assigning a civilian job."
            if pair else
            f"Review RG 226 Entry A1-224, Box {box}, for an initial assignment, alternate full name and dated earlier work."
        )
        if row == "18":
            details = "Compare Box 311 and British reference HS 9/654/2 (C9050893); inspect rank and protected identifier privately."
        refs = [original(row, box), *([ref(src_key)] if src_key else [])]
        extras = dict(possible_duplicate_group=PAIR) if pair else {}
        ppl.append(dict(person_id=pid, research_status=status, identity_status=identity,
                        identity_evidence=CECELIA_NOTE if pair else note, manual_review_required=True,
                        archival_review_priority="high", next_action=details, **extras))
        attempt(row, pid, name, box, inquiry, note, details, refs, disposition == "I" and not pair)
        if pair:
            claims.append(dict(key=P + f"pair-{row}", person_id=pid, claim_type="identity",
                               claim_text="Two similar names in Box 312 are retained as separate filings.",
                               evidence_paraphrase=CECELIA_NOTE, identity_match_assessment=CECELIA_NOTE,
                               match_notes=CECELIA_NOTE, temporal_assessment="No dated earlier affiliation is established.",
                               publication_status="publish_qualified", source_quality=A, claim_confidence="medium",
                               sources=refs))
        elif src_key or row == "18":
            claims.append(dict(key=P + f"lead-{row}", person_id=pid, claim_type="identity",
                               claim_text="A candidate was not established as the person in this index filing.",
                               evidence_paraphrase=note, identity_match_assessment=note,
                               match_notes=note, temporal_assessment="No prior work is assigned from this comparison.",
                               publication_status="withheld_low_confidence", source_quality=A, claim_confidence="low",
                               sources=refs))

    refs = [original("41", "312"), ref("frus"), ref("carleton", relation="supports"),
            ref("rascholar", relation="supports"), ref("photo", relation="supports"), ref("chicago")]
    org = dict(key=P + "ming-yi", canonical_name="Ming I Middle School", historical_name="Ming I Middle School",
               aliases=["Ming Yi Middle School", "Mingyi Middle School"], organization_type="school",
               sector="academia_and_research", city="Fenyang (Fenchow)", state_or_region="Shanxi", country="China",
               normalization_notes="Host school at the Fenchow mission; kept separate from Carleton College and the mission board.")
    akey = P + "bernice-placement"
    affs.append(dict(key=akey, person_id=BERNICE, organization_key=org["key"],
                     organization_name_as_found="Fenchow mission school", relationship_type="professional_affiliation",
                     role_title="English teacher, Carleton-in-China placement", occupation="Teacher",
                     start_date="1935", end_date="1936", date_precision="Placement documented in 1935–36; exact endpoints unknown",
                     city="Fenyang (Fenchow)", state_or_region="Shanxi", country="China", immediate_pre_oss=False,
                     last_civilian_pre_service=False, pre_oss_temporal_basis="documented_prewar", identity_confidence="probable",
                     source_quality=B, claim_confidence="medium", publication_status="publish_qualified", research_notes=HANS_TIME))
    claims.append(dict(key=akey, person_id=BERNICE, affiliation_key=akey, claim_type="other_pre_oss_affiliation",
                       claim_text="The likely match taught English at the Fenchow mission school in 1935–36.",
                       evidence_paraphrase="The embassy telegram names Bernice Brown in connection with Fenchow during the 1936 school closure. "
                       "The Carleton archive summary identifies the program's host as Ming I Middle School. A collection description documents "
                       "Brown's English teaching; Taylor describes her 1935 trip and association with the program.",
                       identity_match_assessment=HANS_MATCH, match_notes=HANS_MATCH, temporal_assessment=HANS_TIME,
                       source_quality=B, claim_confidence="medium", publication_status="publish_qualified", sources=refs))
    action = "Compare Box 312 with the Carleton Mission Board placement records and dated wartime documents before confirming identity or a paid appointment."
    ppl.append(dict(person_id=BERNICE, research_status="needs_identity_review", identity_status="probable",
                    identity_evidence=HANS_MATCH, archival_review_priority="high", manual_review_required=True, next_action=action))
    attempt("41", BERNICE, "Bernice Brown Hanson", "312", "full and pre-marriage names, alumni record, embassy telegram, and Fenchow placement history",
            HANS_TIME + " A teaching affiliation is not a confirmed employer.", action, refs, False)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 192 closing archival review", sources=sources,
                organizations=[org], affiliations=affs, claims=claims, person_updates=ppl, research_attempts=attempts)


if __name__ == "__main__":
    result = build()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
