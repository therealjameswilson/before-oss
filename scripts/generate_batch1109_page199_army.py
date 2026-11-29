"""Save page 199 Army comparisons and period records of Francis Hayashi."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1109-p199-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page199-army_batch-1109_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1109_page199.csv"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
UNKNOWN_TIMING = "The civilian status is dated by the Army entry, not an individual OSS appointment."
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
HAYASHI = "df88bc48-b19b-57fc-b2d0-52bb4b0c33ad"
ROBERT_HAY = "1aaf417f-8beb-5da3-9879-2848d9a90d0a"

OCCUPATIONS = """1|4ffe8288-8f9c-50a0-b8b5-64f5ab8f9859|Richard C. Hawkins|a6bfb554-268a-5930-899c-b1f855a6dcb6|1943-09-21|0-61|171, left|Radio operator|A Marine Corps namesake is not matched to this Army filing; the Army's code does not identify a station, employer, or branch within OSS.
3|51d72246-567b-5bf4-9b37-8fd61246791f|William L. Hawley|6a7a5b35-fe82-5f52-8cb6-30759e415f2a|1940-09-18|3-16|172, printed XIII|Farm hand on a general farm|This is farm labor, not ownership, crop specialization or an identified farm.
14|db7a7380-32a8-5b45-8e2d-c6adcdfe8efc|Bernard H. Haydock|d7e07056-c014-5c49-a3e1-ec1c9f6576f6|1945-08-15|9-22|174, printed XVI|Mineral extraction work, not elsewhere classified|The code is distinct from petroleum production. The Army entry is late in the war and does not say when he entered OSS. A Cincinnati funeral-business directory lacks the match and dates needed for attribution.
15|c208b7af-829c-5049-b469-e894498df50f|Edward C. Haydu|19e5a71c-81e1-5bee-877b-6fb0dc389bcf|1942-12-08|1-75|171, printed XI|Salesperson|The Army record uses the reserve-card field layout. It does not identify the goods or business, and an Edward Haydu veteran lead without C. does not establish an employer.
30|d1cdfa9e-73b7-5d17-b8ab-828cf38732b0|Marion Hayes Jr.|d2a2aa8f-7ebd-5b44-8edf-6355a7f89759|1943-06-30|3-16|172, printed XIII|Farm hand on a general farm|The Army entry carries the Jr. suffix; a Robert Marion Hayes namesake does not support assigning a place or a farm.
37|e07f126e-d0e8-5ead-ab0f-4fc148a5218c|Harry G. Hayman Jr.|080d1c83-c285-5613-a14b-23bb88ac4e79|1943-08-16|1-01|171, printed XI|Bookkeeper or cashier, except bank cashier|The Army group does not say whether bookkeeping or cashier work was performed, and does not support a named company or bank.
45|e564cc59-5472-590a-a895-20c560bd862e|Luther G. Haynie|0990605d-b99d-5c4e-a6c3-5f4dc76b58dd|1943-05-17|4-29|173, printed XIV|Inspector, scaler, or grader of logs and lumber|A 1933–34 Dallas directory gives an exact name with a painting abbreviation but supplies no independent identifier tying that person to the indexed filing. Keep the earlier directory lead separate from the Army code."""

HELD = """5|b988fea4-8e92-589b-9273-1fa4fedf5314|Gerald F. Hay|dbfb46b9-44f0-582c-aeaa-11f987598efe|high_confidence|The name and protected field agree. The coded field is 982; no relevant contemporary definition was established for this entry. It is not a basis to assert employment, unemployment or student status.|
13|39b8691f-a2e4-53f5-b7c9-c21cc80f4a26|Weston Stewa Hayden||probable|The printed given name is clipped. The University of Oregon lists Weston Stewart Hayden as a biology sophomore in 1929–30 and the 1942 Albany newspaper names a man of that full name among those summoned for induction. The eight-digit Army comparison returned no row. The two period sources lack a protected field, confirmed induction or an explicit bridge to this OSS file.|directory,albany
16|fa780161-ab9b-500a-b1e1-a7becf2505ba|Paul J. Haydu||unresolved|The protected exact-eight comparison returned no Army entry. A later Boston University student or contemporary architect is not an attributable earlier role. An online roster lead does not supply a dated pre-OSS occupation or a corroborating service identifier.|
21|e2d44ff9-7937-54a0-8454-04e08361eb72|Cloys R. Hayes||unresolved|The exact-eight comparison produced no Army row. A matching-name cemetery transcription is a lead, not a file match or an earlier occupation.|
23|19907427-de1b-5500-b6c0-f8cb7f946fd8|Edward J. Hayes||unresolved|The eight-digit Army comparison returned no row. Same-name military and directory entries need another matching identifier; do not mix this filing with the adjacent Edward B. Hayes.|
33|7bb64cca-b13c-5795-a5fb-60692c1a6bbc|Hayes A. C. Hayes-Kroner|d9cc66ff-ef9b-551c-a763-d50f5f7ea248|conflicting|The protected field occurs under a substantively different name in the Army entry. The wartime federal record for Brig. Gen. Hayes A. Kroner differs on surname, middle initials and grade and supplies no corroborating protected field for the printed Captain Hayes-Kroner. Do not attach either man's career or use the disputed Army occupation code.|kroner"""

HAYASHI_ID = ("The unusually specific full name Francis Minoru Hayashi appears in the index, a period Japanese "
              "American newspaper and the researcher's citation of a separate archival case file. Three earlier "
              "sources identify the same minister in Portland. A 1945 government background list independently "
              "describes the Rev. Francis Hayashi as a Methodist clergyman, but is not an OSS appointment.")
HAYASHI_NOTE = ("An April 24, 1942 contemporary church letter calls him a Japanese Methodist pastor. A separately "
                "preserved 1942 newspaper clipping names Portland's Japanese Methodist church and reports that he had "
                "held its pastorate for several years. This supports an earlier named pastoral role, not a payroll "
                "statement, exact start or end date, or a documented transfer into OSS.")


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 199, Boxes 320–322", archival_identifier="RG 226, Entry A1-224, Boxes 320–322")
    sources[2].update(locator="Physical pp. 44–46 and 65, Army forms and 1943 code 992 instruction")
    sources[3].update(locator="Physical pp. 171–174, historical civilian classification")
    other = (
        ("clipping", "https://ddr.densho.org/media/ddr-densho-72/ddr-densho-72-21-mezzanine-3003800a79.htm",
         "Scrapbook page of newspaper clippings, ca. 1942", None, "Densho Digital Repository",
         "1942 (circa)", "Item denshopd-p72-00021, first clipping, Rev. Francis Hayashi paragraph", C),
        ("letter", "https://digicoll.lib.berkeley.edu/record/172833/files/cubanc6714_b285t02_0006.pdf",
         "Letter to Mr. Conard on Japanese American forced removal in Portland", None,
         "The Bancroft Library, University of California, Berkeley", "1942-04-24",
         "Digital object 172833, April 24, 1942 letter, second page", A),
        ("award", "https://digicoll.lib.berkeley.edu/record/114432/files/jan_19351013.pdf",
         "The Japanese American News", None, "The Bancroft Library, University of California, Berkeley", "1935-10-13",
         "Printed p. 3, item naming Francis Minoru Hayashi", C),
        ("dissertation", "https://escholarship.org/content/qt9vn7n94x/qt9vn7n94x_noSplash_1faa42f9b9d3e2f6d528bb3ef07af193.pdf",
         "Making Home Again: Japanese American Resettlement in Post-World War II Los Angeles, 1945–1955",
         "Kristen Tamiko Hayashi", "University of California, Riverside / eScholarship", "2019-09",
         "Prologue, note 36 and discussion of Francis Minoru Hayashi's Portland ministry", C),
        ("background", "https://upload.wikimedia.org/wikipedia/commons/0/0c/NDL9883734_Background_Doc._No._30-_Friendly_Japanese_1945-08-21_-_Original_Box_No._2_part5.pdf",
         "Background Document No. 30: Friendly Japanese", None,
         "National Diet Library digital collection, archival scan mirrored by Wikimedia Commons", "1945-08-21",
         "Original Box 2, part 5, list entry 61; names occupation but does not attest appointment", A),
        ("church", "https://www.oregonencyclopedia.org/articles/epworth_united_methodist_church_portland_/",
         "Epworth United Methodist Church (Portland)", None, "Oregon Historical Society, Oregon Encyclopedia",
         None, "History of wartime interruption, reorganization and subsequent name", B),
        ("directory", "https://scholarsbank.uoregon.edu/server/api/core/bitstreams/96bc380e-41a5-40b3-8169-0fcab7b43902/content",
         "University of Oregon Faculty and Student Directory, 1929–1930", "Associated Students of the University of Oregon",
         "University of Oregon Libraries", "1929–1930", "Alphabetical student entries, Weston Stewart Hayden", A),
        ("albany", "https://oregonnews.uoregon.edu/lccn/sn96088460/1942-06-15/ed-1/seq-1.pdf",
         "Albany Democrat-Herald: Linn County men summoned for Army service", None,
         "Historic Oregon Newspapers, University of Oregon Libraries", "1942-06-15",
         "Page 1, Weston Stewart Hayden in the June 16 reporting list", C),
        ("kroner", "https://www.ibiblio.org/pha/pha/clarke/clarke_1.html",
         "Clarke investigation, part I: testimony of Hayes A. Kroner", "U.S. War Department",
         "Pearl Harbor Archive, ibiblio", "1944",
         "Testimony of Brig. Gen. Hayes A. Kroner; distinguish from p. 199/33", A),
    )
    sources.extend(dict(source(P + k, url, title, who, repository, date, locator, quality), access_date=DATE)
                   for k, url, title, who, repository, date, locator, quality in other)
    organizations = [dict(key=P + "church-org", canonical_name="Japanese Methodist Church (Portland)",
        historical_name="Japanese Methodist Church", organization_type="Methodist congregation",
        sector="labor_nonprofit_and_religion", city="Portland", state_or_region="Oregon", country="United States",
        normalization_notes="The Oregon Historical Society documents a later renaming as Epworth Methodist Church. Use the period church name for the 1942 role.")]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P + k, locator_override=locator, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 199/{row}, Box {320 if row <= 12 else 321}")

    def review(row, pid, name, status, confidence, public, note, refs, rejected=0, *, topic=None, **extra):
        next_action = (f"Examine Box {320 if row <= 12 else 321} for another dated record and the individual OSS sequence. "
                       "Do not infer an employer or assignment from an occupation code or a similar name.")
        if row == 8:
            next_action = "Examine Box 320 to determine the reason for the filing and whether an OSS appointment actually occurred."
        if row == 13:
            next_action = "Use the Box 321 file or the original induction record to corroborate the full given name before publishing the student and induction leads."
        people.append(dict(person_id=pid, identity_status=confidence, identity_evidence=public, research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=next_action, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            query_text=f'Printed p. 199/{row}: "{name}"; {topic or "exact official Army comparison and exact-name historical research"}.',
            query_variant_type="page199_archive_comparison", attempt_number=1, started_at=DATE + "T17:13:00-05:00",
            completed_at=DATE + "T17:19:00-05:00", outcome="source_reviewed", sources_reviewed=len(refs),
            candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
            research_notes=note, next_action=next_action, research_agent_version=VERSION))

    def claim(row, pid, text, identity, timing, refs, *, aff=None, kind="occupation", quality=A,
              confidence="high", publication="published", paraphrase=None):
        claims.append(dict(key=P + f"claim-{row}", person_id=pid, affiliation_key=P + aff if aff else None, claim_type=kind,
            claim_text=text, evidence_paraphrase=paraphrase or text, identity_match_assessment=identity,
            temporal_assessment=timing, source_quality=quality, claim_confidence=confidence, publication_status=publication,
            match_notes=identity, sources=refs))

    for line in OCCUPATIONS.splitlines():
        row, pid, name, cid, date, code, pg, role, note = line.split("|")
        row = int(row)
        earlier = date < "1942-06-13"
        timing = ("This Army observation predates the establishment of OSS. It does not establish a direct transition."
                  if earlier else UNKNOWN_TIMING)
        publication = "published" if earlier else "publish_qualified"
        refs = [index(row), ref("army", f"Army entry of {date}, protected comparison", "supports"),
                ref("tech", "Army-entry civilian field"), ref("codes", f"Physical p. {pg}; code {code}", "supports")]
        review(row, pid, name, "occupation_only_found", "high_confidence", EXACT, note, refs,
               rejected=int(row in (1, 14, 15, 30, 45)))
        k = f"occupation-{row}"
        affiliations.append(dict(key=P + k, person_id=pid, relationship_type="unknown", role_title=role,
            occupation=role, start_date=date, end_date=date, date_precision="Single Army observation, not an employment interval",
            pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
            identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
            publication_status=publication, research_notes=timing))
        claim(row, pid, f"The Army entry dated {date} lists the civilian group {role.lower()}.", EXACT, timing,
              refs, aff=k, publication=publication, paraphrase=f"The historical Army code gives group {code}. No employer is named.")
        decisions.append((cid, "accepted", EXACT + " The civilian field does not identify an employer."))

    student_note = ("The July 12, 1943 entry uses the standard enlistment-card layout and the civilian field is 992. "
                    "The May 1943 manual defines this code as an aggregate for students. The entry supplies no institution.")
    student_refs = [index(7), ref("army", "July 12, 1943 standard-layout civilian code 992", "supports"),
                    ref("tech", "Physical p. 65, TM 12-305 §11(b)(3)", "supports")]
    review(7, ROBERT_HAY, "Robert L. Hay", "needs_temporal_review", "high_confidence", EXACT, student_note, student_refs)
    affiliations.append(dict(key=P + "student-7", person_id=ROBERT_HAY, relationship_type="student",
        role_title="Student (institution not named)", start_date="1943-07-12", end_date="1943-07-12",
        date_precision="Single Army observation; attendance interval unstated", pre_oss_temporal_basis="temporal_relation_uncertain",
        identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
        publication_status="publish_qualified", research_notes=UNKNOWN_TIMING))
    claim(7, ROBERT_HAY, "The July 1943 Army entry records civilian student status.", EXACT, UNKNOWN_TIMING, student_refs,
          kind="other_pre_oss_affiliation", aff="student-7", publication="publish_qualified", paraphrase=student_note)
    decisions.append(("d83a102c-4565-59d4-8582-b8954064e3d0", "accepted", EXACT + " The matched entry does not name a school."))

    for line in HELD.splitlines():
        row, pid, name, cid, confidence, note, extra = line.split("|")
        row = int(row)
        r = [index(row), ref("army", "Private comparison; no securely attributable occupation")]
        r.extend(ref(k) for k in extra.split(",") if k)
        public = (EXACT if confidence == "high_confidence" else
                  "The Army name conflicts with the index despite an agreeing protected field." if confidence == "conflicting" else
                  "Period records provide a possible expanded name and chronology; the indexed identity and Army link remain unverified."
                  if confidence == "probable" else "No exact match was found in this Army comparison. This is not evidence of non-service.")
        status = {"conflicting": "conflicting_sources", "probable": "needs_identity_review"}.get(confidence, "requires_archival_review")
        review(row, pid, name, status, confidence, public, note, r, rejected=int(row != 5))
        if confidence != "unresolved":
            quality = A if row != 13 else C
            level, pub = {"conflicting": ("conflicting", "conflicting"), "probable": ("low", "withheld_low_confidence"),
                          "high_confidence": ("high", "published")}[confidence]
            claim(row, pid, public, public, "The compared material supplies no confirmed prior affiliation.", r,
                  kind="identity", quality=quality, confidence=level, publication=pub,
                  paraphrase=public if confidence == "conflicting" else note)
        if cid:
            decisions.append((cid, "accepted" if row == 5 else "rejected", note))

    refs = [index(8), ref("clipping", support="supports"), ref("letter", support="supports"), ref("award"),
            ref("dissertation"), ref("background"), ref("church")]
    review(8, HAYASHI, "Francis Minoru Hayashi", "needs_temporal_review", "high_confidence",
           HAYASHI_ID, HAYASHI_NOTE, refs, topic="exact three-part name, 1935 period press, two 1942 witnesses, archived 1945 list and church history",
           name_variants=["Francis Hayashi"])
    affiliations.append(dict(key=P + "portland-pastor", person_id=HAYASHI, organization_key=P + "church-org",
        organization_name_as_found="Portland's Japanese Methodist church", relationship_type="professional_affiliation",
        role_title="Pastor", occupation="Methodist minister", start_date=None, end_date=None,
        date_precision="Documented April 1942; contemporary clipping reports several prior years",
        city="Portland", state_or_region="Oregon", country="United States", pre_oss_temporal_basis="documented_prewar",
        identity_confidence="high_confidence", source_quality=C, claim_confidence="high", publication_status="published",
        research_notes=HAYASHI_NOTE))
    claim(8, HAYASHI, "Francis Minoru Hayashi was pastor of the Japanese Methodist Church in Portland before OSS was formed.",
          HAYASHI_ID, HAYASHI_NOTE, refs, kind="other_pre_oss_affiliation", aff="portland-pastor", quality=C,
          paraphrase=HAYASHI_NOTE)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 199 Army and municipal archives reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, bundle["reviewer"], VERSION)
                         for cid, decision, rationale in decisions)
