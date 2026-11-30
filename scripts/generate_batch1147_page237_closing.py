"""Individual archival requests for held and unresolved page 237 profiles."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-p237-close-"
OUT = ROOT / "research/evidence-page237-closing_batch-1147_2026-11-30.json"
I = "needs_identity_review"
R = "requires_archival_review"

# These are reviewed dispositions, not no-result-after-protocol decisions.
# Separate comparison-only aliases from official index spelling.
ROWS = (
    (2,383,"8a9833c7-81a9-5421-b856-b245988a90ad","unresolved",R,"Joyce A. Jopp; Joyce Jopp; Joyce A. Jop; period directory and obituary",
     "A Canadian notice for Joyce Mary Eleanor Jopp has different middle names; its much later nursing history does not document this indexed person's early work. The source PDF gives A. and no field for a service comparison.",
     "Check the signed A. expansion and wartime employment declaration; then search the identified locality.",("jopp",)),
    (3,383,"366f25ca-905a-5d93-b6cf-5951a01cc111","unresolved",R,"Basil J. Jordan; Basil Jordan; Jordan, Basil; Army enlistment and work notices",
     "A regional Army transcription returned a different surname for Basil with a different initial and other Jordan filings; it does not bridge this case. The printed six-digit field falls outside the page Army comparison. No branch or position is derived.",
     "Inspect the six-digit field label and signed name; search the resulting branch register and appointment date.",()),
    (5,383,"b9237925-1375-5f69-9fbe-cf87509cf6a7","ambiguous",I,"Henry D. Jordan; Henry Jordan; period church/municipal records and 1940 workplace discovery",
     "County, church and census discovery returned multiple Henry Jordans without an independently corroborated D. expansion or dated link to this index row. No rank or number provides a filter and a municipal reference is not evidence of employment.",
     "Find the signed middle name and recruiting locality, then verify the workplace in a period directory.",()),
    (6,383,"e4b7b223-27be-54c8-9adf-18a76003689e","ambiguous",I,"Jack E. Jordan; Jack Jordan; J. E. Jordan; wartime Army, promotion and occupations",
     "The optional seven-digit padded comparison found no Army hit. A later same-name biographical index gives neither verified OSS linkage nor a dated prewar role; the general-order discovery lead was not identified on a verified image.",
     "Check the protected field's printed label and the signed full name, then compare dated unit records.",("army",)),
    (7,383,"2cbbb0bf-56a4-5bc2-81a9-ae7e29205175","ambiguous",I,"James W. Jordan; Lieutenant James Jordan; J. W. Jordan; service rosters and prewar employment",
     "The original field is Lt with no number. Period and later indexes show same-name or abbreviated leads but no name, appointment and date combination joins one to this entry. A lieutenant label alone does not identify the unit.",
     "Match the signed W. expansion and original Lieutenant appointment to a date and branch.",()),
    (8,383,"853bef14-412f-5180-ab3e-28dd3ec6f569","ambiguous",I,"Julius F. Jordan; Julius Jordan; newspaper, burial indexes and occupation",
     "Julius Jordan notices and regional enlistment tables lack a corroborating F. expansion or documented connection to this row. No rank, field, place or employer is recoverable from the index alone.",
     "Read the original personnel statement for signed full name, employment or draft locality, and dates.",()),
    (9,383,"b8d8a366-366f-514a-b7e8-96182a809e3e","ambiguous",I,"Paul E. Jordan; Paul Jordan; P. E. Jordan; wartime service and pre-service employment",
     "No hit in the optional padded Army comparison. Searches return multiple Paul Jordan military and civilian leads, including same-initial names, but no matching original field and dated workplace. No namesake's service is used.",
     "Verify the original field and signed E. expansion before a prewar directory or unit search.",("army",)),
    (10,383,"2fe0642a-925a-548d-a76e-f5e66a1fe126","ambiguous",I,"Rudolf Jordan; Rudolph Jordan; Rudolf Jordan OSS; German archives and wartime employment",
     "The dominant German political namesake cannot be joined to this OSS personnel filing by name alone. No corresponding protected-field or agency appointment evidence was found. The optional padded Army comparison has no hit; do not infer allegiance, nationality or U.S. military service.",
     "Inspect Box 383 for the original field label and signed name before using civil or foreign records.",("army",)),
    (11,383,"bdbfdc74-83ce-5409-94fd-c774bdc41cfc","ambiguous",I,"Donald W. Jorgensen; Donald W. Jorgenson; Donald Jorgensen; wartime enlistment, cemetery and occupation",
     "There is no match to the exact eight-digit field in the pinned Army comparison. Later military or memorial references give no independent bridge for the Jorgensen/Jorgenson search variants or for a civilian job.",
     "Read the original index field and appointment; search the corroborated W. expansion and branch.",("army",)),
    (13,383,"b939b617-e541-5523-ab43-b5a7c2a5aab5","probable",I,"Reid Jorgensen; Captain Reid Jorgensen; Major Reid Jorgensen; Camp Shelby, 442nd and contemporary military press",
     "A May 1943 Hattiesburg American clipping names Captain Reid Jorgensen in the 442nd at Camp Shelby; a separate November 1945 Army school newsletter names Major Reid Jorgensen. The OSS filing gives no printed grade or field; neither independently links the 1943 posting directly to this folder or establishes OSS intake. The younger musician is not the wartime captain.",
     "Compare a signed duty history and a separate OSS appointment or dated transfer order before assigning the 442nd posting.",("reid1943","reid1945")),
    (16,383,"698c3488-7ef1-5181-ac4e-eb0e832e1593","ambiguous",I,"Oscar Jorgenson; Oscar Jorgensen; Army and state National Guard, period occupation",
     "The optional padded comparison recovered no Army hit. A North Dakota wartime unit lead and other same-name memorial and family-index hits do not match the protected field or a second dated identifier. No Guard affiliation is assigned.",
     "Read the original field and a corroborated recruiting place before distinguishing Oscar Jorgenson from the spelling variants.",("army",)),
    (19,383,"eb1ddc22-5df1-5db0-83a7-aef069de62e4","unresolved",R,"Esther Joseph; Esther M. Joseph as a discovery variant only; period directories and federal staffing",
     "The record gives neither initial nor field. The city directory discovery hit does not give an exact Esther Joseph entry in the section reviewed. Other short-name hits lack dated OSS and workplace linkage. No inferred initials or connection to the adjacent personnel are adopted.",
     "Find the signed legal name and wartime recruiting city in the original file before a local directory search.",("rochester",)),
    (20,383,"7cb1f16d-4db9-5cc8-b200-c0479ad6f866","unresolved",R,"Ethel H. Joseph; Ethel Joseph; wartime press and city employment directories",
     "The printed H. is legible. Uninitialed press and burial leads do not corroborate the H. expansion, locality or a dated pre-OSS occupation. No connection to the other Joseph entries is inferred.",
     "Read the signed H. expansion or other signed name and employment or first-assignment declaration.",()),
    (21,384,"2e905912-a4f3-5a25-a7d0-d050a0696971","ambiguous",I,"Jack A. Joseph; Jack Joseph; John Joseph as a discovery variant; wartime registration and employment",
     "Short-name records were not independently attributable, and Jack is not changed to John. The six-digit field is outside the Army comparison and the index does not identify the field’s branch or meaning.",
     "Read the signed full name and field label; verify a dated military entry or last workplace independently.",()),
    (23,384,"01186799-f78f-54a3-89cb-20a282930de5","ambiguous",I,"Roland Joseph; Joseph, Roland; Lieutenant Roland Joseph; French and Allied archives",
     "French defense catalog results repeatedly use Roland Joseph as given names with a different surname; they do not identify this unnumbered Lieutenant filing. The grade does not establish that the indexed person served in France or in a particular service branch.",
     "Use the signed surname, claimed branch and commission date from the original file as anchors before pulling an Allied file.",("shd",)),
    (24,384,"d1e48090-6ed6-5e9c-b642-a128189acb57","ambiguous",I,"William L. Joseph; William Joseph; Army and Foreign Service, wartime workplace",
     "Short-name wartime service and memorial discovery lacks verified L. expansion, dated workplace and linkage to OSS. The adjacent William M. filing is distinct and supplies no authorization to copy fields.",
     "Verify L. expansion, intake location and occupational line against a separately dated record.",()),
    (25,384,"7ecdeb80-f741-5a55-9701-0e37106deff3","ambiguous",I,"William M. Joseph; William Joseph; Army and Marine Corps discovery; period employment",
     "The optional seven-digit padded comparison has no hit. A general-order discovery lead was not verified on its page and no independent match linked a period workplace or unit to this filing; do not borrow data from William L.",
     "Inspect the original field label and signed middle name; corroborate any duty order before assigning a branch.",("army",)),
    (27,384,"344f1dda-22e6-5a52-9a98-fa9dd6bff319","unresolved",R,"Eleanor T. Joss; Eleanor Joss; Joss, Eleanor; 1940 directories and contemporary newspapers",
     "Directories and newspaper discovery returned separate Joss or Eleanor entries without the same initial and historical work context. No inference is drawn from a different Joss biography.",
     "Use the original signed T. expansion and date or city of intake to locate an independent employment document.",()),
    (33,384,"0c9bd4a5-bdc2-52bd-a049-3c48fb715c8f","unresolved",R,"Ruby M. Jowett; Ruby Jowett; Jowett and Jowet variants; Britain, Commonwealth and U.S. wartime discovery",
     "Several British and Commonwealth surname leads lack Ruby M. plus a contemporaneous link; a Jowett family mention is not identity or prior occupation. No maiden name or nationality is inferred.",
     "Inspect the original signed middle name and any nationality or workplace field; verify internationally if indicated.",()),
    (35,384,"f84ba25d-5713-5fb3-a192-050e28c94b46","unresolved",R,"Jane C. Joyce; Jane Joyce; Jane C Joyce; wartime newspapers and Washington directories",
     "The institutional and directory discovery does not independently join a Jane Joyce to the C. initial or this filed person's dates. The longer-name clue did not verify the exact match. No relative’s role or assumed clerical job is assigned.",
     "Read the signed C. expansion and campus or former workplace only if the intake document names one.",()),
    (36,384,"0d5fa7cc-a1a7-5fcc-acff-367d7384d3ec","unresolved",R,"Ricahrd E. Joyce; Richard E. Joyce as search alias; Private Richard Joyce; service rosters, newspapers and NARA Entry 214",
     "The rendered page prints Ricahrd and Pvt without a field. Richard is a search variant, not a spelling correction. Wartime surname leads and the separate RG 226 inventory do not verify the signed name, a match or a prior workplace. The neighboring Robert P. record is not a bridge.",
     "Read the signed name and private’s unit or original induction order, then check the prior work declaration.",("entry214",)),
    (39,385,"f27c0cd3-5dd1-5a86-b5f6-88fa31439070","ambiguous",I,"Thomas N. Joyce; Thomas Joyce; T. N. Joyce; wartime rosters and press",
     "A county Army transcription did not verify the Thomas N. clue; other Thomas Joyce leads lack the N. expansion or private field for corroboration. The nearby Thomas F. entry does not support a merger or transfer of civilian occupation.",
     "Verify the signed N. expansion and one other identifier, then review a separately dated appointment or former workplace.",()),
    (40,385,"06f76f2a-45f2-5da2-b148-af3bd9a58b1c","ambiguous",I,"Gloria M. Joyner; Gloria Joyner; wartime federal or Norfolk employment and obituary",
     "A cemetery transcription gives a matching initialed name but no link to 1940s OSS, intake or a job; later names and differently initialed records are not evidence. The printed record is unnumbered.",
     "Compare the signed M. expansion and wartime locality before checking directory or appointment records.",()),
    (41,385,"65f2b1b6-c6ed-5779-bc8a-1a7bb7e4819f","unresolved",R,"Verna Joyner; Verna Joiner as a discovery alias; prewar directory and employment",
     "Later names and surname-variant family-tree leads lack a matching wartime document. A postwar birth-year lead cannot identify a wartime personnel profile; no age, kinship or occupation is adopted.",
     "Find the signed given or middle name and wartime intake locality from the original file.",()),
    (45,385,"ad0edfaa-2c60-537a-8b0a-2faff25011b2","ambiguous",I,"Maurice Judd; Captain Maurice Judd; M. Judd; prewar press and Allied officer indexes",
     "A contemporary Oregon article's captain title belongs to a Girl Scout leader, not a wartime military commission. Other local references do not link their Maurice Judd to this filing; a later notice explicitly uses Junior. The six-digit field is outside the Army comparison.",
     "Compare the signed name, suffix and protected field against a dated Captain appointment or original personnel card.",("judd1933","judd1944")),
)


def build():
    idx,army,_,_=official()
    documents=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Boxes 383–385",
             locator="Printed p. 237, row and box specified for each case"),
        dict(army,key=P+"army",locator="Pinned Army comparison record; coverage and negative outcomes only"),
        source(P+"jopp","https://www.myborderland.com/obituaries/archives/08-2021/4",
               "Joyce Mary Eleanor Keating (Jopp)",None,"Borderland / local obituary archive","2021-08-16","Namesake only",C),
        source(P+"reid1943","https://442sd.org/learn/clippings/",
               "Lt. Jorgensen Promoted",None,"Hattiesburg American, archived by Sons and Daughters of the 442nd","1943-05-01",
               "Clipping title and dated report for Army candidate; not a link to the OSS index",C),
        source(P+"reid1945","https://downloads.densho.org/ddr-csujad-49/ddr-csujad-49-128-mezzanine-8d5f02efb8.pdf#page=3",
               "Yaban Gogai: Military Intelligence Service Language School newsletter",None,"Densho Digital Repository, ddr-csujad-49-128",
               None,"PDF image 3, Tokyo correspondent’s note naming Major Reid Jorgensen; candidate only",A),
        source(P+"rochester","https://www.libraryweb.org/rochcitydir/images/1940/1940q-r.pdf",
               "Rochester city directory, 1940, digitized excerpt",None,"Central Library of Rochester and Monroe County","1940",
               "Letter section returned in discovery; no qualifying person entry",C),
        source(P+"shd","https://www.servicehistorique.sga.defense.gouv.fr/ark/1172503",
               "Dossier individuel de personnel de Lehain, Roland Joseph","Service historique de la Défense",
               "Service historique de la Défense",None,"Different surname; representative rejection, not the indexed lieutenant",A),
        source(P+"entry214","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html",
               "Records of the Office of Strategic Services (RG 226): Entry 214","National Archives and Records Administration",
               "National Archives and Records Administration",None,"Separate inventory searched for the Joyce variant, not comprehensive personnel coverage",A),
        source(P+"judd1933","https://oregonnews.uoregon.edu/lccn/sn99063862/1933-09-21/ed-1/seq-4.pdf",
               "Sand Lily Girl Scouts Invite Mothers to Tea",None,"Gate City Journal via Historic Oregon Newspapers",
               "1933-09-21","Image 4, captain is a Girl Scout title for a different subject; candidate rejection",C),
        source(P+"judd1944","https://oregonnews.uoregon.edu/lccn/sn99063863/1944-03-02/ed-1/seq-3.pdf",
               "Nyssa Gate City Journal, March 2, 1944",None,"Gate City Journal via Historic Oregon Newspapers",
               "1944-03-02","Printed p. 3, basketball event treats the name as a local participant, not as an OSS officer",C),
    ]
    keys={s["key"] for s in documents}
    people,attempts=[],[]
    for row,box,pid,identity,status,query,rationale,step,refs in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=rationale,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        consulted=[P+x for x in ("index",*refs)]
        assert set(consulted)<=keys
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T09:02:00-05:00",completed_at=DATE+"T09:11:00-05:00",
                             query_text=f"Printed p. 237/{row}, Box {box}: {query}.",
                             query_variant_type="case_level_archival_handoff",outcome="source_reviewed",
                             sources_reviewed=len(consulted),research_notes=rationale+" Consulted: "+", ".join(consulted)+".",
                             rejection_reasons=rationale,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 237 closing reviewer",person_updates=people,research_attempts=attempts,
                sources=[dict(s,access_date=DATE) for s in documents])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
