"""Replay the remaining 28 individually reviewed page-224 cases."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1134-p224-closing-"
OUTPUT = ROOT / "research/evidence-page224-closing_batch-1134_2026-11-30.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
M, U, Q, H = "ambiguous", "unresolved", "probable", "high_confidence"
INGEGNI = "dc0bf69a-3848-58c4-a012-993c6bfd1686"
INGEGNI_ID = (
    "The National Archives cites a wartime report by S/Sgt. Albert A. Ingegni, matching the distinctive name and index grade. "
    "The Berkshire Eagle corroborates the junior suffix, full middle name Anthony, Army service and OSS."
)

# Printed row, box, stable ID, identity status, research status, queries,
# review outcome, specific follow-up question, and any reviewed source keys.
ROWS = (
    (1,362,"d17f4f3a-389b-5cd5-b4a3-aa87ab4aa347",M,I,"Dorothy Z. Imber and Dorothy Imber; wartime occupation and civil listings",
     "Directory and biographical discoveries without the Z. initial and a dated wartime identifier do not attach work to this filing.",
     "Find a signed expansion of the middle initial and a period office, employer, or location.",()),
    (3,362,"ba231bb6-8907-545d-befb-d7b9550c0e9d",M,I,"Technician fifth grade Walter M. Imbrock; Army field and wartime employer",
     "The protected field does not match the surviving Army bulk file. No period civilian workplace or unit was independently tied to this exact grade and middle initial.",
     "Compare the original service field and grade with an Army record before attaching a namesake's work.",("army",)),
    (6,362,"c732d04d-985f-57e3-9220-1f220baf7d76",M,I,"Frank E. Immel, Frank Immel; 1940 work and wartime Army context",
     "Earlier city-directory and veterans discovery do not jointly establish the E. initial and this OSS listing. No trade is inferred from the surname.",
     "Find a dated signed identity and period location before using a directory or service listing.",()),
    (7,362,"2042be06-86fb-57e0-b604-da5c63d7bd29",M,I,"Joseph H. Immel with the shorter printed field; check same-box homonym",
     "The adjacent line repeats the name but omits the protected field. Its absence is not confirmation or conflict; the six-digit field was not converted to an enlisted Army serial.",
     "Compare the folder covers and identify the meaning of the shorter field before resolving the duplicate group.",()),
    (8,362,"0ba1bef2-c507-58fe-bef8-fc8e29ef603c",M,I,"Joseph H. Immel without a service field; prewar role and adjacent duplicate",
     "No corroborating field permits assigning the other Joseph H. row or a namesake's job. Preserve both positions in the PDF.",
     "Obtain a cross-reference, full middle name, or other independent non-name clue from the dossier.",()),
    (9,362,"5944cfb6-5f68-5841-a6b6-d312956e0fb4",U,R,"Ellyne C. Immer and Ellyne Immer; prewar employer and archival records",
     "Regional Immer surname results do not establish the full indexed forename, initial and a dated earlier role.",
     "Find the signed name in Box 362 and a dated wartime work or personnel record before extending the search.",()),
    (12,363,"1ea0f3e8-fcc0-54f2-a45c-5a7bc6f02360",U,R,"Joan F. Ims and Joan Ims; WWII occupation and official index context",
     "Same-name and OCR keyword results do not establish a period job or an independently matched wartime identity.",
     "Recover a signed full name and duty location; compare only contemporary employer evidence.",()),
    (13,363,"7dcbe297-f741-546c-a69b-fc2598c4ec53",Q,T,"Noboru Inamoto; USC account, Japan and Minnesota training, OSS chronology",
     "USC documents an exact-name person who studied in Japan and worked on an Army language program at the University of Minnesota during WWII. "
     "No reviewed record independently connects those roles to this OSS listing or dates the indexed man's OSS entry.",
     "Confirm the index identity and timeline with an intake record, then check the training assignment and whether the university was his employer.",("inamoto",)),
    (14,363,"b123bded-ba6a-534d-adbc-cdfa61f4fc60",U,R,"Major C. B. Ince, C B Ince; British wartime officer lists and archival context",
     "The clipped British annotation and initials do not justify expanding the name or assigning a branch or predecessor unit. The reviewed documents did not match the three printed elements together.",
     "Check British Army List or attached-service references using a full signed name and wartime commission.",()),
    (15,363,"fb500649-7e13-5911-9e9a-a8f5324df2c7",U,R,"Bhon Indradat and transliteration variants; WWII Thai personnel and archival sources",
     "The spelling is confirmed on the original page. The surname and transliteration searches did not independently tie a period government or private role to the row; no nationality or alternative spelling is assigned.",
     "Obtain the original signed name or a documented Thai spelling and the intake organization's name.",()),
    (19,363,"52e00cf0-2ff7-5c15-a2da-2dde421e85e4",M,I,"Marjorie C. Ingalls and Marjorie Ingalls; wartime work and directories",
     "The common surname, one middle initial and blank grade cannot identify a particular Marjorie Ingalls in a commercial directory or biographical lead.",
     "Obtain a wartime city, department or signed earlier surname before attributing employment.",()),
    (20,363,INGEGNI,H,T,"S/Sgt. Albert A. Ingegni Jr. and Albert Anthony Ingegni Jr.; exact grade, dated study and industrial-employer chronology",
     INGEGNI_ID+" The obituary dates his Lee High School graduation to 1939. It does not date the accounting program or the start of Monument Mills employment; the Mead cost-accounting role was later.",
     "Obtain dated attendance or mill payroll documentation, the original induction, and the immediate predecessor assignment before OSS.",("army","ingegni-nara","ingegni-obit")),
    (21,363,"909e529a-5285-5176-87a2-71c77522a88c",U,R,"Sergei Inger and Sergei/Sergey variant; wartime employment and official records",
     "No reliable period document reviewed assigns a signed alternate form, a language assignment or an earlier workplace. Form and nationality are not inferred.",
     "Recover full signed name, dates and any documented alternate spelling from the original archive.",()),
    (22,363,"a5153ec7-48c1-5aad-942b-5079b7c6407f",M,I,"George F. Ingersol and Ingersoll; wartime role and prewar work",
     "The PDF prints the one-L surname. Search-candidate careers for different initials or the two-L form do not establish an alias or a predecessor.",
     "Confirm the signed spelling and middle name or military unit in the original dossier.",()),
    (23,363,"99208d4d-1fcd-5476-bcc4-4f2450505cc8",M,I,"Allan C. Ingle, Alan C. Ingle; protected Army comparison and wartime occupation",
     "No exact field match in the surviving Army file. The alternate given-name spelling is a discovery query only, and no corroborated workplace was found.",
     "Check the protected field and a signed full name or dated duty station.",("army",)),
    (24,363,"3a27a1f3-8887-5792-8224-f27dcb13cad5",U,R,"Clayton Nason Ingle and Clayton N. Ingle; period occupation",
     "Results for other Ingle or Nason families do not establish a contemporaneous record for the exact three-name filing.",
     "Locate signed wartime paperwork and a city or service branch before attaching employment.",()),
    (25,363,"b132a833-a13d-56c3-a561-7182d0939575",U,R,"Jesse Forrest Ingle and Jesse F. Ingle; early jobs and wartime Army",
     "A same or similar first and last name does not establish the full Forrest middle name, an age, or a period employer.",
     "Find a wartime locale and signed name or rank before interpreting census and newspaper leads.",()),
    (29,363,"dd7d551d-beac-54ba-8de2-4a16e2fdd1c0",M,I,"Anthony Ingrassia; comparison-only padding, wartime records and employer",
     "The padded seven-digit comparison has no match in the surviving Army file. More than one same-name wartime discovery lacks corroborating field or grade.",
     "Identify the type of the shorter field and locate the signed name or duty location.",("army",)),
    (31,363,"ebb6d607-8cc9-5d87-85a1-eadbfc9c3ad6",M,I,"George E. Inlow and George Inlow; padded Army comparison and 1940 work",
     "The padded field produced no surviving match. Search returns do not identify the E. initial, year and a corroborated workplace together.",
     "Find a signed middle name and verified pre-OSS appointment or location.",("army",)),
    (32,363,"05bba243-a7d3-5b00-b433-3ad4ca2d6d00",U,R,"Audrey Ada P. Inman and Audrey Ada Inman; wartime staff context and work",
     "Other Audrey Inman results do not corroborate Ada and P. in a wartime setting or supply a dated period job. No surname history is assumed.",
     "Recover the full signed names and a location or organization from the original dossier.",()),
    (33,363,"4c030877-7df4-578c-9776-c234310972c4",M,I,"Clarence W. Inman; padded Army comparison and WWII namesakes",
     "The shortened field has no padded Army hit. Others with similar names cannot link the W. initial and printed field to an employer.",
     "Check the original field, branch or wartime residence at city level to distinguish namesakes.",("army",)),
    (34,363,"f05c6050-0f02-5281-85a1-d430fae0f185",M,I,"Andrew R. M. Innes; short field and wartime national personnel research",
     "The padded field produced no surviving Army hit; this does not establish another national service. Earlier namesake casualties and modern directories do not identify this individual.",
     "Find the full name, rank and national service from the original file before assigning a military predecessor.",("army",)),
    (35,363,"8ea3cffe-ea9f-557d-9af9-27aebef4a36e",Q,I,"Ariaki Larry Inouye, Ariaki Inouye, Ari Inouye; prewar education and Navy language school",
     "The Sacramento Bee dates Berkeley studies to 1936 and 1941. The Pacific Citizen independently identifies an exact uncommon name as a civilian Navy language teacher in wartime. "
     "The published sources omit Larry and an OSS linkage; no military or institutional position is attached to this listing yet.",
     "Confirm Larry or another identifier and the date of any OSS detail from Box 363 or the Navy language-school files.",("inouye-obit","inouye-navy","mis")),
    (36,363,"5eca3d3a-6ef6-5c19-a7ec-1bcd89826330",M,I,"Joe Inouye and Joseph Inouye; wartime school faculty and employment",
     "The merged MIS registry lists a civilian faculty member Joseph Inouye but gives no date or direct connection to Joe. The nickname is a search variant, not an identity fact.",
     "Compare alternate given name and a unique location, service record or original staff appointment.",("mis",)),
    (37,363,"cf8cc4e8-eb65-55d5-9d5c-9f54f34114cf",M,I,"Toshiro Edwar Inouye, Toshiro Edward Inouye and reversed order variants",
     "The printed first-name field ends with Edwar. The expanded searches and near-name wartime discoveries do not establish an original full form or attach a dated employer.",
     "Verify the original name and any wartime service or employer in Box 363 before expanding it.",()),
    (38,363,"d3286ef2-ac08-5db2-9937-d92ebd0dcd46",M,I,"Anthony A. Insalaco; Army field and period Connecticut work",
     "The surviving Army bulk file has no exact match. Later same-surname or military search results do not corroborate the protected field and prior employer.",
     "Verify the original identifier and locality; match census or trade records only after resolving the full name.",("army",)),
    (39,363,"55d098ca-9e82-5d82-90bc-a135baf5244e",U,R,"Nellie Grace Inshuren, Nellie Inshuren, Inschuren search alias; wartime work",
     "The surname is visually preserved as Inshuren. No independent record reviewed establishes the alternate spelling, an earlier job or whether the six-digit field is a service number.",
     "Inspect the original signed name and identify the personnel category and an earlier employer.",()),
    (41,363,"5fa2a33d-8584-531f-b3a7-d1d2e77e738f",M,I,"Herbert R. Inskip and Herbert Inskip; padded Army lookup and period directory",
     "The padded comparison did not match. A directory discovery could not be inspected and does not establish the indexed initial, identity or workplace.",
     "Recover the signed name and identify the printed field; then revisit a specific city or wartime unit.",("army",)),
)


def build():
    idx, army, _, _ = official()
    sources = [dict(idx, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 362–363",
                    locator="Printed p. 224"),
               dict(army, key=P+"army", access_date=DATE, locator="Verified ASNEF.FIN.DAT; page 224 exact and comparison-only short fields")]
    materials = (
        ("ingegni-nara","https://text-message.blogs.archives.gov/2017/10/17/the-office-of-strategic-services-and-the-simcol-operation-in-italy-october-1943/",
         "The Office of Strategic Services and the SIMCOL Operation in Italy October 1943","National Archives",
         "National Archives, The Text Message","2017-10-17","Notes 11–12: wartime report signed or given by S/Sgt. Albert A. Ingegni; identity only",A),
        ("ingegni-obit","https://www.legacy.com/us/obituaries/berkshire/name/albert-ingegni-obituary?id=17486182",
         "Albert Anthony Ingegni Jr. obituary","The Berkshire Eagle","The Berkshire Eagle / Legacy","2015",
         "Opening biographical paragraphs; dated Lee High School graduation; Army and OSS; subsequent career details",C),
        ("inamoto","https://emeriti.usc.edu/programs/emeriti-college/usc-noboru-inamoto-lectureship/noboru-inamoto-biography/",
         "Noboru Inamoto Biography","USC Emeriti Center","University of Southern California",None,
         "Opening paragraphs, education and wartime Army language training work; unresolved index link",B),
        ("inouye-obit","https://www.legacy.com/us/obituaries/sacbee/name/ariaki-inouye-obituary?id=11793541",
         "Ariaki Inouye obituary","The Sacramento Bee","The Sacramento Bee / Legacy","2011",
         "Educational chronology and civilian wartime teaching; no direct OSS connection",C),
        ("inouye-navy","https://www.pacificcitizen.org/2002/11/a-west-coast-port-lockout-the-2002-elections-and-navy-language-teachers/",
         "Navy Honors WWII Japanese Language Teachers","Caroline Aoyagi","Pacific Citizen","2002",
         "Issue p. 1 summary, names Ariaki Inouye as a Navy language teacher in Boulder",C),
        ("mis","https://java-us.org/wp-content/uploads/2023/09/7.pdf",
         "Military Intelligence Service (MIS) Registry Merged (alphabetical)","Japanese American Veterans Association",
         "Japanese American Veterans Association",None,"Physical p. 54, separate civilian faculty entries under Ari and Joseph Inouye",B),
    )
    sources.extend(dict(source(P+k,u,t,a,p,d,l,q), access_date=DATE) for k,u,t,a,p,d,l,q in materials)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(
            person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
            next_action=action, manual_review_required=True, archival_review_priority="medium" if pid==INGEGNI else "high",
            **({"name_variants":["Albert Anthony Ingegni Jr."]} if pid==INGEGNI else {}),
        ))
        attempts.append(dict(
            key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=1,
            started_at=DATE+"T04:08:00-05:00", completed_at=DATE+"T04:15:00-05:00",
            query_text=f"Printed p. 224/{row}: {query}.", query_variant_type="page224_individual_case_review",
            outcome="source_reviewed" if refs else "no_result", sources_reviewed=1+len(refs),
            research_notes=note+(" Sources: "+", ".join(P+k for k in refs) if refs else ""),
            rejection_reasons=note, next_action=action, research_agent_version=P+"v1",
        ))
    org = organization(P+"lee","Lee High School","secondary school",city="Lee",state_or_region="Massachusetts",
                       normalization_notes="The institution named in Ingegni's account of schooling in Lee; not a named employer.")
    timing = ("The 1939 graduation predates wartime service. The first attendance date is unknown. "
              "No later college term, civilian employer or immediate assignment is inferred.")
    aff = dict(key=P+"school", person_id=INGEGNI, organization_key=P+"lee", organization_name_as_found="Lee High School",
               relationship_type="student", role_title="High school student", end_date="1939",
               date_precision="Year of high school graduation reported; entry date unknown", city="Lee",
               state_or_region="Massachusetts", country="United States", pre_oss_temporal_basis="documented_prewar",
               identity_confidence=H, claim_confidence="high", source_quality=C, publication_status="published", research_notes=timing)
    claim = dict(key=P+"school-claim", person_id=INGEGNI, affiliation_key=aff["key"], claim_type="other_pre_oss_affiliation",
                 claim_text="Albert Anthony Ingegni Jr. graduated from Lee High School in 1939.",
                 evidence_paraphrase="The obituary dates his graduation from Lee High School to 1939, before WWII Army service.",
                 identity_match_assessment=INGEGNI_ID, temporal_assessment=timing, match_notes=INGEGNI_ID,
                 claim_confidence="high", source_quality=C, publication_status="published",
                 sources=[dict(source_key=P+"ingegni-obit"),
                          dict(source_key=P+"ingegni-nara",support_type="context_only"),
                          dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 224/20, Box 363")])
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 224 closing reviewer", sources=sources, organizations=[org],
                affiliations=[aff], claims=[claim], person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
