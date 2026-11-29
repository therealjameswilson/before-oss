"""Create the closing page 177 dispositions with reviewable evidence."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1087_opening_bundle import A, DATE, MATCH, ROOT

P = "b1087-p177-close-"
REVIEWER = "Before OSS page 177 closing reviewer"
OUTPUT = ROOT / "research/evidence-page177-goulet-through-granger_batch-1087_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1087.csv"

# Format: row, stable person ID, index display form, box, candidate ID, date, code,
# codebook physical page, historical category paraphrase, match rationale, outcome note.
ARMY = (
    (1, "35f5f2bf-7366-52ec-81e6-d09e77b24fdc", "Alexander Goulet", 285, "316443d3-497b-5ae3-ba37-0a892a7bdfc7",
     "1943-04-07", "031", 171, "secondary-school teacher or principal",
     "The surname and nonshared protected field agree. The given names Alexander and Alexandre are corresponding English and French forms; both records keep their exact wording.",
     "The code names neither a school nor a specific position. Uninitialed civilian leads do not independently establish a workplace."),
    (10, "4a7cc38a-06b9-507b-9719-be3a2ed974f7", "Daniel Grabel", 286, "184a19d6-8a6a-5626-b1b8-13bcced1f068",
     "1942-08-17", "057", 171, "athlete, sports instructor or sports official",
     "The Army transcription joins the surname and given name without a space. Its letters and nonshared protected field agree with the indexed Daniel Grabel.",
     "The code does not identify a sport, event or employer. The Library of Congress finding aid for Victor Grabel is a different given name."),
    (21, "bbd407e1-20cd-5736-b349-badb932a21df", "Billy P. Graham", 286, "3433b9b8-24a2-5358-ae12-6edf6bbfcee2",
     "1945-07-21", "736", 174, None, MATCH,
     "The code is a driving category, but the July 1945 entry does not establish a date before this person's OSS attachment. Do not attach the better-known Billy Graham's biography."),
    (30, "c0e2165e-7453-5d10-9e0a-b4f4bb674306", "Robert J. Graham", 286, "cb6c56c1-00f7-572d-91ab-a5edf8115a0d",
     "1945-04-06", "066", 171, "technician, excluding laboratory technicians",
     "The nonshared protected field, given name and middle initial agree. The Army transcription's GR HAM has a single gap in the position of the first A; it is not a spelling correction to the index.",
     "The category identifies neither technical specialty nor employer, or a date before OSS. The separate D-Day interview finding-aid lead lacks an independent crosswalk."),
    (32, "c9240cb1-f93b-58b4-a6dc-f3cc32ce7676", "Henry E. Grahn", 286, "993c9243-ad55-5e91-b589-9965a189abe9",
     "1943-11-18", "116", 171, "correspondence clerk",
     "Nonshared protected field, given name, surname and E initial agree. The Army transcription includes an additional C initial, not expanded or taken as a change to the index.",
     "The correspondence-clerk category names no business or government office. The unrelated Ritchie roster discovery does not establish an earlier unit."),
    (38, "ce7f1618-e86a-5724-a569-b64a04eaefff", "Rene C. Grammel", 287, "0c70624e-9a86-5815-a9a9-d84c5b696dc6",
     "1943-06-17", "068", 171, "semiprofessional work, not elsewhere classified", MATCH,
     "This residual category identifies no specific job. The declassified CIA draft mentions a Rene Grammel in Munich in 1946; that is not pre-OSS assignment or employment evidence. Preserve the index's 'also AS' note without expansion."),
)

# Case-specific review conclusions. Unverified leads never feed public claims.
# Counts are items opened and examined (including the index), not queries.
CASES = """5|d335cad4-43f7-52eb-b8a6-5069e135fcdb|Arthur R. Gourley|285|1|identity|Arthur and Arthur R. Gourley, Army and service rosters, period employment|No matched Army enlistment candidate. The R-initial index entry cannot be linked to the abbreviated names on Allied and United States service rosters.
6|b822cae1-35bb-5296-aa53-92948980bed5|Henri Gourmelin|285|4|archive|Gourmelin and Gourmelen, French sous-lieutenant, Resistance homologation and personnel records|The French files GR 16 P 265655 and AC 21 P 618084 share the indexed name and a Tours identity, but the inventories do not give the OSS cross-reference, prior posting or occupation. The Brest source is about a different, older Henri Yves Gourmelen; its quoted spelling variant does not establish the link. Do not assign his masonry work.
7|72f13e0c-bfd3-56f4-8313-53b962efcc2f|Bernard Gout|285|2|archive|Bernard Gout, French private, OSS roster and French military records|The French Resistance inventory has GR 16 P 265972 for a same-name person from Lyon. It does not establish the rank, joint-service sequence or a civilian job. The Bayard candidate with a different given name is not assigned.
9|5d1de36b-00fd-5bcf-90f5-7a8d568eb330|Paul Grabbe|286|2|identity|Paul and Pavel Grabbe, émigré memoir, period copyright and Library of Congress listings|The Library of Congress collection lists two music books by Paul Grabbe in 1940 and 1942. Authorship does not establish employment by the publisher, and the uninitialed index filing has no independent cross-reference to the author.
11|47409e7a-e52b-505e-962c-8a9cf0b80b41|Howard C. Grabow|286|1|archive|Howard C. Grabow, Grabow and Grabowski variants, Army and period civilian work|No concordant link connects the C-initial filing to shorter-name military or later records. Grabowski spelling is not treated as an alias without documentation.
12|3ca74edd-7595-5b8f-9665-aa8fab596cf3|Albert P. Grace|286|1|archive|Albert Grace, Captain Grace, service registers and prewar occupations|The index prints Capt. Navy and common-name Army discovery do not match both the P initial and a wartime identifier. Do not infer the branch from rank alone.
14|fb9c657c-60cc-5116-96d2-6cc2411cb01d|Ivan C. Grace|286|1|archive|Ivan and Ivan C. Grace, Texas roster, service records and employment|A regional Army transcription was surfaced but did not independently establish both an OSS link and a pre-service job. No employer can be taken from the roster.
16|9d440fbb-8fd9-5f05-8964-ed86ea5e6226|William T. Grady Jr.|286|1|identity|William T. Grady Jr and William Grady, airborne rosters and earlier work|Uninitialed records and longer and shorter surname forms cannot identify the T-initial Junior filing. An infiltration chronology returned in discovery is not evidence of this person's role.
17|ca959d18-c647-5a90-a824-3cfea0f43aed|Betty J. Graeff|286|1|archive|Betty Graeff, Betty J. Graeff, Graf and Graff search spellings, university and newspapers|The Graeff spelling remains distinct from adjacent Graf and Graff. No contemporary job record or second wartime identifier was established.
19|558d1dab-97a4-5228-b123-cfb4eb5b97a5|William F. Graff|286|1|identity|William F. Graff and Lieutenant Graff, French infiltration chronology and Army roster discovery|Different officers of similar names and nonmatching casualty leads do not identify the F-initial first lieutenant. Do not attribute an earlier unit or job.
20|40cf1ae2-b9df-591a-8803-7308825f6cfc|Anna D. Graham|286|1|identity|Anna D. Graham and Anna Graham, wartime civil directories, archives and occupation|The D-initial filing lacks two independent corroborating identifiers in the civil and war records surfaced by discovery. A shorter name is inadequate.
22|a59c508f-988c-5aca-bfc7-a25d0376472b|Henry F. Graham|286|2|identity|Henry F. Graham and Henry Graham, state unit roster and early civilian employment|New York's 27th Infantry Division register lists Henry L. Graham, not the F-initial filing. Do not borrow his unit or use other shorter-name hits as employment evidence.
23|0b2f885e-dec8-5557-b6d6-493f3abb0084|James W. Graham|286|1|identity|James W. Graham and James Graham, service rosters and newspaper employment discovery|Common-name service and newspaper results do not distinguish the W-initial person by two independent identifiers. No pre-OSS assignment or job is assigned.
24|c0384828-5762-5748-858d-74397fad852f|John O. Graham|286|1|identity|John O. Graham, John Graham, Smithsonian name alternatives and government directories|The Smithsonian John D. Graham archives are a different middle initial. Neither a similar shorter name nor a modern service record supplies a match.
25|e31be2d5-951c-58a5-8040-e75ad987a50e|Joseph A. Graham|286|1|identity|Joseph A. Graham and Joseph Graham, wartime Army and Navy rosters and trade listings|No independently corroborated position for the A-initial row; do not attach the neighboring L-initial filing or a common-name maritime entry.
26|2e741ff3-1b5e-5a92-9829-fd73a9f6fc51|Joseph L. Graham|286|2|identity|Joseph L. Graham, British wartime memorial and U.S. roster variants|The Patterdale memorial describes a Royal Army Service Corps driver. There is no second wartime cross-reference to the indexed L-initial person. Do not present a British affiliation or merge with Joseph A.
27|95e18ff5-42e8-526f-811f-13e72f431053|Milford R. Graham|286|1|archive|Milford R. Graham, Milford Graham, military, county and newspaper discovery|No dated named workplace or matching personnel record confirms the R-initial identity. The wartime surname-only research is not a job finding.
28|40de9bf1-df25-545a-a565-943646bc246d|Peggy T. Graham|286|1|identity|Peggy T. Graham, Peggy Graham and Margaret search variant, civil roles and historical directories|Margaret is a search alias only. Later directory and congressional results do not independently establish this T-initial person's legal name or earlier job.
31|3dc1aa32-ba2a-590a-b015-7194dc192247|William G. Graham|286|1|identity|William G. Graham, William Graham, officer registers, period occupation|Searching separately from the Billy P. Graham row did not corroborate the G-initial identity with a dated pre-OSS position. Do not merge the given names or borrow a chaplain or military role.
33|f4a840d1-ed93-5a39-a52b-237a9c87abfb|Alexander P. Grakavac|286|2|archive|Alex and Alexander Grakavac, Milwaukee Road employee magazine and earlier work|A 1949 Milwaukee Road employee magazine mentions Alex Grakavac in a social item. It does not name him as railroad staff, corroborate P, or document a wartime job. Do not assign his connection to anyone else's railway employment.
34|3a80e93d-e4bb-538a-8904-5f97867ea8b0|Walter J. Gralewski|286|2|identity|Walter J. Gralewski and Walter Gralewski, military casualty lists and regional work|The 5th Marine Division list returned a Walter S. Gralewski, not the indexed J initial; this near-match does not establish an earlier assignment.
35|8bd3a5c0-9822-57c7-ae68-c4d7c6684e7f|Gladys V. Gralow|286|1|archive|Gladys V. Gralow, Gralow and Graelow, period newspapers and civil appointments|No documentary match for the V-initial row or named work before OSS. Similar surnames and later administrative notices are not evidence.
39|0c9bdb3f-da70-5a71-a8aa-f71bbd047567|Frederick R. Grams|287|1|archive|Frederick R. Grams, Fred Grams and technician fifth grade, military and period directories|Keep the T-5 grade. No second service identifier or pre-OSS employment record was established; the grade is not a civilian trade or job.
40|66dc1fdf-0c25-5986-b2b2-b0ea454c03a4|Harry A. Granary|287|1|archive|Harry Granary, H. A. Granary, possible OCR variants, wartime name and prior work|Granary also appears as an ordinary word in results. No independent service or employment record resolves this A-initial index name and no corrective spelling is assigned.
41|bb57285a-3e74-5cd4-9d12-9f455fde37a3|Marcel E. Grand|287|2|identity|Marcel E. Grand and Marcel Grand, U.S. and French registers, patent and wartime discovery|The later patent for a French pharmaceutical firm names an uninitialed Marcel Grand. No evidence places its signatory in this OSS filing or backdates his later corporate role.
42|59e896ca-5ca7-5f1b-9ae6-e17582951178|James R. Grandin|287|1|identity|James R. Grandin, Grandin Jr, state archive and wartime records|A Maryland equity index does not establish the OSS filing or a job. The Grandin family's earlier history, including oil and banking, cannot be transferred to this person.
43|d80bf5d2-3ca6-57e0-8143-de8f883133b2|Michael A. Grandinetti|287|1|archive|Michael A. Grandinetti, Michael Grandinetti, WWII units and institutional name discovery|Later institutional or uninitialed candidates do not establish an A-initial wartime cross-reference. No civilian employer is assigned.
44|498bfb8a-aadd-582d-b8e1-f9a1285e6b4d|Cyrus W. Grandy Jr.|287|1|identity|Cyrus W. Grandy Jr, Cyrus Wiley Grandy, military and legal institutional registers|The multigenerational name repeats; a much later school alumni notice with a numbered suffix cannot be backdated or attached to the wartime Junior filing.
45|11c221f6-8d8e-50d0-b5ae-d56321f28db0|Donald R. Grangaard|287|4|identity|Donald R. Grangaard, contemporary banking press and Air Corps at Williams Field, OSS cross-reference|1942 trade press places a matching-name private in the Air Corps at Williams Field. A 1950 article places the banker's two summer jobs before his 1939 degree; a 1954 article describes a series of affiliates without individual start dates. No protected or independently corroborated link was established to Box 287. The bank headed by a relative is not assigned merely because it appears next to his name.
46|8d855023-3128-540c-9dd5-467ae869939c|Dorman V. Granger|287|1|archive|Dorman V. Granger and Dorman Granger, POW records, earlier occupation and wartime directories|Regional cemetery, Navy and POW search hits do not establish a wartime cross-reference for the indexed V-initial name. Do not infer a military assignment from surname matches."""

LEADS = {
    6: ("SHD GR 16 P 265655: https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf ; "
        "SHD AC 21 P 618084: https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-12/SHDAC_21P_DIR.pdf ; "
        "Brest namesake: https://www.resistance-brest.net/article4655.html"),
    7: "SHD GR 16 P 265972: https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf",
    9: "Nijinska collection appendix: https://findingaids.loc.gov/exist_collections/ead3pdf/music/2023/mu023015.apx6.pdf",
    22: "New York 27th Division roster: https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-g",
    24: "Smithsonian John D. Graham papers: https://sirismm.si.edu/EADpdfs/AAA.grahjohn.pdf",
    26: "Patterdale memorial: https://www.ullswatermemorial.co.uk/pdf/patterdale_war_memorial_book-of-remembrance-nov-2018-v40.pdf",
    30: "Ohio University Cornelius Ryan Collection Box 024, Folder 21: https://beta.fromthepage.com/ohiouniversitylibraries/d-day-accounts/box-024-folder-21-robert-j-graham",
    33: "Milwaukee Road magazine, September 1949, physical p. 33: https://www.milwaukeeroadarchives.com/MilwaukeeRoadMagazine/1949September.pdf#page=33",
    34: "Fifth Marines list: https://worldwartwoveterans.org/wp-content/uploads/2019/02/Wounded-in-Action-5th-Marine-Division.pdf",
    38: "CIA Reading Room draft, ch. 10, p. 6 n. 6: https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0011.pdf",
    42: "Maryland State Archives: https://msa.maryland.gov/megafile/msa/transer/t5100/t5190/000000/000035/pdf/mdsa_t5190_35.pdf",
    45: ("The Northwestern Banker, July 1942: https://fraser.stlouisfed.org/files/docs/publications/nfr/nwbanker/nwbanker_194207.pdf ; "
         "Commercial West, January 28, 1950: https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19500128.pdf ; "
         "Commercial West, January 23, 1954: https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19540123.pdf"),
}

NEXT = {
    6: "Compare Box 285 with original SHD GR 16 P 265655 and AC 21 P 618084 for matched rank, previous posting and work, without substituting Henri Yves Gourmelen.",
    7: "Compare Box 285 and SHD GR 16 P 265972 for the French private's wartime personnel and first prior-work entries.",
    9: "Check Box 286 and look for the author's name on an original assignment or employment record before assigning his publishing activities.",
    21: "Inspect Box 286 for the first OSS attachment date before interpreting the July 1945 observation as earlier work.",
    45: "Compare Box 287 with Donald R. Grangaard's Air Corps orders and contemporary First Bank Stock affiliate staff records; do not conflate the named banks.",
}


def build_bundle():
    sources = [dict(s, key=P + slug, access_date=DATE) for s, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 285–287", locator="Printed PDF p. 177",
                      rights_notes="The printed names and rank column were visually checked; protected identifiers are withheld.")
    sources[1].update(locator="ASNEF.FIN.DAT; private protected-field checks")
    sources[3].update(locator="Physical PDF pp. 171, 174–175; civilian occupational categories",
                      rights_notes="Occupation group descriptions cannot establish a named employer or timing before OSS.")
    affs, claims, updates, attempts = [], [], [], []

    def ref(s, loc=None, ctx=False):
        return dict(source_key=P + s, locator_override=loc, support_type="context_only" if ctx else "supports")

    def record(row, pid, name, box, status, match, note, query, count, *, high=False, reject=False, variants=None):
        action = NEXT.get(row) or f"Compare the original Box {box} personnel file against a dated independent identity and work or assignment source."
        updates.append(dict(person_id=pid, identity_status="high_confidence" if high else "unresolved",
                            identity_evidence=match, research_status=status, manual_review_required=not high or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 177/{row}: "{name}" with prior occupation and WWII OSS; {query}.',
                             query_variant_type="name_variants_official_period_employment_review", started_at=DATE + "T06:43:30-05:00",
                             completed_at=DATE + "T06:49:00-05:00", outcome="source_reviewed", sources_reviewed=count,
                             candidate_sources_rejected=int(reject), rejection_reasons=note if reject else None,
                             research_notes=" ".join(filter(None, (note, LEADS.get(row)))), next_action=action,
                             attempt_number=1, research_agent_version="before-oss-b1087-page177-close-v1"))

    for row, pid, name, box, _cid, date, code, page, role, match, note in ARMY:
        if role:
            key = P + f"army-{row}"
            timing = "The published date is an Army-entry observation, not the date of an appointment or an OSS transfer."
            common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
            affs.append(dict(common, identity_confidence="high_confidence", relationship_type="unknown", role_title=role, occupation=role,
                             start_date=date, end_date=date, date_precision="Army-entry observation only",
                             pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
            claims.append(dict(common, affiliation_key=key, claim_type="occupation",
                               claim_text=f"The {date} Army entry records the civilian category: {role}.",
                               evidence_paraphrase=f"Army occupation group {code}; no employer named.",
                               identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                               sources=[ref("army", f"Army entry {date}; protected field withheld"),
                                        ref("code", f"Physical PDF p. {page}, category {code}"),
                                        ref("tech", ctx=True), ref("index", f"Printed PDF p. 177, row {row}, Box {box}", ctx=True)]))
        record(row, pid, name, box, "occupation_only_found" if role else "needs_temporal_review", match, note,
               f"private nonshared Army field, historical codebook, and variant searches; {role or '1945 military timing'}",
               5 if row in (10, 38) else 4, high=True, variants=["Alexandre Goulet"] if row == 1 else None)

    for row_data in CASES.splitlines():
        row_s, pid, name, box_s, count_s, kind, query, note = row_data.split("|", 7)
        row, box, count = int(row_s), int(box_s), int(count_s)
        record(row, pid, name, box, "requires_archival_review" if kind == "archive" else "needs_identity_review",
               "No independent wartime identity concordance establishes a prior job or assignment.", note, query, count,
               reject=row in (6, 22, 24, 34, 41))
    return dict(bundle_version="batch-1087-page177-close-v1", reviewer=REVIEWER, sources=sources,
                affiliations=affs, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", row[10], REVIEWER, "army-page177-close-v1"))
