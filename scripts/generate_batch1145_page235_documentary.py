"""Replay the page 235 documentary cases and adjudicate the remaining exact Army hits."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1145-p235-doc-"
REV = "Before OSS page 235 documentary reviewer"
OUT = ROOT / "research/evidence-page235-documentary_batch-1145_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1145_page235_documentary.csv"
BETTY = "9ebea52a-dd40-5b4e-8b74-ac779a9d9ded"
FRANK = "a0ce01f4-a27a-5cd6-9d39-12ea816f23d3"
GEORGE = "19d5ef72-b3d1-5a97-89a6-cfc105db34b3"

CASE_LEADS = (
    (8, "ef8ea1fe-f81a-585d-a959-85c66c9ed813", 380, "James A Jolicoeur; exact Army-field check, period union letters, maritime crew records and name variants",
     "No exact Army field hit. In a May 1945 letter an exact-name James A. Jolicoeur discusses working aboard a ship and applying to the Seafarers International Union. The letter names neither the shipowner nor a second usable identifier, and does not establish the date of any OSS intake. An application is not membership.",
     "Obtain the signed full name and dated appointment from Box 380, then compare a crew agreement or merchant-mariner document with an independent matching identifier.", ("army", "seafarers")),
    (10, "7c8adad3-6797-5686-bb2c-b48ca3be997d", 380, "Otto J Jolles, Otto Jolle Matthijs Jolles and O J Matthijs Jolles; Cornell and Chicago faculty sources, exact OSS archive discovery",
     "The Cornell memorial and budget corroborate the full-name forms of Otto Jolle Matthijs Jolles, who taught German in Wales from 1935 to 1938 and at Chicago from 1938. Chicago confirms the faculty association. None of those records independently joins the unnumbered index entry to that scholar or dates OSS intake; a wartime military-institute teaching role does not establish a military assignment.",
     "Seek the signed name and date in Box 380 and compare the college and U.S. faculty appointments only after verifying the identity bridge.", ("cornell", "cornellbudget", "uchicago")),
    (46, "822c47b4-be93-534f-a4cc-eec3046a5337", 381, "Hontis B Jones, Hontis Jones and reverse order; exact wartime-name and regional historical discovery",
     "The shorter-name genealogy lead supplies no independently documented middle name or wartime organization. With no numbered index field, it does not establish a contemporary appointment or civilian employer.",
     "Read the signed form in Box 381 for the complete name, locality and hiring office, then check period directories under the verified name.", ()),
)

ARMY_HOLDS = (
    (12, "4bc1df0a-2780-58d4-b4c7-3108109faeb3", "e52e4ddf-6f3f-5da5-913b-8364f4ff7944", 380,
     "Richard E. Jolly and Eugene Jolly; exact field, initials and wartime Jolly namesake research", "conflicting",
     "The Army entry bearing the protected field names Eugene Jolly, not Richard E. Jolly. No original signature, documented alias, or second record joins them. The conflicting Army entry is not a source for Richard's schooling or occupation.",
     "Check the source-folder cover and original Army image for the precise name and field before resolving the discrepancy."),
    (24, "55a9d42c-38db-51e1-b0bf-917c0d879c0f", "b87985b7-4e8e-51d4-95e6-598b0551abf3", 380,
     "Charles E. Jones; exact Army field, full-name frequency and December 1942 observation", "probable",
     "The printed field and initials agree with one Army entry, but Charles E. Jones occurs 204 times in that data. No signed recruiting document independently matches the locality or occupation; the December 1942 civilian code is held.",
     "Find the full signed middle name, locality and dated intake record before assigning a civilian role."),
    (32, "c4d4ff69-6c26-521d-8abe-838b172e5299", "0aa766e4-3de0-54eb-a6da-da0cc6d40c33", 380,
     "Edward A. Jones; exact Army field, full-name frequency and November 1942 observation", "probable",
     "The field and initials agree with a November 1942 entry, but the same name occurs 38 times. The Army code supplies no employer and neither the signed full name nor the observation's sequence relative to OSS is independently established.",
     "Obtain the full signed name and dated recruiting locality before attributing the Army code or a particular employer."),
    (34, "56123382-f3e8-5227-9ea3-0ff5469cc535", "c7c6468e-11ed-5de2-bf12-8d2dd0802b73", 380,
     "Edwin F. Jones; exact Army field, full-name frequency and November 1944 observation; same-name WWII memorial discovery", "probable",
     "The protected field and initials agree with a November 1944 Army entry; the same name occurs ten times. A separately discovered Massachusetts service listing does not join the locality and dated field. The civilian code and the timing relative to OSS are held.",
     "Find the signed middle name, recruiting locality and occupation statement in the original folder."),
    (44, "545bd759-6a92-5cbb-9181-6dcd3f349f1d", "c6b52bc3-8ceb-5233-a759-7de69a9fbfee", 381,
     "Harry D. Jones; exact Army field, January 1942 date, NY wartime locality and earlier employment discovery", "probable",
     "A January 1942 Army entry agrees in field and initials but the same name occurs 20 times. Neither local WWII namesake discovery nor matching initials alone independently corroborates the signed identity. No clerk category or employer is transferred.",
     "Compare the signed full name and dated recruiting locality with an original discharge or an earlier employer record."),
)

FRANK_MATCH = (
    "The exact nonshared field and Frank H. Jonas reading agree between the OSS index and the Army record. "
    "The signed contemporary autobiography supplies Frank Herman Jonas, an independently agreeing birth year, "
    "and a New Mexico teaching appointment consistent with the Army residence and place-of-entry codes. "
    "A 1941 journal notice independently corroborates the appointment sequence, but prints Frank A.; "
    "that initial does not replace the signed name."
)
BETTY_MATCH = (
    "The declassified text names Betty L. Johnstone as indexed. The reissued translation's comment (iii) "
    "strikes out the earlier unidentified label, supplies Betty Lloyd Johnstone, and explicitly connects her to OSS. "
    "The underlying appointment orders have not been examined."
)
GEORGE_MATCH = (
    "The index prints Geoge E. Jonas. The foundation history names George E. Jonas at the start, "
    "identifies him as the same camp founder and businessman in dated correspondence, and explicitly documents OSS work. "
    "The 1967 federal record corroborates the full initialed name and distinctive foundation and camp pairing. "
    "The printed spelling is retained."
)


def ref(tag, context=False, **extra):
    return dict(source_key=P + tag, support_type="context_only" if context else "supports", **extra)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 379–381",
             locator="Printed p. 235; exact case rows in individual citations"),
        dict(army, key=P+"army", access_date=DATE, locator="Pinned ASNEF.FIN.DAT; date, name, field and geography only"),
        dict(tech, key=P+"tech", access_date=DATE, locator="Physical pp. 44–46; Army name, date, residence and birth-year fields"),
        dict(codes, key=P+"codes", access_date=DATE, locator="Physical pp. 41, 109 and 179; New Mexico, Santa Fe and civilian category"),
    ]
    documents = (
        ("venona", "https://afghanistan.wilsoncenter.org/sites/default/files/media/documents/article/Venona-New-York-KGB-1941-42.pdf",
         "VENONA reissue: New York to Moscow, no. 865, 18 June 1942", "VENONA translators and annotators; original message New York to Moscow",
         "Declassified VENONA records; Wilson Center Digital Archive", "1942-06-18", "3/NBF/T1032, reissue of 24 May 1966, comment (iii) on p. 2; PDF leaf 59", A),
        ("nara-coi", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Records of the Office of Strategic Services", "National Archives and Records Administration",
         "National Archives Guide to Federal Records", None, "Sections 226.1–226.2, agency succession and June 13 reorganization", A),
        ("frank1944", "https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1944_APR.pdf",
         "Dr. Frank Herman Jonas: autobiographical inset", "Frank Herman Jonas",
         "The Shield and Diamond, Pi Kappa Alpha, vol. 53, no. 4", "1944-04", "Printed p. 41 (PDF leaf 43), full name, birth year and dated employment", C),
        ("frank1941", "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5A64452CDACCE6EB16F35C0CFACC4A26/S0003055400041691a.pdf/personal_and_miscellaneous.pdf",
         "News and Notes", None, "American Political Science Review, vol. 35, no. 4", "1941-08",
         "Printed p. 749; university appointments with the discrepant initial A.", C),
        ("crs", "https://lajf.z2systems.com/np/viewDocument?id=4028e48c50ad4aba0150b40b2c4700ad&orgId=lajf",
         "Camp Rising Sun 1929–2015", "Maurice N. Richter, Jr.", "Louis August Jonas Foundation", "2015",
         "Printed pp. 2, 4–5 and 33–34; name, business, founding and wartime chronology with quoted correspondence", B),
        ("crs-site", "https://www.lajf.org/blog/2020/5/1/rick-richters-90th-birthday-rick-reflects-on-90-years-of-crs",
         "Some Thoughts On the History of CRS", "Maurice N. Richter, Jr.", "Louis August Jonas Foundation", "2020-05-19",
         "Opening paragraphs; founder's name and 1930 start; same author as the longer history", B),
        ("camp-register", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1967-pt17/pdf/GPO-CRECB-1967-pt17-5-1.pdf",
         "Congressional Record, House, August 16, 1967", "United States Congress", "U.S. Government Publishing Office",
         "1967-08-16", "Printed p. 22798, foundation and camp entry; corroborates the pairing of person and institution, not the prewar date", A),
        ("patent", "https://patents.google.com/patent/US2432207A/en",
         "Fur carroting solution and process", "Michael Mulqueen", "U.S. Patent Office, digital reproduction via Google Patents", "1947-12-09",
         "Patent US2432207A, filed December 23, 1942; assignee's company name, not Jonas's personal service", A),
        ("seafarers", "https://seafarerslog.org/sites/default/files/document/1945-05-25.pdf",
         "Excerpts From NMU Rank & File Letters To SIU", "James A. Jolicoeur, among others",
         "The Seafarers Log; Seafarers International Union", "1945-05-25",
         "Printed p. 4, signed letter; describes shipboard work and membership application, no company", C),
        ("cornell", "https://hdl.handle.net/1813/18328", "Jolles, Otto Matthijs: memorial statement",
         "Cornell University, Office of the Dean of the University Faculty", "Cornell University Library eCommons", "1968",
         "First biographical paragraphs; appointments in Wales and Chicago, no OSS appointment", B),
        ("cornellbudget", "https://ecommons.cornell.edu/server/api/core/bitstreams/934517ae-6333-4e76-b3e4-90316098b2a1/content",
         "Cornell proceedings: 1965 German Literature departmental roster", "Cornell University",
         "Cornell University Library eCommons", "1965", "Departmental roster p. 66; name form Otto J. M. Jolles", B),
        ("uchicago", "https://www.lib.uchicago.edu/scrc/archives/frequently-asked-questions-about-uchicago-history/",
         "Frequently asked questions about UChicago history", "University of Chicago Library",
         "Hanna Holborn Gray Special Collections Research Center", None,
         "European immigrants and refugees at the University of Chicago, German faculty list", B),
    )
    for tag, url, title, author, repository, date, locator, quality in documents:
        sources.append(dict(source(P+tag, url, title, author, repository, date, locator, quality), access_date=DATE))
    organizations, people, attempts, affiliations, claims, decisions = [], [], [], [], [], []

    def org(tag, name, kind, sector, state=None, city=None, **extra):
        organizations.append(dict(key=P+tag, canonical_name=name, organization_type=kind, sector=sector,
                                  country="United States", city=city, state_or_region=state, **extra))

    org("coi", "Coordinator of Information", "federal government office", "federal_government",
        organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338", historical_name="Office of the Coordinator of Information",
        aliases=["COI", "Office of the Coordinator of Information"],
        normalization_notes="Wartime office preceding OSS, not a private employer or a modern successor.")
    for tag, oid, name, state, city, aliases, notes in (
        ("usc", "3a1936cb-bf94-5240-a045-2377eae7ed4d", "University of Southern California", "California", "Los Angeles", ["USC"],
         "Student status is modeled separately and is not counted as employment."),
        ("unm", "fce0ba5d-da78-5962-ba1a-a7ae18424fa3", "University of New Mexico", "New Mexico", "Albuquerque", ["UNM"],
         "O'Jibway's relationship was student, not employment."),
        ("utah", "becaca99-2c02-5d1a-85c5-8807fe4739e1", "University of Utah", "Utah", "Salt Lake City", ["the U"],
         "Student affiliation remains separate from employment analytics."),
    ):
        org(tag, name, "university", "academia_and_research", state, city,
            organization_id=oid, historical_name=name, aliases=aliases, normalization_notes=notes)
    org("idaho-south", "University of Idaho, Southern Branch", "historical university branch", "academia_and_research",
        "Idaho", "Pocatello", historical_name="University of Idaho, Southern Branch",
        normalization_notes="Separate Pocatello branch as named in the 1944 account; do not merge with the University of Idaho main campus.")
    org("carbon", "Carbon County High School", "public high school", "academia_and_research", "Utah", "Price",
        historical_name="Carbon County High School")
    org("deseret", "Deseret News", "newspaper", "journalism_and_media", "Utah", "Salt Lake City",
        historical_name="Deseret News")
    org("pellissier", "Pellissier Jonas and Rivet Inc.", "felt manufacturer", "business_and_industry", "New York",
        historical_name="Pellissier Jonas and Rivet Inc.", aliases=["Pellissier Jonas and Rivet", "Pellissier, Jonas & Rivet"],
        normalization_notes="American company name from U.S. Patent 2,432,207; do not silently merge with the Paris company.")
    org("lajf", "Louis August Jonas Foundation", "educational nonprofit foundation", "labor_nonprofit_and_religion",
        "New York", historical_name="Louis August Jonas Foundation",
        normalization_notes="Foundation and sponsor of Camp Rising Sun; the camp is a program, not a company or alias.")

    def outcome(row, pid, box, identity, status, query, note, followup, docs, variants=None):
        next_step = f"Review Box {box}. {followup}"
        people.append(dict(person_id=pid, identity_status=identity, research_status=status, identity_evidence=note,
                           next_action=next_step, archival_review_priority="medium" if identity=="high_confidence" else "high",
                           manual_review_required=True, **({"name_variants": variants} if variants else {})))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=1, started_at=DATE+"T07:31:00-05:00", completed_at=DATE+"T07:42:00-05:00",
                             query_text=f"Printed p. 235/{row}: {query}.", query_variant_type="individual_evidence_adjudication",
                             outcome="source_reviewed" if docs else "no_result", sources_reviewed=1+len(docs),
                             research_notes=note + (" Consulted: "+", ".join(P+d for d in docs)+"." if docs else ""),
                             rejection_reasons=note if identity!="high_confidence" else None, next_action=next_step,
                             research_agent_version=P+"v1"))

    def fact(key, pid, tag, name, role, relation, start, end, precision, timing, match, paraphrase, refs, *,
             quality=C, immediate=False, location=None):
        key = P + key
        affiliations.append(dict(key=key, person_id=pid, organization_key=P+tag if tag else None,
                                 organization_name_as_found=name, role_title=role, relationship_type=relation,
                                 **({"employer_name_status": "named"} if relation=="employment" else {}),
                                 start_date=start, end_date=end, date_precision=precision, country="United States",
                                 **({"state_or_region": location} if location else {}),
                                 immediate_pre_oss=immediate, last_civilian_pre_service=False,
                                 pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
                                 identity_confidence="high_confidence", claim_confidence="high", source_quality=quality,
                                 publication_status="published", research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=paraphrase, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, claim_confidence="high", source_quality=quality,
                           publication_status="published", sources=refs))

    for row, pid, box, query, note, next_step, refs in CASE_LEADS:
        outcome(row, pid, box, "ambiguous", "needs_identity_review", query, note, next_step, refs)
    for row, pid, cid, box, query, decision, note, next_step in ARMY_HOLDS:
        outcome(row, pid, box, decision, "conflicting_sources" if decision=="conflicting" else "needs_identity_review",
                query, note, next_step, ("army", "tech"))
        decisions.append((cid, decision, note))

    outcome(5, BETTY, 379, "high_confidence", "needs_temporal_review",
            "Betty L Johnstone, Betty Lloyd Johnstone; declassified VENONA page image and NARA agency history",
            BETTY_MATCH, "Verify the administrative transfer date and the prior-duty and civilian-work statements on the original personnel forms.",
            ("venona", "nara-coi"), ["Betty Lloyd Johnstone"])
    fact("betty-coi", BETTY, "coi", "C.O.J.", "Government assignment; title not established",
         "government_assignment", "1942-06-08", None, "June 8 entry and September 10 transfer as annotated; end date not established",
         "The personal sequence is explicit in the later annotation, which reports a September 10 transfer. The typed C.O.J. is read as COI from that agency succession. NARA separately dates the institutional reorganization to June 13. The note is not the personnel order; no exact last COI workday or intervening payroll is inferred.",
         BETTY_MATCH, "A declassified annotation identifies the predecessor assignment as the Coordinator of Information and reports a subsequent transfer to OSS on September 10, 1942.",
         [ref("venona"), ref("index", True, locator_override="Printed p. 235/5, Box 379"), ref("nara-coi", True)],
         quality=A, immediate=True)

    outcome(15, FRANK, 380, "high_confidence", "documented_prewar_employer_found",
            "Frank H Jonas and Frank Herman Jonas; Army code and name check, dated first-person professional account, journal appointment notices and university catalog discovery",
            FRANK_MATCH, "Find the original dated appointment and separation papers; resolve the 1943 Army entry and the account published in April 1944 before determining his last civilian employer or immediate assignment.",
            ("army", "tech", "codes", "frank1944", "frank1941"), ["Frank Herman Jonas"])
    decisions.append(("5fd74f3b-8b8a-5ddc-8bd8-3f322ae9d0b2", "accepted", FRANK_MATCH))
    for tag, name, role, start, end, precision, timing, sentence, state in (
        ("unm", "University of New Mexico", "Assistant professor of government", "1941-09", None,
         "September from 1941 appointment announcement; final teaching date unverified",
         "The appointment began before OSS existed. The autobiography published in April 1944 describes the post in the present tense, while the Army record contains a December 1943 entry. Neither the precise end date nor the relationship of that entry to university leave or OSS is established.",
         "Jonas reported becoming an assistant professor of government at the University of New Mexico in fall 1941.", "New Mexico"),
        ("usc", "University of Southern California", "Instructor, then assistant professor of political science", "1938", "1941",
         "Appointment in 1938 after doctorate, through summer 1941", "The dated teaching appointment ends before OSS existed; it is an earlier civilian employer.",
         "Jonas taught at the University of Southern California after completing his doctorate in 1938 and remained there through summer 1941, rising to assistant professor.", "California"),
        ("idaho-south", "University of Idaho, Southern Branch", "Instructor in social studies and related subjects", "1936", "1937",
         "Years stated in first-person account", "The stated dates precede OSS; this is not the main campus or his last known civilian post.",
         "Jonas taught social studies, economics, sociology, history and government at the Southern Branch of the University of Idaho in 1936–1937.", "Idaho"),
        ("carbon", "Carbon County High School", "Teacher of history and English", "1932", None,
         "After return in 1932; two years reported, no exact end date", "Both reported years fall well before OSS. The precise end date is not stated.",
         "Jonas reported teaching history and English for two years at Carbon County High School after returning to the United States in 1932.", "Utah"),
        ("deseret", "Deseret News", "Newspaper reporter", "1928", "1929",
         "Fall 1928 to the following summer in his account", "The reporting job is earlier civilian employment, not his later political science work.",
         "Jonas was a reporter for the Deseret News beginning in fall 1928 and ending the following summer.", "Utah"),
        ("utah", "University of Utah", "Part-time publicity director", "1928", None,
         "Part-time job reported in 1928; start and end not precisely stated", "His account identifies a paid organizational role separately from his enrollment; it falls well before OSS.",
         "In 1928 Jonas worked part time in university publicity at the University of Utah, separately from his student activities.", "Utah"),
        ("union-pacific", "Union Pacific Co.", "Bus driver", "1928", None,
         "Work in 1928; no precise start or end dates", "The company is recorded as Jonas named it; its exact subsidiary or legal form is not established.",
         "Jonas reported driving a bus for Union Pacific Co. in southern Utah and the Grand Canyon in 1928.", None),
    ):
        fact("frank-"+tag, FRANK, tag if tag!="union-pacific" else None, name, role, "employment",
             start, end, precision, timing, FRANK_MATCH, sentence,
             [ref("frank1944"), ref("army", True), ref("index", True, locator_override="Printed p. 235/15, Box 380")]
             + ([ref("frank1941", True)] if tag in ("unm", "usc") else []), location=state)

    outcome(16, GEORGE, 380, "high_confidence", "documented_prewar_employer_found",
            "Geoge E Jonas and George E Jonas; Foundation history, dated camp correspondence, contemporary U.S. patent and federal directory",
            GEORGE_MATCH, "Verify the name on the original cover and find the OSS appointment date and contemporaneous company title or payroll before designating an immediate predecessor.",
            ("crs", "crs-site", "camp-register", "patent"), ["George E. Jonas", "Freddie Jonas"])
    fact("george-felt", GEORGE, "pellissier", "Pellissier Jonas and Rivet", "Business management", "employment",
         "1929", None, "1929 evidence of active management; tenure endpoints not stated",
         "The history describes actual operation of the business when Jonas was arranging the camp in 1929. The later patent attests to the business name only. The sources do not establish his formal title, payroll basis, or employment immediately before OSS.",
         GEORGE_MATCH, "During the organization of Camp Rising Sun in 1929, George E. Jonas ran the felt manufacturer Pellissier Jonas and Rivet.",
         [ref("crs", locator_override="Printed pp. 4–5, Getting a Campsite and Campers"), ref("patent", True),
          ref("index", True, locator_override="Printed p. 235/16, Box 380")], quality=B, location="New York")
    fact("george-foundation", GEORGE, "lajf", "Louis August Jonas Foundation", "Founder and organizer of Camp Rising Sun",
         "professional_affiliation", "1930", None, "Foundation and first camp season 1930; end date not established here",
         "The founder role predates OSS. The 1942 correspondence and institutional history indicate continuing involvement into the war, not a switch of employers. Salary or employment by the foundation is not asserted.",
         GEORGE_MATCH, "George E. Jonas founded the Louis August Jonas Foundation and opened Camp Rising Sun in 1930. The history says he continued leading the foundation while working for OSS.",
         [ref("crs", locator_override="Printed pp. 4–5 and 33–34; founding and governance"),
          ref("crs-site", True), ref("camp-register", True), ref("index", True, locator_override="Printed p. 235/16, Box 380")],
         quality=B, location="New York")
    return dict(bundle_version=P+"v1", reviewer=REV, sources=sources, organizations=organizations,
                person_updates=people, research_attempts=attempts, affiliations=affiliations, claims=claims), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid, decision, note in decisions:
            writer.writerow(("candidate_match", cid, decision, note, REV, P+"v1"))
