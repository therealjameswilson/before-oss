"""Resume page 206 from the Army checkpoint; save the remaining 24 first reviews."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1116-p206-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page206-closing_batch-1116_2026-11-29.json"
D = "D_correlative_or_secondary"
HIATT = "0b3102f6-da7b-56a5-81b8-e7b588f4d745"
HICKERSON = "4960091e-0cea-521a-a517-d99f1a94cbd8"
HIATT_ID = ("The full name and middle initial agree in the printed index and official Army file. Their nonshared "
            "protected fields agree after removing a single leading padding zero in the eight-character Army field.")
HICKERSON_ID = ("The full name and nonshared protected field agree between Box 332 and the Fifteenth Army promotion "
               "order after comparing the Army officer prefix and field spacing. A 17th Airborne Division order "
               "independently corroborates the name, commissioned grade and infantry service.")

# Page row | stable identity | research name variants | Army name hits, not identity matches |
# identity assessment | difference or evidence found | additional documents | targeted next step.
REVIEWS = """2|f90e9f2f-6996-5139-aa84-58f2ff69377b|Kenneth A. Hess / Kenneth Hess|2|ambiguous|Two Army entries agree on the name and initial. The index has no protected comparison value; nearby military roster results have different initials. No occupation can be transferred from either match.|-|Match the date or place of birth before following either Army career.
6|2a70d52e-815d-5f9a-8d21-cac09cd9dc78|Arlene M. Hesse / Arlene Hesse / Arlene Hess|0|ambiguous|A 1953 Librascope staff notice identifies Arlene Hesse, without the indexed initial. It supplies no earlier job or OSS connection. Hess remains a query variant only.|librazette|Resolve identity and look for an earlier appointment or staff list; do not backdate the 1953 notice.
7|fcb183d1-ce42-5a96-92eb-92a662a29926|Henry Hesse / Henry Hess / Heinrich Hesse|10|ambiguous|The index gives no middle initial or protected comparison field. The Army name sweep retrieves ten records; neither the 1939 Fort Lee affidavit nor older advertisements for a same-name shop distinguish the indexed person.|affidavit shop|Use a birth year, location or branch from the jacket before comparing the ten official entries.
8|7b7dc79f-d2b8-538f-9247-26a94035f9f9|John Hessel / J. Hessel|1|ambiguous|Army histories distinguish civilian radio engineering at the Signal Corps Laboratories and later uniformed service for a John Hessel. No source ties those jobs, or the separately found Army enlisted entry, to the private value in the OSS index.|hessel-test hessel-outcome|Compare the indexed field with the Signal Corps personnel jacket and appointment record before attributing either career.
12|cf63196b-da51-5050-bd24-6bcd643a8816|Frederick R. Heuberger / Frederick Heuberger / Fred Heuberger|0|unresolved|The full-name wartime workplace and federal searches did not establish a link. Results for Richard Heuberger and for Carl Heuberger in a voter list do not match the indexed given name.|-|Seek a birthplace or personnel classification before opening geographically specific directories.
20|92dabf41-6604-560d-b54d-2b65a4328b21|Abraham Hewitt / Abram Hewitt / A. Hewitt|0|ambiguous|A cemetery research project documents a same-name 1942 draftee and a prior trust-company employer but says his service location was unknown. No independent evidence ties that candidate to this OSS filing, so the employer is withheld.|greenwood|Compare Box 331 against the 1942 draft and induction trail; do not assume the Abram spelling.
23|5590f910-2498-563e-9bb3-971bbefdd108|Daniel B. Heyl / Daniel Heyl / D. B. Heyl|1|ambiguous|One Army entry agrees on the name and middle initial. No index comparison field or pre-OSS appointment independently links it. The same surname as another Box 331 entry is not corroboration.|-|Obtain a verified identifier or unit before assigning the occupation in the Army entry.
25|bb2f561f-b354-5263-adea-5089905ce515|John G. Heyman / John Heyman / John G. Heymann / John G. Hyman|0|unresolved|Official and wartime occupation searches returned other Heyman and Heymann given names. The middle initial does not independently support any spelling expansion or workplace.|-|Confirm full name and wartime role; compare spelling variants only as search terms.
26|ed0a2607-02c9-51c3-9e2a-e899761b4c73|Anne K. Heyniger / Anne Heyniger / Ann Heyniger|0|unresolved|The New-York Historical Society finding aid catalogs a different Heyniger form. A later biographical mention of an Anne does not supply a matching initial, OSS link, or an appointment at a school.|lundi|Identify the indexed person from her own records before treating an institutional mention as a lead.
27|eb2df1cd-cfbd-5239-929d-d3a8518350b1|John G. Heyns / John Heyns / John G. Heys|0|unresolved|The Calvin periodical index has a John G. Heys. That different spelling does not confirm the OSS entry. No official or occupational record tied an expanded name to the indexed form.|banner|Confirm the middle name and identify location before pursuing the Heys spelling.
28|25764a87-3259-5749-bc7f-5919f31bcf34|Capt. Robert E. Heyns / Robert Heyns|1|ambiguous|The index records Capt. A same-name Army entry reports an enlisted grade at entry and does not match the private field. Different career stages are possible; neither the entry nor the Berkeley biography of Roger W. Heyns identifies this Captain's branch or civilian employer.|berkeley|Check the grade and officer field in wartime appointments or Navy and Army officer files before linking the enlisted entry.
29|0b3102f6-da7b-56a5-81b8-e7b588f4d745|Earle B. Hiatt / Earl B. Hiatt / Earle Hiatt|1|high_confidence|The official Army entry dates to April 10, 1940 and matches the seven-digit index value when the Army file's leading padding zero is removed. The period occupation mapping has not been established; no civilian job, grade or Army unit is inferred.|tech|Identify the 1940 civilian work and any later assignment or transfer date from the jacket.
30|8cb37861-1932-5b3e-b04f-4cfe704f70e4|Randall L. Hibbard / Randall Hibbard / R. L. Hibbard|0|unresolved|The 1940 census transcription identifies Randall B. Hibbard, not the indexed middle initial. It provides no OSS bridge and is not accepted as an alias or a career source.|randall|Match an independent period identifier before pursuing any geographic census or work record.
31|c9c44142-4839-5b70-bf9f-863426a43b10|Richard E. Hibbard / Richard Hibbard / Richard E. Hibberd|0|unresolved|The official Army name comparison yields no exact name and initial. Wartime military roster and newspaper results did not supply corroboration for the indexed initial or a dated civilian role.|-|Use an exact identifier or a location from Box 332 rather than relaxing the middle initial.
32|ee44c7b3-4024-55d1-b6d4-574b25bbba10|John A. Hibner / John Hibner / John A. Hibbert|0|unresolved|The private value yields no bulk-file comparison. A cemetery transcription gives John Robert Hibner; a later federal appointment lists John A. Hibbert. Neither supports correcting the spelling, choosing a branch, or attributing a prior job.|hibner hibbert|Check the original jacket for identifier format and branch before comparing military career sources.
34|4960091e-0cea-521a-a517-d99f1a94cbd8|Arthur D. Hickerson / Arthur Hickerson / A. D. Hickerson|1|high_confidence|The division order identifies an infantry second lieutenant with the 17th Airborne Division on March 24, 1945. A May promotion list agrees with his full name and index field. An earlier enlisted entry with the same name is not bridged by those sources. The OSS transfer or assignment date remains unknown.|hickerson-go hickerson-so|Find the OSS assignment date, the last Army posting before it and the last civilian employer independently.
35|9561e4e8-4067-5073-a3fe-94a4d26216af|Horace G. Hickerson / Horace Hickerson|0|unresolved|A draft-card lead describes Horace Silas Hickerson, not the indexed middle initial. The card image was not used; no supporting wartime or employment link establishes a name expansion.|-|Confirm birth details and middle name in the indexed jacket before seeking a draft or census record.
36|2c122ef0-066a-59ba-8d0a-f4abf24fa100|Francis B. Hickey / Francis Hickey / F. B. Hickey|0|unresolved|British naval officer listings and U.S. cemetery records found in the wartime search refer to different middle names. The indexed name and initial did not yield a corroborated assignment or workplace.|navy|Obtain a full middle name and branch or agency before pursuing more namesakes.
37|8824620c-dcc2-511d-a6c5-aa21cfa65f89|William P. Hickey / William Hickey / W. P. Hickey|4|ambiguous|Four full-name-and-initial matches appear in the Army file. The index provides no comparative field, and other official occupational search results join nearby names rather than identifying this person.|-|Use dated branch or residence-level identifiers from the jacket before comparing any Army occupations.
39|ae5c1dba-2751-5e6c-9360-582f0e6fd502|Robert D. Hickman / Robert Hickman / R. D. Hickman|6|ambiguous|Six Army entries match the name and initial; none matches the protected value. The Pennsylvania Military College memorial names David E. Hickman Jr., not Robert. A Vietnam namesake is outside the chronology.|pmc|Resolve the branch and protected field; do not treat the six Army entries as one career.
42|4e0e2a8f-273d-5bfe-bb57-59fa77c2f262|Auburn L. Hicks / Auburn Hicks / A. L. Hicks|0|unresolved|The Army search did not match the name or indexed field. Newspaper and occupation searches commonly interpret Auburn as a city or school. A municipal cemetery list uses Auburn as a geographic heading, not this given name.|soule|Recheck the original file for alternate given name or branch before repeating geographic searches.
43|8118b805-8daa-5f6b-afff-f540f6f95ce1|John R. Hicks / John Hicks / J. R. Hicks|12|ambiguous|Twelve Army entries have the same name and initial. A county veteran list gives no OSS identifier. The famous economist is one namesake possibility, not an identification; no civilian role is assigned.|sevier|Compare a dated assignment and geographic identifier before attributing any candidate career.
44|be97c907-4fac-5c3a-9576-1a3d5857dc65|Mary E. Hicks / Mary Hicks / M. E. Hicks|1|ambiguous|One Army entry and an Army first lieutenant listed in a cemetery transcription share the name and initial. Neither independently connects to the unnumbered OSS filing, and neither establishes an earlier employer.|mary|Seek a protected comparison field or branch from the file; examine staff and appointment records separately.
45|094be915-c639-5507-9643-6745d2539bc7|Norman E. Hicks / Norman Hicks / N. E. Hicks|0|unresolved|The short protected value has no padded Army-file hit. The Norman Eugene Hicks genealogical lead and later same-name mentions do not independently link an occupation or an alternate name to the OSS entry.|-|Seek the original number format and identity, then check branch-specific records and dated jobs."""

MATERIALS = (
    ("librazette", "https://computermuseum.informatik.uni-stuttgart.de/ftp/lgp30/librazette/1950_-_1959_files/530100%20Librazette.pdf",
     "The Librazette, January 1953", "Librascope", "University of Stuttgart Computer Museum", "1953-01",
     "Printed p. 3, Arlene Hesse staff mention, no indexed initial", C),
    ("affidavit", "https://www.govinfo.gov/content/pkg/SERIALSET-10546_00_00-115-0754-0000/pdf/SERIALSET-10546_00_00-115-0754-0000.pdf",
     "U.S. Congressional Serial Set, Henry Hesse affidavit", "Henry Hesse", "U.S. Government Publishing Office", "1939-02-25",
     "Affidavit signed at Fort Lee; no OSS or occupational linkage", A),
    ("shop", "https://tile.loc.gov/storage-services/service/sgp/sgpbatches/batch_dlc_doggerbank_ver01/data/sn78004456/print/1915122601/0010.pdf",
     "The New York Times, December 26, 1915", "The New York Times", "Library of Congress", "1915-12-26",
     "Image 10, Henry Hesse specialty shop advertisement; namesake lead only", C),
    ("hessel-test", "https://www.govinfo.gov/content/pkg/GOVPUB-D114-PURL-gpo107516/pdf/GOVPUB-D114-PURL-gpo107516.pdf",
     "The Signal Corps: The Test", "George Raynor Thompson and others", "U.S. Army Center of Military History", None,
     "Reference to January 19, 1942 memorandum for John Hessel, Chief of Field Radio Section", A),
    ("hessel-outcome", "https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/S%20PDF/signal-corps-2.pdf",
     "The Signal Corps: The Outcome", "George Raynor Thompson and Dixie R. Harris", "U.S. Army Center of Military History", None,
     "Narrative identifying John Hessel's engineering work before uniformed service; not an independent OSS identity link", A),
    ("greenwood", "https://www.green-wood.com/2021/world-war-ii-project-second/",
     "World War II Project: Costa–Krutz", "Green-Wood Cemetery", "Green-Wood Cemetery", "2021",
     "Abraham Hewitt entry, 1942 draft and service chronology; namesake lead only", B),
    ("lundi", "https://findingaids.library.nyu.edu/nyhs/ms104_causeries_du_lundi/all/",
     "Causeries du Lundi records", "New-York Historical Society", "NYU Special Collections Finding Aids", None,
     "MS 104, Heyniger entry uses a different name form", B),
    ("banner", "https://www.calvin.edu/hh/Banner/1965-1974%20A-L.pdf",
     "Personal Announcements in the Banner, 1965–1974, A–L", None, "Calvin University", None,
     "Heys entry is not linked to John G. Heyns", B),
    ("berkeley", "https://psychology.berkeley.edu/about/history/memoriam",
     "In Memoriam: Roger W. Heyns", "University of California, Berkeley", "Department of Psychology", None,
     "Roger W. Heyns entry; different forename and initial", B),
    ("randall", "https://walnuthills.historyforge.net/census/1940/3930",
     "1940 Census transcription, Randall B. Hibbard", None, "Walnut Hills HistoryForge", "1940",
     "Randall B. entry; middle initial differs from the index", D),
    ("hibner", "https://www.interment.net/data/us/il/sangamon/campbutler/index_hehof.htm",
     "Camp Butler National Cemetery, surnames He–Hof", None, "Interment.net", None,
     "John Robert Hibner; not the indexed John A.", D),
    ("hibbert", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1947-pt5/pdf/GPO-CRECB-1947-pt5-7-1.pdf",
     "Congressional Record, Senate, May 29, 1947", "U.S. Congress", "Government Printing Office", "1947-05-29",
     "Printed p. 6078, John A. Hibbert listing; different surname", A),
    ("hickerson-go", "https://worldwartwoveterans.org/wp-content/uploads/2024/10/17th-Airborne-Division-General-Orders-Part-2-of-3.pdf",
     "General Orders No. 30, 17th Airborne Division", "Headquarters, 17th Airborne Division",
     "U.S. Army; digital scan via World War Two Veterans", "1945-05-08",
     "Part 2, PDF p. 43; Infantry, Second Lieutenant Arthur D. Hickerson, 24 March 1945", A),
    ("hickerson-so", "https://www.indianamilitary.org/106ID/AllRef/074.pdf",
     "Fifteenth U.S. Army Special Orders No. 105", "Headquarters, Fifteenth United States Army",
     "U.S. Army; reproduction via IndianaMilitary.org", "1945-05-16",
     "Promotion orders, end of named Infantry column; exact protected comparison, not reproduced", A),
    ("navy", "https://www.unithistories.com/officers/RN_officersH5.html",
     "Royal Navy Officers 1939–1945, H", None, "Unit Histories", None,
     "Hickey entries; Francis Alexander differs from Francis B.", D),
    ("pmc", "https://digitalwolfgram.widener.edu/digital/api/collection/p16069coll12/id/9/download",
     "Pennsylvania Military College", "Pennsylvania Military College", "Widener University Archives", None,
     "World War II memorial list, David E. Hickman Jr.; not Robert D.", B),
    ("soule", "https://www.auburnny.gov/DocumentCenter/View/425/Soule-Cemetery-1800s-to-2010-PDF",
     "Soule Cemetery interment list", "City of Auburn", "City of Auburn", None,
     "Geographic Auburn heading; does not identify the given name", A),
    ("sevier", "https://sevier.tngenealogy.net/research-assistance/records-resources/31-military/37-sevier-county-world-war-ii-veterans?showall=1",
     "Sevier County World War II Veterans", None, "Sevier County TNGenWeb", None,
     "John R. Hicks entry not connected to the indexed filing", D),
    ("mary", "https://www.interment.net/united-states/texas/bexar-county/san-antonio/fort-sam-houston-national-cemetery/transcription/837.php?page=713",
     "Fort Sam Houston National Cemetery, page 713", None, "Interment.net", None,
     "Same-name Mary E. Hicks officer; candidate without an index link", D),
)


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official()[:3], ("index", "army", "tech"), strict=True)]
    sources[0].update(locator="Printed p. 206, Boxes 331–332; protected fields omitted",
                      archival_identifier="RG 226, Entry A1-224, Boxes 331–332")
    sources[1]["locator"] = "ASNEF.FIN.DAT; page 206 exact-name and private comparisons"
    sources.extend(dict(source(P+k, url, title, author, repo, day, loc, qs), access_date=DATE)
                   for k, url, title, author, repo, day, loc, qs in MATERIALS)
    orgs = [
        dict(key=P+"army-org", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", organization_type="military service", sector="military", country="United States"),
        dict(key=P+"airborne", canonical_name="17th Airborne Division, U.S. Army", historical_name="17th Airborne Division",
             organization_type="Army division", sector="military", country="United States",
             normalization_notes="A U.S. Army division, distinct from Fifteenth U.S. Army headquarters. The regiment is not asserted."),
    ]
    people, attempts, affs, claims = [], [], [], []

    def idx(row, box):
        return dict(source_key=P+"index", locator_override=f"Printed p. 206/{row}, Box {box}", support_type="context_only")

    def ref(key, locator=None, support="supports"):
        return dict(source_key=P+key, locator_override=locator, support_type=support)

    def verified(row, pid, filename_key, org, role, date, identity, timing, statement, refs, basis):
        key = P + filename_key
        pub = "published" if basis == "documented_prewar" else "publish_qualified"
        affs.append(dict(key=key, person_id=pid, organization_key=P+org,
                         organization_name_as_found="Army" if pid == HIATT else "17th Airborne Division",
                         role_title=role, relationship_type="military_assignment", start_date=date,
                         date_precision="Single dated observation; not a documented assignment interval",
                         pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                         claim_confidence="high", source_quality=A, publication_status=pub, research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key,
                           claim_type="other_pre_oss_affiliation", claim_text=statement, evidence_paraphrase=timing,
                           identity_match_assessment=identity, temporal_assessment=timing, source_quality=A,
                           claim_confidence="high", publication_status=pub, match_notes=identity,
                           sources=[idx(row, 332), *refs]))

    for line in REVIEWS.splitlines():
        row, pid, name, hits, identity, note, reviewed, followup = line.split("|")
        row, hits = int(row), int(hits)
        box = 331 if row <= 28 else 332
        docs = reviewed.split() if reviewed != "-" else []
        followup = f"Review Box {box}. {followup}"
        status = "needs_identity_review" if identity == "ambiguous" else "requires_archival_review"
        assessment = HIATT_ID if pid == HIATT else HICKERSON_ID if pid == HICKERSON else note
        extra = {}
        if pid == HICKERSON:
            extra = dict(commissioned_officer=True, personnel_category="commissioned_army_officer")
            status = "needs_temporal_review"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=assessment,
                           research_status=status, manual_review_required=True, archival_review_priority="high",
                           next_action=followup, **extra))
        rejected = (hits if pid != HIATT else 0) + int(pid not in {HIATT, HICKERSON} and bool(docs))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'Printed p. 206/{row}, Box {box}; "{name}"; exact name with OSS and '
                                         'World War II; CIA Reading Room, NARA, LoC and GovInfo discovery; '
                                         f'dated work, directory or military records; {hits} exact Army name hits; '
                                         f'additional documents: {", ".join(docs) or "none confirmed"}.'),
                             query_variant_type="page206_closing_context_and_name_comparison", attempt_number=1,
                             started_at=DATE+"T21:12:00-05:00", completed_at=DATE+"T21:18:00-05:00",
                             outcome="source_reviewed", sources_reviewed=2+len(docs),
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             research_notes=note, next_action=followup, research_agent_version=VERSION))
    verified(29, HIATT, "hiatt-army", "army-org", "Army entry; unit and grade not established", "1940-04-10", HIATT_ID,
             "The Army entry predates OSS. It does not establish the last military assignment before OSS, "
             "and the 1940 civilian occupation field is not assigned a meaning without period support.",
             "The Army recorded Earle B. Hiatt's entry on April 10, 1940.",
             [ref("army", "Entry dated April 10, 1940; protected crosswalk"), ref("tech", support="context_only")], "documented_prewar")
    verified(34, HICKERSON, "hickerson-airborne", "airborne", "Infantry second lieutenant", "1945-03-24", HICKERSON_ID,
             "The division order attests an assignment on March 24, 1945. It does not date OSS service "
             "or show that the division was his immediately preceding assignment.",
             "A wartime order records Arthur D. Hickerson as an infantry second lieutenant with the 17th Airborne Division on March 24, 1945.",
             [ref("hickerson-go"), ref("hickerson-so")], "temporal_relation_uncertain")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 206 closing reviewer", sources=sources,
                organizations=orgs, affiliations=affs, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
