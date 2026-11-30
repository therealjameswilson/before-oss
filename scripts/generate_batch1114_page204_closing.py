"""Close first reviews on printed p. 204 without promoting name-only leads."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1114-p204-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page204-closing_batch-1114_2026-11-29.json"
D = "D_correlative_or_secondary"
CLEMET = "16a21fe2-91b2-5d26-a12f-5b2783081e27"
HEPBURN = "57b6b1a3-d5f7-51e4-bf88-9eef29ba6746"
CLEMET_ID = ("The rare full name agrees with a 1945 Army entry after restoring one leading zero to the shorter "
             "protected field. No other indexed row shares that comparison. The 1935 results and the 1965 "
             "Camp Lejeune report independently use the same distinctive name. The Army date is not his initial military service date.")
CLEMET_TIME = ("The 1935 results transcription lists a private first class with the Inf. Team, without naming "
               "the service branch in that row. The 1965 Camp Lejeune report identifies him as a retired Marine "
               "master sergeant; it does not establish which branch he served in thirty years earlier. "
               "Neither establishes the exact military unit or transfer into OSS.")
HEPBURN_ID = ("The released OSS memoranda use Louise Hepburn in the body and Louisa in one subject heading. "
              "They concern the distinctive given name and surname in the same wartime OSS context, "
              "but do not give the middle initial printed in the index.")
HEPBURN_TIME = ("The August 11, 1943 memo concerns travel from London and liaison correspondence; another memo "
                "approves a registry and administrative transfer. They document wartime activity, not the "
                "employer or institution before her OSS appointment.")

# Printed row, profile ID, indexed name and query variants, identity, search, findings, source keys.
REVIEWS = """4|70bafb72-06f5-5214-979e-cc88057fe5cc|Harold A. Henrichs|probable|Exact initials, Henrichs variant and the 1942 Diller newspaper|The May 1942 Diller lead names a Private Harold Henrichs but supplies neither the A initial nor a positive protected field match. That posting and any civilian job remain unattributed.|army diller
5|487c7adf-6998-5434-85c9-b63cbd66125c|Ernest B. Henrichsen|unresolved|Exact and uninitialed names, Henricksen variant, Fort Bend wartime volume|The nearby Ernest and Henrichsen hits concern differently named people; no Army name comparison or short-field match supports a link. Do not assign the neighbor's service or trade.|army fortbend
6|01fdfeef-d504-5999-92b0-e0ece5a9df76|Richard E. Henrichsen|unresolved|Richard E and Richard Ernest, 1940s work and service|The same-name Richard Ernest found in an obituary was born in 1940 and cannot supply adult pre-OSS employment. No exact Army name candidate or reliable earlier occupation was identified.|army youngrichard
8|32014498-0ba8-5aa1-a1c1-492cf97145a7|Torsten M. Henriksen / Thorsten Henriksen|unresolved|Torsten and Thorsten; Navy, Army and maritime occupations|The Army comparison gives no exact match for the printed field or the name as indexed. Neither a branch, nationality nor sailing employer can be inferred from the name.|army
12|7ed3135b-0fa1-52bf-9f42-5c61d876fd34|Husted Holling Henry / Husted H. Henry|unresolved|Distinctive given names, inverted Holling Henry searches, historical directories|The near matches use Holling as a different person's surname or omit the distinguishing given names. No documentary bridge justifies inverting the printed columns or assigning an occupation.|army
13|39c8963a-83b1-5fee-9344-f64b8a1a2845|James M. Henry|ambiguous|Exact initial, military, government and occupational name searches|The Army comparison yields fifteen name-field entries across different dates. No additional protected field, rank or second corroborating detail justifies choosing an occupation or person.|army
14|b47037c7-3b83-5eb7-a747-ff21e9c921fb|Mae A. Henry / Mae Henry|unresolved|Exact initial variants, federal clerical and wartime civilian searches|No reviewed candidate establishes a match to the indexed middle initial and wartime filing. The printed name alone establishes neither WAC status nor federal employment.|army
17|e5ad6c6d-a112-528c-ac28-5b8fa5e7bad4|Wallace Edwar Henry / Wallace Edward Henry|ambiguous|Printed given-name text and possible Edward expansion; Allied records|The printed given-name field ends with Edwar. A wartime Australian memorial names Peter Wallace Edward Henry, an additional given name with no bridge to this filing. Do not silently expand or merge the name.|army peter
21|845369eb-3f9d-56b1-8058-0e1e7fcd36d3|Carl M. Hensley|ambiguous|Exact middle initial, wartime and civilian employment variants|The two Army name-field entries have different dates and civilian codes. A later obituary for a Carl Hensley reports manufacturing work, but neither the exact initial nor a wartime bridge ties it to this filing.|army carl
22|16a21fe2-91b2-5d26-a12f-5b2783081e27|Clemet Hensley / Clement Hensley|high_confidence|Exact and alternate forename; protected field, 1935 competition and service sources|A reviewed leading-zero comparison connects the rare name to a 1945 Army entry. A 1935 roster gives a qualified earlier military observation; the later Marine retirement notice does not establish his 1935 branch or the OSS transfer sequence.|army nti globe
23|3fc8716f-96cf-5f73-a8b5-666f7f2cf5ee|Jewell Kay Hensley / Jewel Kay Hensley / Jewell K. Hensley|unresolved|Full name, single-L and middle-initial variants; wartime occupation and published rosters|No candidate supplies the joint given names or a second match clue. A surname-only or Jewell Hensley record does not establish an occupation for this filing.|army
24|9059bb1c-b998-559a-ac5a-b294a859a6c0|Jonny Banks Hensley / Johnny Banks Hensley / John B. Hensley|unresolved|Printed and expanded given-name variants, military and occupational searches|The spelling and full second given name occur together only in the index among reviewed results. Neither a suggested alternate spelling nor unrelated Hensley and Banks references supply earlier employment.|army
27|57b6b1a3-d5f7-51e4-bf88-9eef29ba6746|Louise E. Hepburn / Louise Hepburn / Louisa Hepburn|high_confidence|Wartime Donovan correspondence, first-name spelling variants and federal work|Two released OSS notes give her wartime registry and transfer context. They do not identify her agency or job before OSS. The later Foreign Service Journal mention is not used as an identity or employment bridge.|hep
31|c83d1120-193b-5b09-bbb2-586b0519a2ff|M. Lou Herber / Mary Lou Herber|unresolved|Printed initial and possible expansion; wartime institutional and occupational records|No wartime bridge supports expanding the M or assigning a later same-name biography. No branch, title or employer appears in the indexed filing.|army
34|d0ddddd7-150a-5ce7-a286-8453097c9126|Henry U. Herbert|unresolved|Exact initial, military and civilian pathways|Neither the indexed field nor printed name parts give a match in the reviewed Army comparisons. Differently initialed Henry Herbert military and cemetery records do not justify an assignment.|army
37|0fd1e089-907e-5192-a724-fe4e3a1b7708|Lillian G. Herbert / Lillian G. Porter Herbert|probable|Initial variants, Lillian Porter Herbert lead, wartime institutional employment|A same-name Connecticut memorial gives the longer form, but no wartime or occupational information tying it to the OSS filing. The name lead is kept out of the published career.|army lillian
39|778c49cc-eb61-56dc-bfda-14cbae40b5fd|Rudolph E. Herbert / Rudolf Herbert|unresolved|Rudolph and Rudolf spellings, Army and civilian wartime work|Neither the printed field nor name-field comparison gives an Army match. Results that reverse Rudolph and Herbert or refer to different initials do not establish a preceding employer or nationality.|army
40|68b7850a-b1e5-5a9f-a2d7-5ec338d3b4cb|William S. Herbig|unresolved|Exact initial, commissioned lieutenant, wartime rosters and employment|The short field has no corroborated Army entry, and the enlisted bulk file is not an officer roster. Wartime records for other Herbig given names and ranks are not attributed to the indexed lieutenant.|army
41|9e0b45d0-8df6-57ff-b90e-8cd80497d96b|Bernard Herbst|ambiguous|Exact uninitialed name, wartime Army and civilian occupations|Four Army name-field entries with different dates and civilian codes lack a shared protected clue in the index. No single earlier occupation is supported for this filing.|army
42|de3798e6-ee78-5f07-8293-2978850c1e90|Catherine Patri Herbst / Catherine Patricia Herbst / Catherine P. Herbst|unresolved|Printed first-field text, Catherine and Catharine variants, possible Patricia and civilian work|The printed name field ends with Patri. No candidate with an expanded name provides a second corroborating clue. The expansion is a search aid, not a correction or job attribution.|army
45|cd380aa5-b625-5c27-849b-078528c3ac0b|Kenneth J.A. Herbst / Kenneth J. Herbst|ambiguous|Both printed initials and simplified variants; Army records, officer and occupational searches|Two Army entries share the given name, surname and first initial only; neither verifies both printed initials or a second match clue. Do not assign either civilian code or equate a later general of similar name.|army"""


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 328–329",
             locator="Printed p. 204, Boxes 328–329; review of printed spellings and rank columns",
             rights_notes="No full protected field is republished. Printed name endings Edwar and Patri are retained."),
        dict(army, key=P+"army", access_date=DATE,
             locator="ASNEF.FIN.DAT; page 204 name sweep and abbreviated-field diagnostic, not proof of service absence"),
    ]
    specs = (
        ("diller", "https://newspaperarchive.com/the-diller-record-may-21-1942-p-1/",
         "The Diller Record, May 21, 1942", "The Diller Record; NewspaperArchive", "1942-05-21",
         "Page 1, Harold Henrichs notice; unbridged lead", C),
        ("fortbend", "https://worldwartwoveterans.org/wp-content/uploads/2020/09/Fort-Bend-County-Texas-pdf-book-wm.pdf",
         "Fort Bend County, Texas, World War II veterans", "County veterans volume; digital copy via World War Two Veterans", None,
         "H surname section, separately listed Henrichsen and Hamby entries", C),
        ("youngrichard", "https://www.legacy.com/us/obituaries/saltlaketribune/name/richard-henrichsen-obituary?id=19878136",
         "Richard Ernest Henrichsen obituary", "The Salt Lake Tribune; Legacy", "2017",
         "Biographical opening, birth in 1940 identifies a younger namesake", C),
        ("peter", "https://vwma.org.au/explore/people/1238521",
         "Peter Wallace Edward Henry memorial entry", "Virtual War Memorial Australia", None,
         "Filed full name and wartime service entry; unbridged candidate", B),
        ("carl", "https://www.legacy.com/us/obituaries/indystar/name/carl-hensley-obituary?id=21638648",
         "Carl Hensley obituary", "The Indianapolis Star; Legacy", "2012",
         "Name and career paragraphs; identity not linked to the index", C),
        ("nti", "https://acrossthecourse.com/highpower_web/nationals/N-NTI1935.html",
         "National Trophy Individual Match, 1935 results", "Across the Course, historical results transcription", "1935",
         "Camp Perry, row 91, Hensley, Clemet, Pfc., Inf. Team; branch not spelled out in that row", D),
        ("globe", "https://media-cdn.dvidshub.net/pubs/pdf_61221.pdf",
         "Camp Lejeune Globe, October 28, 1965", "Camp Lejeune; Defense Visual Information Distribution Service",
         "1965-10-28", "Printed p. 9, report identifying retired Marine Master Sergeant Clemet Hensley", A),
        ("hep", "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100200004-8.pdf",
         "OSS memoranda concerning Louise Hepburn", "Office of Strategic Services; CIA Reading Room", None,
         "CIA-RDP13X00001R000100200004-8, registry transfer note and Edward Hutton memo of August 11, 1943", A),
        ("lillian", "https://peoplelegacy.com/lillian_g_porter_herbert-0k2v2y",
         "Lillian G. Porter Herbert memorial lead", "PeopleLegacy", None,
         "Name and memorial identity only; not employment or OSS evidence", D),
    )
    sources.extend(dict(source(P+k, url, title, None, repo, date, locator, tier), access_date=DATE)
                   for k, url, title, repo, date, locator, tier in specs)
    people, attempts, claims, affiliations = [], [], [], []

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P+k, locator_override=locator, support_type=support)

    for line in REVIEWS.splitlines():
        row, pid, name, identity, query, note, keys = line.split("|")
        row = int(row)
        box = 328 if row < 25 else 329
        r = [ref("index", f"Printed p. 204/{row}, Box {box}"), *(ref(k) for k in keys.split())]
        action = f"Examine Box {box} for the employment application and dated chronology; keep the printed spelling."
        action += {
            4: " Compare the Diller service notice only after corroborating the individual Army or other-service file.",
            8: " Check Navy, Allied or maritime records only once a branch or nationality is established.",
            12: " Read the application before inverting any given and family name.",
            13: " Require two corroborating details beyond name before selecting a candidate.",
            17: " Compare the original jacket before expanding Edwar or assigning the Australian lead.",
            22: " Obtain the original 1935 roster and Marine and Army service dates and compare the actual OSS jacket.",
            27: " Trace the earliest appointment or prior assignment rather than interpreting the 1943 transfer as entry into OSS.",
            31: " Resolve the M initial using a signed or contemporaneous record.",
            40: " Check an officer register or the original military jacket.",
            42: " Compare the original jacket before expanding Patri.",
            45: " Require both middle initials or a protected-field bridge.",
        }.get(row, "")
        state = "needs_identity_review" if identity in ("probable", "ambiguous") else "requires_archival_review"
        if row == 22:
            state = "needs_temporal_review"
        identity_note = {22: CLEMET_ID, 27: HEPBURN_ID}.get(row, note)
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note,
                           research_status=state, manual_review_required=True, next_action=action,
                           archival_review_priority="high" if row in (4, 8, 13, 17, 22, 27, 34, 39, 40, 42, 45) else "medium"))
        reviewed_lead = row not in (8, 12, 14, 23, 24, 27, 31, 34, 39)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 204/{row}: "{name}"; NARA and CIA discovery; {query}.',
                             query_variant_type="page204_closing_targeted_sources", attempt_number=1,
                             started_at=DATE+"T20:05:00-05:00", completed_at=DATE+"T20:10:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(r),
                             candidate_sources_rejected=int(reviewed_lead and row != 22),
                             rejection_reasons=note if reviewed_lead and row != 22 else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))

        def claim(kind, statement, paraphrase, evidence, *, confidence, pub, tier, timing, link=None, suffix=""):
            claims.append(dict(key=P+f"claim-{row}"+suffix, person_id=pid, affiliation_key=link, claim_type=kind,
                               claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=identity_note,
                               temporal_assessment=timing, source_quality=tier, claim_confidence=confidence,
                               publication_status=pub, match_notes=identity_note, sources=evidence))

        if row == 22:
            claim("identity", "A reviewed protected comparison connects Clemet Hensley to a 1945 Army entry.",
                  CLEMET_ID, [r[0], ref("army", "September 22, 1945. Reviewed leading-zero comparison; unique in index", "supports"),
                              ref("nti"), ref("globe")], confidence="high", pub="published", tier=A,
                  timing="The Army observation is not by itself an appointment before OSS.")
            key = P+"clemet-infantry"
            affiliations.append(dict(key=key, person_id=pid, relationship_type="military_assignment",
                                     organization_name_as_found="Inf. Team", role_title="Private first class, infantry team (reported)",
                                     date_precision="Listed in the 1935 match, not a service or posting interval",
                                     pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                     source_quality=D, claim_confidence="medium", publication_status="publish_qualified",
                                     research_notes=CLEMET_TIME))
            claim("other_pre_oss_affiliation", "The 1935 results record Clemet Hensley as a private first class on an infantry team.",
                  CLEMET_TIME, [r[0], ref("nti", support="supports"), ref("globe"), ref("army")], confidence="medium",
                  pub="publish_qualified", tier=D, timing=CLEMET_TIME, link=key, suffix="-earlier")
        elif row == 27:
            claim("identity", "Released wartime OSS memoranda refer to Louise Hepburn.",
                  HEPBURN_TIME, [r[0], ref("hep", support="supports")], confidence="high", pub="published", tier=A,
                  timing=HEPBURN_TIME)
        elif identity in ("ambiguous", "probable"):
            claim("identity", "The identity and any earlier role require corroboration.",
                  note, r, confidence="low", pub="withheld_low_confidence", tier=B,
                  timing="No earlier job or military assignment is attributed to an unlinked candidate.")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 204 closing reviewer",
                sources=sources, organizations=[], affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
