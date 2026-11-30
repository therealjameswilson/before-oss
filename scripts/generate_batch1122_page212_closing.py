"""Replay the last 26 bounded first reviews of printed index page 212."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C

DATE = "2026-11-30"
P = "b1122-p212-closing-"
VERSION = P+"v1"
OUTPUT = ROOT/"research/evidence-page212-closing_batch-1122_2026-11-30.json"
HOLLADAY = "ce9f4188-5604-552f-86fa-a0312086503b"
HOLBERG = "024da398-830b-5723-b0f2-c424af6ac425"

# Printed row, box, profile, name variants searched, Army name-only
# comparisons, identity disposition, observation, inspected extra sources,
# and specific archival follow-up. These are not exhaustive negative findings.
HOLDS = """1|340|ba358c2b-d271-5309-8790-d1c59b4e2767|Mary E. Hohenthal / Mary Hohenthal|0|unresolved|The Manchester search combines names from neighboring items. The nearby Mary E. in the 1943 issue has another surname, and the separate Hohenthal item is not this person's work.|manchester|Find full name, wartime locality and appointment.
2|340|2faebf5e-8531-5a40-a986-3e48ec5d7ace|Sherwood Hoidale / S. Hoidale|1|probable|An exact-name May 1941 Army lead has no match to the protected index field. The Minnesota council papers name Einar Hoidale, not Sherwood; no service or work is assigned.|hoidale|Verify branch and the original identifier or find a wartime assignment with full name.
4|341|5e6e9c6d-ae95-540c-bc37-8802995dc3a0|Ralph C. Holberg / Ralph Holberg|1|ambiguous|The March 1943 Army namesake is unlinked. The obituary and later bar article do not date a prewar legal role or connect the filing to a specific person. Stanley's wartime evidence does not identify Ralph.|bar ralph|Compare original appointment and protected field before attaching earlier work.
10|341|9d1dbbfe-29fc-5366-80f4-20d957850b24|Charlotte R. Holbrook / Charlotte Holbrook|0|unresolved|Wartime and college discovery yielded no dated employer linked to the exact middle initial. Academic namesakes without a wartime bridge are not assigned.|-|Verify full name, locality and appointment.
11|341|7793535a-5532-57d0-bc51-3cf4dfcd4312|F. E. Holbrook / F E Holbrook|0|unresolved|Initials and surname searches did not establish an expansion or protected comparator; similar names do not establish a branch.|-|Use original signature and grade to find an attested full name.
12|341|d11efad7-e2ed-5f36-97ec-de6cc9de054d|Annette E. Holcomb / Annette Holcomb / Annette Holcombe|0|unresolved|Spelling variants and personnel searches did not corroborate the exact indexed name and wartime appointment. Holcombe is a discovery spelling, not an attested alias.|-|Find full wartime name and work location for directory research.
14|341|e614ab0d-7b5e-5c66-96dd-04749aa81c5f|William N. Holcomb / William Holcomb / William N. Holcombe|1|ambiguous|The Army exact-name lead is from December 1945 and unlinked. A Marine casualty list names William McKinley Holcomb, not William N. Neither supplies an earlier affiliation.|usmc|Verify protected field and branch before picking a source record.
17|341|d4864c73-170b-5b90-918a-7407ed07175e|Francis A. Holden / Francis Holden / F. A. Holden|1|ambiguous|The exact Army name has the protected value on the adjacent Arthur F. Holden filing, not this unnumbered line. No code is transferred and no names or entities merged.|-|Compare both jackets and dated Army papers for independent corroboration.
18|341|12339daf-1bd6-58f5-b13e-292733923176|Frederick T. Holden / Fred T. Holden / Frederick Holden|0|unresolved|The exact name is absent from the Army comparison. Wartime Holden hits with other initials and a separately documented architect do not identify the indexed person.|-|Find expanded name and a dated wartime assignment.
20|341|b65624af-13d2-5e5d-af39-a27cdb2a78f8|Ross G. Holden / Ross Holden|0|unresolved|Directory and government discovery do not corroborate a dated job. The distinct Grenville Ross Holden evidence is not assigned by reversing his names.|-|Determine full name from the original file before applying agency records.
21|341|3e0d8b9d-9c73-57f1-9aa1-a41a86f0e514|Ruth W. Holden / Ruth Holden|0|unresolved|Namesake and directory leads do not substantiate the W initial plus an OSS or employment connection. A property mention is not a job.|-|Find full name, locality and wartime appointment.
25|341|075fc8d4-cf80-51fe-91bc-7b87a3c40c23|Carolyn J. Holdway / Carolyn Holdway / Caroline Holdway|0|unresolved|Distinctive-name searches did not corroborate a dated job or wartime appointment. Caroline is not adopted as an attested spelling.|-|Find the original signed name and work locality.
28|341|830280c3-a2cc-5b28-8d82-31bd742afc43|Rita B. Holladay / Rita Holladay / Rita Holliday|0|unresolved|Wartime and institutional searches do not establish the middle initial, an alias or earlier work. Other Holladay entries are not assigned by surname.|-|Find work locality, middle name and second identifier.
29|342|3a9c3f1a-6955-5884-b416-29a304b71dee|Maj. Charles M. Holland / Charles Holland|9|ambiguous|Nine exact Army name records are unlinked. Military name-only leads do not verify this major's branch or pre-OSS role.|-|Require two independent identifiers, preferably orders and a protected match.
30|342|5231b78c-7fe2-5633-a032-40ffa1669aef|Cleo A. Holland / Cleo Holland|0|unresolved|Later same-name hits and a newspaper lead using another middle initial do not establish earlier work or a match to this filing.|-|Verify full name and dated original appointment.
32|342|5d705834-52eb-5f4b-ad6f-f99677c954a1|Eleanor Holland / E. Holland|0|ambiguous|A 1942 publication names an Eleanor Holland as an Ohio Wesleyan student athletics officer. It does not link that student to this uninitialed filing; club office does not establish paid work.|theta|Obtain independent school or wartime locality evidence.
34|342|130b480d-3c41-5694-af84-3c562935df6d|John G. Holland / John Holland|5|ambiguous|Five exact Army name records are unlinked, and no dated locality bridge distinguishes the directory or military results.|-|Require two independent identifiers before applying any Army occupation.
35|342|5b53fc88-88df-5cae-8f93-2311aefcacf2|2nd Lt. Joseph E. Holland / Joseph Holland|4|ambiguous|Four Army name comparisons do not bridge the protected field. Older or differently ranked same-name service leads do not identify the indexed officer.|-|Verify commissioning papers and interpretation of the printed prefix.
37|342|954c3a28-2561-5692-89b1-01175625ac8e|Mabel L. Holland / Mabel Holland|0|unresolved|No corroborating Army or dated institutional source links the unnumbered entry. Modern namesakes are not wartime evidence.|-|Check full wartime name and original duty locality.
38|342|5e1e0a8b-ea64-578c-a064-286082f415aa|Ruth J. Holland / Ruth Holland|0|unresolved|Directory and archival discovery did not establish a dated connection to the J-initial filing. Differently initialed people are not accepted.|-|Use dated appointment or locality to check civilian records.
41|342|8ec7d4ce-98fa-5119-9105-19bb72516fc4|William L. Holland / William Holland|12|ambiguous|Twelve exact Army name records are unlinked. Later military results, including a Vietnam case, do not support an OSS-era biography for this line.|-|Require two independent wartime identifiers before assigning a role.
42|342|b1b0211c-6c24-53a2-ae85-31a5429fbe42|William J. Holland / W. J. Holland|17|ambiguous|Seventeen exact Army name matches are unlinked. Later naval or differently initialed results cannot establish this entry's identity or civilian job.|-|Verify first appointment, branch and independent identifier.
45|342|76de3c04-577d-554f-9c79-99d29f475855|Richard T. Hollander / Richard Hollander|0|unresolved|Recent same-name listings and wartime results with different given names lack independent corroboration. No work is assigned.|-|Check branch and original appointment, then look for a dated civilian directory.
46|342|bf61dd2a-d849-5a02-9de7-f62950d8b7b3|John S. Holliday / John Holliday / J. S. Holliday|1|ambiguous|One November 1943 Army name comparator is unlinked. John S. Holladay has a separate Army comparison and newspaper trail, neither of which establishes this spelling as an alias.|-|Verify full name and first wartime appointment from the original filing."""

MATERIALS = (
    ("manchester","https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1943-08-04.pdf",
     "Manchester Evening Herald, August 4, 1943","Manchester Historical Society","1943-08-04",
     "OCR vicinity includes a different Mary E.; no relevant employment",C),
    ("hoidale","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/00359.html",
     "Quetico-Superior Council records","Minnesota Historical Society",None,"Lists Einar Hoidale; not Sherwood",B),
    ("bar","https://www.alabar.org/assets/2014/08/The_Alabama_Lawyer_01-1994.pdf",
     "The Alabama Lawyer, January 1994","Alabama State Bar","1994-01","Later Holberg professional entries",C),
    ("ralph","https://www.legacy.com/us/obituaries/detroitnews/name/ralph-holberg-obituary?id=41604153",
     "Ralph Holberg obituary","The Detroit News; Legacy","2008","No prewar employer or OSS identity linkage",C),
    ("usmc","https://naval-history.net/WW2UScasaaDB-USMCbyNameH.htm",
     "World War II Marine Corps casualty list","Naval-History.net",None,"William McKinley Holcomb, not William N.",C),
    ("theta","https://www.gpbarchives.org/wp-content/uploads/2017/07/1942_September.pdf",
     "The Crescent, September 1942","Gamma Phi Beta Archives","1942-09","Alpha Eta, Ohio Wesleyan student organization",C),
    ("oss","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
     "OSS Detachment in Paris awards board proceedings","National Archives JFK Assassination Records Collection","1945",
     "104-10165-10120, Theater Commander's Certificate of Merit, Stanley M. Holberg",A),
    ("lawrence","https://slcha.org/wp-content/uploads/quarterly/SLCHA_Quarterly_v040_no4.pdf",
     "St. Lawrence County Historical Association Quarterly 40(4)","St. Lawrence County Historical Association",None,
     "About the Author, emeritus post; no earlier appointment date",B),
    ("statesman","https://oregonnews.uoregon.edu/lccn/sn85042470/1933-12-02/ed-1/seq-8/",
     "The Oregon Statesman, December 2, 1933","University of Oregon, Historic Oregon Newspapers","1933-12-02",
     "Image 8, Life in Siam article",C),
    ("albany33","https://oregonnews.uoregon.edu/lccn/sn96088460/1933-12-12/ed-1/seq-2.pdf",
     "Albany Democrat-Herald, December 12, 1933","University of Oregon, Historic Oregon Newspapers","1933-12-12",
     "Image 2, Presbyterian missionary work on return to Siam",C),
    ("albany45","https://oregonnews.uoregon.edu/lccn/sn96088460/1945-09-14/ed-1/seq-5/ocr/",
     "Albany Democrat-Herald, September 14, 1945","University of Oregon, Historic Oregon Newspapers","1945-09-14",
     "Image 5, Albany Woman's Brother Aids in Forming Thailand Underground",C),
    ("mission","https://pcusa.org/historical-society/collections/research-tools/guides-archival-collections/rg-268",
     "Kenneth E. Wells and Margaretta B. Wells Papers, RG 268","Presbyterian Historical Society",None,
     "Box 8, folder 1, Holladay photographs; mission context",B),
    ("secrets","https://znaci.org/00001/294.pdf","The Secrets War: The Office of Strategic Services in World War II",
     "National Archives and Records Administration; digital reproduction","1992",
     "Siam discussion; note 29 cites Holladay letter, RG 226, Entry 154, Box 133, File 2328",C),
)
JOHN_ID = ("The 1933 Statesman names the Rev. John S. Holladay in Siam. The Albany reporting independently links "
           "the minister and locality to wartime strategic services; a NARA-published study cites the former "
           "missionary's OSS correspondence. The Army comparison and separately filed Holliday are not used to identify him.")
JOHN_TIME = ("Two 1933 newspapers describe missionary work in Siam before his independently documented OSS service. "
             "The contemporary account names Presbyterian churches but does not establish the specific employing board, "
             "remuneration, tenure or exact move to OSS.")
STAN_ID = ("A wartime OSS board awards table names First Lieutenant Stanley M. Holberg with its Paris detachment. "
           "The distinctive exact name and explicit OSS context support the index identity. Unlinked enlisted material "
           "and variable OCR initials elsewhere in the proceedings do not prove his prior assignment.")


def build():
    index, army, *_ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 340–342",
             locator="Printed p. 212, original names and boxes",rights_notes="Protected fields withheld."),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; page 212 exact-name and protected comparison"),
    ]
    sources.extend(dict(source(P+k,u,t,None,r,d,l,q),access_date=DATE) for k,u,t,r,d,l,q in MATERIALS)
    people, attempts = [], []

    def review(row,box,pid,name,hits,ident,note,refs,step,status=None,rejected=0):
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,
                           research_status=status or ("requires_archival_review" if ident=="unresolved" else "needs_identity_review"),
                           manual_review_required=True,archival_review_priority="medium" if ident=="unresolved" else "high",
                           next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=(f"Printed p. 212/{row}, Box {box}: {name}; wartime or OSS and earlier work "
                                         f"discovery; {hits} Army name comparisons without an independent bridge."),
                             query_variant_type="page212_exact_and_variant_discovery_with_archive_referral",attempt_number=1,
                             started_at="2026-11-29T23:57:45-05:00",completed_at=DATE+"T00:03:00-05:00",
                             outcome="source_reviewed",sources_reviewed=2+len(refs),candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None,research_notes=note,next_action=action,
                             research_agent_version=VERSION))

    for line in HOLDS.splitlines():
        row,box,pid,name,hits,ident,note,checked,step=line.split("|")
        refs=() if checked=="-" else checked.split()
        review(row,box,pid,name,hits,ident,note,refs,step,rejected=len(refs))
    review(5,341,HOLBERG,"Stanley M. Holberg / Stanley Holberg",1,"high_confidence",STAN_ID,
           ("oss","lawrence"),"Seek original commission and first OSS date; do not backdate the later university role.",
           "requires_archival_review",rejected=1)
    review(27,341,HOLLADAY,"John S. Holladay / John Scott Holladay / Rev. John Holladay",1,"high_confidence",JOHN_ID,
           ("statesman","albany33","albany45","mission","secrets"),
           "Identify the specific mission board or hospital appointment and verify the first OSS date.",
           "occupation_only_found")
    people[-1]["name_variants"]=["John Scott Holladay"]
    attempts[-1]["research_notes"]=f"{JOHN_ID} {JOHN_TIME}"
    key=P+"mission-affiliation"
    org=dict(key=P+"presbyterian",canonical_name="Presbyterian mission in Siam",
             historical_name="Presbyterian churches' mission in Siam",organization_type="religious mission",
             sector="labor_nonprofit_and_religion",country="Thailand",
             normalization_notes="Descriptive affiliation; the responsible employing board and remuneration are not established.")
    aff=dict(key=key,person_id=HOLLADAY,organization_key=org["key"],occupation="Missionary",
             organization_name_as_found="missionary work for the Presbyterian churches",role_title="Presbyterian missionary",
             relationship_type="professional_affiliation",start_date="1933-12",date_precision="Two December 1933 observations only",
             country="Thailand",pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
             claim_confidence="high",source_quality=C,publication_status="published",research_notes=JOHN_TIME)
    claim=dict(key=key+"-claim",affiliation_key=key,person_id=HOLLADAY,claim_type="other_pre_oss_affiliation",
               claim_text="John S. Holladay was doing Presbyterian mission work in Siam, now Thailand, by 1933.",
               evidence_paraphrase=JOHN_TIME,identity_match_assessment=JOHN_ID,temporal_assessment=JOHN_TIME,
               source_quality=C,claim_confidence="high",publication_status="published",match_notes=JOHN_ID,
               sources=[dict(source_key=P+k,support_type="supports" if k in ("statesman","albany33") else "context_only")
                        for k in ("statesman","albany33","index","albany45","mission","secrets")])
    board=dict(key=P+"holberg-identity",person_id=HOLBERG,claim_type="identity",
               claim_text="A wartime OSS awards record names First Lieutenant Stanley M. Holberg with its Paris detachment.",
               evidence_paraphrase="The award table lists two wartime posts, not an earlier employer or assignment.",
               identity_match_assessment=STAN_ID,temporal_assessment="Wartime OSS service; no earlier affiliation assigned.",
               source_quality=A,claim_confidence="high",publication_status="published",match_notes=STAN_ID,
               sources=[dict(source_key=P+"oss",support_type="supports"),dict(source_key=P+"index",support_type="context_only")])
    return dict(bundle_version=VERSION,reviewer="Before OSS page 212 closing reviewer",sources=sources,
                organizations=[org],person_updates=people,research_attempts=attempts,affiliations=[aff],claims=[claim,board])


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
