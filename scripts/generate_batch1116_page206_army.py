"""Replay 20 first reviews on printed page 206 without copying protected fields."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1116-p206-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page206-army-careers_batch-1116_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1116_page206_army.csv"
HENRY = "c5a7ee7f-3ee3-5b1a-abf8-e955812c3e3e"
HEYL = "51c4554f-b49c-56d2-b2b7-8217ce64285a"
PAIR = "p206-heuser-heinrich-henry-b613"
PAIR_NOTE = ("The index files Heinrich K. Heuser and 2nd Lt. Henry K. Heuser on separate lines in Box 331. "
             "One line has an incomplete 'also AS' note. A book and academic records connect the Henry and "
             "Heinrich spellings in the literature, but do not prove that these two index lines are one file or one person.")
HENRY_ID = ("The obituary uses the indexed Henry K. Heuser spelling, explicitly names OSS, and names the same "
            "international-trade book and teaching institutions as contemporary records. The academic materials "
            "also use the Heinrich spelling; that does not in itself resolve the other indexed line.")
HEYL_ID = EXACT + " The 1939 NBC staff bulletin repeats the distinctive full name."
HOLD = ("The exact match establishes the Army identity, but the entry is earlier than the verified May 1943 "
        "instruction for interpreting code 992. No student status, school, or employer is assigned from this code.")
STUDENT = "Student status recorded by the Army; no institution named"
SCHOOL_LOC = "pp. 65 (technical instructions) and 304 (civilian occupation key), physical PDF pagination"

# Date and code were checked against the official fixed-width file, not public name-search snippets.
ROWS = """1|0e1ce992-8faa-5b8c-a3b1-2c8bd792e041|Delmar R. Hess|04b1f9b9-3c08-512b-ac88-dab9994871f5|1942-04-14|316|172, 3-16|Farm hand on a general farm
3|5998c0bf-7b8e-53ef-b740-8fc1b31c5de6|Raymond H. Hess|2f6ee004-af36-5389-ad37-3d66d660283d|1945-08-27|649|173, 4,6,8-49 and skill key|Semiskilled printing and publishing work, not elsewhere classified
4|a724b947-3ba0-509d-87a8-76723088b269|Robert O. Hess|5a929326-3f3a-51bf-b5b4-ea9399d00485|1942-12-02|992|304|
5|62ffc0d3-f301-53fd-a838-3059edc96eea|William V. Hess|19e40342-2fdf-5ee7-9255-d5e12c71fe46|1943-02-10|892|174, 4,6,8-92; 173 skill key|Unskilled ferrous or nonferrous metal production work, not elsewhere classified
9|552edccc-74e6-5ba3-9bf3-5d603053ab5b|James D. Hesser|fe41f2dd-b73f-51b4-a71e-c7c52bd67d9e|1945-05-25|097|171, 0-97 to 0-99|Manager or official, not elsewhere classified
10|6ecb87d8-8643-5a03-ad10-6884882254aa|Rolf E. Hessler|477ff4bd-91f8-58a4-9852-f5e99f874e28|1942-12-15|992|304|
11|fd671f57-fac3-5369-92b8-b19a024d1d4b|Charles E. Hetzel|4a270c6c-7394-55d2-b137-e08feed124e1|1943-08-14|992|304|{student}
14|94a7e67c-6209-5cd1-a80f-0b3118bec5cc|Richard A. Heurteur|8ef341e6-18f4-5432-8c19-e3864092fdf3|1942-10-20|225|172, 2-25; 304|Housekeeper, steward, or hostess
15|700e0c5d-49ba-53ee-aad4-3d15dd54afdf|Heinrich K. Heuser|315c9035-bd1d-5947-bb08-438766cfe0fd|1943-04-29|039|171, 0-38 and 0-39|Professional occupation, not elsewhere classified
17|4520ff4c-9388-52bc-b41a-9b8652161b32|William J. Heuser|7abff94e-1d54-51e9-80b7-78f8df338088|1942-05-27|068|171, 0-68 and 0-69; 304|Semiprofessional occupation, not elsewhere classified
19|64972e42-1721-587d-9211-ccff7338b270|Thurman C. Hewett|07b6d3e8-e210-535e-9cd4-d30c78f01da0|1942-09-23|583|175, 5,7,9-83; 173 skill key|Skilled mechanic or repairer, not elsewhere classified
21|3a901b4b-0834-5445-a80d-3e2451ff3057|Horatio L. Hewitt|5ed5606f-463c-58d3-8cdb-868a48ba53b1|1942-12-15|105|171, 1-05|General office clerk
22|0f0b45bb-4e73-5778-9c51-5fa5cd4f1837|Winston R. Hewitt|c2507923-e878-5466-ad50-4f0c0175a736|1942-12-07|992|304|
24|51c4554f-b49c-56d2-b2b7-8217ce64285a|Hamilton Heyl|0da4970f-baf0-53cd-ac37-7d3aad4b9741|1942-11-07|118|171, 1-18|General industrial clerk
33|c2ec1633-dda8-5182-a602-dd46a6f592f0|William F. Hickam Jr.|b68e7e65-38f8-55e0-b684-54b5d6d95f7d|1942-10-01|678|174, 4,6,8-78; 173 skill key|Semiskilled machine shop or related work, not elsewhere classified
38|b3a3cb02-2107-5e85-8990-1fdbd4519230|Flavel B. Hickman|e2b57c02-735d-5e59-a73e-b67d15af49aa|1941-04-23|401|173, 4-01|Baker
40|1384d941-a1a8-5126-87bd-7c29d1dd5ac5|John T. Hickmott Jr.|7f2a1570-fae8-590e-ae12-561a1c442945|1943-12-16|992|304|{student}
41|29e14770-0667-5de1-bac7-d58383829fe0|Reed M. Hickok|9b6c599d-0543-5837-90d1-83146cab76da|1943-02-13|185|175, alphabetical list 1-85|Sales agent, except to consumers
46|950a252e-171d-5e23-95c7-8f266cfc0ed4|Sam H. Hicks|46655c88-79ca-5064-a6dd-0599f6eea13c|1942-02-06|316|172, 3-16|Farm hand on a general farm""".format(student=STUDENT)

MATERIALS = (
    ("minnesota", "https://conservancy.umn.edu/server/api/core/bitstreams/bcc62bb4-81ed-4e9a-af12-2b747a55b60b/content",
     "University of Minnesota publication for parents, bound 1939 issues", "University of Minnesota",
     "University of Minnesota Digital Conservancy", "1939", "Staff mention in the notice on Heuser's Control of International Trade", A),
    ("harvard", "https://www.irwincollier.com/harvard-international-trade-and-commerical-policy-haberler-harris-leontief-1940/",
     "Harvard: International Trade and Commercial Policy, 1940", "Harvard University; transcription by Irwin Collier",
     "Economics in the Rear-View Mirror", "2018", "Harvard President's Report for 1939–40, p. 99; 1948 AEA entry and book attribution", B),
    ("letter", "https://www.irwincollier.com/harvard-wolfgang-stolpers-describes-his-training-in-letter-to-hobart-college-1941/",
     "Wolfgang F. Stolper to the president of Hobart College", "Wolfgang F. Stolper",
     "Duke University, Wolfgang F. Stolper Papers; transcription by Irwin Collier", "1941-03-18",
     "Box 23, letter of March 18, 1941, describing the Fletcher appointment", B),
    ("obituary", "https://www.washingtonpost.com/archive/local/1995/04/21/yugoslav-leader-dissident-milovan-djilas-dies-at-83/f113db8a-6d63-4b88-ab1b-3830cbb45e99/",
     "Henry K. Heuser, Economist", "The Washington Post", "The Washington Post", "1995-04-21",
     "Henry K. Heuser entry in the April 21 obituary column; trade book, academic appointments and OSS", C),
    ("nbc", "https://www.worldradiohistory.com/Archive-Station-Albums/Networks/NBC-Transmitter/NBC-Transmitter-1939-Jan.pdf",
     "NBC Transmitter, 1939 staff notices", "National Broadcasting Company", "World Radio History", "1939",
     "Staff notice naming Hamilton Heyl in Duplicating and formerly in the Mail Room", C),
    ("crain", "https://www.aaa.si.edu/collections/interviews/oral-history-interview-gene-crain-11603",
     "Oral history interview with Gene Crain", "Archives of American Art", "Smithsonian Institution", None,
     "Retrospective reference to Thurman Hewett in a painting context; no wartime work chronology", B),
    ("winston", "https://www.csudh.edu/Assets/csudh-sites/library/gerth-archives/campus-catalog/CSUDH-CATALOG-1979-1980.pdf",
     "California State University, Dominguez Hills: 1979–1980 Catalog", "California State University, Dominguez Hills",
     "Gerth Archives and Special Collections", "1979", "Faculty list, Winston R. Hewitt; too late to establish a 1942 role", A),
    ("hickmott", "https://www.marshallfoundation.org/wp-content/uploads/2014/06/100thdatabase_Sep2015_opt.pdf",
     "100th Infantry Division Database", "George C. Marshall Foundation", "George C. Marshall Foundation", "2015",
     "Entry for John T. Hickmott without Junior; not an identity or unit assignment for the OSS profile", B),
    ("hickok", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
     "Released record 104-10165-10120", None, "National Archives and Records Administration", None,
     "Reference to Lt. Reed W. Hickok; middle initial differs from this index line", A),
    ("hicks", "https://naval-history.net/WW2UScasaaDB-USMCbyNameH.htm",
     "U.S. Marine Corps WWII casualties, surnames beginning with H", None, "Naval-History.net", None,
     "Same-name Marine entry; branch and private comparison do not support a link", "D_correlative_or_secondary"),
)

LEADS = {
    19: ("crain", "A later oral history in an artistic context does not establish pre-OSS art work or indicate what kind of mechanic the Army entry describes."),
    22: ("winston", "A 1979 faculty listing for the same name does not answer the 1942 status question."),
    40: ("hickmott", "The division roster omits the indexed suffix and does not independently establish this person's unit."),
    41: ("hickok", "The released record identifies Reed W. Hickok, not the indexed Reed M. Hickok. No guard assignment or name correction is taken from it."),
    46: ("hicks", "A same-name Marine roster entry has a different protected field and does not establish dual service or an earlier affiliation."),
}


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 206, Boxes 331–332; protected fields omitted",
                      archival_identifier="RG 226, Entry A1-224, Boxes 331–332")
    sources[1]["locator"] = "ASNEF.FIN.DAT; private page 206 entry comparisons"
    sources[2]["locator"] = "Physical pp. 44–46 and 65, entry layouts and May 1943 civilian occupation instructions"
    sources[3]["locator"] = "Physical pp. 171–175 and 304, numerical lookup, skill key and miscellaneous code"
    sources.extend(dict(source(P+k, url, title, author, repo, date, loc, q), access_date=DATE)
                   for k, url, title, author, repo, date, loc, q in MATERIALS)
    orgs = [
        dict(key=P+k, organization_id=oid, canonical_name=name, historical_name=name,
             organization_type=otype, sector=sector, city=city, state_or_region=state, country="United States")
        for k, oid, name, otype, sector, city, state in (
            ("umn", "a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1", "University of Minnesota", "public university",
             "academia_and_research", "Minneapolis and Saint Paul", "Minnesota"),
            ("harvard-org", "45ddf347-21c6-59f5-a8ae-517418adf941", "Harvard University", "university",
             "academia_and_research", "Cambridge", "Massachusetts"),
            ("fletcher", "9e530bde-2638-5755-affc-91b5349ed405", "Fletcher School of Law and Diplomacy", "graduate school",
             "academia_and_research", "Medford", "Massachusetts"),
            ("nbc-org", "f8b54577-fc09-5c6a-9b36-d68aee691c07", "National Broadcasting Company", "radio broadcasting network",
             "journalism_and_media", "New York", "New York"),
        )
    ]
    people, attempts, claims, affs, decisions = [], [], [], [], []

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P+k, locator_override=loc, support_type=support)

    def box(row):
        return 331 if row <= 28 else 332

    def indexed(row):
        return ref("index", f"Printed p. 206/{row}, Box {box(row)}")

    def review(row, pid, name, status, identity, note, refs, next_step, rejected=0):
        followup = f"Review Box {box(row)}. {next_step}"
        extra = dict(possible_duplicate_group=PAIR) if row in {15, 16} else {}
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=identity,
                           research_status=status, manual_review_required=True,
                           archival_review_priority="high" if row in {4, 10, 15, 16, 22} else "medium",
                           next_action=followup, **extra))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in refs)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 206/{row}: "{name}"; official crosswalk and wartime chronology; {labels}.',
                             query_variant_type="page206_occupation_and_career_clues", attempt_number=1,
                             started_at=DATE+"T20:58:00-05:00", completed_at=DATE+"T21:06:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=followup,
                             research_agent_version=VERSION))

    def claim(key, pid, kind, statement, note, identity, timing, refs, *, linked=None,
              quality=A, confidence="high", pub="published"):
        claims.append(dict(key=P+key, person_id=pid, affiliation_key=linked, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=pub, match_notes=identity,
                           sources=refs))

    for line in ROWS.splitlines():
        row, pid, name, cid, day, code, locator, role = line.split("|")
        row = int(row)
        refs = [indexed(row), ref("army", f"Entry dated {day}; exact protected comparison", "supports"),
                ref("tech", "Physical p. 65, May 1943 instructions" if code == "992" else None),
                ref("codes", "Physical p. " + locator, "supports" if role else "context_only")]
        student = role == STUDENT
        identity = HEYL_ID if row == 24 else EXACT
        timing = OBSERVATION + (" The entry predates OSS's establishment." if day < "1942-06-13"
                                else " The date does not establish sequence relative to this person's OSS service.")
        note = ("This observation does not name an employer, school, or specific post." if role else HOLD)
        status = "occupation_only_found" if role and not student else "needs_temporal_review"
        followup = "Identify a named employer or school, and establish any intervening service and the first OSS appointment."
        if row in LEADS:
            other, reason = LEADS[row]
            refs.append(ref(other))
            note += " " + reason
        if row == 15:
            status, followup = "needs_identity_review", "Compare the two index lines and both original filings before linking or copying claims."
            note += " " + PAIR_NOTE
        if row == 24:
            status = "documented_prewar_employer_found"
            refs.append(ref("nbc"))
            note += " The NBC staff notice documents 1939 employment, not the employer behind the 1942 clerk code."
        review(row, pid, name, status, identity, note, refs, followup, int(row in {19, 40, 41, 46}))
        decisions.append((cid, "accepted", EXACT + (" " + HOLD if not role else "")))
        if not role:
            claim(f"hold-{row}", pid, "identity", "The Army entry corroborates identity but leaves civilian status unassigned.",
                  note, identity, HOLD, refs, pub="publish_qualified")
            continue
        if row == 15:
            claim("identity-15", pid, "identity", "A relationship with the separately indexed Henry K. Heuser remains possible.",
                  PAIR_NOTE, identity, "The possible linkage is not used to attach either person's appointments to the other.",
                  [indexed(15), ref("harvard"), ref("obituary")], confidence="medium", pub="publish_qualified")
        known = day < "1942-06-13"
        pub = "published" if known else "publish_qualified"
        key = P+f"observation-{row}"
        affs.append(dict(key=key, person_id=pid, relationship_type="student" if student else "unknown",
                         role_title=role, occupation=None if student else role, start_date=day, end_date=day,
                         date_precision="Single Army observation, not a tenure interval",
                         pre_oss_temporal_basis="documented_prewar" if known else "temporal_relation_uncertain",
                         identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                         publication_status=pub, research_notes=timing))
        claim(f"observation-claim-{row}", pid, "other_pre_oss_affiliation" if student else "occupation",
              f"The Army entry dated {day} records the civilian category: {role}.", note, identity,
              timing + (f" For student status, see {SCHOOL_LOC}." if student else ""), refs[:4], linked=key, pub=pub)

    h_refs = [indexed(16), ref("minnesota"), ref("harvard"), ref("letter"), ref("obituary")]
    review(16, HENRY, "Henry K. Heuser", "documented_prewar_employer_found", HENRY_ID,
           "Earlier work is supported at Minnesota, Harvard and Fletcher. The sources do not establish his final job or its end date. "
           + PAIR_NOTE, h_refs, "Compare both Heuser filings and appointment dates; do not merge from a spelling match alone.")
    claim("identity-16", HENRY, "identity", "This spelling matches the obituary; the other index filing remains separate.",
          PAIR_NOTE, HENRY_ID, "The academic chronology does not resolve whether the index filed this person twice.",
          h_refs, confidence="medium", pub="publish_qualified")

    for key, pid, row, org, found, role, relation, date, precision, timing, identity, quality, evidence in (
        ("umn-work", HENRY, 16, "umn", "University of Minnesota, School of Business Administration",
         "Business school staff member; taught economics", "employment", "1939", "Staff observation in 1939; start and end unknown",
         "The university's own publication names Heinrich Heuser on the business school staff in 1939. "
         "The later obituary connects the same book and Minnesota teaching to Henry K. Heuser. Neither fixes the date he left.",
         HENRY_ID, A, (("minnesota", "supports"), ("obituary", "supports"))),
        ("harvard-teaching", HENRY, 16, "harvard-org", "Harvard University",
         "International trade and commercial policy teaching", "professional_affiliation", "1939",
         "1939–40 academic year; no tenure dates established",
         "The 1939–40 President's Report names Dr. Heuser with Dr. Stolper as teaching a commercial policy course. "
         "The report does not establish the terms of an employment appointment or a final civilian role.",
         HENRY_ID, B, (("harvard", "supports"), ("obituary", "context_only"))),
        ("fletcher-work", HENRY, 16, "fletcher", "Fletcher School of Law and Diplomacy",
         "Professor", "employment", "1941-03-18", "Appointment attested on March 18, 1941; dates of tenure unknown",
         "Stolper's March 1941 letter identifies H. K. Heuser as a Fletcher professor. The obituary names Fletcher as an institution "
         "where he taught. These records establish earlier work, not that he left Fletcher to join OSS.",
         HENRY_ID, B, (("letter", "supports"), ("obituary", "supports"))),
        ("nbc-work", HEYL, 24, "nbc-org", "NBC", "Mail Room and Duplicating staff", "employment", "1939",
         "Staff notice in 1939; exact transfer and end dates not given",
         "NBC's own staff bulletin reports Hamilton Heyl moving from the Mail Room to the Duplicating staff. "
         "The Army's broader 1942 clerk code names no employer and is not evidence that he was still with NBC.",
         HEYL_ID, C, (("nbc", "supports"), ("army", "context_only"))),
    ):
        affs.append(dict(key=P+key, person_id=pid, organization_key=P+org, organization_name_as_found=found,
                         role_title=role, relationship_type=relation, start_date=date, date_precision=precision,
                         country="United States", pre_oss_temporal_basis="documented_prewar",
                         identity_confidence="high_confidence", source_quality=quality, claim_confidence="high",
                         publication_status="published", research_notes=timing))
        claim(key+"-claim", pid, "other_pre_oss_affiliation", f"{role} at {found}.", timing, identity, timing,
              [indexed(row), *(ref(k, support=s) for k, s in evidence)], linked=P+key, quality=quality)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 206 Army and career reviewer", sources=sources,
                organizations=orgs, affiliations=affs, claims=claims, person_updates=people,
                research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, bundle["reviewer"], VERSION)
                         for cid, decision, note in decisions)
