"""First dispositions for 13 name, employment, and Allied-affiliation leads."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1103-focus-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page193-focused_batch-1103_2026-11-29.json"
D = "D_correlative_or_secondary"
BENJI = "3bf85e19-6d7b-5826-8ac9-bf728d1091c2"

# Row, person ID, name, box, identity, question searched, finding, inspected source slugs.
ROWS = """3|e6135dca-4a28-56fe-a125-6d50c6728d7e|Major Hansteen|312|probable|Major Hansteen, Wilhelm von Tangen Hansteen, Norwegian major, attaché, Norwegian High Command and OSS liaison|Wilhelm von Tangen Hansteen held the grade of major as a military attaché and became a major general in early 1942. British liaison scholarship and U.S. presidential papers put him in Allied command, not on an OSS appointment. The filing gives no first name or date. Retain as a probable match, not a confirmed assignment.|hansteen,hansteen-calendar,eisenhower,soe
7|3bf85e19-6d7b-5826-8ac9-bf728d1091c2|Benji Hara|312|probable|Benji Hara, wartime radio engineer, Poston, Long Island, Radio Engineering Laboratories and official OSS/LoC discovery|Poston's dated report documents prior radio-repair experience; a trade account places a Benji Hara at Radio Engineering Laboratories in 1945. The exact uncommon name and occupation corroborate the civil sources, but no secondary identifier ties the civil evidence to the OSS filing or places the company before his OSS association.|poston,tradition,rel,ire
8|513e2e1e-4d15-516f-8b53-8ba55c0b38a7|George Yoshio Hara|312|ambiguous|George Yoshio Hara, Yoshio Hara, George Hara, MIS and institutional wartime rolls|The Minidoka honor roll distinguishes a George Hara from George Shigeru Hara. Neither establishes the filing's middle name, and the 100th Battalion roll is not a match to this full name. Do not import Benji Hara's work or assign an MIS role.|minidoka,100th
10|635c5301-8cc6-5936-907e-e69b107b7041|Thomas Alfred Harastany|312|ambiguous|Thomas Alfred and Thomas A. Harastany, Chicago directory, 1910–1945 and OSS|The 1911 directory lists a Thos. A. Harastany as a bookkeeper, without a named employer. It is too early and lacks a second identifier; a separately indexed later Thomas shows why the rare surname is not sufficient. No employment or Chicago locality is attributed to the filing.|chicago
11|6e69b8ca-382f-57aa-af1c-c31df7695bd0|Ralph L. Harbert|312|ambiguous|Ralph L. Harbert, Ralph Lee Harbert, period military rosters, government work and West Virginia publications|The 1969 West Virginia Blue Book and 1974 college directory are postwar and cannot date a wartime position or independently identify the filed person. The naval-register Harbert search did not supply the appropriate given name.|wv,kanawha
14|b03bdd97-7375-52c7-bc65-86560a0ac29a|Edwin F. Hardecker|312|ambiguous|Edwin F. Hardecker, Edwin Hardecker, contemporaneous military and industry records, and Newsday|The Newsday obituary gives the complete indexed name and an age consistent with possible wartime service. It gives no OSS connection or earlier employer, and no original service or employment record was independently linked.|newsday
15|3333d592-b704-5012-a166-e3c583df3590|Evangelos T. Hardeloupas|312|unresolved|Evangelos T. Hardeloupas, Evangelos Hardeloupas and Hardelupas, OSS and period occupational discovery|The visually checked index gives Hardeloupas. Other spelling hits did not independently match the full name and middle initial with a wartime identity. Do not infer nationality, resistance service or a profession from the name.|
18|dfbeb576-1c98-515c-b4fe-4d50ad1955fd|Shirley J. Harden|313|unresolved|Shirley J. Harden, Shirley Harden, OSS, wartime records and newspaper occupation variants|Searches primarily returned records with other names or initials, including Harden/Harding variants. No matching full middle name, wartime affiliation or employer was established; do not infer a clerical job.|
19|9d96922c-1ca6-523b-bdb5-b5f264e69411|Ethel A. Hardester|313|ambiguous|Ethel A. Hardester, Ethel Hardester, period Washington directory and official wartime search|An initial-based directory result does not establish an Ethel A. Hardester employment entry; other Ethel Hardester and Alexander leads do not independently connect to the OSS filing. Do not transfer the postwar Lucie R. Hardester role or assume a relationship between the two filings.|dc
20|eaf3c7a5-92c3-5eed-a493-263f6ee539aa|Lucie R. Hardester|313|probable|Lucie, Lucile and Lucie Reynolds Hardester, wartime federal directories and declassified findings|The original image reads Lucie, not Lucile. A later official release identifies a Lucie R. Hardester in an intelligence administrative context in 1961–63. The burial register expands a corresponding name, but does not connect the wartime folder. No pre-OSS role or direct personnel continuity is demonstrated.|declass,cemetery
39|3606be6c-73e3-5f5d-b00a-374f8c288795|Carl Hare|313|probable|Carl Hare, Carl Ha(a)re, Aalborg resistance, Danish records, school register and OSS/SOE context|The filing explicitly says Danish. The local historical literature records a Carl Hare in the Aalborg resistance and a 1937 school report names a student Carl Hare. Exact name and locality make the school plausible; no additional school-to-resistance identifier or OSS transfer is established. Do not read Danish as an OSS rank.|danish,school,hare-witness
40|e96cf93e-9545-5681-9b3c-e84da9d43ec9|Jacqueline B. Hare|313|ambiguous|Jacqueline B. Hare, Jacqueline Hare, OSS, 1944, secretarial and artistic namesake candidates|The 1973 Essex Police newsletter candidate is not corroborated by middle initial or period context. The artist Jacqueline Lamba Hare surfaced as a discovery lead but the B is not corroborated; no exhibit, employer or role transfers from either namesake.|essex
42|36a35de0-2ce9-5aa3-b28d-3c13ccd9d7b2|Edna Mae Hargis|313|ambiguous|Edna Mae Hargis, wartime employment, 1940s Texas newspaper and office searches|A Midland newspaper names Edna Mae Hargis as a church guild participant. Even where a social role is described, it is not paid employment and the newspaper gives no separate bridge to the OSS filing.|hargis"""


def build():
    sources = [dict(official()[0], key=P + "index", access_date=DATE,
                    locator="PDF p. 193; original name and rank columns visually checked",
                    archival_identifier="RG 226, Entry A1-224, Boxes 312–313")]

    def src(key, url, title, creator, repository, date, locator, quality):
        sources.append(dict(source(P + key, url, title, creator, repository, date, locator, quality), access_date=DATE))

    src("hansteen", "https://snl.no/Wilhelm_von_Tangen_Hansteen", "Wilhelm von Tangen Hansteen", None,
        "Store norske leksikon", None, "Military career; 1936–41 Helsinki attaché and subsequent promotion", C)
    src("hansteen-calendar", "https://runeberg.org/norkal/1935/0470.html", "Norges statskalender, 1935",
        "Norwegian state directory", "Project Runeberg scan", "1935", "Columns 815–816; General Staff lists Wilhelm von Tangen Hansteen", A)
    src("eisenhower", "https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Principal%20File.pdf",
        "Dwight D. Eisenhower: Principal File", "Dwight D. Eisenhower Presidential Library", "National Archives",
        None, "Finding aid; Hansteen, Wilhelm Von Tangen filing", A)
    src("soe", "https://fileserver-az.core.ac.uk/download/pdf/228196859.pdf",
        "The Special Operations Executive in Norway 1940–1945", "Ian Herrington", "De Montfort University",
        "2002", "Norwegian High Command liaison discussion and cited Hansteen correspondence", C)
    src("poston", "https://digicoll.lib.berkeley.edu/record/173565/files/cubanc_35_1_00259607ta.pdf#page=11",
        "Poston Community Enterprise and Colorado River War Relocation Project reports", "Colorado River War Relocation Project",
        "Bancroft Library, University of California, Berkeley", "1942-06-10",
        "Physical PDF p. 11; Daily Report of Activities and Accomplishments, radio repair interview", A)
    src("tradition", "https://api.pageplace.de/preview/DT0400.9798216232285_A63333715/preview-9798216232285_A63333715.pdf#page=20",
        "The Human Tradition in America 1865 to the Present: Introduction", "Charles W. Calhoun",
        "Rowman & Littlefield preview", None, "Printed p. xix; wartime Long Island electronics job, firm unnamed", C)
    src("rel", "https://www.worldradiohistory.com/Archive-Radio-Club-of-America/Radio-Club-of-America-Diamond-Jubilee-1984-Fall.pdf",
        "The REL Story", "Paul Gruber", "Radio Club of America, via World Radio History", "1984",
        "Diamond Jubilee Year Book, pp. 141–142; 1945 receiver project and later employment", C)
    src("ire", "https://w140.com/tekwiki/images/e/ec/IRE-Directory-1960-Members.pdf", "Institute of Radio Engineers Directory",
        "Institute of Radio Engineers", "TekWiki digitized directory", "1960", "Printed p. 205; Benji Hara listing under Hara, postwar corroboration only", C)
    src("minidoka", "https://www.nps.gov/miin/getinvolved/honorroll.htm", "Minidoka Honor Roll", "National Park Service",
        "Minidoka National Historic Site", None, "H section; George Hara and George Shigeru Hara listed separately", A)
    src("100th", "https://www.100thbattalion.org/history/veterans/rollcall/", "100th Infantry Battalion Roll Call",
        "100th Infantry Battalion Veterans Education Center", "100th Infantry Battalion Veterans Education Center", None,
        "H section, Hara entries; no exact George Yoshio Hara", B)
    src("chicago", "https://ldsgenealogy.com/IL/books/The-Lakeside-annual-directory-of-the-city-of-Chicago-1911-part-516.htm",
        "The Lakeside Annual Directory of the City of Chicago", "Chicago Directory Company", "LDS Genealogy transcription",
        "1911", "Part 516; abbreviated Thos. A. Harastany", D)
    src("wv", "https://www.wvlegislature.gov/legisdocs/publications/bluebook/WVS_Bluebook_1969.pdf",
        "West Virginia Blue Book", "West Virginia Legislature", "West Virginia Legislature", "1969", "Printed p. 190, Public Offices Section", A)
    src("kanawha", "https://www.glenville.edu/sites/default/files/2018-09/kanawhachen_1974.pdf", "Kanawhachen yearbook",
        "Glenville State College", "Glenville State University", "1974", "Printed p. 148, student directory", B)
    src("newsday", "https://www.legacy.com/us/obituaries/newsday/name/edwin-hardecker-obituary?id=5078735",
        "Edwin Hardecker obituary", None, "Newsday, via Legacy", "2004-02", "Opening identifying notice; no wartime or employer bridge", C)
    src("dc", "https://ldsgenealogy.com/DC/books/Washington-District-of-Columbia-city-directory-1921-part-170.htm",
        "Washington, District of Columbia, city directory", None, "LDS Genealogy transcription", "1921",
        "Part 170; search comparator does not establish an Ethel A. Hardester occupation", D)
    src("declass", "https://www.archives.gov/files/research/jfk/releases/2022/180-10145-10362.pdf",
        "Barker chronology and document extracts", "U.S. House Select Committee on Assassinations", "National Archives", None,
        "180-10145-10362, Barker p. 5; extract of memorandum dated 1963-08-21 refers to 1961 activity", A)
    src("cemetery", "https://ivyhill.org/ihc-web%20site%20core-bk%2004-12-10%20%20.pdf", "Ivy Hill cemetery register",
        "Ivy Hill Cemetery", "Ivy Hill Cemetery", None, "Hardester, Lucie Reynolds listing; identity lead only", B)
    src("danish", "https://fabech-holm.dk/onewebmedia/2024%20-%20Danmark_Frihedskamp_I.pdf", "Danmarks Frihedskamp, volume I",
        "Ebbe Munck, editor", "Digital book scan", None, "Aalborg resistance chapter; Carl Hare and the K company", C)
    src("school", "https://skolehistorie.dk/713208.pdf", "Aalborg Katedralskole annual report", "Aalborg Katedralskole",
        "Dansk Skolehistorie", "1937", "Printed p. 24, school award for 1935–36", B)
    src("hare-witness", "https://www.kystmuseet.dk/fileadmin/Arkiv/Skudhuller_i_skabet__indsendt_af_Jes_Reiner_Pedersen__Halvrimmen.pdf",
        "Skudhuller i skabet", "Jes Reiner Pedersen", "Kystmuseet", None, "Aalborg occupation recollection and wartime nickname; memory evidence only", D)
    src("essex", "https://essexpolicemuseum.org.uk/the-law-archive/n_7308lw.pdf", "The Law, August 1973", "Essex Police",
        "Essex Police Museum", "1973-08", "Printed p. 7; name comparator only, no matching wartime context", B)
    src("hargis", "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/a150da4d-b276-4b5c-926f-a225cc62fd06/content",
        "The Reporter-Telegram (Midland)", "The Reporter-Telegram", "Southwest Collection, Texas Tech University Libraries",
        "1949-07", "Printed p. 3; Wesleyan Service Guild article names Edna Mae Hargis as a hostess, not an employee", C)

    def ref(slug, relation="context_only", locator=None):
        return dict(source_key=P + slug, support_type=relation, locator_override=locator)

    followups = {
        3: "Compare Box 312 to Norwegian High Command London records and seek an original Hansteen liaison signature or dated OSS cross-reference.",
        7: "Open Box 312 for a second identity point and OSS entry date; compare it with the dated personnel or War Relocation Authority leave and employment records.",
        8: "Compare Box 312 and any War Relocation Authority or military index under the complete middle name Yoshio; do not inherit another Hara's role.",
        10: "Check Box 312 for age or locality before testing the 1911 Chicago occupation lead or later census namesakes.",
        20: "Seek a dated entry-on-duty record in Box 313 or an approved personnel-history source; compare the 1961–63 identity clue without backdating it.",
        39: "Read Box 313 and compare it to the Aalborg City Archives resistance files and original school registers; establish identity and chronology separately.",
    }
    public_match = {
        3: "The surname and Norwegian designation fit an Allied military candidate, but the filing has no given name or date to establish the match.",
        7: "The exact uncommon name and matching technical occupation corroborate the civilian records. The index has no independent identity field or entry date, so this is a probable match.",
        10: "A period namesake has not been independently linked to the middle name and the wartime filing.",
        11: "The exact name recurs in later records, but nothing independently identifies the person in this wartime filing.",
        19: "The directory results do not independently corroborate the indexed name and wartime identity. There is no documented link to the other Hardester filing.",
        20: "The original spelling is Lucie. Later records are compatible with the name and initial but do not establish continuity with this wartime filing.",
        39: "The exact name and the Danish index designation fit a likely wartime candidate. A second source tying the candidate to this filing is still needed.",
        40: "Sources with the same or similar given and last names do not corroborate the middle initial or the wartime filing.",
        42: "Local notices give the exact name but no corroborating wartime identifier for the indexed person.",
    }
    people, attempts, claims = [], [], []
    for record in ROWS.splitlines():
        row_text, pid, name, box, identity, inquiry, finding, keys = record.split("|")
        row = int(row_text)
        task = followups.get(row, f"Review RG 226 Entry A1-224, Box {box}, for an identifying detail and a dated prior assignment or workplace.")
        status = ("needs_temporal_review" if row == 7 else
                  "requires_archival_review" if identity == "unresolved" else "needs_identity_review")
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public_match.get(row, finding),
                           manual_review_required=True, archival_review_priority="high", research_status=status,
                           next_action=task))
        refs = [ref("index", locator=f"Printed p. 193, row {row}, Box {box}")]
        refs.extend(ref(key) for key in keys.split(",") if key)
        rejection = row in {8, 10, 11, 14, 19, 20, 40, 42}
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 193/{row}, Box {box}: "{name}". {inquiry}.',
                             query_variant_type="page193_exact_name_namesake_and_employment",
                             started_at=DATE + "T14:08:00-05:00", completed_at=DATE + "T14:14:00-05:00",
                             outcome="source_reviewed", attempt_number=1, sources_reviewed=len(refs),
                             candidate_sources_rejected=int(rejection), rejection_reasons=finding if rejection else None,
                             research_notes=finding, next_action=task, research_agent_version=VERSION))
        if row == 7:
            benji_refs, benji_match = refs, public_match[row]
        else:
            claims.append(dict(key=P + f"review-{row}", person_id=pid,
                               claim_type="identity" if keys else "archival_file_status",
                               claim_text=f"The available sources do not establish a pre-OSS role for the indexed {name}.",
                               evidence_paraphrase=finding, identity_match_assessment=finding, match_notes=finding,
                               temporal_assessment="No dated pre-OSS role is assigned by this review.",
                               source_quality=({10: D, 14: C, 19: D, 39: B, 40: B, 42: C}).get(row, A),
                               claim_confidence="low" if keys else "unresolved",
                               publication_status="withheld_low_confidence" if keys else "needs_review", sources=refs))

    common = dict(person_id=BENJI, identity_match_assessment=benji_match, match_notes=benji_match,
                  claim_confidence="medium")
    org = dict(key=P + "rel-org", canonical_name="Radio Engineering Laboratories, Inc.",
               historical_name="Radio Engineering Laboratories, Inc.", aliases=["REL", "Radio Engr. Labs., Inc."],
               organization_type="electronics manufacturer", sector="engineering_science_and_technology",
               city="Long Island City", state_or_region="New York", country="United States",
               normalization_notes="Historical electronics company; do not merge with other similarly named laboratories or later companies.")
    chrono = "The trade history supplies 1945 for the project, not the hire date or the order of this work relative to OSS. The scholarly account does not name its wartime employer."
    aff = dict(key=P + "rel-job", person_id=BENJI, organization_key=org["key"],
               organization_name_as_found="Radio Engineering Laboratories", relationship_type="employment",
               employer_name_status="named", date_precision="Documented in 1945; hire and departure dates unknown",
               pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="probable", claim_confidence="medium",
               source_quality=C, publication_status="needs_review", research_notes=chrono)
    claims.extend([
        dict(common, key=P + "radio-occupation", claim_type="occupation", source_quality=A,
             claim_text="A June 1942 report describes a probable match for Benji Hara as a radio engineer with earlier repair experience.",
             evidence_paraphrase="The project interviewed Benji Hara as someone with one year of radio repair experience; it discussed a possible shop, not an appointment or opened business.",
             temporal_assessment="The June 10, 1942 observation records earlier experience without a start date or the date of any OSS affiliation.",
             publication_status="publish_qualified", sources=[benji_refs[0], ref("poston", "supports"), ref("tradition")]),
        dict(common, key=P + "rel-claim", affiliation_key=aff["key"], claim_type="other_pre_oss_affiliation",
             claim_text="Radio Engineering Laboratories is a 1945 employment lead; the pre-OSS sequence is unproved.",
             evidence_paraphrase="A colleague's company history describes Hara working on a receiver in 1945. The 1960 directory lists him at that firm, but neither dates entry into OSS.",
             temporal_assessment=chrono, source_quality=C, publication_status="needs_review",
             sources=[benji_refs[0], ref("rel", "supports"), ref("ire"), ref("tradition")]),
    ])
    return dict(bundle_version=VERSION, reviewer="Before OSS page 193 archival reviewer", sources=sources,
                organizations=[org], affiliations=[aff], claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    payload = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
