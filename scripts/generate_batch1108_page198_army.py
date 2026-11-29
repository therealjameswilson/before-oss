"""Reviewed Army comparisons and dated occupation evidence for index page 198."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1108-p198-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page198-army_batch-1108_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1108_page198.csv"
C = "C_reputable_contemporary_or_scholarly"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
UNCERTAIN = "The Army entry dates this civilian observation, not the person's OSS appointment."
HAVSKY = "c8448169-ee8a-5012-a962-9abde7f2531c"
HATTER = "0d0eb119-356a-507c-9133-547a6394e755"
HAUPTLI = "1c82e466-05d8-5d0e-b599-33d180b80a65"

# Dates and civilian categories were independently checked against the official bulk
# archive and visually read on the printed codebook pages. IDs are project IDs.
OCCUPATIONS = """1|bd84f3d6-972f-5c56-8b88-956437a4df56|Edmond S. Hatem|0f17ac04-6ded-53d7-9d80-aae6e9fd0bed|1942-11-17|5-03|174–175, aircraft group|Aircraft manufacturing, not elsewhere classified|The period New Bern directory lists an Edmond Hatem without the needed corroboration. The record does not identify a plant or say what work he performed there.
22|5ed0bd55-7e60-5901-a372-6a1fdefa041a|Donald W. Haun|31b759cc-6884-58e1-b4f0-609f781782bd|1943-03-16|1-18|171, printed XI|General industry clerk|A wartime William T. Haun personnel lead has a different given name and initial. Do not assign its military context or a specific office to Donald.
25|3ca80c6d-5b98-52c1-8e13-dc2553c8e731|George H. Hauss Jr.|eab1aa3d-f829-57fa-8d11-3f147cd587cc|1942-11-05|7-36|174, printed XVII|Chauffeur or vehicle driver|The Army name retains Jr. The group includes bus, taxi, truck and tractor driving; it does not identify a vehicle, employer, or self-employment.
34|c8448169-ee8a-5012-a962-9abde7f2531c|Vladimir Havsky|78c42147-c605-5485-b847-9cbc7c6b4206|1943-03-05|0-24|171, printed X|Musician or music teacher|The exact rare name and same civilian field link a documented Shanghai pianist with the Army entry; the Army code does not establish teaching employment.
46|cb40c9d3-16f1-5c89-bb4c-eb52eeda3bf1|Raymond W. Hawkins|95514623-f221-5407-847f-290e35dfa3f9|1942-05-06|1-75|171, printed XI|Salesperson|The dated Army record precedes OSS. Its code names neither the goods sold nor a business. Other wartime Hawkins records use different initials or identifiers."""

HELD = """6|d5453c63-43cd-5975-ba75-a82549a4af5c|Wilbur M. Hathorn||unresolved|The full-file exact eight-digit comparison returned no row. Similar names in census discovery results do not provide a matching identifier.
8|6959254d-cda2-5c7a-a9e4-b10bbf831d92|Anselm J. Hatt||unresolved|The full-file exact eight-digit comparison returned no row. Indexed and abbreviated name searches did not locate an attributable personnel or civilian record.
9|0d0eb119-356a-507c-9133-547a6394e755|Blythe A. Hatter|3314c202-1c60-51ba-b533-a22469d55950|conflicting|The matching protected field occurs under a substantively different Army name. An exact-name Jerome Relocation Center roster reports a junior fiscal accountant from October 20, 1942 and Army furlough on May 24, 1945, unlike the coding date in the disputed Army record. Verify the personnel file or the independent military record from the furlough before attaching the employer.
14|a98f9b87-b184-5534-8157-0a3edcea227b|Panagiotis Hatzivassiliou|8355ed82-89a0-5cd7-a140-83e2b59e6c36|conflicting|The protected field search returned a substantively different Army name, not a spacing-only Greek transliteration. Similar Greek wartime names and a different Hatzivassiliou do not establish identity.
18|ff93ac5e-1f7a-5eda-ad73-6b652928d587|Olaf M. Hauge||unresolved|The full-file exact eight-digit comparison returned no row. Olaf and Olav variants in resistance and genealogy leads lack corroboration and cannot be conflated with the adjacent Jens C. Hauge filing.
28|6e5d13fa-60b9-52b3-a54b-d5cfc0d2890e|Armand J. Havens|5ca245af-7fa8-522a-829c-9c8f20223360|high_confidence|The matched Army record dates to January 11, 1946, after OSS was abolished. It supports identity without dating its coded civilian information before OSS service.
29|4d4440e7-9ea3-5a28-95b2-51a76f3cbb0a|Wesley M. Havens||unresolved|The full-file exact eight-digit comparison returned no row. Same-surname Havens military records and the adjacent indexed names do not resolve this filing.
33|ee5e6e95-d7de-5eee-8486-7be10b55a929|Robert J. Havlin|d1753bd6-fae7-562d-afc4-50b9c5069861|conflicting|The protected field matches a substantively different Army name. A later Robert J. Havlin in municipal vital-record discovery does not supply a checkable link. Do not attach the Army entry or its civilian information.
35|3d79236a-3d2c-5780-9582-75e27542bcaa|John L. Hawes|fab819ec-63d4-5b0f-98e8-5051395458b4|high_confidence|The matched Army record dates to November 20, 1945, after OSS was abolished. Do not use its civilian code to identify the person's earlier occupation.
40|a0a19cde-ed22-5cfa-aa6f-0c4ff3d9018c|Eddie V. Hawkins|bb171abf-46b8-5929-ba4a-6c9644919721|high_confidence|The matched Army record dates to October 18, 1945, after OSS was abolished. Neither its grade nor its civilian code proves the earlier occupation or role at OSS."""


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed page 198, Boxes 317, 319–320", archival_identifier="RG 226, Entry A1-224, Boxes 317, 319–320")
    sources[2].update(locator="Physical pages 44–46 and 65; Army-entry layout and TM 12-305 §11(b)(3)")
    sources[3].update(locator="Code No. 30; physical pages 171 and 174–175, printed classification and alphabetical list")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "oss-end", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
               "Records of the Office of Strategic Services", "National Archives and Records Administration",
               "National Archives and Records Administration", None, "RG 226.1, effective abolition October 1, 1945", A),
        source(P + "lyceum", "https://osu.repo.nii.ac.jp/record/2557/files/031-060.pdf",
               "The List of Performances of Shanghai Lyceum Theater (3): From October 1937 to December 1941",
               "Hiroyuki Fujita", "Osaka Sangyo University repository", None,
               "Printed p. 51; 1940-10-29 farewell concert and 1940-11-03 Shanghai Municipal Orchestra concert", C),
        source(P + "liner", "https://nwr-site-liner-notes.s3.amazonaws.com/nwcrl470.pdf",
               "Edwin London / Lionel Nowak, CRI liner notes", "Composers Recordings, Inc.",
               "New World Records", None, "Performer note for Vladimir Havsky", C),
        source(P + "jerome", "https://digicoll.lib.berkeley.edu/record/175122/files/cubanc_35_1_01259282ta.pdf",
               "Jerome Relocation Center employees on military furlough", "War Relocation Authority, Jerome Relocation Center",
               "The Bancroft Library, University of California, Berkeley", None,
               "Bancroft digital object 175122, military furlough roster, Hatter entry", A),
    ))
    person_updates, attempts, affiliations, claims, decisions = [], [], [], [], []
    organizations = [
        dict(key=P + "orchestra", canonical_name="Shanghai Municipal Orchestra", historical_name="Shanghai Municipal Orchestra",
             organization_type="orchestra", sector="arts_and_culture", city="Shanghai", country="China",
             normalization_notes="Concert-era name; the performance register does not establish a payroll relationship, and no successor is inferred."),
    ]

    def ref(key, locator=None, support="context_only"):
        return dict(source_key=P + key, locator_override=locator, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 198/{row}, Box {319 if row <= 20 else 320}")

    def person(row, pid, name, status, confidence, public, note, refs, *, topic, rejected=0):
        box = 319 if row <= 20 else 320
        task = (f"Examine the OSS personnel filing in Box {box} and any independent dated career or service records. "
                "Establish the earlier employer or institution and the transition to OSS separately.")
        person_updates.append(dict(person_id=pid, identity_status=confidence, identity_evidence=public, research_status=status,
                                   manual_review_required=True, archival_review_priority="high", next_action=task))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 198/{row}: "{name}"; {topic}.',
                             query_variant_type="page198_army_comparison_and_context", attempt_number=1,
                             started_at=DATE + "T16:52:00-05:00", completed_at=DATE + "T17:00:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=task,
                             research_agent_version=VERSION))

    def claim(row, pid, message, reasoning, timing, refs, *, affiliation=None, suffix="main", kind="occupation",
              quality=A, confidence="high", publication="published", paraphrase=None):
        claims.append(dict(key=P + f"claim-{row}-{suffix}", person_id=pid, affiliation_key=P + affiliation if affiliation else None,
                           claim_type=kind, claim_text=message, evidence_paraphrase=paraphrase or message,
                           identity_match_assessment=reasoning, temporal_assessment=timing, source_quality=quality,
                           claim_confidence=confidence, publication_status=publication, match_notes=reasoning, sources=refs))

    for line in OCCUPATIONS.splitlines():
        row, pid, name, cid, date, code, page, role, note = line.split("|")
        row = int(row)
        pre = date < "1942-06-13"
        timing = ("The dated observation predates the creation of OSS; it does not establish the immediate "
                  "civilian or military status before joining." if pre else UNCERTAIN)
        refs = [index(row), ref("army", f"Army entry dated {date}; protected field compared privately", "supports"),
                ref("tech", "Army-entry date and civilian occupation fields"), ref("codes", f"Physical page {page}; group {code}", "supports")]
        extra = [ref("lyceum"), ref("liner")] if row == 34 else []
        person(row, pid, name, "occupation_only_found", "high_confidence", EXACT, note, refs + extra,
               topic="indexed name/variants, private Army comparison and date, codebook, occupation and biographical discovery",
               rejected=0 if row in (25, 34) else 1)
        k = f"occupation-{row}"
        pub = "published" if pre else "publish_qualified"
        affiliations.append(dict(key=P + k, person_id=pid, role_title=role, occupation=role, relationship_type="unknown",
                                 start_date=date, end_date=date, date_precision="Single dated observation, not employment dates",
                                 pre_oss_temporal_basis="documented_prewar" if pre else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                                 publication_status=pub, research_notes=timing))
        claim(row, pid, f"The Army entry dated {date} records the civilian category {role.lower()}.", EXACT, timing, refs,
              affiliation=k, publication=pub, paraphrase=f"The historical codebook gives group {code}. It names no employer. {note.split('. ')[-1]}")
        decisions.append((cid, "accepted", EXACT + " This code does not identify an employer."))

    student = "The June 29, 1943 Army entry uses code 992 in the standard enlistment-card occupation field."
    srefs = [index(23), ref("army", "Army entry dated 1943-06-29; standard-card civilian code 992", "supports"),
             ref("tech", "Physical p. 65, TM 12-305 §11(b)(3), special coding for the civilian-occupation field", "supports")]
    task_note = student + " The contemporary May 1943 manual defines it as an aggregate code for students. No institution is named."
    person(23, HAUPTLI, "John H. Hauptli", "needs_temporal_review", "high_confidence", EXACT, task_note, srefs,
           topic="indexed name and Pfc. grade, private name/record comparison, standard-card student code, dated university and service leads")
    affiliations.append(dict(key=P + "student-23", person_id=HAUPTLI, role_title="Student (institution not named)",
                             relationship_type="student", start_date="1943-06-29", end_date="1943-06-29",
                             date_precision="Single Army entry observation; no attendance interval",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                             source_quality=A, claim_confidence="high", publication_status="publish_qualified", research_notes=UNCERTAIN))
    claim(23, HAUPTLI, "The June 1943 Army entry describes Hauptli's civilian status as student, without naming a school.",
          EXACT, UNCERTAIN, srefs, affiliation="student-23", kind="other_pre_oss_affiliation",
          publication="publish_qualified", paraphrase=task_note)
    decisions.append(("cb38157c-e7e1-5e98-8bc3-d48bd306212d", "accepted", EXACT + " Student was coded, not an employer."))

    for line in HELD.splitlines():
        row, pid, name, cid, confidence, note = line.split("|")
        row = int(row)
        refs = [index(row), ref("army", "Private Army comparison; pre-OSS work not established")]
        if confidence == "high_confidence":
            refs.append(ref("oss-end"))
        if row == 9:
            refs.append(ref("jerome", "Employees on military furlough, Blythe A. Hatter, junior fiscal accountant", "supports"))
        public = (EXACT if confidence == "high_confidence" else
                  "The Army identifier agrees but the name is substantively different. The records remain separate."
                  if confidence == "conflicting" else
                  "No exact match was found in the checked Army data. This does not disprove military service.")
        person(row, pid, name, "conflicting_sources" if confidence == "conflicting" else "requires_archival_review",
               confidence, public, note, refs, topic="Army name/field comparison, historical name variants and occupation discovery",
               rejected=1 if cid else 0)
        if cid:
            accepted = confidence == "high_confidence"
            claim(row, pid, public, public, "This comparison establishes no pre-OSS work or military sequence.", refs,
                  kind="identity", confidence="high" if accepted else "conflicting",
                  publication="published" if accepted else "conflicting", paraphrase=note if accepted else public)
            decisions.append((cid, "accepted" if accepted else "rejected", note))

    # Separate documented concert affiliation from the Army's coded civilian
    # occupation: neither the theatre nor the orchestra is established as employer.
    reasoning = (EXACT + " The Shanghai performance register and recording notes share the distinctive full name; "
                 "the documented piano work accords with the Army's civilian music category.")
    timing = "A concert is dated November 3, 1940, before OSS existed. It establishes no later recruitment link or payroll interval."
    affiliations.append(dict(key=P + "shanghai-concert", person_id=HAVSKY, organization_key=P + "orchestra",
                             organization_name_as_found="Shanghai Municipal Orchestra", role_title="Piano soloist",
                             occupation="Pianist", relationship_type="professional_affiliation", city="Shanghai", country="China",
                             start_date="1940-11-03", end_date="1940-11-03", date_precision="Dated concert only",
                             pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                             source_quality=C, claim_confidence="high", publication_status="published", research_notes=timing))
    claim(34, HAVSKY, "Vladimir Havsky was listed as soloist with the Shanghai Municipal Orchestra on November 3, 1940.",
          reasoning, timing, [index(34), ref("army", "Protected field, exact name and civilian music group"),
                              ref("lyceum", "Printed p. 51, November 3 concert, Havsky named as soloist", "supports"),
                              ref("liner", "Biographical note identifying Havsky as a pianist")],
          affiliation="shanghai-concert", suffix="concert", kind="other_pre_oss_affiliation", quality=C,
          paraphrase="The repertoire register lists Havsky as the orchestra's soloist. The record does not describe a job or a contract.")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 198 Army and institutional reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=person_updates, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, bundle["reviewer"], VERSION)
                         for cid, decision, rationale in decisions)
