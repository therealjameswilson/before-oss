"""Save the remaining first-review outcomes for all 29 page 235 cases."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1145-p235-closing-"
OUT = ROOT / "research/evidence-page235-closing_batch-1145_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Research outcomes, not evidence of absence. Frequencies concern only the
# pinned Army file, never the likelihood that two namesakes are the same person.
ROWS = (
    (1,379,"5bde1e6d-e973-5409-b0e5-fa22c239c2ff",R,"Mary V Johnston and Mary Johnston; wartime office-employment and period press checks",
     "The indexed name has no field or grade. The pinned Army file has no exact initialed name; shorter-name office notices and nonperiod leads do not independently supply the V. expansion or an office. No employment is assigned.",
     "Confirm the signed name and dated hiring office before consulting a corresponding civil-service record.",()),
    (2,379,"6d9e1d9f-ead1-5c3c-a7a7-aa29e91b76a4",I,"Ronald A Johnston and Ronald Johnston; optional restored-prefix, Army names, Navy leads and Duke soccer roster",
     "The optional restored-prefix check did not give a name-qualified hit. Two Ronald A. Johnston entries in the Army file have different fields. Duke's 1939 roster has Ronald Johnston without the A. or any bridge to this field; neither study nor service transfers.",
     "Read the original field label and signed full name and verify any dated recruiting or educational record.",("duke",)),
    (3,379,"12e4024a-6257-57a6-9db4-28fc0d03cfd2",I,"Warren R Johnston, Warren R Johnson as a separate spelling; military entries and period directory discovery",
     "Four same-name Army entries span distinct localities and dates. The unnumbered R. listing has no independent corroboration for one of these. The adjacent Warren L. row is a separate initialed identity.",
     "Require the signed middle name and locality or branch evidence before choosing an Army entry or earlier role.",()),
    (4,379,"2aa94942-f554-50e4-95ea-20d3ac548a84",I,"Warren L Johnston, Warren L Johnson as a search-only spelling; period regional and Army research",
     "Five same-name Army entries include observations from both before and after OSS was created. None can be selected without a further identifier. No Warren R. biography or job is transferred.",
     "Read the L. expansion, locality and independently dated service or civilian work in the source file.",()),
    (6,379,"d70c8e0a-526c-50f4-adc7-7a3c3c90ba58",I,"William Johnstone and William Johnston; wartime OSS and Allied liaison discovery, Army name frequency",
     "The Army file has 32 William Johnstone-name hits before distinguishing middle names. Allied search results for a man whose surname was Keswick do not identify this unnumbered Johnstone. No wartime branch or civilian work is assigned.",
     "Use the signed full name and dated nationality, branch or appointment from Box 379, then compare independent service and workplace records.",()),
    (13,380,"ff609b4e-91c3-5706-9039-90bfc1aaae68",I,"William T Jolly, William Jolly and William T Jolley; academic, wartime and Army discovery",
     "Two Army entries share the exact initialed name. The American School roster lists a William T. Jolly at Southwestern at Memphis in 1985–1986, not a dated prewar employer and not verified as this index subject.",
     "Find the signed full name and wartime locality and distinguish the people before seeking a dated employer.",("ascsa",)),
    (17,380,"d9fe5e43-acac-52ab-8422-56b31393dba4",I,"Harold J Jonas and Harold Jonas; exact Army field, March 1942 institutional document and 1940 city directory",
     "No exact printed-field Army hit. The exact initialed name in the March 1942 Post War World Council enclosure is listed with New York City, not a job or formal appointment. The Rochester directory's chief clerk entry is under another surname, so it gives no occupation for Jonas. The name-only Army entry does not match the printed field.",
     "Read the original cover, signed full name and prior-work statement. Corroborate the New York lead only with a dated appointment or employer record.",("berkeley","rochester")),
    (18,380,"661b964a-d218-5401-825f-d7a127e5c063",I,"Alfred J Jones and Alfred Jones; exact and uninitialed military and occupational discovery; distinct Alfred J Jonas row",
     "Six same-name Army entries supply no unique bridge to this unnumbered file. The separately indexed Alfred J. Jonas has a different surname and a documented sales category that does not transfer.",
     "Verify the signed surname and middle name, and require at least two independent distinguishing observations for common-name variants.",()),
    (19,380,"baf4485b-9504-5b12-8233-ad86b31e27c5",I,"Ann L Jones, Ann Jones and Annie Jones as a search-only variant; WAAC and employment discovery",
     "The Calverton burial transcription names a WWII Women's Army Auxiliary Corps veteran Ann L. Jones. Neither this transcription nor the sole same-name Army entry links a protected value or documented duty to the unnumbered OSS row. No rank or unit is assigned.",
     "Read the signed middle name, dated recruiting locality and military or civil-service marker before matching the veteran.",("calverton",)),
    (20,380,"d2324c50-4b49-53ec-9c30-fd45a48fdc03",I,"Aubrey F Jones and Aubrey Jones; exact Army name and optional restored-prefix, U.S. military memorial names",
     "No full initialed Army name and no name-qualified optional restored-prefix hit were found. WWII memorial entries for Aubrey D. and Aubrey W. use other middle initials. Nothing connects those assignments to this file.",
     "Confirm the original field type and F. expansion, then look for a separately dated branch or employer.",("bushnell",)),
    (21,380,"e7ef9c1c-0884-561e-b95b-b546484d4031",I,"Barney Jones; optional padded field, Duke rosters, Texas newspaper and division roster discovery",
     "No optional padded field hit; there are 14 Army entries before distinguishing middle names. The 1945 news story places a Corporal Barney Jones with the 36th Division's ordnance unit. The division's summer 1945 roster names Technician Fifth Grade Barney B. Jones under the 736th Ordnance (LM) Company. The 1939–1940 Duke rosters list a Barney Jones. No source connects either lead to the printed field or dates OSS intake; the leads are not merged.",
     "Compare the original field and signed full name with the division award order or personnel card; revisit Duke only with a second independent identifying link.",("duke","santaanna","texas-roster")),
    (22,380,"f0e93430-a4ce-541a-af59-cadf52558b70",R,"Betty R Jones and Betty Jones; wartime office and WAAC/WAVES discovery",
     "No exact initialed name in the Army file. The printed line supplies no grade, and the shorter-name military and clerical results do not corroborate the R. expansion. No branch or employer is inferred.",
     "Find the signed full name and dated intake office; compare both civilian and service records only after identifying the person.",()),
    (23,380,"aa7ff821-b110-5075-aec2-992a4e9a57b4",I,"Lieutenant Blain E Jones, Blaine E Jones and Blain Jones; optional padded field, Army names and 1945 officer register text",
     "No optional padded hit or exact printed-name Army hit. The bounded name text check of the 1945 Register did not show this lieutenant. Search variants do not establish a spelling correction, rank chronology, or military branch.",
     "Read the original signature and commissioning paper and verify the field's type before choosing a branch or posting.",("army-register",)),
    (25,380,"d578118a-0660-5828-80f5-c17d7ebcfdb2",I,"Clarence F Jones, Clarence Jones; Army name frequency and Urbana-Champaign period directory",
     "The 1938 Urbana-Champaign directory lists a Clarence F. Jones as a cook for Prehn & Babcock. There are also four exact-name Army entries. Without a signed F. expansion or locality for the unnumbered OSS filing, neither the cook's employer nor an Army observation is assigned.",
     "Verify the signed middle name and locality, then seek the directory subject in a dated hiring or service document.",("urbana",)),
    (26,380,"92498c9d-3ba0-5aa3-8b46-e1e9f3dbed15",I,"Clarence M Jones and Clarence Jones; optional padded field and Army names, prewar discography and wartime discovery",
     "No optional padded field hit; the Army file contains 17 matching initialed names. The pianist in the 1920s discography is not linked to the printed field. Neither an occupation nor a previously named branch is adopted.",
     "Find the signed M. expansion and field type and independently verify 1940s place and occupation.",("rust",)),
    (27,380,"6819c019-4295-57f6-8d18-df6dcaeb7bd7",I,"Donald A Jones and Donald Jones; optional padded field, Army name cluster and period enlistment and employment searches",
     "No optional padded field hit; 25 initialed matches in the Army file are not joined to this case. Neither uninitialed enlistment records nor later namesake material resolve the original A. identity.",
     "Confirm the field type and signed name, then require a dated matching locality and service or employer entry.",()),
    (28,380,"260ed332-f362-5a8c-8cb9-f78cfdf85f1a",I,"Dorothy M Jones and Dorothy Jones; Army names, wartime women's service and federal period press discovery",
     "Seven Army entries match the printed name without a shared field to link them. Abbreviated names and nonwartime directory results do not resolve this file or distinguish the adjacent Dorothy T. Jones.",
     "Find the signed M. name and wartime locality and verify any appointment from an independently dated record.",()),
    (29,380,"2d00e7ef-e8e9-5a9a-ac4a-577504a7fa1a",R,"Dorothy T Jones and Dorothy Jones; exact Army name, wartime directory and clerical work discovery",
     "No exact initialed Army name was found. Shorter name and later notices cannot corroborate the T. expansion or a wartime office. The adjacent Dorothy M. entry is not used to fill this history.",
     "Read the signed middle name and earliest hiring date, then compare known workplace or civil-service directories.",()),
    (30,380,"d4954fe6-0e41-55ab-b621-67926792a9d0",I,"Edna M Jones and Edna Jones; Army name comparison, Allied and U.S. regional wartime record discovery",
     "One Army name result is not linked by the unnumbered entry. The UK house-history source gives an exact-name namesake but does not establish an identity match or OSS role; nearby Edna D. is separate.",
     "Read the original signature and dated origin or recruiting office before evaluating the Army or overseas leads.",("llangollen",)),
    (31,380,"71d3eb84-35bf-56b9-a64c-e10c0d3a8022",R,"Edna D Jones, Edna Jones; Army names and 1936 Rocky Mount directory",
     "No exact initialed Army name was found. The 1936 directory gives an Edna D. in another person's entry, without an occupation of her own or a link to the OSS folder. No relative's job is transferred.",
     "Verify the signed full name and employment declaration or recruitment locality before researching an earlier job.",("rockymount",)),
    (33,380,"70e468f6-7181-5794-80fb-9eb41bf82024",I,"Edward C Jones and Edward Jones; optional padded field, Army name cluster, 1936 and 1942 Oranges directories",
     "No optional padded hit; the Army file has 47 exact initialed name matches. A company secretary named Edward C. Jones appears in East Orange directories in 1936 and 1942 for Crocker-Wheeler Electric. Neither directory establishes the indexed field, branch or staffing chronology; the named role remains a lead.",
     "Confirm the C. expansion and printed field type, and look for independently dated custody or work records from the East Orange lead.",("oranges36","oranges42")),
    (36,380,"d843ddd4-735f-55a3-993a-855c17950232",R,"Eve C Jones and Eve Jones; Army name check, earlier office and period press discovery",
     "The initialed name has no Army match; the shorter-name and later locality leads do not join a dated position to the index. No unverified middle name or job is adopted.",
     "Review the signed full name, hiring agency and locality, then check the earliest named workplace.",()),
    (37,380,"63293be5-9f42-5cd9-9a93-5890c5ce3f40",I,"Evelyn R Jones and Evelyn Jones; dated Army name, wartime civilian and periodical research",
     "The sole initialed Army row is a name-only lead. Period local notices and shorter-name institutional results do not confirm its number or locality for this unnumbered index case.",
     "Get a signed middle name and dated branch or civil-service appointment; compare the name-only lead after identifying another corroborating field.",()),
    (38,381,"48365f9f-d1a0-5e2f-9d4e-24de1484c385",I,"Captain Franklin W Jones, Franklin Jones and Frank W Jones; six-field restored-prefix, Army names, 1945 Official Army Register",
     "No name-qualified restored-prefix result. Six Army entries share the initialed name without proving the printed captain grade or field. The 1945 register's Frank W. Jones Jr. has a different field after comparing number formatting. No different rank or field is assigned.",
     "Verify the original officer field, signed name, suffix and dated commission before selecting a predecessor unit.",("army-register",)),
    (40,381,"08cc8fc4-2145-56cd-ab70-c693e741ac59",I,"George Jones and G Jones; wartime exact-name and archival newspaper discovery, Army name cluster",
     "The Army file has 940 matching surname and given-name records including initials. The Vernonia OCR result refers to Mrs. George Jones in a separate local notice, not an appointment for this person. The uninitialed row does not justify a namesake assignment.",
     "Check the signed name and obtain two independent links such as service branch and recruiting locality before selecting any record.",("vernonia",)),
    (41,381,"ad7c21a2-325a-59d4-be38-8bcc7d7626c0",I,"Gerald S Jones and Gerald Jones; three Army name results, wartime employment and postwar locality discovery",
     "Three Army entries in distinct localities share the initialed name but cannot be tied to the unnumbered filing. A later namesake business discovery does not establish prior work.",
     "Obtain the full signed S. name and independently dated branch or locality before looking for an earlier employer.",()),
    (42,381,"a103ff5d-bc7c-5062-b4ea-c29ec3152834",I,"Gwendolen Jones and Gwendolyn Jones; Allied and official wartime staff lists and exact Army name",
     "The London Gazette lists Gwendolen Mary Jones under Women's Forces in October 1943. The unnumbered OSS index does not supply a middle name, rank or field linking that entry. Spelling or nationality is not inferred.",
     "Check the signature and nationality, then verify a dated Allied or civilian appointment independently of the namesake Gazette entry.",("gazette",)),
    (43,381,"c23823c2-511d-5a8d-85d1-e47f7f17fe60",I,"Harold N Jones and Harold Jones; prewar and wartime Army candidates, press and occupational discovery",
     "Five Army records share the name, including postwar or demobilization-period entries. No additional signed identifier ties the unnumbered OSS listing to a particular branch or earlier workplace.",
     "Read the signed N. expansion and the dated intake form and reject later service unless it identifies the wartime subject.",()),
    (45,381,"08a791b5-de9a-5d9b-97ab-91216cdbcf6d",I,"Technical Sergeant Henry E Jones and T/Sgt Henry Jones; exact Army field, roster and WWII dates",
     "No exact field hit; the pinned Army data contain 28 same-name entries. The compared roster and memorial names do not verify this grade and printed field. No route into OSS or earlier occupation is assigned.",
     "Read the original field and dated Technical Sergeant order, then require a signed middle name or matching unit before tracing earlier work.",()),
)

SOURCES = (
    ("duke","https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/goduke.com/documents/2025/8/12/2025_MSOC_Media_Guide.pdf?timestamp=20250812043417",
     "2025 Duke Men's Soccer Media Guide","Duke Athletics","Duke University","2025","Printed p. 44; 1939–1940 roster names, no link to OSS",B),
    ("ascsa","https://www.ascsa.edu.gr/archives/uploads/ASCSA_AR_105_1985-86.pdf",
     "American School of Classical Studies at Athens: 105th annual report","American School of Classical Studies at Athens","ASCSA archives",
     "1986","Printed pp. 10–11, William T. Jolly and Southwestern at Memphis, postwar context only",B),
    ("berkeley","https://digicoll.lib.berkeley.edu/nanna/record/172770/files/cubanc6714_b013a16_0214.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0",
     "Post War World Council letter to President Franklin D. Roosevelt and enclosure","Post War World Council","The Bancroft Library, University of California, Berkeley",
     "1942-03-06","Digital record 172770, alphabetical enclosure entry under Jonas; locality but no job",B),
    ("rochester","https://www.libraryweb.org/rochcitydir/images/1940/1940q-r.pdf",
     "Rochester City Directory, 1940, Q–R section",None,"Central Library of Rochester and Monroe County","1940",
     "Rosser alphabetical listing; chief clerk lead is a different surname",C),
    ("calverton","https://www.interment.net/data/us/ny/suffolk/calverton/calverton-national-cemetery-records-johnston-jonke.htm",
     "Calverton National Cemetery records: Johnston–Jonke",None,"Interment.net transcription of cemetery data",None,
     "Ann L Jones entry, WWII WAAC and Army; no bridge to the filing",C),
    ("bushnell","https://www.interment.net/data/us/fl/sumter/florida-national-cemetery/records-jon-jyr.htm",
     "Florida National Cemetery records: Jon–Jyr",None,"Interment.net transcription of cemetery data",None,
     "Aubrey Jones entries with D. and W. names, not the index's F. name",C),
    ("santaanna","https://newspapers.swco.ttu.edu/bitstreams/f286a0ec-9200-4c89-bbe6-4c20aeda58e6/download",
     "Jones Boys From Texas Awarded Soldiers Medal",None,"The Santa Anna News; Southwest Collection, Texas Tech University",
     "1945-01-12","Printed p. 7; Barney Jones of the 36th Infantry Division, without indexed number or OSS link",C),
    ("texas-roster","https://texasmilitaryforcesmuseum.org/wp-content/uploads/2016/09/36thID-roster-part-1.pdf#page=6",
     "36th Infantry Division roster — WWII","36th Infantry Division Association","Texas Military Forces Museum",
     "1946","Part 1, PDF image 6, 736th Ordnance (LM) Company; summer 1945 snapshot, not a full membership record",B),
    ("army-register","https://archive.org/details/officialarmyregi1945unit",
     "Official Army Register for 1945","U.S. War Department","U.S. Government Printing Office; Internet Archive",
     "1945-01-01","Jones alphabetical entries; protected fields are not reproduced in the project",A),
    ("urbana","https://libsysdigi.library.uiuc.edu/OCA/Books2009-06/johnsonsurbanach/johnsonsurbanach1938love/johnsonsurbanach1938love.pdf",
     "Johnson's Urbana-Champaign, Illinois city directory",None,"University of Illinois Urbana-Champaign Library",
     "1938","Jones alphabetical listing; namesake listed as cook, no personnel-file link",C),
    ("rust","https://mainspringpress.org/wp-content/uploads/2026/01/RUST_JRR-6.pdf",
     "Jazz and Ragtime Records (1897–1942), sixth edition","Brian Rust","Mainspring Press",None,
     "Printed pp. 930–931; 1920s piano recording entries, not a link to the OSS index",C),
    ("llangollen","https://llangollenmuseum.org.uk/wp-content/uploads/StreetHistories/HallStreet.pdf",
     "Hall Street: street histories",None,"Llangollen Museum",None,"1939 register material with an Edna M Jones, relationship unproved",B),
    ("rockymount","https://ldsgenealogy.com/books2/hillsrockymountn1936hill.pdf",
     "Hill's Rocky Mount, North Carolina City Directory","Hill Directory Co.","Hill Directory Co.; digital reproduction",
     "1936","Jones alphabetical listings; another person's entry does not establish Edna D.'s occupation",C),
    ("oranges36","https://www.digifind-it.com/maplewood/data/city-directories/1936/1936_p12.pdf",
     "The Oranges Directory, 1936","Price & Lee Co.","Price & Lee Co.; Maplewood directory collection",
     "1936","Corporations, Crocker Wheeler Electric Mfg Co.; same-name secretary",C),
    ("oranges42","https://www.digifind-it.com/maplewood/data/city-directories/1942/1942_p5.pdf",
     "The Oranges Directory, 1942","Price & Lee Co.","Price & Lee Co.; Maplewood directory collection",
     "1942","Printed p. 220, Crocker-Wheeler Electric Mfg. Co.; same-name secretary",C),
    ("vernonia","https://oregonnews.uoregon.edu/lccn/sn99063854/1943-01-07/ed-1/seq-5.pdf",
     "Vernonia Eagle, January 7, 1943",None,"Vernonia Eagle; Historic Oregon Newspapers",
     "1943-01-07","Image 5; local notice unrelated to a nearby OSS reference",C),
    ("gazette","https://www.thegazette.co.uk/London/issue/36223/supplement/4728",
     "Supplement to The London Gazette, October 26, 1943",None,"The London Gazette",
     "1943-10-26","Issue 36223, p. 4728, Women's Forces; Gwendolen Mary Jones is a candidate only",A),
)


def build():
    index, army, _, _ = official()
    docs = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 379–381",
             locator="Printed p. 235; individual row and box in each research outcome"),
        dict(army, key=P+"army", access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; exact name counts, exact and optional reconstructed fields, not automatic matches"),
    ]
    docs.extend(dict(source(P+tag,url,title,author,publisher,date,locator,quality), access_date=DATE)
                for tag,url,title,author,publisher,date,locator,quality in SOURCES)
    people, attempts = [], []
    for row,box,pid,status,query,note,step,references in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid, identity_status="ambiguous" if status==I else "unresolved",
                           identity_evidence=note, research_status=status, next_action=action,
                           manual_review_required=True, archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=1, started_at=DATE+"T07:49:00-05:00", completed_at=DATE+"T07:57:00-05:00",
                             query_text=f"Printed p. 235/{row}: {query}. Pinned Army name and applicable index-field comparison.",
                             query_variant_type="individual_case_review", outcome="source_reviewed", sources_reviewed=2+len(references),
                             research_notes=note+" Consulted: "+", ".join(P+ref for ref in ("index","army",*references))+".",
                             rejection_reasons=note, next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 235 closing reviewer", sources=docs,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
