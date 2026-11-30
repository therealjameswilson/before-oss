"""Replay 34 first reviews without promoting unresolved namesakes."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C

DATE = "2026-11-30"
P = "b1123-p213-closing-"
VERSION = P+"v1"
OUTPUT = ROOT/"research/evidence-page213-closing_batch-1123_2026-11-30.json"
URBAN = "297aa58a-ff20-5c0b-ab7d-a736453b2a02"

# Row, box, durable profile, variants searched, unlinked Army names,
# disposition, review note, directly inspected extras, and next inquiry.
ROWS = """2|342|ec448f98-729b-5332-b1be-ff31fa4c97cd|2nd Lt. Sherard F. Hollinger / Sherard Hollinger / Sherard Fleetwood Hollinger|0|ambiguous|Later namesakes include a distinct suffix-bearing Sherard Fleetwood Hollinger III. No independent record connects the lieutenant to earlier work.|-|Verify full name, suffix and original commissioning record.
3|343|67f4a576-c8d1-5803-873b-4fd38dd6b516|Pauline C. Hollingsworth / Pauline Hollingsworth|0|ambiguous|An object catalogue names Pauline C. Hollingsworth in a Donovan presentation list, but the inscription was not independently verified. The lead does not identify which filing is hers or give an employer.|-|Compare both Box 343 jackets and seek the original inscription or a dated personnel record.
4|343|2f751ec6-6e8d-5748-ac2b-6b2f9d88b85b|Pauline C. Hollingsworth / P. C. Hollingsworth|0|ambiguous|This separate filing carries a note about a missing first name. Identical displayed name and box plus an unverified presentation lead do not warrant a merge.|-|Read both jackets and any original index cross-reference before linking.
5|343|09622c58-6e67-520e-8446-7e6bcd299079|Cmdr. Ralph C. Hollingsworth / Ralph Hollingsworth / R. C. Hollingsworth|0|ambiguous|A naval casualty list names Commander John Christie Hollingsworth, not Ralph C. Similar rank and surname do not establish branch or assignment.|navy|Find a rank-bearing order naming Ralph and a second identifier.
6|342|fe4a1fb0-083a-5160-9921-68ca47a89bcb|Capt. Roger H. Hollinngshead / Roger H. Hollingshead / Roger Hollingshead|0|unresolved|The printed spelling has a doubled n. Neither spelling furnished an Army identity bridge; the separately named Corporal Robert Hollingshead is not this captain.|-|Find signed surname and branch in the original appointment.
7|343|bee97024-3b06-5c94-8a51-4580edde6628|Ernest V. Hollis / Ernest Victor Hollis / Ernest Hollis|0|ambiguous|A 1946 Gazette names a British major Ernest Victor Hollis; a U.S. House hearing names Ernest V. Hollis in education. Neither connects the named man to this unnumbered OSS entry, and the two careers are not combined.|gazette education|Verify branch or nationality and first assignment before selecting a candidate.
9|343|fced0386-b606-5c9a-bf3b-f08c87523273|Melvin C. Hollis / Melvin Hollis|0|unresolved|The C initial was not corroborated in war and occupation discovery. A different Hollis entry or another Melvin's work is not evidence for this filing.|-|Find a dated locality and expanded middle name before applying a civilian record.
10|343|8f7c1148-f869-5b11-9f5c-ad406bf651cd|Sanford W. Hollis / Sanford Hollis / S. W. Hollis|0|unresolved|Wartime and work searches did not corroborate the exact name and an assignment. No branch or longer given name is established.|-|Find original signature and documented locality.
11|343|70cba752-0e0a-5bec-9ac2-576225469b49|Harriett D. Hollister / Harriet D. Hollister / Harriett Hollister|0|unresolved|Both first-name spellings were checked. Wartime institutional and government discovery did not tie either spelling and the D initial to this filing.|-|Obtain a signed document naming a wartime appointment and locality.
12|343|bb9ff0b8-f08f-5af5-92e3-df57dcd4b353|Marie A. Hollister / Marie Hollister / M. A. Hollister|0|unresolved|Other Hollister names in directories and wartime lists did not corroborate the exact initial and earlier work.|-|Verify full wartime name and dated work location.
13|343|dac2dbf2-4b68-5851-a6ae-d07c4572f903|John Holloday / John Holladay / John Holliday|0|ambiguous|The original prints Holloday with no middle initial. Neither the separate mission record for John S. Holladay nor the distinct John S. Holliday filing establishes this identity.|-|Check signed name, posting and earliest assignment; do not transfer the Siam evidence.
14|343|976f4e16-dfbf-56aa-803d-7a521168dc06|Hubert J. Holloman / Hubert Holloman / H. J. Holloman|0|unresolved|Name-only family-history discovery does not connect a dated role to the OSS entry. There is no exact Army corroborator.|-|Find two dated role and identity clues independent of family-tree data.
15|343|e6c0657d-81db-5d25-8ff4-386205f582fc|Spurgeon Holloman Jr. / Spurgeon Otis Holloman Jr. / Spurgeon Holloman|0|ambiguous|A Spurgeon Otis Holloman Sr. and later family recollections do not bridge the Junior filing to a wartime job. Expanded names are discovery only.|-|Identify Junior in a dated commission or other original appointment.
21|343|1db0914f-0fc9-56f6-899d-6c88f4873969|Earl R. Holm / Earl Holm / Earl Richard Holm|1|ambiguous|The exact Army comparator is not linked to this protected index field. Later obituary and genealogical Holm leads did not supply a second wartime identifier.|-|Verify branch, dated locality and protected linkage before using an Army code.
22|343|72bb14b4-cdd3-56aa-a662-a0eeddaa78de|Alfred S. Holmes / Alfred Holmes / A. S. Holmes|1|ambiguous|One exact Army name did not corroborate the indexed field. Other military and directory Holmes names do not supply a second identifier.|-|Compare dated orders and the protected field independently.
23|343|0ab41835-9e77-574a-b348-074b3aa71b7f|Alice O. Holmes / Alice Holmes|0|unresolved|Education and work discovery returned similar names without a wartime identity bridge. No dated earlier job is assigned.|-|Find complete name and dated locality from original records.
24|343|1e2a814b-ad56-54b4-ae90-3edf552d7b0e|Basil E. Holmes / Basil Holmes / B. E. Holmes|0|unresolved|Roster and employment searches did not corroborate the E initial. Co-occurrences of Basil and Holmes in the same issue are not evidence of the same person.|-|Confirm signed name and nationality or branch before attaching a record.
25|343|45690c50-3164-56d8-9d5d-98f48e44ede4|Bernard C. Holmes / Bernard Holmes / B. C. Holmes|0|unresolved|Military and local searches did not yield an exact-name protected comparison. Surname-only and differently initialed roles are not applied.|-|Check original identifier, branch and dated appointment.
26|343|687295ce-9534-539c-9f16-8f2f689e7d54|Charles F. Holmes Jr. / Charles Holmes Jr. / Charles F. Holmes|2|ambiguous|Two suffix-bearing Army comparators are unlinked. Younger obituary namesakes and other service-era results do not resolve this filing.|-|Require two independent wartime corroborators, preserving Junior.
27|343|5a2fd8eb-6b3e-5bf6-9a41-dbf2973a0624|Ethel V. Holmes / Ethel Holmes / E. V. Holmes|0|unresolved|Directories and wartime hits did not link the V initial and earlier work to the filing. Another household member's job is not evidence.|-|Find a wartime signature and dated work locality.
28|343|e24d1589-a980-53dd-bf1b-9f4ea9371f5d|Harold F. Holmes / Harold Holmes / H. F. Holmes|3|ambiguous|Three exact Army names are unlinked. Differently initialed service records and separate newspaper column matches do not resolve the name.|-|Check dated rank and locality plus another independent identifier.
29|343|53cf6b0d-ed93-59aa-87d1-85b17bc6001e|Kate C. Holmes / Kate Holmes / Katherine C. Holmes|0|unresolved|Name variants were used only for discovery. No dated work or documented expansion of Kate was tied to the index entry.|-|Verify signed name and locality before applying directory information.
30|343|1dba26b0-80e4-5ca6-aced-dde56e9554b0|Mary B. Holmes / Mary Holmes / M. B. Holmes|0|unresolved|Directory and wartime archive discovery did not connect the B initial to a name-bearing assignment. Earlier employment cannot be assigned from a common name.|-|Find a dated locality and independent wartime identifiers.
31|343|2d016cf6-e41c-5cea-aac4-ffec162d107d|Priscilla Holmes / P. Holmes|0|ambiguous|A Canadian paper names a Priscilla Holmes as a demonstration convenor in 1944. It establishes neither the OSS identity nor paid work. Later academic namesakes are unlinked.|kitchen|Check original appointment and locality before applying Canadian or campus records.
33|343|3b5069cf-9f8d-5372-a405-1551581181a0|Shirley A. Holmes / Shirley Holmes / S. A. Holmes|0|unresolved|Later performance and younger or differently initialed names did not document an OSS-era role. No earlier employer is assigned.|-|Find full signed name, dated appointment and locality.
35|344|f9f7888e-c29a-5af7-b6b4-1c89953e194c|William F. Holmes / William Holmes / W. F. Holmes|10|ambiguous|Ten exact Army names are unlinked. Results involving younger people or other branches cannot establish the same person or his civilian job.|-|Require two independent wartime identifiers before choosing a source record.
36|344|4ac1548f-73d1-5282-954c-167bd83aba52|William B. Holmes / William Holmes / W. B. Holmes|9|ambiguous|Nine exact Army name matches are unlinked. A Civil War namesake and other military hits are not this person's wartime history.|-|Verify full name, dated duty and independent locality before selecting a comparison.
37|344|c3d65434-021e-594b-a4a3-b208623ddc81|Capt. Willian A. Holmin / William A. Holmin / W. A. Holmin|0|unresolved|The original reads Willian. Neither Willian nor William furnished an exact Army comparison. The common variant is not adopted without independent evidence.|-|Find his signed name and dated commission before changing the spelling.
38|344|a336563d-4fe0-5501-9ee7-201955d5fe68|Hugo M. Holmquist Jr. / Hugo Holmquist Jr. / Hugo M. Holmquist|0|unresolved|Suffix and wartime-work searches did not tie the exact name to a dated role. Other Holmquist service biographies are unlinked.|-|Find a dated document attesting Junior and the middle name.
39|344|97cac47c-1660-5eaa-97b6-57a1caf436b4|Vivian M. Holmquist / Vivian Holmquist / Vivian Holmkvist|0|unresolved|Spelling and local-record searches did not establish an earlier role for the precise name. Other middle initials or later notices are insufficient.|-|Verify signed name and dated locality before applying a directory.
40|344|debaaf2e-2831-5216-a0b7-344c292e0818|Helen C. Holmstrom / Helen Holmstrom / Helen Holmström|0|unresolved|Diacritic and newspaper searches did not tie the C initial to a wartime appointment or civilian job.|-|Obtain full name and dated role from a second source.
45|344|6e6e5bd6-72d9-5c3f-97e9-a66e92c21cc6|Tage F. Holst / Tage Holst / T. F. Holst|0|unresolved|Scandinavian wartime and directory results with other given names do not identify this entry. No nationality, service branch or employment is assigned from the surname.|-|Find a full attested name and original wartime appointment.
46|344|42efa6e1-9f32-5f7b-91f6-a1fb088f5b41|Marilyn N. Holstein / Marilyn Holstein / Marilyn N. Hollstein|0|unresolved|Wartime institutional search and spelling variants did not independently identify the N-initial person. Later namesakes are not wartime evidence.|-|Verify original signed surname and dated work locality."""

MATERIALS = (
    ("navy","https://www.naval-history.net/WW2UScasStateaIndexH.htm","U.S. Navy wartime casualty index, H","Naval-History.net",None,
     "Commander John Christie Hollingsworth; not Ralph C.",C),
    ("gazette","https://www.thegazette.co.uk/London/issue/37442/supplement/636/data.pdf","London Gazette supplement 37442","The London Gazette","1946-01-24",
     "Printed p. 636, temporary Major Ernest Victor Hollis",A),
    ("education","https://deliberatedumbingdown.com/ddd/wp-content/uploads/2018/04/Tax_Exempt_Cox_All.pdf",
     "U.S. House hearings on tax-exempt foundations","Congressional hearing reproduction","1952",
     "Ernest V. Hollis testimony and earlier excerpt by Ernest Victor Hollis; no established OSS linkage",A),
    ("kitchen","https://princealbertlibrary.ca/padh/1944/February/Feb%2021%2C1944.pdf","Prince Albert Daily Herald, February 21, 1944",
     "Prince Albert Public Library","1944-02-21","War Kitchen item; does not establish employment or OSS affiliation",C),
    ("unc40","https://upload.wikimedia.org/wikipedia/commons/a/ad/University_of_North_Carolina_catalogue_%28serial%29_%28IA_universityofnort19401941%29.pdf",
     "University of North Carolina catalogue, 1940–41","University of North Carolina; digitized copy","1941","Officers of Instruction, full name and title",A),
    ("unc45","https://upload.wikimedia.org/wikipedia/commons/3/3b/University_of_North_Carolina_catalogue_%28serial%29_%28IA_universityofnort19441945%29.pdf",
     "University of North Carolina catalogue, 1944–45","University of North Carolina; digitized copy","1945-03","Printed p. 24, faculty list",A),
    ("minutes","https://dev.fromthepage.com/unclibraries/unc-system-board-of-trustees/40002-sv0002",
     "UNC System Board of Trustees minutes, volume 02, 1938–1944","UNC-Chapel Hill University Libraries",None,
     "Volume locator, indexed lead at p. 424; leaf not independently read",B),
)
IDENTITY = ("The 1940–41 and 1944–45 catalogues name Urban Tigner Holmes Jr. and the professorship. Archive indexing "
            "points to wartime leave, but the decisive leaf has not been independently read. The unnumbered OSS line "
            "cannot be assigned from a faculty name alone; the older naval officer of the same name is separate.")
TIME = ("The 1940–41 catalogue directly documents the professorship, not its first or last day. "
        "The exact OSS entry date and any immediate transition have not been verified.")


def build():
    index,army,*_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 342–344",
                    locator="Printed p. 213; original names and boxes",rights_notes="Protected fields withheld."),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; page 213 name-only comparison")]
    sources.extend(dict(source(P+k,u,t,None,r,d,l,q),access_date=DATE) for k,u,t,r,d,l,q in MATERIALS)
    people, attempts = [], []

    def review(row,box,pid,name,hits,ident,note,refs,step,outcome="source_reviewed"):
        action=f"Review Box {box}. {step}"
        unresolved=ident=="unresolved"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,manual_review_required=True,
                           research_status="requires_archival_review" if unresolved else "needs_identity_review",
                           archival_review_priority="medium" if unresolved else "high",next_action=action))
        rejected=len(refs) if outcome=="source_reviewed" else 0
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=(f"Printed p. 213/{row}, Box {box}: {name}; OSS or wartime and occupation "
                                         f"discovery; {hits} unlinked Army comparators; checked {', '.join(refs) if refs else 'index and Army context'}."),
                             query_variant_type="page213_exact_variant_and_archival_referral",attempt_number=1,
                             started_at=DATE+"T00:14:13-05:00",completed_at=DATE+"T00:20:10-05:00",
                             outcome=outcome,sources_reviewed=2+len(refs),candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None,research_notes=note,next_action=action,
                             research_agent_version=VERSION))
    for line in ROWS.splitlines():
        row,box,pid,name,hits,ident,note,extras,step=line.split("|")
        review(row,box,pid,name,hits,ident,note,() if extras=="-" else extras.split(),step)
    review(34,344,URBAN,"Urban T. Holmes / Urban Tigner Holmes Jr.",0,"probable",IDENTITY,
           ("unc40","unc45","minutes"),"Inspect the UNC trustees volume 2 p. 424 and corroborate the OSS posting.", "candidate_found")
    attempts[-1]["research_notes"]=IDENTITY+" "+TIME
    key=P+"professorship"
    org=dict(key=P+"unc",organization_id="9cc015ac-3491-56a3-aa28-f56963885d3c",
             canonical_name="University of North Carolina at Chapel Hill",historical_name="University of North Carolina",
             aliases=["University of North Carolina","UNC","UNC-Chapel Hill"],organization_type="university",
             sector="academia_and_research",city="Chapel Hill",state_or_region="North Carolina",country="United States",
             normalization_notes="Existing canonical organization reused; the 1948 staff list establishes affiliation but not the relationship type.")
    aff=dict(key=key,person_id=URBAN,organization_key=org["key"],organization_name_as_found="University of North Carolina",
             role_title="Professor of Romance Philology",relationship_type="employment",employer_name_status="named",
             start_date="1940",end_date="1941",date_precision="Catalogue year, not dates of appointment",
             pre_oss_temporal_basis="documented_prewar",identity_confidence="probable",claim_confidence="medium",
             publication_status="needs_review",source_quality=A,research_notes=TIME)
    claim=dict(key=key+"-claim",affiliation_key=key,person_id=URBAN,claim_type="other_pre_oss_affiliation",
               claim_text="The 1940–41 catalogue lists Urban Tigner Holmes Jr. as professor of Romance Philology; the OSS identity bridge requires review.",
               evidence_paraphrase=TIME,identity_match_assessment=IDENTITY,temporal_assessment=TIME,
               source_quality=A,claim_confidence="medium",publication_status="needs_review",match_notes=IDENTITY,
               sources=[dict(source_key=P+k,support_type="supports" if k=="unc40" else "context_only")
                        for k in ("unc40","unc45","minutes","index")])
    return dict(bundle_version=VERSION,reviewer="Before OSS page 213 closing reviewer",sources=sources,
                organizations=[org],person_updates=people,research_attempts=attempts,affiliations=[aff],claims=[claim])


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
