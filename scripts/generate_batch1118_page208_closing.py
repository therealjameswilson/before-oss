"""Replay the last 29 first reviews for printed page 208."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1118-p208-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page208-closing_batch-1118_2026-11-29.json"

# Army name-only counts are candidate counts, not accepted crosswalks. The two
# Martha names and the Hineman entries are distinct index filings.
REVIEWS = """1|ca26bf3b-70eb-51e1-b14d-c9172c35aac1|James F. Hill / James Hill / J. F. Hill|35|ambiguous|Thirty-five Army name-and-initial matches have no protected comparison for this entry. Wartime roster and work searches did not supply independent biographical details sufficient to select one.|-|Obtain two corroborating details before attaching a branch, posting or civilian career.
2|56282a17-6372-5d18-b0af-fa4ecce9c1f1|Lawrence F. Hill / Lawrence Hill / L. F. Hill|1|ambiguous|One Army name-and-initial result lacks a protected comparison. Other same-name records span different dates; neither occupation nor a wartime appointment was tied to this index entry.|-|Check for a birthplace or service branch and a second independent identifier before accepting the Army comparison.
3|fb689f09-f201-52de-a780-767e262aa19b|Lloyd C. Hill / Lloyd Hill / L. C. Hill|6|ambiguous|The Arizona register names a same-name person in an American Legion listing. Neither that association nor six unlinked Army records establishes this filing's identity, wartime assignment or employer.|arizona|Match the personnel jacket to a dated affiliation using two corroborating details.
6|317ff861-8fa6-5baa-a576-19c4bca42379|Mario E. Hill / Mario Hill / M. E. Hill|0|unresolved|The exact Army name search found no match. A format-expanded protected-field comparison does not produce a matching name. The prefix is not used alone to classify the filing.|-|Check the original spelling and identifier format; verify service affiliation before following a civilian occupation lead.
7|30067950-3778-5bc9-935a-4dd45ee1f0d9|Martha T. Hill / Martha Hill / M. T. Hill|0|unresolved|The Army middle-initial search found no hit. The wartime and employment checks did not independently connect this name and initial with the OSS filing. Martha L. is a separate entry.|-|Confirm the expanded name and seek a location or dated wartime appointment.
8|7795dc99-fc01-5b90-947a-7020253b6043|Martha L. Hill / Martha Hill / M. L. Hill|0|unresolved|The exact Army search found no hit. A Maryland namesake was too young to bridge the wartime filing; the cemetery comparison is not a civilian work record. Martha T. is a separate entry.|maryland|Check Box 334 for a location, full name, or documented name change before testing directory results.
9|f98264dd-c1de-5608-82cb-73459b3f3b24|Mattice M. Hill / Mattice Hill / M. M. Hill|0|unresolved|Exact Army name and occupation searches did not produce a wartime match. The format-expanded field does not agree on the name, and the Mattice surname results are not evidence of an alternate name.|-|Confirm the printed forename and check the prefixed value in the personnel file.
10|b0cf1f57-ed69-58e5-9709-9e59b895ceb7|Richard C. Hill / Richard Hill / R. C. Hill|23|ambiguous|Twenty-three official Army entries agree on name and initial. The unnumbered index filing cannot select one. The military burial compilations also contain different Richard Hill entries without an OSS cross-reference.|-|Establish branch and a second identifier before assigning Army entry or a civilian occupation.
12|8b05cad8-1922-586a-9f8a-072457c1af77|2nd Lt. Robert T. Hill / Robert Hill / R. T. Hill|6|ambiguous|Six Army entries share the name and initial. An indexed second-lieutenant grade alone does not connect an enlistment record to a later commission or place the man with any named unit or employer.|-|Find a service number or commissioning order and a second wartime identifier.
16|4c831cb8-5092-5fff-8fc3-f0ed6d5494c6|William B. Hill / William Hill / W. B. Hill|29|ambiguous|Twenty-nine Army name candidates were not matched to the short protected index field. A 99th Bombardment Group roster entry under the same name gives no independent linkage to this filing.|bombgroup|Verify the field and a service detail before comparing branch and employers.
17|d84e9ccd-c6d3-5bf2-831b-510a63435c73|Beatrice J. Hillebert / Beatrice Hillebert / B. J. Hillebert|0|unresolved|Wartime variants and exact-name Army comparison did not tie Beatrice J. to an employer or appointment. Modern directory and similarly spelled cemetery results were not used.|-|Look for a dated personnel appointment and documented spelling variants; do not use people-finder data.
18|9be73f0a-db7f-53e4-8f9a-67c48ef4d25c|Gaylord L. Hillebert / Gaylord Hillebert / G. L. Hillebert|0|unresolved|Exact name-and-initial and padded Army checks did not locate a matching entry. A later same-name reference lacks contemporaneous corroboration and supplies no pre-OSS job.|-|Check the original field, branch, and independently documented wartime appointment.
19|f15d931c-7adb-5dbb-b40f-62865b7c0329|Hazel W. Hillench / Hazel Hillench / H. W. Hillench|0|unresolved|No Army name-and-initial hit or independently dated wartime occupation surfaced. Similar surname forms are search variants only, not a justified correction.|-|Check the jacket for an independently written signature, alternate name or earlier workplace.
20|44781e47-9ce7-5d21-a120-087a0d1cce2a|Mary L. Hiller / Mary Hiller / M. L. Hiller|0|unresolved|No exact Army name-and-initial record was found. Same-name biographical and occupational leads lack a second wartime identifier; the additional nearby Hiller and Hill names do not resolve this listing.|-|Establish a wartime location and another identifier before using local directories.
22|b000f734-8253-5571-a26e-aaa09928189b|Lawson R. Hillman / Lawson Hillman / L. R. Hillman|1|ambiguous|One official Army name-and-initial result does not agree with the short index comparator. A genealogy lead is only a pointer to a draft record; no independent personnel link was found.|-|Inspect the original jacket and a dated draft or branch record; do not adopt the genealogy occupation.
23|8abecc62-85cf-579c-8570-39fb11f74f88|Owen N. Hillman / Owen Hillman / O. N. Hillman|0|unresolved|Exact Army name-and-initial search yielded no hit. Wartime roster results combine the name Owen with other Hillman service members rather than supplying a match and an employer.|-|Check for a branch, full middle name, or earlier occupation in the original file.
24|1bdb14cf-fa05-5da0-a20b-c5a33cf65742|Paul W. Hills / Paul Hills / P. W. Hills|1|ambiguous|One same-name official Army entry does not agree on the short index field. The official Marine Corps listing for Paul Hills Todd has Hills as his middle name and cannot be attributed to this person.|dpaa|Verify the index field and branch-specific personnel data before linking the Army result or a prior job.
25|d84d0c6e-6b7d-57ca-9439-114c0c94dbeb|Robert Hills Jr. / Robert Hills / Robert Hills Junior|25|ambiguous|Twenty-five broader Army name candidates remain after allowing suffix omission for discovery only. The unnumbered line and the public results do not independently identify the indexed Junior.|-|Verify suffix, full name and a second independent wartime identifier.
26|ca339803-dfc4-5b88-aacf-4dffd0e71219|1st Lt. Caryle D. Hillsman / Caryle Hillsman / C. D. Hillsman|0|unresolved|No Army name-and-initial or padded field hit. Variant searches did not establish the commissioning branch or prewar work. The printed first-lieutenant grade is retained.|-|Check commissioning and transfer paperwork in Box 335 and compare a branch-specific register.
27|35f07df9-35b4-525b-9749-e1af9d884741|Joseph A. Hilpert / Joseph Hilpert / J. A. Hilpert|0|unresolved|No exact or padded Army entry linked to this filing. Other Hilpert military results and the local parish records did not link the Joseph A. initial and comparator to OSS or prewar employment.|-|Check the original identifier and branch; distinguish the similarly named military candidates before using local records.
31|d8edebbc-8302-506d-a5a4-3b65562ac189|Capt. Homer Hilton Jr. / Homer Hilton Jr / Homer Hilton Junior|2|ambiguous|Neither broad Army name result matches the protected value. A 1946 court decision names a same-name Office of Price Administration lawyer and a 1962 trade issue reports a same-name banker. Neither supplies a wartime identity bridge or predates OSS.|porter fraser|Reconcile the captain's appointment and branch with contemporaneous records; keep the lawyer and banking leads separate.
32|a30df3a9-69b0-5558-99ac-442ee4cee44f|Lee Hilton / L. Hilton|2|ambiguous|Two Army name matches lack a protected link to the index. A World War II prisoner-of-war lead identifies a person named Lee Hilton but does not tie him to this jacket or date his civilian employment.|-|Use the original personnel file to determine whether either Army comparator belongs to this Lee Hilton.
33|56315348-a2cb-5c3b-8eeb-ff63df979515|Mildred L. Hilton / Mildred Hilton / M. L. Hilton|0|unresolved|The December 1947 Sylvania staff photograph captions a Mildred Hilton, without a middle initial. It is postwar and does not establish an earlier employer or connect her to the index.|sylvania|Confirm identity with the original file and seek an independently dated employment record from before OSS.
38|1e30a91b-7714-5ac4-8b01-7c576a6358fa|Joan Hinchliff / Joan Hinchcliffe / J. Hinchliff|0|unresolved|A school magazine notes a Joan Hinchcliffe of class Va as a librarian. The surname differs and the school role is not evidence of paid employment or an OSS identity.|wathonian|Obtain an independently attested spelling and education or employment identifiers from the jacket.
39|1665aec7-4fa3-5c5d-a3e4-453e9532fe42|George W. Hinckley / George Hinckley / G. W. Hinckley|2|ambiguous|Two Army name comparators do not match the protected field. The 1942–43 Brunswick directory includes the same name but cannot be linked to the filing or used to attach an employer.|brunswick|Confirm identifying date, locality and branch before using the directory entry or Army records.
41|f9b9683e-311e-5c88-a222-1d7faf874326|Harnet D. Hine / Harnet Hine / Harriet D. Hine|0|unresolved|The printed forename is Harnet. It and the Harriet search variant yielded no independently linked wartime occupation. Different Hine entries in wartime records cannot validate the variant.|-|Verify the name in an original signature or appointment record before searching work records.
42|0096478f-1960-598e-94bd-afd01638899e|Wilton J. Hine / Wilton Hine / W. J. Hine|0|unresolved|No exact Army name or padded comparator was found. The naval results include Wilton as a ship name or as another person's surname; these do not establish a naval posting.|-|Confirm branch and the original field; seek a dated record that names the person rather than the ship.
44|8d333ae7-a17b-5576-b195-a2b8fce694ca|Milo K. Hineman / Milo Hineman / M. K. Hineman|0|unresolved|The exact Army name-and-initial search found no record, and wartime work searches did not bridge this filing. The separately indexed Kalo A. Hineman's education and military evidence is not Milo's.|-|Check the original jacket for this distinct person; do not copy the neighboring Hineman's education or service.
46|5299be03-8360-56f9-8d04-f0b929900077|Sgt. Harry G. Hines / Harry Hines / H. G. Hines|3|ambiguous|Three Army entries agree on the name and initial but not on a nonshared identifier. Harry Hines Woodring is differently named, and general military mentions and memorial results do not identify this sergeant.|woodring|Obtain a service identifier and independent grade or assignment evidence; then verify the civilian employer separately."""

MATERIALS = (
    ("arizona","https://azmemory.azlibrary.gov/assets/displaypdf/102612","Arizona register and directory",None,"Arizona State Library, Archives and Public Records",
     None,"American Legion listing, Lloyd C. Hill; association entry not tied to OSS filing",B),
    ("maryland","https://www.interment.net/united-states/maryland/veterans-burials/records.php?page=770","Veterans buried in Maryland cemeteries",
     None,"Interment.net",None,"Martha L. Hill namesake; no career or OSS link","D_correlative_or_secondary"),
    ("bombgroup","https://www.99bg.org/hill-william-h5225-99bg.cfm","William B. Hill: 99th Bombardment Group listing",
     None,"99th Bombardment Group historical roster",None,"Same-name wartime roster entry without an OSS cross-reference",B),
    ("dpaa","https://www.dpaa.mil/portals/85/Documents/Reports/US_Marine_Corps.pdf","U.S. Marine Corps accounting roster",
     "Defense POW/MIA Accounting Agency","U.S. Department of Defense",None,"Todd, Paul Hills; differently indexed surname",A),
    ("porter","https://case-law.vlex.com/vid/888144729","Dunham & Reid v. Porter, 157 F.2d 1022",
     "Emergency Court of Appeals","Federal Reporter; vLex reproduction","1946","Counsel line for Homer Hilton, Jr.; no pre-OSS relationship established",A),
    ("fraser","https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest_19620630.pdf","Commercial West, June 30, 1962",
     "Commercial West","FRASER, Federal Reserve Bank of St. Louis","1962-06-30","Bank trade personnel report, Homer Hilton, Jr.; postwar discovery only",C),
    ("sylvania","https://www.lamptech.co.uk/Documents/Journals/Sylvania%20Journal%20-%20The%20Beam%20-%201947-12.pdf",
     "The Beam, December 1947","Sylvania Electric Products","Lamptech trade-periodical digitization","1947-12",
     "Base Filling Section photograph caption; no middle initial or OSS link",C),
    ("wathonian","https://www.wcs.rotherham.sch.uk/_site/data/files/users/49/torch/35E58604058AF0B80D405D4627592781.pdf",
     "The Wathonian, 1943","Wath Secondary School","Wath Comprehensive School","1943",
     "PDF image 18, Joan Hinchcliffe of Va; school role, not a confirmed namesake",C),
    ("brunswick","https://curtislibrary.com/wp-content/uploads/2020/03/1942-43-Brunswick-Directory.pdf",
     "Brunswick directory, 1942–1943",None,"Curtis Memorial Library","1942",
     "Directory entry and street listing for George W. Hinckley; identity not established",C),
    ("woodring","https://archives.lib.ku.edu/repositories/3/resources/1046","Harry Hines Woodring papers",None,
     "Kenneth Spencer Research Library, University of Kansas",None,"RH MS 202; different surname from indexed Sgt. Harry G. Hines",B),
)


def build():
    index,army,*_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,locator="Printed p. 208; Boxes 334–335; protected fields not reproduced"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT: protected, padded and name-only comparisons for printed p. 208")]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    people,attempts = [],[]
    for line in REVIEWS.splitlines():
        row,pid,name,hits,identity,note,checked,step = line.split("|")
        row,hits=int(row),int(hits)
        box=334 if row<=25 else 335
        keys=[] if checked=="-" else checked.split()
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
                           research_status="needs_identity_review" if identity=="ambiguous" else "requires_archival_review",
                           manual_review_required=True,archival_review_priority="high" if hits else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 208/{row}, Box {box}: "{name}"; wartime/occupation and indexed '
                                        f'official-domain discovery; {hits} unlinked Army name candidates; reviewed '
                                        f'{", ".join(keys) or "index and Army comparison"}.',
                             query_variant_type="page208_filtered_online_and_bulk_review",attempt_number=1,
                             started_at=DATE+"T22:05:00-05:00",completed_at=DATE+"T22:12:34-05:00",
                             outcome="source_reviewed",sources_reviewed=2+len(keys),
                             candidate_sources_rejected=len(keys),rejection_reasons=note if keys else None,
                             research_notes=note,next_action=action,research_agent_version=VERSION))
    return dict(bundle_version=VERSION,reviewer="Before OSS page 208 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
