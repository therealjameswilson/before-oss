"""Record the remaining page 233 outcomes, without resolving on name alone."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1143-p233-closing-"
OUTPUT = ROOT / "research/evidence-page233-closing_batch-1143_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

ROWS = (
    (1,376,"e2dcdb47-4b96-5b4d-8322-647e5fe66d15",I,"Floyd H Johnson and Floyd Herbert Johnson; exact Army comparison, wartime rosters and period occupational discovery",
     "No exact Army hit. The H. name is compatible with more than one regional record and none joins the original field to an earlier employer. Floyd L. is a separate entry.",
     "Verify the signed middle name, field label and an independently dated duty or workplace.",("army",)),
    (2,376,"0a424b3d-5ade-577a-b070-869e07ec51c6",I,"Floyd L Johnson, Floyd L Johnson Jr and Floyd Johnson; exact Army and official veterans-register checks",
     "No exact Army hit. The VA memorial documents a WWII Army lieutenant colonel under Floyd L. Johnson Jr. This index entry has no Junior suffix or grade; the memorial does not establish the connection.",
     "Read the signed suffix and official field and compare with a dated commission or duty record.",("army","va-floyd")),
    (4,376,"bba60a1f-3872-559e-a5fb-b0d9675d9dc9",I,"Frederick B Johnson, Fred B Johnson and Frederick Bancroft Johnson; period aviation and college leads",
     "A reconstruction based on a crash report names Major Frederick Bancroft Johnson; it does not identify him as the OSS index subject. The unnumbered entry has no rank, and the retrospective electronics employers are not earlier work.",
     "Confirm the full middle name, branch and service field in the filing before comparing the crash report and a dated college record.",("baldonnel",)),
    (6,376,"ca6d8eac-949d-5137-9402-c321564de3b4",I,"George Johnson without middle initial; prior official-source attempts, optional padded comparison, European aircrew and Norwegian and Far East OSS discovery",
     "No optional padded Army hit. The published account of a Captain George Johnson in the 788th Bombardment Squadron supplies a candidate only: flying support for OSS does not show this personnel filing or a dated OSS assignment for that pilot. Keep the initialed George records separate.",
     "Check the seven-character field type, grade, signed full name and service record in Box 376, then compare the candidate's squadron papers.",("army","pilot","ossrb")),
    (10,376,"f57f63ea-8fea-5c16-971c-137e712501e8",I,"Gertrude M Johnson, Gertrude Johnson and middle-name variants; wartime staff and regional records",
     "Later cemetery, biographical and institutional discoveries do not join this name and middle initial to a dated hiring office. No workplace was identified.",
     "Find the signed middle name and a recruiting or employment locality, then inspect a dated federal or local directory.",()),
    (11,376,"e7ac19b1-7543-5d4a-8aa3-7d3b55140772",I,"Harold D Johnson and Harold Johnson; WWII register and general orders, service and prewar work",
     "The military and same-name discovery results provide no independent link to this particular filing. The neighboring I. and L. names are separate.",
     "Check the signed D. expansion and whether any original order gives both the recruiting locality and a dated earlier assignment.",()),
    (12,376,"3b05da32-91f0-584a-a1ed-f2750a2c50ca",I,"Harold I Johnson, Harold Johnson and I. initials; wartime military rosters and civilian records",
     "The I. middle name is not expanded by the printed row. Located shorter-name and veteran leads do not verify the filed identity or earlier organization.",
     "Recover the signed middle name and an independent wartime posting or prior-work record before choosing a namesake.",()),
    (16,376,"b16dab8f-dcac-5c22-8883-8e7c1af23dec",I,"Corporal Harry W Johnson and Harry Johnson; exact Army field, general orders and namesake checks",
     "No exact Army field hit. The published wartime roster and later military namesakes do not establish the printed corporal grade and protected field together.",
     "Read the original entry for the field type, full name and service branch, and compare to a dated unit roster.",("army",)),
    (17,376,"7a485311-9d56-5bf6-a39a-cf9e14d60ba5",R,"Hedvig E Johnson, Hedvig Johnson and Hedwig Johnson; historical directories, declassified source and Scandinavian-language discovery",
     "The declassified document discovery was not available for the required name check. Directory and shorter-name discoveries do not independently verify the E. initial and wartime role. The spelling and nationality are not changed.",
     "Check the signed E. expansion, original language or hiring office, and identify the declassified document page before reuse.",()),
    (20,376,"6c802aa1-a6ff-513a-a6a5-baea4211ed5f",I,"Iver N Johnson, Iver Johnson and Ivar Johnson as a search-only variant; optional padded Army and Norwegian service discovery",
     "No optional padded Army hit. Military-history and earlier Nordic namesake results do not connect the signed N. name or establish national origin or a unit.",
     "Verify the signed spelling, original field length and dated service or recruiting locality in Box 376.",("army",)),
    (21,377,"a06ff4fb-5491-51ce-8658-e5494e8eee0f",I,"James H Johnson; first of two separately numbered Box 377 slips; wartime rosters and restored-prefix exception check",
     "The six-character field differs from the other James H. Johnson field. The optional restored-prefix scan gave no name-qualified candidate. Same-name military citations do not identify either filing.",
     "Read this cover's original field label and full middle name. Require an independent dated posting or employment record.",("army",)),
    (22,377,"54f03a2c-97df-5595-957d-ae9555adbd86",I,"James M Johnson and James Johnson; Army and federal intelligence records, contemporary occupation discovery",
     "The filing has no protected comparison field. Military histories and general namesake results do not join the M. middle name to a wartime appointment or earlier employer.",
     "Use the signed middle name, relevant locality and dated posting to distinguish this record from the adjacent James H. and N. rows.",()),
    (23,377,"15fd09fa-ebb6-59ec-8662-6c601ef4de8e",I,"James N Johnson and James Johnson; optional padded Army comparison, wartime roster and district records",
     "No optional padded hit. Infantry and district namesake records do not independently establish both the N. name and field. No occupation is attributed.",
     "Check field type and original N. expansion, then corroborate the date and locality of recruitment or earlier work.",("army",)),
    (24,377,"f487cfd3-d72f-5358-bf91-946cbd5a2525",I,"James H Johnson; second, differently numbered Box 377 occurrence; restored-prefix exception and federal military discovery",
     "No optional restored-prefix candidate met the name check. The two James H. identity fields differ. Later and earlier same-name military leads do not identify this filing or justify merging.",
     "Compare both signed covers and dates, then corroborate this row's separate field against a military or employment document.",("army",)),
    (25,377,"bc6edf4e-e67f-5a96-aa0f-bd5e616169a5",I,"Jeanne M Johnson, Jeanne Johnson and Jean M Johnson; WWII military and civilian office discovery",
     "Same-name memorial and obituary leads do not connect the original Jeanne spelling and M. name to a dated appointment. The possible Jean spelling is not verified.",
     "Recover the exact signed name and wartime hiring office or recruiting locality, then look for a prior-work statement.",()),
    (26,377,"64b2e2cb-574b-5c7e-8ad1-b67fa041b418",I,"John G Johnson, John Johnson; government and military namesake searches and period directory discovery",
     "Names in service rosters and directories do not confirm the G. name and filing, and a match to a generic John Johnson is not sufficient.",
     "Find the signed middle name and two period corroborators such as branch and dated post.",()),
    (28,377,"1a2a0dbf-aec8-5281-93a3-a939913c5f04",I,"John H Johnson, John Johnson and John Henry Johnson as a search-only variant; veteran register and wartime context",
     "The VA memorial and wider service discoveries provide same-name candidates, not a signed full-name and file match. No expanded middle name, branch or work history is established.",
     "Check the signed H. expansion, field and dated branch or hiring-office evidence; preserve the different indexed initials.",("va-john",)),
    (29,377,"7548af3c-6dd2-513e-b2ec-adfe5f75794e",I,"John N Johnson and John Johnson; WWII directories, exact-name service and wartime newspaper discovery",
     "The N. name and dated hiring or service record were not jointly corroborated. Nearby John entries and shorter-name military rosters cannot fill this gap.",
     "Obtain full signed name and a dated recruiting locality or posting, then trace any earlier work.",()),
    (31,377,"36140923-bfef-51e4-a76a-ac2792b66c6e",I,"Katherine B Johnson and Catherine B Johnson; WWII federal personnel and institutional records",
     "Later professional namesakes and broad wartime references do not identify this B. name. Neither a famous biography nor a later workplace licenses a wartime claim.",
     "Verify the signed spelling, middle name and dated recruiting office before comparing institutional records.",()),
    (32,377,"f03a9c1c-67fd-58b1-b631-93aa556fd214",I,"Kenneth R Johnson, Kenneth Johnson; exact Army crosscheck, official veterans register and prewar work",
     "No exact Army field hit. Same-name memorial discoveries provide no independent link between the R. name, the field and this index record.",
     "Verify the field type and signed middle name and obtain a dated branch or work reference before using a memorial match.",("army",)),
    (34,377,"05600d11-5501-504e-b371-f41258c70c78",I,"Laura p Johnson, Laura P Johnson and Laura Johnson; keep lower-case printed middle initial; period clerical and other employment discovery",
     "The source reads a lower-case p. Later and regional name leads do not independently corroborate the signed middle name or earlier occupation.",
     "Read the signed middle name and any recruiting-office or prior-work entry; keep the original printed spelling recoverable.",()),
    (36,377,"2c7aa6c3-6957-540b-96ad-c9aac9309af1",I,"Leslie W Johnson, Leslie Johnson; WWII service namesakes and occupational archives",
     "Same-name service and technical publications do not give a verified dated employment record for the W. name and this filing. No occupation or branch is inferred.",
     "Check the full middle name and a dated posting or original period workplace.",()),
    (38,377,"3389998d-6bc5-5dc8-a281-9b94d87a9ca5",I,"Lillian B Johnson, Lillian Johnson and period federal work discovery",
     "Later same-name documents and wartime directory leads do not independently identify the signed B. name or a 1940s assignment. No agency or role is attached.",
     "Find the full signed middle name and date or place of recruitment before checking a period employer.",()),
    (39,377,"0d247c7a-761a-5e4f-8b29-f695441cae7b",R,"Lossie P Johnson, Lossie Johnson and older local-record discovery; wartime occupation, official records and printed name",
     "A historical index lead with a shorter name does not establish that the same person appears here. The underlying record could not be fully inspected and supplies no verified dated wartime work.",
     "Identify the signed middle name, relevant period locality or recruiting office and a directly linked work or assignment record.",()),
    (40,377,"dd79ec82-0953-5d07-804d-66ebf88bb1bd",I,"Luther V Johnson and Luther Van Johnson as an unverified expansion; exact Army and wartime employment discovery",
     "No exact Army match. Earlier military and regional namesake leads do not authenticate the printed field or expansion of V.",
     "Read the original field and signed name, then compare period recruiting and occupational records before assigning a role.",("army",)),
    (41,377,"eea7669f-e83c-591b-bf8e-d787a35bd2f5",I,"Lyall E Johnson, Lyall Johnson and Lyle Johnson as a search alias; optional padded Army and Allied wartime records",
     "No optional padded Army match. Allied service and casualty discoveries do not verify the E. name or branch; no spelling correction or foreign affiliation is made.",
     "Verify the original field type and signed spelling, then seek an independently dated military or civilian record.",("army",)),
    (42,377,"77c4394e-748a-5cc8-944e-10fae7af4791",I,"Malcolm C Johnson Jr, Malcolm Johnson Jr and Malcolm Johnson; historical directories and wartime military discovery",
     "A recent professional namesake does not supply wartime evidence, and older directory leads do not establish the Junior suffix, full middle name and dated role together.",
     "Confirm signed suffix and middle name and require another period discriminator before assigning a workplace.",()),
    (44,377,"00c74c77-74f6-5dac-aa8c-0d3340ce1ffc",R,"Olga E Johnson, Olga Elizabeth Johnson and Olga Elisabet Johnson as possible search expansions; WWII civilian and regional source discovery",
     "Separate later household or foreign biographical names do not establish the E. expansion or a wartime link. No nationality or employer is assigned.",
     "Obtain full signed spelling and a dated recruiting or prior workplace record before selecting a possible expansion.",()),
    (45,377,"6c53cc47-0ab3-5960-9653-697905161c6d",I,"Oliver R Johnson, Oliver Johnson; exact Army, service-history and period occupational records",
     "No exact Army hit. Shorter-name military and historical lists do not establish the signed R. name, official field or prior service.",
     "Find the original field label, full middle name and an independently dated service or work record.",("army",)),
    (46,377,"dd2a321d-f291-5338-bb27-0c526f9cebdb",R,"Ophelia P Johnson and Ophelia Johnson; WWII federal work, regional directory discovery and same-name records",
     "A Florida memorial matches the name but not an independent wartime identifier. Later mentions cannot establish an earlier employer or dates for the indexed person.",
     "Confirm the signed P. name and recruitment location, then verify a named institution and dated relationship.",()),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 376–377",
             locator="Printed p. 233, individual source row and box"),
        dict(army,key=P+"army",access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; bounded exact, optional padding and optional restored-prefix comparisons"),
    ]
    refs = (
        ("va-floyd","https://www.vlm.cem.va.gov/FLOYDLJOHNSONJR/A83396C","Floyd L Johnson Jr's memorial page",
         "Department of Veterans Affairs, Veterans Legacy Memorial","Service panel: suffix, WWII Army service and LTC grade; not linked to index",A),
        ("va-john","https://www.vlm.cem.va.gov/JOHNHJOHNSON/2294580","John H Johnson's memorial page",
         "Department of Veterans Affairs, Veterans Legacy Memorial","Individual memorial, namesake only",A),
        ("baldonnel","https://www.ww2irishaviation.com/baldonnel.htm","Foreign aircraft landings at Baldonnel and Collinstown Aerodromes, 1935 to 1945",
         "WW2 Irish Aviation","January 1945 B-17 crash section; uses USAAF crash report and names Frederick Bancroft Johnson",C),
        ("pilot","https://historynet.com/brave-b-24-aircrews-smuggled-spies-into-enemy-territory-in-europe/",
         "Brave B-24 Aircrews Smuggled Spies Into Enemy Territory in Europe","HistoryNet","Article introduction identifies Captain George Johnson and the 788th Bombardment Squadron; namesake only",C),
        ("ossrb","https://www.ossreborn.com/files/Issue121.pdf","Final Missions","OSS Reborn",
         "PDF physical p. 9; the George Johnson crew is named but no identity field connects it to the personnel entry",C),
    )
    sources.extend(dict(source(P+k,u,t,None,p,None,l,q),access_date=DATE) for k,u,t,p,l,q in refs)
    people, attempts = [], []
    for row,box,pid,status,query,note,step,evidence in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status="unresolved" if status==R else "ambiguous",
                           identity_evidence=note,research_status=status,next_action=action,
                           manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=15 if row==6 else 1,started_at=DATE+"T06:54:45-05:00",completed_at=DATE+"T07:03:00-05:00",
                             query_text=f"Printed p. 233/{row}: {query}.",query_variant_type="individual_case_review",
                             outcome="source_reviewed" if evidence else "no_result",sources_reviewed=1+len(evidence),
                             research_notes=note+(" Consulted: "+", ".join(P+k for k in evidence)+"." if evidence else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 233 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
