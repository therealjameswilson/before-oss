"""Replay the last 28 first reviews for printed page 207."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1117-p207-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page207-closing_batch-1117_2026-11-29.json"
GENE = "a53e4845-a459-5397-8b40-3d1dd9003643"
D = "D_correlative_or_secondary"

# Exact Army names are candidates, not assignments. Suffix omission in the Army
# display field is allowed only for this discovery count, not for accepting identity.
REVIEWS = """3|9c554837-8f51-5e47-b18e-d70db21a37ee|Robert L. Hiegel / Robert Hiegel|0|ambiguous|The short protected comparison and exact name-and-initial comparison returned no Army hit. The same-name engineering report does not independently link its author to OSS. The adjacent Hiegel line has a different middle initial.|hiegel-engineer|Compare Box 332 and independent service or education records; do not copy the other Hiegel line.
4|00416440-ddce-5626-b50f-56189739895d|1st Lt. Robert J. Hiegel / Robert James Hiegel|0|ambiguous|A July 1942 bank trade notice names Private Robert J. Hiegel in a service-star column, but it does not establish his own appointment at the bank or bridge that private to the separately indexed first lieutenant. The Maryland burial lead is not an identity bridge.|banker|Look for commissioning or service records that link the prewar and OSS-era records. Check the bank's employee rolls independently.
5|4d0bb743-32fa-55c1-8396-ee1dcc575286|Anne Hiers / Ann Hiers / Anne Hiers OSS|0|unresolved|The federal register OCR places different names together; the Hiers entry actually names Bryant D. Hiers. No identified 1940s work or agency record supports the Anne or Ann leads.|register|Seek the indexed person's full name and agency details before pursuing employment or volunteer records.
8|85ed1ef2-e96e-5797-9b5d-ca30af050a19|Matsutaro Higaski / Matsutaro Higashi / Matsutaro Hagashi|0|unresolved|The rendered index reads Higaski. A different transcription with Hagashi and other Japanese forename and surname results did not resolve the identity. No alternative spelling, incarceration history or earlier affiliation is assigned.|wra|Seek a documented Japanese spelling or corroborating original record before joining variants.
9|b4993093-05d7-55d6-8494-c5dd8cb93e82|Charles E. Higdon / Charles Higdon / C. E. Higdon|3|ambiguous|Three official Army entries agree on the name and initial, but the index has no identifying comparison value. Cemetery material for Charles D. or Charles J. does not resolve the three Charles E. candidates.|-|Use a birthplace or date of birth and an independent wartime identifier before attaching a career.
11|ea2bbb57-1aa0-55a7-b27a-660d1e165088|Robert E. Higginbotham / Robert Higginbotham / Robert Higinbotham|2|ambiguous|Two Army records share the name and initial without a link to the unnumbered index line. The separately reported military Higginbotham and variant Higinbotham entries do not supply the required second identifiers.|-|Compare the 1940 and 1942 entries to the original jacket and an independent service record.
13|8f11c5c1-1744-50e2-9b2a-cd50261d35be|John F. Higgins / John Higgins / J. F. Higgins|26|ambiguous|Twenty-six Army name-and-initial results are unlinked to this unnumbered line. The exact-name OSS and occupation searches do not independently identify one of them. A general unit roster is not a work record.|ny-military|Obtain two corroborating wartime identifiers, then compare dated civilian employment.
14|f2ccf926-465f-586f-8def-0e6e8c5bbd2e|Lawrence D. Higgins / Lawrence Higgins / L. D. Higgins|0|unresolved|No padded private match or exact middle-initial entry was found in the Army file. A Coast Guard donor and class list joins separate names in search output; it does not establish a Lawrence D. Higgins commission or workplace.|coast-alumni|Check the short identifier's format against the original file before searching a branch-specific register.
15|657c5880-d4e8-5ba4-b1c4-edd5292195b2|Marjorie Higgins / M. Higgins|1|ambiguous|One official Army name entry dates to 1945, but the index supplies no comparison value and no other source links that person to the printed filing. Similar names in wartime women's service lists do not resolve it.|-|Obtain a second identifier and appointment chronology before assigning the dated 1945 Army result.
17|1ece9875-1980-53f4-988d-08ff22164e3a|Roger K. Higgins / Roger Higgins / R. K. Higgins|0|unresolved|Wartime roster and occupation searches did not tie the exact middle initial to an appointment. The Army comparison did not yield the exact name and initial, and the index has no protected value.|-|Check the original jacket for the expanded name, branch or a location to narrow the comparison.
23|cb6c4e1b-69a0-5fc5-a20a-374d0786ecc0|George H. Hilderbrand Jr. / George H. Hildebrand Jr. / George H. Hilderbrand|0|ambiguous|A 1942 directory lists a machinist under George H. Hilderbrand but omits Jr. Sources for an economist use Hildebrand. No record bridges either career to the indexed surname and suffix. Neither occupation is assigned.|belleville labor-bulletin|Confirm suffix and spelling from an independent prewar or OSS record, then test each career separately.
24|acef29a2-129f-590e-94a9-5aa6d7151551|Walter Hilderbrand / Walter Hildebrand / Walter Hilderbrant|1|ambiguous|An Army name match in 1942 has no protected comparator. Different published spellings and older namesake mentions are insufficient to select the Army person's career or to normalize this surname.|-|Look for an original wartime signature or a protected field before linking the Army entry or any name variant.
26|9386d991-f005-51f0-97af-1142a8b5ddc9|Edward O. Hileman / Edward Hileman / E. O. Hileman|0|unresolved|The exact and padded Army comparisons found no identity match. The naval register result is for Joseph L. Hileman, not Edward O.; the line break in discovery output did not establish a naval role.|naval-cadets|Check the original field and branch. Keep Hileman and Hill names separate.
31|ec062c3f-8e8a-5c21-8d41-a1ff0110e9a9|Albert H. Hill / Albert Hill / A. H. Hill|7|ambiguous|Seven Army name-and-initial records were found but none matches the short protected field. The index does not name a branch or military unit, and occupation results lack a second corroborating detail.|-|Seek alternate protected-field format and an independently dated assignment.
32|2dd4b709-f3f1-523c-af24-ef6029e765d5|Augustus W. Hill / Augustus Hill / A. W. Hill|0|unresolved|The exact Army name comparison returned no hit, and wartime directory searches did not identify the middle initial with a job. Similar and much later names cannot bridge the OSS file.|-|Use the jacket to establish date and location before repeating a city-directory search.
33|53ecbd7d-2b16-5503-87bf-4cce476bedba|Betty E. Hill / Betty Hill / B. E. Hill|0|unresolved|The exact middle-initial searches did not produce a wartime work or OSS connection. The nearby Betty J. line has a different initial and supplies no cross-reference.|-|Check Box 333 for an expanded middle name or alternative surname; keep the E. and J. filings separate.
34|f801e65b-1570-5c5b-a6c4-a91f6372bfc6|Betty J. Hill / Betty Hill / B. J. Hill|0|unresolved|A later promotion-list name match does not establish a World War II identity. Exact wartime searches and the Army comparison did not link this line; Betty E. remains a separate record.|-|Compare the original jacket to wartime service or staff appointments without collapsing either initial.
35|953d138b-2b01-5586-9f10-357354619607|Caroline Q. Hill / Caroline Hill / C. Q. Hill|0|unresolved|The Q. initial was searched in full and compact forms. No exact Army comparison or dated civilian appointment was recovered. The search variants do not establish an expanded middle name.|-|Identify an independently recorded full name or workplace in the original jacket before broadening the query.
37|ede772df-29d3-54b6-a89c-a8317ea21268|Ethel W. Hill / Ethel Hill / E. W. Hill|0|unresolved|The name-and-initial comparison retrieved no Army entry. Directories and wartime references for Ethel Hill do not establish that middle initial or independently identify pre-OSS work.|-|Obtain a place or expanded name from the jacket before using geographic occupational sources.
38|497bc7ee-a788-5c2c-9e59-594e8e9d1f89|Evelyn E. Hill / Evelyn Hill / E. E. Hill|0|unresolved|City-directory results for Evelyn or another middle initial lack an independent wartime OSS link. The Army comparison yields no exact name and initial. No role is assigned from the search leads.|-|Find at least two identifiers before evaluating a particular city-directory career.
39|f55afb93-0af8-5849-b86a-d288e50a6d68|Flora S. Hill / Flora Hill / F. S. Hill|0|unresolved|Exact initials, government and Red Cross or work-context searches did not establish a dated role. No Army name-and-initial hit and no branch or protected value in the index support choosing a namesake.|-|Seek the person's full name and any civilian assignment in the personnel file.
40|729ab7b2-a9dd-5f0d-9e3e-b2db9db559e7|Lt. Frank M. Hill / Frank Hill / F. M. Hill|9|ambiguous|Nine official Army entries match the name and initial, none matching the index value. The grade Lt by itself does not distinguish the Army, Navy or another service; an older city directory is not the identity bridge.|-|Use the original appointment or branch-specific register to resolve the printed grade, then establish earlier work.
41|a53e4845-a459-5397-8b40-3d1dd9003643|Gene A. Hill / Gene Hill / G. A. Hill|1|probable|The NARA personnel folder list begins enlisted morning-report card Roll 7 with Gene A. Hill. The roll itself was not inspected. The same-name Army comparator is from 1946 and does not match the protected value. An aviation biography found by search names Gene A. Dennis, a different person.|morning-reports class-memorial|Check Box 333 and Box 100, Roll 7 for entry dates and an independent earlier employer. Do not use the 1946 result as a pre-OSS assignment.
42|7a8aef51-1749-55cb-ad82-8028c621e46b|George W. Hill / George Hill / G. W. Hill|71|ambiguous|Seventy-one official Army entries match the name and initial, none matching the short protected field. Common-name directory and military leads need corroborators before any earlier job can be attached.|-|Check both the protected field format and date or place of birth before considering the 71 candidates.
43|8d07f467-8e56-5f38-8035-4c477289fc72|Gordon D. Hill / Gordon Hill / G. D. Hill|0|unresolved|Possible expansions surfaced in genealogy discovery, not as verified appointments. No exact Army name-and-initial match or original wartime record ties an expanded name to this filing.|-|Resolve the full name from Box 334 before testing dated occupations.
44|6bd275bf-7116-51a1-9513-e96b6450c941|Grant B. Hill / Grant Hill / G. B. Hill|0|unresolved|No exact Army value and name hit was found. The prominent Grant Hill and military references with different names do not identify this person or his prior work.|-|Check the protected field from the original jacket and then a branch-specific roster.
45|55263779-e7a2-5c80-8d68-dc0bf1e80d99|Harry C. Hill / Harry Hill / H. C. Hill|5|ambiguous|Five Army name-and-initial results lack a matching protected field. Cemetery searches give different names and branches; a common name does not select an earlier career.|-|Reconcile the index value with an independent branch record and at least one further identifier.
46|1a3596d3-5eee-52bd-b6c2-b5e937c0fd20|Henry B. Hill / Henry Hill / H. B. Hill|5|ambiguous|Five official Army records share the name and initial, and the index is unnumbered. The Library of Congress building survey under a same name gives no basis to attribute a workplace to the OSS filing.|loc-building|Match two dated identifiers to a candidate, then independently research his civilian employer."""

MATERIALS = (
    ("hiegel-engineer", "https://erdc-library.erdc.dren.mil/bitstreams/81b728f8-726f-4ef8-e053-411ac80adeb3/download",
     "Tidal prism: inlet area relationships", None, "U.S. Army Engineer Research and Development Center Library", None,
     "Same-name Professor Robert L. Hiegel; not an OSS or pre-OSS linkage", A),
    ("banker", "https://fraser.stlouisfed.org/files/docs/publications/nfr/nwbanker/nwbanker_194207.pdf",
     "The Northwestern Banker, July 1942", "The Northwestern Banker", "FRASER, Federal Reserve Bank of St. Louis",
     "1942-07", "Davenport Bank & Trust Company service-stars paragraph; identity and relationship not assumed", C),
    ("register", "https://www.govinfo.gov/content/pkg/GOVPUB-CS1-77f482ea6566c699067b84cd47438113/pdf/GOVPUB-CS1-77f482ea6566c699067b84cd47438113.pdf",
     "Official Register of the United States", "U.S. Civil Service Commission", "Government Publishing Office", None,
     "Bryant D. Hiers listing, not Anne Hiers", A),
    ("wra", "https://fraser.stlouisfed.org/archival-collection/records-war-relocation-authority-6151",
     "Records of the War Relocation Authority, Record Group 210", "National Archives",
     "FRASER, Federal Reserve Bank of St. Louis", None, "Portland finding aid checked for spelling variants; no linkage established", A),
    ("ny-military", "https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
     "27th Infantry Division: men federalized in 1940, H", "New York State Military Museum",
     "New York State Military Museum and Veterans Research Center", None, "Higgins entries do not select the OSS index name", A),
    ("coast-alumni", "https://www.cgaalumni.org/s/1043/images/editor_documents/Financial%20Reports/bulletin_annual_report_2012.pdf",
     "Coast Guard Academy Alumni Association annual report", "Coast Guard Academy Alumni Association",
     "Coast Guard Academy Alumni Association", "2012", "Names in donor lists; no wartime identity or appointment evidence", B),
    ("belleville", "https://www.digifind-it.com/belleville/data/city%20directories/1942.pdf",
     "Price & Lee's 1942 Belleville city directory", "The Price & Lee Company", "Belleville digital directory collection",
     "1942", "p. 266, George H. Hilderbrand without suffix; not attributed to the indexed Jr.", C),
    ("labor-bulletin", "https://digicoll.lib.berkeley.edu/nanna/record/71057/files/irla0021.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0",
     "University of California labor relations bulletin", "University of California",
     "University of California, Berkeley Digital Collections", None, "Economist George Hildebrand, different surname spelling", B),
    ("naval-cadets", "https://www.govinfo.gov/content/pkg/SERIALSET-03672_00_00-002-0169-0000/pdf/SERIALSET-03672_00_00-002-0169-0000.pdf",
     "Naval Cadets list, U.S. Congressional Serial Set", "U.S. Navy", "Government Publishing Office", None,
     "p. 65, Joseph L. Hileman entry; not Edward O.", A),
    ("morning-reports", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf",
     "National Archives OSS personnel folder list", "National Archives", "National Archives and Records Administration",
     None, "Box 100, roll 7, enlisted personnel morning-report cards; first endpoint is Hill, Gene A.", A),
    ("class-memorial", "https://www.usma1950.com/memorial/category/KIA", "Memorials, U.S. Military Academy Class of 1950",
     "United States Military Academy Class of 1950", "U.S. Military Academy Class of 1950", None,
     "Gene A. Dennis biography; not a Gene A. Hill military or aviation career", B),
    ("loc-building", "https://www.loc.gov/item/az0347/", "Henry H. Hill House", "Historic American Buildings Survey",
     "Library of Congress", None, "Building history and name entry; no link to the unnumbered OSS filing", A),
)


def build():
    index, army, *_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,locator="Printed p. 207, Boxes 332–334; protected values omitted"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; name and repeat protected checks for printed p. 207")]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    people, attempts, claims = [], [], []
    for line in REVIEWS.splitlines():
        row,pid,name,hits,identity,note,checked,step = line.split("|")
        row,hits = int(row),int(hits)
        box = 332 if row < 12 else 333 if row < 42 else 334
        keys = [] if checked == "-" else checked.split()
        next_action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
                           research_status="needs_identity_review" if identity == "ambiguous" else "requires_archival_review",
                           manual_review_required=True,archival_review_priority="high" if pid == GENE or hits else "medium",
                           next_action=next_action))
        rejected = hits + int(bool(keys) and pid != GENE)
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 207/{row}, Box {box}: "{name}"; exact name, OSS and wartime occupation; '
                                        f'CIA/NARA/LoC/GovInfo discovery; {hits} Army name hits; checked {", ".join(keys) or "index and Army file"}.',
                             query_variant_type="page207_filtered_online_and_bulk_review",attempt_number=1,
                             started_at=DATE+"T21:39:00-05:00",completed_at=DATE+"T21:44:00-05:00",
                             outcome="source_reviewed",sources_reviewed=2+len(keys),candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None,research_notes=note,next_action=next_action,
                             research_agent_version=VERSION))
        if pid == GENE:
            claims.append(dict(key=P+"gene-roll",person_id=pid,claim_type="identity",
                               claim_text="The National Archives finding aid names Gene A. Hill at the beginning of Roll 7 of enlisted personnel morning-report cards.",
                               evidence_paraphrase="This is an archival retrieval pointer, not a reviewed card or a dated assignment.",
                               identity_match_assessment="A second finding aid repeats the exact name; the underlying card has not been inspected.",
                               temporal_assessment="The roll list does not date earlier work or a military assignment.",
                               source_quality=A,claim_confidence="high",publication_status="publish_qualified",
                               match_notes="The same-name 1946 Army record does not bridge the protected value.",
                               sources=[dict(source_key=P+"index",locator_override="Printed p. 207/41, Box 333",support_type="context_only"),
                                        dict(source_key=P+"morning-reports",support_type="supports")]))
    return dict(bundle_version=VERSION,reviewer="Before OSS page 207 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts,claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
