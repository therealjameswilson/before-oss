"""Complete first-pass dispositions on printed index page 198."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1108-p198-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page198-closing_batch-1108_2026-11-29.json"
ADELAIDE = "37730428-3089-5ca3-b4c6-3d65cac7ddf9"

# These are first-pass dispositions, not declarations that the online protocol
# has been exhausted. Each records the distinction that needs archival review.
HELD = """2|010581b7-eac5-5404-9803-23b5c535c954|Forest A. Hatfield|1939–45 Army, Forest / Forrest variants, Hawaii Guard and cemetery leads|The Hawaii Department of Defense reproduces records for a postwar lieutenant colonel with the exact name. The index provides no grade or matching identifier. The Guard entries reviewed concern later service and do not prove this filing or a pre-OSS assignment.|guard
3|a9513248-44de-5a57-8a13-210779f3835b|Frank William Hatfield|Frank William / Frank W. variants, pre-1945 occupation, Army and archival discovery|Partial-name matches in military and local records do not establish the same Frank William Hatfield or a dated occupation. Seek the full name and a branch or geographic clue in the file.|
4|239b3a80-8fa5-5968-bce4-7a5212315a3b|Jeremy K. Hatfield|Jeremy K. and Jeremy Hatfield, wartime service and occupation|No attributable wartime name in the reviewed results. Hatfield-only military and school hits did not match the given name and initial.|
5|02db381a-8311-5d34-8a03-4e84de1e35e9|Joseph Hathaway|Joseph Hathaway, Office of Strategic Services, wartime units and institutional papers|The UCSB Hathaway papers are for Charles Montgomery Hathaway. The indexed line gives no middle letter, rank, or protected field to distinguish Joseph Hathaway namesakes.|
7|fadc8dc1-b755-5e5a-8073-82d46d13f507|Edwin E. Hatrick Jr.|Edwin E. Hatrick Jr. and Edwin Hatrick Jr., motion picture and military sources|The contemporary film account concerns Edwin F. Hatrick during World War I; neither the middle initial nor the suffix identifies the indexed person. Request Box 317 as printed, not Box 319 inferred from neighbors.|
10|8742c76b-3de0-5324-aa87-f762cb3ce253|Katherine D. Hatter|Katherine D. and Catherine/Katherine Hatter; directories, school and wartime context|The 1940 Oranges directory lead is Katherine M.; the State Normal list gives no comparable middle initial or wartime bridge. Do not link either to the indexed Katherine D.|
11|90b91e14-0824-5bd1-814b-375bb6f5e404|Blanche M. R. Hatton|Blanche M.R., Blanche M. R., Blanche Hatton; wartime and archival discovery|Grouped forenames in register indexes are not an exact person record. No match establishes this combination of initials or a wartime occupation.|
12|8d54af75-cdf1-5fd6-a6cb-03070e62cc71|Frank Hideo Hatton|Frank Hideo Hatton, Hideo Hatton, NARA and Densho wartime discovery|Densho newspaper discovery does not establish the complete name or identify the index filing. No relationship to another Frank Hatton, a military unit, or a civilian employer is supported.|
13|8c2834b4-d343-5b3e-874c-e47e4c284568|Howard R. Hatton|Howard R. Hatton and Howard Hatton, wartime search and Maryland State Archives|Maryland's 1946 equity index prints the exact name, but gives no pre-OSS role and cannot tie the party to this personnel file. The artist Howard Hatton is not established as the same person.|equity
15|3eccaf15-fccc-5b0e-93a1-09c8cbc3b264|Barbara Franc Hauer|Barbara Franc, Barbara Frank, Barbara Hauer, wartime and newspaper search|Modern namesakes and partial matches in musical sources do not match the indexed compound name. Retain Franc as printed, not a corrected middle name.|
16|89e33aea-eea4-5439-93b3-505c71985411|Hugo Hauff|Hugo Hauff and Hugo Hauf; exact-name copyright, dated theater work and German-language archival discovery|The February 1940 copyright catalog credits H. Hauff for the text of Mary Brown and names Hugo Hauff and Jimmy Berg in the entry. It does not link that writer to OSS or identify a payroll employer. Retain as a lead.|copyright
19|2794839e-7dd4-5f71-9a75-7594b98c6a47|Joseph Arthur Haugland|Joseph Arthur and Joseph A. Haugland, WWII Army and aircrew rosters|Military roster and cemetery candidates do not identify the index filing or an earlier workplace. The adjacent Knut Haugland is a different given name and must remain separate.|
24|9d91db67-6b60-5d8e-8474-c12d9fa913d5|Bruno Haus|Bruno Haus, Haas and Hauss; multilingual wartime, exile and Catalog discovery|Searches returned surname and unrelated given-name hits. The adjacent George Hauss filing and variants do not identify Bruno. Preserve the printed spelling.|
26|5db0a0df-5a07-5a0c-8264-bd3d80923065|Helen May Haven|Helen May and Helen M. Haven; wartime context, city directories and archival discovery|Period directories with truncated or different Haven names do not identify this filing. Do not infer an employer or expand the name to Havens.|
27|b73d1b6b-d7f8-5a22-a3aa-3072459b4c6c|Alfred L. Havens|Alfred L. Havens, Alfred Havens, 1940s and OSS context|Context-only intelligence histories and partial-name directory results provide no item-level identity or date-matched work for this filing.|
30|067665df-d1c8-5d09-a822-1da6a54477be|Pierre Haveton|Pierre Haveton or Havéton, French lieutenant-colonel, Résistance, FranceArchives/SHD/Gallica discovery|No matching French officer record was located in the reviewed results. The index prints French and Lt. Col.; do not infer a branch, unit, nationality history, or any earlier assignment.|
31|f82cff8e-57d9-5e5e-bd85-dc92a70851cc|James Daniel Haveyon|James Daniel Haveyon and James Haveyon, wartime press and military search|Loose-name newspaper matches did not contain a checkable wartime person. Keep Haveyon exactly as indexed; do not assign a similar surname or broaden affiliation.|
36|db09a810-fbe0-5c7c-b061-20e5acf6955a|Ray L. Hawk|Ray L. Hawk and Ray Hawk, wartime draft and unit leads|Regional draft and air service leads do not identify this specific Ray L. Hawk. The file must supply a second identifier before assigning service or work.|
37|08d7ebda-7f55-5d34-91fc-62edea890d6a|Harriet M. Hawkes|Harriet M. Hawkes, Harriet Hawkes and Hawk/Hawkins variants; local newspaper and OSS context|An Elmira obituary index and other partial-name leads do not supply a complete match. Do not merge this name with the separate Harriet Hawkins entry.|
39|82afa8da-c05e-597f-9858-185ae9224166|Earle L. Hawkins|Earle L. and Earl L. Hawkins; occupation and period search|Modern employer references and a later same-initial Earl lead cannot be assigned to this Earle. The file needs an independent date, place, or military clue.|
41|c9ee5c2d-ba7a-5c60-ba71-71d3d191d4ec|Edward J. Hawkins|Edward J. Hawkins and Capt. Hawkins; wartime official, Signal Corps and namesake search|The Adelaide Hawkins official account mentions Army Signal Corps study in her household but does not identify her husband as this captain. The index does not provide a branch or protected field. No affiliation is transferred.|panel
42|ccb59948-7e11-59b0-8351-a9ad58696d62|Harriet Hawkins|Harriet Hawkins and wartime government/OSS context|The reviewed general OSS sources do not contain a dated career for this exact filing. Do not borrow findings from indexed Harriet M. Hawkes, Adelaide Hawkins or other Hawkins personnel.|
43|311a6e3b-63ec-522e-aadf-452f8508858d|Harry C. Hawkins Jr.|Harry C. / Harry Camp Hawkins Jr., wartime official and diplomatic sources|State Department volumes list Harry C. Hawkins without Jr. The index explicitly prints Jr.; no second identifier establishes that the diplomat is this filing. His State Department job is not assigned.|frus
44|50115db4-5a7a-5c1f-9f4d-c552641721a5|Marion L. Hawkins|Marion L. and Marion Hawkins, wartime sources and work|Period surname-only and unrelated modern candidates do not corroborate the indexed middle initial or early role. Retain possible namesakes for file-based disambiguation.|"""

IDENTITY = ("The uncommon exact indexed name is the same person identified by CIA's official career history and "
            "personnel-document bibliography as having entered COI and served in OSS communications.")
COI = ("Hawkins entered the Coordinator of Information on December 3, 1941 as a GS-3 code clerk. "
       "CIA identifies COI as the immediate predecessor to her OSS service. Its March 1942 item "
       "describes conditional approval for junior cryptanalyst, not a confirmed start date for that title.")
COURSE = ("Her account identifies a series of Army Signal Corps extension courses in 1941 before the COI offer. "
          "It documents coursework, not Army employment or military enlistment.")
HOUSEHOLD = ("Hawkins recalled that she did unpaid household work before her first job with COI. "
             "The source does not give a start date or identify a civilian employer before COI.")


def build():
    sources = [
        source(P + "index", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
               "OSS Personnel Files from Excel", "National Archives and Records Administration",
               "National Archives and Records Administration", "2010-12-23", "Printed p. 198; boxes 317 and 319–320", A),
        source(P + "panel", "https://www.govinfo.gov/content/pkg/GOVPUB-PREX3-PURL-gpo182541/pdf/GOVPUB-PREX3-PURL-gpo182541.pdf",
               "The Petticoat Panel: A 1953 Study of the Role of Women in the CIA Career Service",
               "Central Intelligence Agency, Center for the Study of Intelligence",
               "U.S. Government Publishing Office, GovInfo", "2003-03", "Printed pp. 28–29, Adelaide Hawkins profile and 2002 interview citation", A),
        source(P + "history", "https://www.cia.gov/static/from-Typist-to-Trailblazer-The-Evolving-View-of-Women-in-the-CIAs-Workforce.pdf",
               "From Typist to Trailblazer: The Evolving View of Women in the CIA's Workforce",
               "Central Intelligence Agency", "Central Intelligence Agency", "2013-10-30", "Wartime OSS section, Adelaide Hawkins", A),
        source(P + "memo", "https://www.cia.gov/readingroom/docs/2013-10-18.pdf",
               "Typist to Trailblazer: Annotated Bibliography", "Central Intelligence Agency",
               "CIA Freedom of Information Act Electronic Reading Room", None,
               "March 6, 1942 memorandum entry, conditional junior cryptanalyst approval", A),
        source(P + "guard", "https://dod.hawaii.gov/blog/1960s-photographs/",
               "1960s HING Photographs", "State of Hawaiʻi Department of Defense",
               "State of Hawaiʻi Department of Defense", None, "1960s, Forest A. Hatfield entries; later service only", A),
        source(P + "equity", "https://msa.maryland.gov/megafile/msa/transer/t5100/t5190/000000/000024/pdf/mdsa_t5190_24.pdf",
               "Equity and Tax Sales Index", "Maryland court clerk", "Maryland State Archives",
               None, "November 29, 1946 Howard R. Hatton entry, no earlier work documented", A),
        source(P + "copyright", "https://upload.wikimedia.org/wikipedia/commons/a/ae/Catalog_of_Copyright_Entries_1940_Dramatic_Compositions_New_Series_Vol_13_Pt_1_%28IA_catalogofcopyrig131libr%29.pdf",
               "Catalog of Copyright Entries 1940, Dramatic Compositions, Vol. 13, Part 1",
               "United States Copyright Office", "Library of Congress, digitized government publication",
               "1940", "Printed p. 27, entry 869, Mary Brown, D 39782", A),
        source(P + "frus", "https://history.state.gov/historicaldocuments/frus1946v01/index",
               "Foreign Relations of the United States, 1946, Volume I, index", "U.S. Department of State",
               "Office of the Historian", None, "Harry C. Hawkins entry, no Jr. suffix or OSS file identification", A),
    ]
    for item in sources:
        item["access_date"] = DATE
    sources[0]["archival_identifier"] = "RG 226, Entry A1-224, Boxes 317, 319–320"
    sources[1]["archival_identifier"] = "GOVPUB-PREX3-PURL-gpo182541"
    sources[1]["rights_notes"] = "Only career chronology and job title summarized. Family, private, and unrelated details omitted."
    organizations = [
        dict(key=P + "coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338",
             canonical_name="Coordinator of Information", historical_name="Office of the Coordinator of Information",
             aliases=["COI", "Office of the Coordinator of Information"], organization_type="federal government office",
             sector="federal_government", country="United States",
             normalization_notes="Wartime office preceding OSS, not a private employer or a modern successor."),
        dict(key=P + "signal", organization_id="37fe0e48-9745-5a0a-8e04-6be9bc7c5c91",
             canonical_name="United States Army Signal Corps", historical_name="United States Army Signal Corps",
             aliases=["U.S. Army Signal Corps", "Army Signal Corps"], organization_type="military branch",
             sector="military", country="United States",
             normalization_notes="Coursework and military service are recorded separately; neither is presumed from an organization name."),
    ]
    person_updates, attempts, claims, affiliations = [], [], [], []

    def item_ref(key, locator=None, support="context_only"):
        return dict(source_key=P + key, locator_override=locator, support_type=support)

    def attempt(row, pid, name, topic, note, next_action, reviewed, rejected=0):
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            query_text=f'Printed p. 198/{row}: "{name}"; {topic}.', query_variant_type="page198_index_archival_and_period_discovery",
            attempt_number=1, started_at=DATE + "T17:00:00-05:00", completed_at=DATE + "T17:04:00-05:00",
            outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=rejected,
            rejection_reasons=note if rejected else None, research_notes=note, next_action=next_action, research_agent_version=VERSION))

    for line in HELD.splitlines():
        row, pid, name, topic, note, source_key = line.split("|")
        row = int(row)
        box = 317 if row == 7 else 319 if row <= 20 else 320
        task = (f"Inspect the indexed personnel file in Box {box}, then match an independent period source "
                "using the file's dated organization or service and at least one additional identifier.")
        lead = row in (2, 13, 16, 41, 43)
        person_updates.append(dict(person_id=pid, identity_status="ambiguous" if lead else "unresolved",
            identity_evidence=("A related item or plausible namesake was found, but does not link the wartime filing."
                               if lead else "The index is preserved; the reviewed material does not securely identify earlier work."),
            research_status="needs_identity_review" if lead else "requires_archival_review",
            manual_review_required=True, archival_review_priority="high" if lead or row in (7, 12, 30) else "medium",
            next_action=task))
        attempt(row, pid, name, topic, note.strip(), task, 1 + bool(source_key), rejected=int(lead))
        if source_key:
            claims.append(dict(key=P + f"hold-{row}", person_id=pid, claim_type="identity",
                 claim_text="Unverified candidate for further identity research", evidence_paraphrase=note.strip(),
                 identity_match_assessment="The item does not sufficiently corroborate the indexed identity.",
                 temporal_assessment="No securely attributed earlier work or immediate transition is established.",
                 source_quality=A, claim_confidence="low", publication_status="withheld_low_confidence",
                 match_notes=note.strip(), sources=[item_ref("index", f"Printed p. 198/{row}, Box {box}"), item_ref(source_key)]))

    task = "Compare the Box 320 file if a more precise OSS reassignment or later effective date for the cryptanalyst title is needed."
    person_updates.append(dict(person_id=ADELAIDE, identity_status="confirmed", identity_evidence=IDENTITY,
        name_variants=["Adelaide M. Hawkins", "Margaret Adelaide Hawkins", "Adelaide Mullheran"],
        personnel_category="civilian_professional_or_administrative_grade", commissioned_officer=False,
        research_status="needs_temporal_review", next_action=task, manual_review_required=True, archival_review_priority="high"))
    attempt(38, ADELAIDE, "Adelaide Hawkins", "official OSS history, wartime approval, personnel-based profile and recalled entry chronology",
            COI + " " + COURSE + " " + HOUSEHOLD, task, 4)
    for key, organization, relationship, role, start, end, precision, kind, basis, note, summary in (
        ("coi-job", "coi", "government_assignment", "Code clerk, GS-3", "1941-12-03", None,
         "Exact entry-on-duty date; separate transfer day not documented", "immediate_pre_oss_affiliation", "explicit_immediate",
         COI, "Adelaide Hawkins worked as a code clerk with the Coordinator of Information before OSS."),
        ("signal-course", "signal", "student", "Army Signal Corps extension-course participant", "1941", "1941",
         "Year of documented coursework; attendance dates not supplied", "other_pre_oss_affiliation", "documented_prewar",
         COURSE, "In 1941, Hawkins took Army Signal Corps extension courses before taking the COI job."),
        ("household", None, "unknown", "Unpaid household work", None, None,
         "Recalls doing this before starting her COI job; interval unspecified", "occupation", "documented_prewar",
         HOUSEHOLD, "Hawkins recalled unpaid household work before starting her first agency job."),
    ):
        org_name = {"coi": "COI", "signal": "US Army Signal Corps"}.get(organization)
        affiliations.append(dict(key=P + key, person_id=ADELAIDE, organization_key=P + organization if organization else None,
            organization_name_as_found=org_name, relationship_type=relationship, role_title=role, occupation=role,
            start_date=start, end_date=end, date_precision=precision, country="United States" if organization else None,
            immediate_pre_oss=key == "coi-job", pre_oss_temporal_basis=basis, identity_confidence="confirmed",
            source_quality=A, claim_confidence="confirmed", publication_status="published", research_notes=note))
        locations = [item_ref("index", "Printed p. 198/38, Box 320"),
                     item_ref("panel", "Printed p. 28, Adelaide Hawkins biographical profile", "supports")]
        if key == "coi-job":
            locations += [item_ref("history", "Wartime OSS section, COI and OSS service", "supports"), item_ref("memo")]
        claims.append(dict(key=P + f"claim-{key}", person_id=ADELAIDE, affiliation_key=P + key,
            claim_type=kind, claim_text=summary, evidence_paraphrase=note, identity_match_assessment=IDENTITY,
            temporal_assessment=note, source_quality=A, claim_confidence="confirmed", publication_status="published",
            match_notes=IDENTITY, sources=locations))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 198 institutional and archival reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=person_updates, research_attempts=attempts)


if __name__ == "__main__":
    package = build()
    EvidenceBundle.model_validate(package)
    OUTPUT.write_text(json.dumps(package, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
