"""Reviewed first dispositions for page 196: chronology, Army, WAAC and Allied evidence."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1106_page196_opening import C, D

P = "b1106-p196-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page196-army_batch-1106_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1106_page196.csv"
EXACT = "The indexed name and a nonshared protected field agree with the official Army record."
WAAC = "The index name and nonshared six-digit field agree with a documented WAAC entry after restoring its observed prefix; the visible names and initials also agree."

# The dated observations are from the individual's matched military entry,
# not dates of joining OSS or employment intervals.
OBSERVATIONS = """14|9f9ba480-73ad-53c8-960b-91c9e9950d07|Horace T. Harry|8c395808-a70b-5209-a775-98e9d3f2a173|1943-01-19|819|173|Textile manufacturing, not elsewhere classified|No mill, job title or location is named.
25|79f0ac5d-dbb0-5ae8-a11f-fdc3006f1ca8|Joel L. Hart|229ac81b-efe7-5814-8574-81b8c2b54f2d|1942-08-03|903|174 and 175|Aircraft manufacturing, not elsewhere classified|This is not the similarly named Lt. Joel Hartmeister. No manufacturer or plant is named.
26|5fe28875-edfa-50b1-8958-f4922c9ac3cf|Kenneth G. Hart|1286873e-3b53-5f2d-95ca-f324c6855ae2|1942-11-04|503|174 and 175|Aircraft manufacturing, not elsewhere classified|The group does not specify a manufacturer or job title, and it is distinct from the adjacent automobile-manufacturing row.
33|481cfb64-9222-5cd3-8427-59a41fb902ad|Raymond H. Hartleroad|c04b75e7-c95f-5762-b278-2b4c333ba755|1942-12-01|048|171|Drafting|Neither a drafting specialty nor an employer is named. The Army entry grade should not replace the indexed Technical Sergeant grade.
37|280eb3ad-9ecb-59f8-bc72-cf8dcee9d43f|David B. Hartman|fa9504c6-2cf0-5eeb-9029-3edf6f23d7d3|1942-06-23|002|170|Acting|The occupational group names no theatre, studio, broadcaster, or production. The June 23 Army entry was after OSS was established.
41|40f9881e-0c6d-5b71-8f27-78e52fb7ef27|Alfred C. Hartmann Jr.|85c77a3b-9222-5eab-b59d-e7f8e5dbbc42|1945-01-26|025|171|Pharmacy|The record does not identify a shop, hospital, employer or OSS entry date; the suffix agrees.
42|668a5556-cc1a-5774-95c3-4d408538c723|Edward W. Hartmann|6a4ecf02-aa1e-5392-8419-dca04f60e42c|1943-06-23|449|173|Printing or publishing, not elsewhere classified|The grade-free Hartmann filing and the neighboring Sgt. Edward W. Hartmeister filing have different surnames and are not merged."""

CONFLICTS = """2|e68dbf64-7393-5dab-a0a5-d08770cdf101|Perry W. Harrison|ae1c5af3-80df-5e91-99b2-840b952df337|The protected field points to Parry rather than Perry. It is a plausible one-letter variant but not a verified transcription correction.|Compare the printed Perry with the Box 316 folder and an original service record; do not infer an occupation from the comparison.|probable
6|bef256b5-6096-5b9c-beac-389a3eeb66df|Robert A. Harrison|fce61a87-077e-5a36-a926-02d5820c4703|The Army row tied to the protected field differs in given name and surname.|Check Box 316 for a clerical mix-up or an independent chronology; do not attribute the different person's occupation.|rejected
10|663722fb-c9d0-56f6-b21f-c74a6632c820|William T. Harrison|22a64153-9229-5c31-8ab8-efe91a7a3dc8|The Army row tied to the protected field has a wholly different name.|Check Box 316 for the correct identifying field and earliest orders; the different person's civilian group remains withheld.|rejected"""

NONHITS = """18|bff30660-56b8-5c60-818c-b7451fa9d2c4|Charles H. Hart|The full Army comparison returned no hit; a common surname and single middle initial do not distinguish namesakes.|Check the Box 317 index and service papers for branch, exact birth year, and earliest duties.
27|7fdd068c-587f-535a-8651-3ae209d66d3c|Leon T. Hart|The full Army comparison returned no hit. Exact and no-initial discovery did not prove an earlier work record for this filing.|Check Box 317 for branch, recruiting location and prior civilian work.
29|843ad920-6936-5310-a361-26da42b1f5fa|Zelman T. Hart|Even the distinctive indexed name lacks an independent linked record in this comparison, and the protected field returned no hit.|Check Box 317 for spelling variants, a branch and earlier records before extending the search.
35|13e6d120-e5f9-5e3f-90c2-15c6079a855c|Clarence M. Hartman|The full Army comparison returned no hit. A same-name public listing without an independent identifier cannot date an immediate role.|Use Box 317 and official service records before attaching a civilian biography.
36|3241be03-c0fe-5ec9-9935-7d151826afb0|Clyde J. Hartman|The full Army comparison returned no hit. The neighboring Hartman filings are not alternatives that may simply be combined.|Compare Box 317 for a branch, recruitment timeline and dated civilian records."""


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed pages 152, 196, 198, 202 and 228; exact filing given with each citation",
                      archival_identifier="RG 226, Entry A1-224, Boxes 245, 316, 317, 320, 325 and 369",
                      rights_notes="Protected identifiers are withheld; the raw filings are unchanged.")
    sources[3].update(locator="Code No. 30; physical pp. 170–171, 173–175 and amended p. 304; civilian groups")

    def src(k, url, title, author, pub, date, locator, quality, **extra):
        sources.append(dict(source(P + k, url, title, author, pub, date, locator, quality), access_date=DATE, **extra))

    src("nps", "https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm",
        "A Wartime Organization for Unconventional Warfare", "John Whiteclay Chambers II", "National Park Service", None,
        "Assessment section, Sidney L. Harrow paragraph and note 164; Philadelphia law and Army draft before recruitment", A)
    src("crimson", "https://www.thecrimson.com/article/1936/4/17/six-men-appointed-to-positions-in/",
        "Six Men Appointed to Positions in Sociology", None, "The Harvard Crimson", "1936-04-17",
        "University Hall announcement of the September 1936 appointment", C)
    src("harvard-guide", "https://guides.library.harvard.edu/c.php?g=1034799&p=7565860",
        "Harvard Faculty Personal Archives and Papers: Hab–Hur", "Harvard University Archives",
        "Harvard Library", None, "Edward Yarnall Hartshorne, sociology; pointers to his personal papers", B)
    src("meyer", "https://open.ifz-muenchen.de/server/api/core/bitstreams/154e66bf-57da-4bf2-8648-7813757a7d2e/content",
        "(K)eine Grenze: Das Private und das Politische im Nationalsozialismus 1933–1940", "Christian Meyer",
        "De Gruyter Oldenbourg, via the Institut für Zeitgeschichte", "2020",
        "Printed pp. 35, 55: sociology at Harvard; COI entry on September 1, 1941, and subsequent OSS and OWI work", C)
    src("parsons", "https://api.pageplace.de/preview/DT0400.9781351502009_A30937868/preview-9781351502009_A30937868.pdf",
        "Talcott Parsons on National Socialism", "Uta Gerhardt", "Aldine de Gruyter, via publisher preview", None,
        "Printed p. 27, The War Effort; states September 1941 COI entry", C)
    src("oss-date", "https://www.archives.gov/research/guide-fed-records/groups/226.html", "Records of the Office of Strategic Services [OSS]",
        "National Archives and Records Administration", "National Archives, Guide to Federal Records", None,
        "RG 226.1 and 226.2, creation of OSS on June 13, 1942 and transfer of COI units", A)
    src("cia-log", "https://www.cia.gov/readingroom/docs/FOIA%20CASE%20LOGS%20-%20JANUARY%20%5B15941475%5D.pdf",
        "FOIA case log, January extract", "Central Intelligence Agency", "CIA Reading Room", None,
        "Request F-2019-01096, March 14, 2019; wording of request about the COI/OSS staff member, not the underlying personnel record", A,
        document_number="C06802443")
    src("waac", "https://history.army.mil/portals/143/Images/Publications/catalog/11-8.pdf", "The Women's Army Corps",
        "Mattie E. Treadwell", "U.S. Army Center of Military History", None, "Printed p. 46 n. 2, auxiliary serial prefix; WAC conversion chapters", A)
    src("grade", "https://history.army.mil/portals/143/Images/Publications/catalog/70-38.pdf",
        "The Story of the Noncommissioned Officer Corps: The Backbone of the Army",
        "David W. Hogan Jr., Arnold G. Fisch Jr., and Robert K. Wright Jr., eds.", "U.S. Army Center of Military History", "2007",
        "Printed p. 296, extract of Army Circular 202 of 1948, §6, technician grades in the enlisted structure", A)
    src("rochester", "https://www.libraryweb.org/rochcitydir/images/1943/1943g-i.pdf",
        "Rochester City Directory, 1943", None, "Rochester Public Library digital collections", "1943",
        "Printed p. 387, Hartleben surname group: clerk listing for Ruth P.; no named employer", B)
    src("heller", "https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf",
        "OSS Secret Intelligence Branch War Report, Labor Division, vol. 6",
        "Office of Strategic Services", "CIA Reading Room", None,
        "Printed pp. 295, 299, Paris office and Jan.–May 1945 staff roster: Cpl. Caroline Heller, WAC secretary", A,
        document_number="C00026664")
    src("diary", "https://57thbombwing.com/321stHistory/321_BG_1943-04.pdf", "321st Bombardment Group Squadron War Diaries, April 1943",
        "321st Bombardment Group", "57th Bomb Wing Association, digital transcription", "1943-04",
        "April 17, 1943, crew list names Joel T. Hartmeister as co-pilot with second lieutenant grade", A)
    src("dissertation", "https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=kent1271704826&disposition=inline",
        "Time on the Mountain: The Office of Strategic Services in Axis-Occupied Greece, 1943–1944",
        "Kyriakos Nalmpantis", "Kent State University, OhioLINK", "2010-05",
        "Printed p. 212 and note 343; cites Hartmeister's wartime report, RG 226, Entry 154, Box 39, Folder 580", C)
    src("macr", "https://www.armyaircorpsmuseum.org/missing-aircrew-reports/macr-01307-42-64590.cfm",
        "Missing Air Crew Report 1307, October 8, 1943 — index entry", None, "Army Air Corps Museum", None,
        "Names Joel Hartmeister as pilot; pointer to MACR 1307, not a reviewed original report", D)
    src("gazette46", "https://www.thegazette.co.uk/London/issue/37617/supplement/3121/data.pdf",
        "Supplement to The London Gazette, 24 June 1946", None, "The London Gazette", "1946-06-24",
        "Printed p. 3121, Reginald Frederick Lakin Harrison honor; second entry refers to a different man employed by J. & C. Harrison", A)
    src("gazette48", "https://www.thegazette.co.uk/London/issue/38288/supplement/2919/data.pdf",
        "Supplement to The London Gazette, 14 May 1948", None, "The London Gazette", "1948-05-14",
        "Printed p. 2919, Reginald Frederick Lakin Harrison; gives Intelligence Corps and temporary lieutenant-colonel", A)
    src("harrison-roster", "https://www.unithistories.com/officers/Army_officers_H01.html",
        "British Army Officers 1939–1945 — H, Reginald Frederick Lakin Harrison", None, "Unit Histories", None,
        "Harrison biography, 1938 Territorial Army commission and 1935 employment paragraph", D)
    organizations, attempts, affiliations, claims, people, decisions = [], [], [], [], [], []

    def org(key, name, kind, sector, country, **extra):
        organizations.append(dict(key=P + key, canonical_name=name, organization_type=kind,
                                  sector=sector, country=country, **extra))

    org("harvard", "Harvard University", "university", "academia_and_research", "United States",
        organization_id="45ddf347-21c6-59f5-a8ae-517418adf941", historical_name="Harvard University",
        city="Cambridge", state_or_region="Massachusetts",
        normalization_notes="Existing canonical organization reused; student and employment relationships remain separate.")
    org("coi", "Coordinator of Information", "federal intelligence organization", "federal_government", "United States",
        organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338", historical_name="Office of the Coordinator of Information",
        city="Washington", state_or_region="District of Columbia")
    org("army", "United States Army", "military branch", "military", "United States",
        organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9", historical_name="United States Army",
        aliases=["U.S. Army", "Army of the United States"], normalization_notes="Military assignment remains distinct from civilian employment.")
    org("waac", "Women's Army Auxiliary Corps", "military service component", "military", "United States",
        organization_id="13cb93ac-0a5a-5267-8bc3-4a0c36294476", historical_name="Women's Army Auxiliary Corps", aliases=["WAAC"],
        city="Fort Oglethorpe", state_or_region="Georgia",
        normalization_notes="Existing canonical organization reused. The source specifically identifies the Third Training Center at Fort Oglethorpe.")
    org("rasc", "Royal Army Service Corps", "British Army corps", "military", "United Kingdom",
        organization_id="0c7051d6-c974-59a3-9c03-e1c836f8413b", historical_name="Royal Army Service Corps",
        aliases=["RASC"], active_dates="1888-1965",
        normalization_notes="Kept distinct from the Special Operations Executive. The official Gazette identifies Thackthwaite with the Royal Army Service Corps.")
    org("445th", "445th Bombardment Squadron, 321st Bombardment Group", "Army Air Forces squadron", "military", "United States",
        historical_name="445th Bombardment Squadron, 321st Bombardment Group",
        normalization_notes="The wartime squadron is distinct from the modern units using the same group number.")
    org("ship1", "J. & C. Harrison Ltd", "shipping company", "business_and_industry", "United Kingdom",
        historical_name="J & C Harrison Ltd", normalization_notes="Preserved as distinct from Harrisons (London) Ltd; corporate relationship not inferred.")
    org("ship2", "Harrisons (London) Ltd", "shipping company", "business_and_industry", "United Kingdom",
        historical_name="Harrisons (London) Ltd", normalization_notes="Second company named in the biographical account; not merged with J. & C. Harrison.")

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=support)

    def index(row, page=196, box=None):
        if box is None:
            box = 316 if row <= 13 else 317
        return ref("index", f"Printed p. {page}/{row}, Box {box}")

    def refs(row, date, code, page):
        return [index(row), ref("army", f"Army-entry record dated {date}", "supports"),
                ref("tech", "Physical pp. 44–46; documented Army-entry fields"),
                ref("codes", f"Physical p. {page}; group {code}", "supports")]

    def result(row, pid, name, status, identity, public, private, references, next_action, *, query="", rejection=None, page=196, **extra):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public, research_status=status,
                           archival_review_priority="high", manual_review_required=True, next_action=next_action, **extra))
        attempt_key = f"attempt-{row}" if page == 196 else f"attempt-{page}-{row}"
        attempts.append(dict(key=P + attempt_key, person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. {page}/{row}: "{name}". {query or "Official Army record and civilian code comparison."}',
                             query_variant_type=f"page{page}_identity_and_pre_oss_chronology", attempt_number=1,
                             started_at=DATE + "T15:45:00-05:00", completed_at=DATE + "T16:01:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len({r["source_key"] for r in references}), candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection, research_notes=private, next_action=next_action, research_agent_version=VERSION))

    def claim(row, pid, key, message, identity, temporal, reference, *, quality=A, confidence="high", visibility="published",
              kind="other_pre_oss_affiliation", affiliation=None, paraphrase=None):
        claims.append(dict(key=P + key + "-claim", person_id=pid, affiliation_key=affiliation, claim_type=kind, claim_text=message,
                           evidence_paraphrase=paraphrase or message, identity_match_assessment=identity, match_notes=identity,
                           temporal_assessment=temporal, source_quality=quality, claim_confidence=confidence,
                           publication_status=visibility, sources=reference if reference else [index(row)]))

    def aff(row, pid, key, role, relation, timing, message, identity, reference, *, org_key=None, original=None,
            temporal_basis="documented_prewar", quality=A, confidence="high", visibility="published",
            kind="other_pre_oss_affiliation", paraphrase=None, **extra):
        affiliations.append(dict(key=P + key, person_id=pid, role_title=role, relationship_type=relation,
                                 organization_key=P + org_key if org_key else None, organization_name_as_found=original,
                                 pre_oss_temporal_basis=temporal_basis, identity_confidence="high_confidence",
                                 claim_confidence=confidence, source_quality=quality, publication_status=visibility,
                                 research_notes=timing, **extra))
        claim(row, pid, key, message, identity, timing, reference, quality=quality, confidence=confidence,
              visibility=visibility, kind=kind, affiliation=P + key, paraphrase=paraphrase)

    pending_time = "The Army record dates a civilian category at entry, not the OSS appointment. It may predate OSS service, but the sequence has not been established."

    def occupation(row, pid, date, role, timing, identity, reference, limit):
        aff(row, pid, f"occupation-{row}", role, "unknown", timing,
            f"The {date} Army entry lists the civilian category: {role.lower()}.",
            identity, reference, temporal_basis="temporal_relation_uncertain", visibility="publish_qualified",
            kind="occupation", paraphrase=limit, occupation=role, start_date=date, end_date=date,
            date_precision="Single dated record; no employment interval")

    for line in OBSERVATIONS.splitlines():
        row, pid, name, candidate, date, code, page, role, limit = line.split("|")
        row = int(row)
        references = refs(row, date, code, page)
        occupation(row, pid, date, role, pending_time, EXACT, references, limit)
        result(row, pid, name, "occupation_only_found", "high_confidence", EXACT, pending_time + " " + limit, references,
               "Check Box 317 or dated occupational records for a named employer and the sequence of military entry and OSS recruitment.")
        decisions.append((candidate, "accepted", EXACT + " The civilian group is not a named employer."))

    for line in CONFLICTS.splitlines():
        row, pid, name, candidate, note, action, decision = line.split("|")
        row = int(row)
        reference = [index(row), ref("army", "Private field comparison; name discrepancy")]
        public = "The name on the Army comparison does not agree exactly with the index; no earlier role is attributed."
        result(row, pid, name, "needs_identity_review", "probable" if decision == "probable" else "ambiguous",
               public, note, reference, action, rejection=note if decision == "rejected" else None)
        claim(row, pid, f"conflict-{row}", public, note, "The comparison does not establish this person's chronology.", reference,
              confidence="low", visibility="withheld_low_confidence", kind="identity")
        decisions.append((candidate, decision, note))

    for line in NONHITS.splitlines():
        row, pid, name, notes, action = line.split("|")
        row = int(row)
        result(row, pid, name, "requires_archival_review", "unresolved", "The Army comparison did not establish an identity beyond the index filing.",
               notes + " This is not evidence of nonservice.", [index(row), ref("army", "Complete bulk file comparison")], action)

    waac_records = [
        (1, "4a6e45e7-3240-54c9-aa13-2d4a4c84f701", "Minnie Alice Harrison", "0c70cf2a-8a8e-543e-90d9-253dbadb5e38",
         "1943-03-05", "133", "Secretarial work"),
        (31, "c9223879-d5f4-5f0b-bb6d-5d700e2de7ab", "Ruth P. Hartleben", "be695ed8-0edb-58b8-80d2-1eec28d7efac",
         "1943-05-17", "137", "Stenography or typing"),
    ]
    for row, pid, name, candidate, date, code, role in waac_records:
        reference = [*refs(row, date, code, "171"), ref("waac")]
        if row == 1:
            reference.append(ref("grade"))
            info = {"personnel_category": "enlisted_army_personnel", "commissioned_officer": False}
            extra = "The separately printed WAC technician grade is enlisted and is not the Army entry's auxiliary grade."
        else:
            reference.append(ref("rochester"))
            info = {}
            extra = "The same-name 1943 Rochester directory entry gives a clerical occupation, but names no employer and does not date the OSS transition."
        timing = "The dated entry is in the auxiliary corps, not the subsequently established WAC. The exact relationship to OSS recruitment is still open."
        aff(row, pid, f"waac-{row}", "Auxiliary", "military_assignment", timing,
            f"The Army entry dated {date} records {name} in the Women's Army Auxiliary Corps.",
            WAAC, reference, org_key="waac", original="Women's Army Auxiliary Corps", start_date=date,
            temporal_basis="temporal_relation_uncertain", visibility="publish_qualified",
            date_precision="Date of Army entry only; no transfer or end date established")
        occupation(row, pid, date, role, pending_time, WAAC, reference, "The coded category does not name an employer. " + extra)
        result(row, pid, name, "occupation_only_found", "high_confidence", WAAC, timing + " " + extra, reference,
               f"Read Box {316 if row == 1 else 317} and WAAC/WAC personnel orders for the transition and named civilian employer.",
               query="Private WAAC prefix audit; exact name/initials, branch and code review; NARA, period newspaper or directory, and official Army context.", **info)
        decisions.append((candidate, "accepted", WAAC + " Identity comparison only; no employer or OSS sequence follows."))

    pid = "613c7660-800d-5d13-9f43-aff83817f0ca"
    date = "1943-05-13"
    reference = [*refs(13, date, "022", "171"), ref("nps", support="supports")]
    identity = EXACT + " The National Park Service names this Philadelphia lawyer and Army draftee in its OSS program history."
    aff(13, pid, "harrow-army", "Army private at induction", "military_assignment",
        "The National Park Service explicitly sequences the Army draft before OSS recruitment in 1943; the draft unit and recruitment day are unstated.",
        "The U.S. Army drafted Sidney L. Harrow as a private before OSS recruited him in 1943.",
        identity, reference, org_key="army", original="Army", temporal_basis="explicit_immediate",
        immediate_pre_oss=True, start_date=date, kind="immediate_pre_oss_affiliation",
        date_precision="Army entry day; no exact OSS recruitment date")
    aff(13, pid, "harrow-law", "Trial lawyer", "unknown",
        "The Park Service describes his pre-draft occupation. Neither the 1943 Army category nor the Park Service names a law firm or states self-employment.",
        "Sidney L. Harrow practiced as a trial lawyer in Philadelphia before his Army draft and subsequent OSS recruitment.",
        identity, reference, kind="occupation", occupation="Trial lawyer", city="Philadelphia",
        state_or_region="Pennsylvania", country="United States")
    result(13, pid, "Sidney L. Harrow", "occupation_only_found", "high_confidence", identity,
           "The professional role and military sequence are supported, but named-employer searches did not establish a firm.",
           reference, "Review Box 316 and pre-1943 Philadelphia bar directories for a named legal employer and Army assignment orders.",
           query="Name and initial variants in NARA, NPS, Army induction, wartime Pennsylvania legal directories and counsel records.")
    decisions.append(("eecd646b-a385-5678-aa66-f7894cf208b2", "accepted", identity))

    pid = "055a087f-0dc3-59f0-bc50-095ada397b3e"
    identity = "The distinctive indexed name and lieutenant grade agree with the wartime diary and the OSS report cited by Nalmpantis; the aircrew index corroborates the pilot role."
    reference = [index(44), ref("diary", support="supports"), ref("macr", support="supports"), ref("dissertation", support="supports")]
    aff(44, pid, "hartmeister-aaf", "Army Air Forces pilot", "military_assignment",
        "The 1943 diary and aircrew index document aviation service. The dissertation expressly places that service before recruitment in Greece. It does not give the recruitment day.",
        "Joel T. Hartmeister served in the 445th Bombardment Squadron, 321st Bombardment Group, before OSS recruited him in Greece.",
        identity, reference, org_key="445th", original="445th Bombardment Squadron, 321st Bombardment Group",
        temporal_basis="explicit_immediate", kind="immediate_pre_oss_affiliation", immediate_pre_oss=True,
        date_precision="Wartime records date the assignment to 1943; exact start and recruitment dates unverified")
    result(44, pid, "Joel Hartmeister", "requires_archival_review", "high_confidence", identity,
           "Documented Army Air Forces to OSS pathway. No named civilian employer established. Do not confuse with Joel L. Hart.",
           reference, "Consult the Box 317 personnel file and the cited RG 226, Entry 154, Box 39, Folder 580 report for dates and earlier civilian work.",
           query="Exact and middle-initial names, Army Air Forces diaries and loss-report pointer, OSS Greece report and institutional thesis.",
           personnel_category="commissioned_army_officer", commissioned_officer=True, name_variants=["Joel T. Hartmeister"])

    pid = "a38a98a3-6c24-5f73-9655-fb9c2663db75"
    identity = "The unusual surname and both indexed initials match the Harvard appointment and faculty record; scholarship specifically links Edward Yarnall Hartshorne to COI and subsequent OSS work."
    reference = [index(46), ref("crimson", support="supports"), ref("meyer", support="supports"),
                 ref("harvard-guide"), ref("parsons"), ref("cia-log"), ref("oss-date")]
    aff(46, pid, "hartshorne-harvard", "Assistant and tutor in sociology", "employment",
        "The announcement dates the original one-year appointment to September 1936. The later study shows faculty work before federal service; the exact final academic appointment and resignation date are not established here.",
        "Harvard University appointed Edward Y. Hartshorne Jr. an assistant and tutor in sociology starting September 1, 1936, before his wartime government work.",
        identity, reference, org_key="harvard", original="Harvard University", start_date="1936-09-01",
        date_precision="Appointment start; no inferred continuous tenure or last date", employer_name_status="named",
        city="Cambridge", state_or_region="Massachusetts", country="United States", quality=C)
    aff(46, pid, "hartshorne-coi", "Government research staff", "government_assignment",
        "The historical study dates COI entry to September 1, 1941, and reports later service for both OSS and OWI. NARA dates agency succession, not his individual transfer.",
        "Hartshorne joined the Office of the Coordinator of Information in September 1941, before OSS was established.",
        identity, reference, org_key="coi", original="Office of the Coordinator of Information", start_date="1941-09-01",
        date_precision="COI entry dated; individual OSS transfer day unknown", quality=C)
    result(46, pid, "E. Y. Hartshorne", "documented_prewar_employer_found", "high_confidence", identity,
           "The Harvard and COI roles are documented; the COI predecessor is not mislabeled OSS in 1941. Direct COI-to-OSS transfer and any intervening OWI assignment need a personnel-file check.",
           reference, "Compare Box 317 with the university appointment and leave records and COI/OSS/OWI assignment orders.",
           query="Indexed initials and full name in Harvard faculty archives and contemporary paper, CIA FOIA log, NARA agency history and scholarship.",
           name_variants=["Edward Y. Hartshorne Jr.", "Edward Yarnall Hartshorne Jr."])

    pid = "f34af86d-0418-5c24-818d-70622093ad16"
    identity = "The distinctive given name and all three middle initials, the index's British note, and two official UK notices support Reginald Frederick Lakin Harrison; the notices do not date an OSS assignment."
    reference = [index(4), ref("gazette46"), ref("gazette48"), ref("harrison-roster", support="supports")]
    aff(4, pid, "harrison-rasc", "Territorial Army officer, 1st Anti-Aircraft Division", "military_assignment",
        "A specialist biography dates his Royal Army Service Corps commission to January 1938, before OSS existed. The later official notices corroborate the identity and officer status, not the early appointment itself.",
        "A specialist history places Harrison with the Royal Army Service Corps, Territorial Army, from January 1938.",
        identity, reference, org_key="rasc", original="Royal Army Service Corps", start_date="1938-01-08",
        date_precision="Secondary account dates commission; no date of OSS association", country="United Kingdom",
        quality=D, confidence="medium", visibility="publish_qualified")
    for short, name in (("ship1", "J & C Harrison Ltd"), ("ship2", "Harrisons (London) Ltd")):
        aff(4, pid, "harrison-" + short, "Company work; title not established", "employment",
            "A single specialist account names two companies and dates his start to 1935. No later tenure, exclusivity, or last-civilian role is inferred.",
            f"A specialist history reports that Harrison joined {name} in 1935.",
            identity, reference, org_key=short, original=name, employer_name_status="named", start_date="1935",
            date_precision="Year only in secondary account", country="United Kingdom", quality=D, confidence="medium", visibility="publish_qualified")
    result(4, pid, "Reginald R.F.L. Harrison", "requires_archival_review", "high_confidence", identity,
           "The printed British note, official British officer records and dated specialist account support a qualified early service and shipping chronology. Neither Gazette citation places the Foreign Office employment immediately before OSS.",
           reference, "Request Box 316, the original Territorial Army commission notice, and the shipping firms' staff papers to confirm two employer leads and date any liaison.",
           query="Exact initials and expanded name in UK official gazettes, British military and business records and NARA index context.",
           personnel_category="foreign_or_allied_military_personnel", commissioned_officer=True, allied_or_foreign_personnel=True,
           name_variants=["Reginald Frederick Lakin Harrison"])

    # Extend the verified comparator to the other unstarted names it found.
    # None is counted as complete merely because it matched.
    frontier = [
        (152, 21, 245, "7ddc98d9-eea5-50a1-bc13-86679b1788bd", "80a06e1a-c761-5b3f-b4d0-6d75c400916c",
         "Ellen H. Fossom", "1943-04-29", "789", "175", None, None),
        (202, 15, 325, "9f9c5f46-dc6d-57a1-8a46-2fccc65eb8f5", "8c4c58b2-dd32-5bd2-a6a0-d3273ffe3c16",
         "Caroline Heller", "1943-05-22", "137", "171", "Stenography or typing", "unknown"),
        (228, 19, 369, "28f3642d-f61e-5e09-93d5-f8d7da568ede", "3e379ff3-9bdf-5dff-8467-1ed958fbf38a",
         "Alice L. James", "1943-03-13", "992", "304", "Student", "student"),
    ]
    for page, row, box, pid, candidate, name, date, code, codepage, role, relation in frontier:
        key = f"waac-{page}-{row}"
        reference = [index(row, page, box), ref("army", f"Auxiliary entry dated {date}", "supports"),
                     ref("tech", "Physical pp. 44–46; name, entry-date, and civilian-field layout"),
                     ref("codes", f"Physical p. {codepage}; group {code}", "supports"), ref("waac")]
        info = {}
        identity = WAAC
        timing = "The auxiliary entry is a dated observation. The exact OSS recruitment date and immediate preceding role are unverified."
        if name == "Caroline Heller":
            reference.append(ref("heller"))
            identity += " The OSS war report independently confirms the indexed corporal's name, WAC status and OSS assignment."
            timing = "The May 1943 auxiliary entry precedes her documented January–May 1945 OSS post in Paris. The earliest OSS assignment, final pre-OSS unit and dates of transition to WAC are not established."
            info = {"personnel_category": "enlisted_army_personnel", "commissioned_officer": False}
        aff(row, pid, key, "Auxiliary", "military_assignment", timing,
            f"The Army entry dated {date} records {name} in the Women's Army Auxiliary Corps.",
            identity, reference, org_key="waac", original="Women's Army Auxiliary Corps", start_date=date,
            temporal_basis="temporal_relation_uncertain", visibility="publish_qualified", date_precision="Dated entry only")
        if role:
            aff(row, pid, key + "-civilian", role, relation, pending_time,
                f"The {date} auxiliary entry records the civilian category: {role.lower()}.", identity, reference,
                temporal_basis="temporal_relation_uncertain", visibility="publish_qualified", kind="occupation",
                occupation=None if relation == "student" else role, start_date=date, end_date=date,
                date_precision="Single dated observation, not a period of enrollment or employment",
                paraphrase="The source does not name a school or employer.")
        notes = timing + (" The miscellaneous group does not establish a usable civilian occupation." if not role else
                          " The civilian code does not name an institution.")
        result(row, pid, name, "occupation_only_found" if role else "requires_archival_review", "high_confidence", identity,
               notes, reference, f"Consult Box {box} and contemporary auxiliary entry or assignment records for latest pre-OSS status and a named institution.",
               query="Full and alternate initial-name queries; official WAAC match, official and wartime source discovery; qualified chronology.",
               page=page, **info)
        decisions.append((candidate, "accepted", identity + " No immediate predecessor or named employer is inferred."))

    pid = "61b03400-efb9-5afa-ab74-15cc75b04b29"
    public = "A proposed auxiliary comparison has a compatible name but a protected field shared with another OSS filing."
    private = "The six-digit value also appears on a different filing on p. 354, so the auxiliary record is held for independent comparison. The WAC search and generic wartime directory hits do not resolve this identity."
    reference = [ref("index", "Printed p. 198/45, Box 320; compared with the different filing printed on p. 354/22"),
                 ref("army", "Auxiliary entry dated April 17, 1943; held for identity review"), ref("waac")]
    result(45, pid, "Mary A. Hawkins", "needs_identity_review", "probable", public, private, reference,
           "Compare Box 320 and the other original filing; seek an auxiliary enlistment card or OSS transfer order before attributing an earlier role.",
           query="Exact and no-initial variants, restored auxiliary prefix, and shared-field and wartime directory checks.", page=198)
    claim(45, pid, "held-198-45", public, private, "No earlier occupation or transfer is attributed.", reference,
          confidence="low", visibility="withheld_low_confidence", kind="identity")
    decisions.append(("a13377b4-fcdd-5cdc-abe5-4f36bc5cc23a", "probable", public))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 196 military and civilian chronology reviewer",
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
