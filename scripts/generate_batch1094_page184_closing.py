"""Reproduce the remaining 35 research dispositions on printed OSS index page 184."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1094-p184-close-"
REVIEWER = "Before OSS page 184 closing reviewer"
OUTPUT = ROOT / "research/evidence-page184-groves-through-guida-closing_batch-1094_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1094_closing.csv"
GRULL = "6d8522c0-19af-5019-8da8-b9597323b56f"
GRUNSSTROM = "039e7b8a-c80f-5fc6-afd4-3c6babeb2336"
GRUSHKIN = "d0c06b6a-350a-507e-bc2b-ba704d4938b4"
GUADA = "b8fdedfd-7562-57ab-9fd9-f6ae42f07e32"
GUARINO = "48c85c61-cd03-59dc-8c78-4b464cf042fe"
GUBA = "76d97f7e-379e-5618-b549-3165ba8a5002"
GUENARD = "dd8e2124-c557-547e-97a8-dc22e984c2ec"
GUERNSEY_E = "6b734369-078e-512d-98f2-0731ae54ccd3"
GUERNSEY = "b9edd47f-ca8d-5ffb-a950-8f1a0548a939"

CRULL_MATCH = ("The Army entry reads Scott L. Crull, the spelling of a separate page 100 filing. "
               "A shared protected field does not show that the page 184 Scott L. Grull filing is the same person. The boxes differ.")
LASSE_MATCH = ("The index reads Grunsstrom and Lasse G.A.; the Army entry reads Grunstrom and Lasse G. "
               "The uncommon given name, matching first middle initial, and nonshared protected field support this comparison without correcting either spelling.")
PHILIP_MATCH = ("The wartime Army entry matches the exact name and nonshared protected field but records private in May 1944. "
                "The index prints Col. without a date. No promotion, correction, or agreement between the ranks is assumed.")
GUBA_MATCH = ("The Army short form John V. Guba agrees with the indexed John Vincent Guba and the nonshared protected field. "
              "The archive's expanded indexed name is retained.")

# Role labels are admitted only when the exact three-digit category is legible in the period list.
ARMY = (
    (1, "f69d88ca-a6cb-50a7-bf21-ee821bb8c6a0", "Ralph D. Groves", 297, "0ff1dd41-2671-51bd-beb4-72a2aec3badc", "1943-03-30", "827", 173, "fabrication of textile products, not elsewhere classified", MATCH, "A workplace cannot be inferred from a broad fabrication category.", "accepted"),
    (10, GRULL, "Scott L. Grull", 297, "bafb5e30-cc0c-55cc-b972-726f67956175", "1943-01-23", "788", 175, None, CRULL_MATCH, "Do not copy the other filing's Army occupation to this person.", "conflicting"),
    (15, GRUNSSTROM, "Lasse G.A. Grunsstrom", 297, "4d149809-9b96-52c2-9261-a0aefba2071d", "1943-06-12", "720", 174, "petroleum production", LASSE_MATCH, "The period list distinguishes petroleum production from miners and mining-machine operators, and from machinery oilers. No oil company, job title, or location is named.", "accepted"),
    (17, GRUSHKIN, "Philip Grushkin", 297, "d9dc5f80-0053-5fb4-88a8-96b9b3f88219", "1944-05-04", "048", 171, "draftsman", PHILIP_MATCH, "The Army civilian code supports a dated drafting observation only. The Cooper Union and book-design chronology is a separate candidate and does not reconcile the grades.", "conflicting"),
    (20, "bca0a336-b107-5591-96a7-c741d73786c7", "James M. Gualco", 298, "7d2dd404-9ef7-5540-9eb8-748e4e882142", "1943-03-26", "590", None, None, MATCH, "The historical code has not been verified against a concordant label. No mechanic specialty, industry, or employer is assigned.", "accepted"),
    (26, GUBA, "John Vincent Guba", 298, "af27bbce-a2f3-57b3-b6d9-6c8a2d6f41f4", "1942-09-03", "971", 175, "oiler of machinery", GUBA_MATCH, "This is machinery lubrication, not evidence of petroleum production, refining, or oil-company employment. No setting or employer is named.", "accepted"),
    (38, "4fbdbbbd-6cd3-56df-8421-1fbe54e6ae98", "Porfirio Guerrero", 298, "d1b87a17-1037-5425-8bc5-beea3e6e09c9", "1942-08-21", "583", 175, "mechanic or repairman, not elsewhere classified", MATCH, "The group names no specialty or repair business.", "accepted"),
    (39, "d78b8c90-8c9f-5b06-a984-e971af42da0b", "Paul J. Guerrieri", 298, "5f160ac5-2056-5e26-aa8b-ffd6f4db03ae", "1942-10-28", "678", 174, "machine shop or related work, not elsewhere classified", MATCH, "The group gives no shop, industry, exact duties or employer.", "accepted"),
    (43, "362af2db-2883-5893-a33f-58343830ef74", "William L. Guethle", 298, "53647550-b8d7-5ac5-85d6-93e5c4af10b1", "1943-06-25", "958", None, None, MATCH, "The adjacent documented codes do not establish the exact 958 label. No trade or company is inferred.", "accepted"),
    (44, "61c2029f-92a9-523f-92a1-7a95c1e841f2", "Abraham Guglielmino", 298, "9bfb1929-a517-58e1-a35c-34f0f19350d6", "1940-07-18", "999", None, None, MATCH, "Code 999 supplies no identifiable civilian occupation and does not imply unemployment, retirement, or student status.", "accepted"),
)

# All remaining people have individual query themes and conservative dispositions.
# Index checks and opened sources only count as reviewed sources; search snippets do not.
CASES = """2|f30d431f-eb61-5f5d-aa19-27de1646ac6b|Thomas Groves|297|identity|Thomas and Tom Groves; Army, Navy, government and earlier directories|The bare name lacks a branch, grade, initial, or protected field that would distinguish the military and civilian namesakes. No occupation is attached.
3|825003ca-c9b6-5f8d-be6e-3e25e8a7e17e|Julia M. Grow|297|archive|Julia M. Grow and Julia Grow; WWII civilian government, directories and period work|No identifiable M-initial wartime record supplies a dated previous workplace. Earlier and later Grow surname mentions cannot establish work or location.
4|4d22224c-b372-5cce-b2eb-9c26e00712cb|Cecil R. Grubaugh|297|identity|Cecil R. and Cecil Grubaugh; period service lists and jobs|The differently initialed Cecil Eugene Grubaugh biography does not corroborate this filing. No pre-OSS appointment or civilian job was found that matched the R initial.
5|8efbc650-e84d-56e7-af44-5940f136db5f|Andrew D. Gruber|297|identity|Andrew D. and Andrew Gruber; wartime personnel, Army and period work|The index does not bridge to the several uninitialed and similarly named Army entries. No pre-OSS occupation or affiliation is inferred from the surname.
7|b7349caf-1898-5891-8703-624826abec79|Edward Grubin|297|archive|Edward Grubin and Grubin surname; wartime Army, Navy and prior employers|No independently concordant professional or military record supplies an earlier role. Do not read branch or rank from the protected field's shape.
8|09a40fd5-0ffa-5ac4-b7cd-e06e285cbaf2|Louis Grudin|297|identity|Louis and Lewis Grudin; WWII, scientific and commercial directories|Search combinations did not link this filing with a dated earlier role. Grubin, Grudin and Grudin variants are not automatically the same person.
11|b05cf196-f160-58d4-bb6d-d9649169e48a|Arthur G. Grundig Sr.|297|identity|Arthur G. Grundig Sr., Arthur Grundig and suffix-free variants; WWII and business archives|No outside source bridged the G initial and Sr. suffix to an indexed appointment and earlier work. No connection to a same-surname manufacturer is assumed.
13|a196c3c2-4f27-5130-ba68-0115ed540504|George R. Grunert|297|identity|George R. and George Grunert; wartime military and earlier occupations|The better-known George Grunert military name lacks independent evidence of the indexed R initial and this file. Do not transfer a general's career by surname and given name alone.
18|e25c918c-7b85-5995-9840-f88957bed0aa|Vivette Gruver|297|archive|Vivette Gruver; literal and spelling variants, university periodicals, WWII and directories|No period institutional listing established an earlier employer, school, or alternate given name for this filing. Retain Vivette as printed in the given-name column.
21|6c65e7a6-5250-5f11-8000-5fd217e986ab|George J. Gualdoni|298|identity|George J. and George Gualdoni; Italian-American wartime names and employment|No period register or employer record establishes this J-initial identity. Similar names in immigrant, military and later municipal sources are not accepted.
27|3e6bbd5a-c228-5baa-9a9e-5a8bbd4668b0|Stella Gubar|298|archive|Stella Gubar; wartime civilian, refugee and period institutional searches|No dated pre-OSS workplace or institutional status was connected to the indexed person. Nationality and refugee status are not inferred from surname or search context.
31|a3e77e2a-999d-5ff1-8df7-0c6178b2b748|Harold Guddman|298|identity|Harold Guddman plus Gudman, Guttman and Goodman discovery variants; earlier work|The uncommon indexed spelling was not bridged to an alternate. Do not assign an employer or a wartime unit from any Goodman or Guttman name alone.
33|4fe0766b-70a5-5dcb-9c14-43476f899e15|Gustav Bismar Guenther|298|identity|Gustav Bismar, Bismarck and Günther variants; U.S. continental wartime repositories and directories|Army Staff name files contain other Guenther entries, not a corroborated person for this compound name. The unexplained numeric mark in the index grade column is not interpreted as rank, service number or unit.
34|5184fa90-c790-505b-9e48-b2a5a651c845|Wilfred Guentherm|298|identity|Wilfred Guentherm and Guenther/Günther for discovery, WWII employment and archival names|Retain the terminal m. No source verifies that an alternate rendering identifies this filing or supplies an earlier affiliation.
35|127d1d18-f46e-57ca-a2d8-65041dd62078|Loretta B. Guenthner|298|archive|Loretta B. and Loretta Guenthner; wartime civilian employment and earlier newspapers|The B initial and exact surname were not independently matched to a dated earlier job. Nearby Guenther spellings remain source-specific.
40|88263f7b-39c2-580a-8898-16955dbc6561|Groover Guerrini|298|identity|Groover and Grover Guerrini; wartime service, directories and prior occupations|No record corroborates the double-o given name or validates an alternative. A similar historical Italian surname alone is not an identification.
41|521dbd59-7b96-584f-9488-67f1a7f6bbc0|Lois V. Guess|298|identity|Lois V. and Lois Guess; federal civilian work, WWII rosters and period directories|The surname often resolves to unrelated text, and the V-initial identity was not corroborated. Other women named Lois in wartime public records do not identify this person.
42|c1c1d366-a009-5bd8-b35e-afe66558c3d1|John R. Guetel|298|identity|John R. and John Guetel; phonetic variants, earlier directories and military records|No R-initial or alternate-surname candidate ties an earlier workplace to this filing. No spelling correction or inferred nationality is made.
45|36ec29f5-995b-51ad-ba61-04aa047e2d5f|Claude W. Guice|298|identity|Claude W. and Claude Guice; Army and naval rosters and civilian work|The dated rosters and earlier-job searches did not establish a protected-field or file linkage. Other initials and surname variants do not supply a branch or employer.
46|ba864e29-7473-5c60-aca8-c82550cb0f26|Michael P. Guida|298|identity|Michael P. and Michael Guida; WWII service, directories and work|The common given/surname combination lacks an independent wartime link. A later trade or younger namesake cannot establish an earlier role."""


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 297–298", locator="Printed PDF p. 184",
                      rights_notes="Original names and grade marks visually checked; protected fields omitted.")
    sources[3].update(locator="Three-digit civilian categories, physical pp. 171, 173–175")
    sources.extend(dict(item, access_date=DATE) for item in (
        dict(source(P + "board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=24",
                    "OSS Personnel Board interview proceedings", "Office of Strategic Services Personnel Board", "Hoover Institution Library & Archives, Stanford University", "1944",
                    "Physical pp. 23–24, numbered entry XCVIII, spans page break; protected field compared privately", A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"),
        dict(source(P + "board-index", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8",
                    "Alphabetical roster, OSS Personnel Board interviews", "Office of Strategic Services Personnel Board", "Hoover Institution Library & Archives, Stanford University", "1944",
                    "Physical p. 8, Joseph P. Guarino, private", A), archival_identifier="HIA-GOODFELLOW-4-A-9-10-7"),
        source(P + "rbml", "https://library.columbia.edu/about/news/libraries/2013/2013_10_22_RBML_Acquires_Grushkin_Collection.html",
               "Rare Book & Manuscript Library Acquires Philip Grushkin Collection", None, "Columbia University Libraries", "2013-10-22",
               "Collection introduction and career chronology; postwar Cooper Union and NYU teaching", B),
        source(P + "archive-book", "https://www.paulshawletterdesign.com/2013/11/philip-grushkin-a-designers-archive/", "Philip Grushkin: A Designer’s Archive",
               "Paul Shaw", "Paul Shaw Letter Design", "2013-11", "Summary of archive catalogue: education, wartime cartography, postwar freelance work", B),
        dict(source(P + "bcra", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=91",
                    "Dossiers des agents du Bureau central de renseignements et d'action", "Service historique de la Défense", "Service historique de la Défense; museum-hosted finding aid", None,
                    "Physical p. 91; dossier 1318, Gabriel Guenard; underlying personnel file not examined", A), archival_identifier="GR 28 P 11 / 46, dossier 1318"),
        dict(source(P + "shd", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf#page=741",
                    "Dossiers administratifs de résistantes et résistants: lettre G", "Service historique de la Défense", "Service historique de la Défense; museum-hosted finding aid", None,
                    "Physical p. 741; multiple Guenard entries; underlying personnel files not examined", A), archival_identifier="GR 16 P 274132–274134"),
        source(P + "army-staff", "https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files.html", "Records of the Army Staff: Personal Name Files",
               "National Archives and Records Administration", "National Archives", None, "RG 319; Guenther name index, noncorroborating", A),
    ))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 184, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **person_values):
        action = action or f"Review Box {box} for identity, dated civilian history, and the appointment or transfer record."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity not in {"confirmed", "high_confidence"} or status == "conflicting_sources",
                            next_action=action, **person_values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 184/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:03:00-05:00", completed_at=DATE + "T10:08:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)),
                             rejection_reasons=rejection, research_notes=note, next_action=action, research_agent_version="before-oss-b1094-p184-close-v1"))

    def claim(slug, pid, match, statement, evidence, timing, refs, *, kind="identity", affiliation_key=None, confidence="medium", publication="publish_qualified", quality=A):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=affiliation_key, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           claim_confidence=confidence, publication_status=publication, source_quality=quality, sources=refs))

    for row, pid, name, box, _, date, code, page, role, match, note, decision in ARMY:
        a_ref = ref("army", f"Army entry {date}; protected field withheld")
        refs = [a_ref, idx(row, box)]
        if role:
            timing = "The Army-entry date is an observation date, not the length of civilian work or the OSS appointment date."
            key = P + f"army-{row}"
            affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role, start_date=date, end_date=date,
                                     date_precision="Army-entry occupation observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                     identity_confidence="high_confidence", source_quality=A, claim_confidence="medium", publication_status="publish_qualified", research_notes=timing))
            refs += [ref("code", f"Physical PDF p. {page}; civilian group {code}"), ref("tech", context=True)]
            claim(f"army-{row}", pid, match, f"The {date} Army entry records the civilian category: {role}.",
                  f"Army occupation group {code}. {note}", timing, refs, kind="occupation", affiliation_key=key)
        query = "exact and alternate names, OSS, earlier employers, and the Army records and codebook"
        status = "occupation_only_found" if role else "requires_archival_review"
        identity = "high_confidence"
        rejection = None
        action = None
        if pid == GRUSHKIN:
            claim("grushkin-rank", pid, match, "Philip Grushkin's two records report different grades.",
                  "The original printed OSS index shows colonel. The matched Army entry shows private at an identified date in 1944. A design-archive account of wartime cartography does not settle the grades.",
                  "A different date or a recording error may explain the difference; no dated promotion or documented rank correction has been identified.",
                  [a_ref, ref("index", "Printed PDF p. 184 row 17, Box 297; grade printed as Col."), ref("archive-book", context=True), ref("rbml", context=True)],
                  confidence="conflicting", publication="conflicting")
            status = "conflicting_sources"
            query += "; Cooper Union, wartime cartography, publisher and Columbia archives"
            action = "Check original Box 297 documents and a dated service chronology before changing grades or publishing the designer's education or jobs."
            rejection = "The book designer is a plausible lead, but there is no documentation of his OSS appointment or the colonel grade. The named publishing and teaching jobs are not documented as pre-OSS."
        elif pid == GRULL:
            claim("grull-crull", pid, match, "Scott L. Grull's index filing shares a protected field with the separately filed Scott L. Crull.",
                  "The two boxes and printed surnames differ. The Army name agrees with Crull, not Grull. No shared occupation is inferred.",
                  "The Army observation cannot establish earlier work for the Grull filing without the original file comparison.",
                  [a_ref, ref("index", "Printed PDF p. 100 row 6, Box 157, and p. 184 row 10, Box 297")], confidence="conflicting", publication="conflicting")
            status, identity = "conflicting_sources", "conflicting"
            action = "Compare original Box 297 and Box 157 papers; leave both person profiles and the earlier Crull decision intact."
            rejection = "The exact Crull Army comparison cannot by itself resolve the shared-field Grull filing."
        elif pid == GRUNSSTROM:
            query += "; Grunstrom and Grunström, work in petroleum production and industry directories"
            action = "Seek a Box 297 application or period employer directory that names a petroleum workplace and dates."
        elif pid == GUBA:
            query += "; full Vincent and V forms, machinery maintenance"
        record(row, pid, name, box, status, identity, match, query, note, 6 if pid == GRUSHKIN else 4 if role else 3,
               action=action, rejection=rejection)

    gu = ("The Personnel Board account gives the exact name and P initial, and its protected field agrees with exactly one index entity. "
          "The same collection's alphabetical interview roster corroborates the name and private grade.")
    timing = "The Board gives the immediate Army predecessor and OSS assignment date, not the replacement center number, town, duty dates, or last civilian job."
    affiliations.append(dict(key=P + "guarino-center", person_id=GUARINO, organization_name_as_found="Replacement Center in Italy",
                             role_title="U.S. Army private", relationship_type="military_assignment", end_date="1944-03-22", country="Italy",
                             date_precision="OSS assignment date; time at the center not given", immediate_pre_oss=True, last_civilian_pre_service=False,
                             pre_oss_temporal_basis="explicit_immediate", identity_confidence="confirmed", claim_confidence="confirmed", source_quality=A,
                             publication_status="published", research_notes=timing))
    claim("guarino-center", GUARINO, gu, "Joseph P. Guarino was assigned to OSS from an Army replacement center in Italy on March 22, 1944.",
          "The Board states he entered the Army in December 1942 and identifies the replacement center immediately before OSS. The center is not numbered.", timing,
          [ref("board"), ref("board-index", context=True), idx(22, 298)], kind="immediate_pre_oss_affiliation", affiliation_key=P + "guarino-center",
          confidence="confirmed", publication="published")
    record(22, GUARINO, "Joseph P. Guarino", 298, "completed", "confirmed", gu,
           "initial and exact variants, earlier occupation, and Hoover Board transcript and alphabetical roster",
           "The replacement center is a military affiliation, not a civilian employer. The original training description does not name another predecessor unit, and the Board's neighbor entries concern different people.",
           3, action="Compare Box 298 with the pre-induction application for named civilian work and documentation of the otherwise unidentified replacement center.",
           personnel_category="enlisted_army_personnel", commissioned_officer=False)

    gn = ("An official French finding aid identifies a Gabriel Guenard in a BCRA dossier, but the resistance inventory lists multiple Gabriel/Gabriel Victor rows. "
          "The OSS index's French note and rank are not a direct cross-reference to a single French person.")
    claim("guenard-candidate", GUENARD, gn, "The French BCRA finding aid contains a Gabriel Guenard candidate, not a resolved match.",
          "A BCRA inventory entry is plausible; three entries in a broader French resistance inventory require comparison. None establishes an earlier employer for the indexed filing.",
          "The finding aids do not establish a personal OSS appointment or chronology of earlier employment.", [ref("bcra"), ref("shd"), idx(32, 298)],
          confidence="low", publication="withheld_low_confidence")
    record(32, GUENARD, "Gabriel Guenard", 298, "needs_identity_review", "ambiguous", gn,
           "Guenard and Guénard; exact French officer context, BCRA and broader resistance inventories, and earlier employment",
           "No keeper of a same-name French file is automatically the person listed in the OSS index. No wartime employer or immediate affiliation is assigned.", 3,
           action="Compare the original Box 298 file with SHD GR 28 P 11 / 46 dossier 1318 and GR 16 P dossiers 274132–274134 for identity and earlier work.")

    lk = ("The p. 184 Guadarelli and p. 185 Guidarelli filings agree on given name, initial, nonprinted protected comparison, and archive box. "
          "The printed surname differs; a possible-duplicate group already links both without a merge.")
    record(19, GUADA, "Louis W. Guadarelli", 298, "needs_identity_review", "ambiguous", lk,
           "Guadarelli and Guidarelli; military records, period employment and comparison of the two index pages",
           "The near-surname search does not establish prior work. Retain the linked filings and use the originals for the authoritative spelling.", 1,
           action="Compare both Box 298 filings, p. 184 row 19 and p. 185 row 1, for spelling and a document-supported civilian work history.")

    for row, pid, name in ((36, GUERNSEY_E, "Jackson E. Guernsey"), (37, GUERNSEY, "Jackson Guernsey")):
        g = ("The adjacent same-box entries differ on the presence of an E middle initial and a protected field. "
             "A possible-duplicate group preserves both; there is no direct evidence that they are the same person.")
        record(row, pid, name, 298, "needs_identity_review", "ambiguous", g,
               "Jackson E., exact initial-free spelling, period military and civic archives, and cross-comparison of the printed entries",
               "Geographic search results for Jackson and Guernsey are not personnel evidence. No earlier job, initial expansion or merger is made.", 1,
               action="Compare both Box 298 Guernsey files for names, dated assignment history and civilian work before resolving the pair.")

    for case in CASES.splitlines():
        row, pid, name, box, group, query, note = case.split("|", 6)
        row, box = int(row), int(box)
        record(row, pid, name, box, "requires_archival_review" if group == "archive" else "needs_identity_review", "unresolved",
               "The accessible evidence did not independently link the indexed person to an earlier role.", query, note, 2 if row == 33 else 1,
               rejection=note if row in {4, 13} else None)

    return dict(bundle_version="batch-1094-p184-close-v1", reviewer=REVIEWER, sources=sources, organizations=[], affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, decision, match, REVIEWER, 1) for _, _, _, _, candidate, _, _, _, _, match, _, decision in ARMY)
