"""Recheck Box 550 using the pinned Army corpus and a separately matched MIS registry."""
import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import subprocess
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD
from scripts.generate_batch1284_box545_recheck import SCHOOL

DATE = "2026-12-02"
BOX = 550
OUT = ROOT / f"research/evidence-box550-recheck_batch-1289_{DATE}.json"
MIS = "https://java-us.org/wp-content/uploads/2023/09/7.pdf"
MIS_SHA = "1fb51a1d9a12018643858aa00985b4a47f1aa537771b3193d24926f7ebab5124"
NPS = "https://home.nps.gov/miss/learn/historyculture/langschool.htm"
ORDER = "https://www.historyofjapaneseinny.org/wp-content/uploads/2024/05/OFFICE-OF-STRATEGIC-SERVICES-1.pdf#page=11"
GROUP = "https://ossog.info/personnel.html"
HONOLULU = "https://archives.starbulletin.com/2001/04/06/features/records.html"
MIS_COMPILERS = "Seiki Oshiro, Paul Tani, Mitzi Matsui and Grant Ichikawa"

CASES = {
    (336,44): Case("Jacqueline I Nadelhoffer",(0,0,0),"unresolved",ARCHIVE,
        "The printed initial is I. CAF-5 indicates a classification, not an earlier office or job. Exact and alternate-name searches did not supply a dated link.",
        "Get the signed name, alternate surname if recorded, appointing office and earlier employment."),
    (336,45): Case("Thomas G Nader",(0,0,0),"unresolved",ARCHIVE,
        "The rank field contains a number, not a demonstrated grade. The comparison-only padded field has no Army hit. Do not infer a rank, unit or employer.",
        "Inspect the signed jacket for field placement, branch, name and predecessor employment."),
    (336,46): Case("Harry C Nadler",(1,3,1),"ambiguous",IDENTITY,
        "One literal Army record agrees on C and three omit the initial. The unranked filing has no protected reference; the candidate lacks corroboration.",
        "Identify full middle name, first appointment and previous work from the original."),
    (337,1): Case("Martin Nadler",(3,0,0),"ambiguous",IDENTITY,
        "Three literal Army records give this common name. Pvt and no protected reference cannot select one or establish a workplace.",
        "Request signed expanded name, service reference and earliest unit or pre-service work.",("hq",)),
    (337,3): Case("Elayne D Naftalin",(0,0,0),"unresolved",ARCHIVE,
        "The index gives Elayne D with neither grade nor reference. Alternate spelling and dated occupation searches supplied no independent person-level link.",
        "Get signed name, earliest appointing office and any earlier work."),
    (337,4): Case("Gary H Nagai",(0,0,0),"unresolved",ARCHIVE,
        "The literal Army band and exact-name military registry check supplied no confirmed match. The unranked filing does not identify a unit, school or employer.",
        "Check full name, any original-language spelling, and signed service or civilian appointment.",("mis-legend",)),
    (337,5): Case("Calvin H Nagel",(1,0,0),"ambiguous",IDENTITY,
        "One Army record agrees on the initialized name, but the eligible exact field yields no hit. A namesake's Army service or business history cannot be attached on that basis.",
        "Confirm full signed reference, middle name and enlisted posting before identifying previous work.",("hq",)),
    (337,6): Case("Nicholas J Nagel",(0,0,0),"unresolved",ARCHIVE,
        "There is no literal Army band and no independently matched period affiliation. Modern namesakes do not help identify the unranked wartime filing.",
        "Obtain signed full name, agency or unit, wartime date and earlier work."),
    (337,8): Case("Catherine G Nagle",(0,0,0),"unresolved",ARCHIVE,
        "The index prints P-1, not a job title. Catherine or Katherine variants did not link a workplace or prior role to this filing.",
        "Request the civilian appointment and earlier employer with the signed name and grade."),
    (337,10): Case("Henry S Nagler",(0,0,0),"unresolved",ARCHIVE,
        "The exact protected comparison and literal Army-name band have no hit. The printed T-5 grade alone cannot identify a predecessor unit or workplace.",
        "Obtain the original service reference, earliest unit and named civilian work.",("hq",)),
    (337,11): Case("Charles Nagy",(24,0,0),"ambiguous",IDENTITY,
        "The unranked name has 24 literal Army returns and no usable protected field. Hungarian and Anglicized name variants do not establish a match to a particular candidate.",
        "Get full signed name with language variants, wartime office and appointment date."),
    (337,15): Case("Kashumi Nakagawa",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Kashumi, not Kazumi or Kasumi. These are exploratory searches only; no rounded spelling or namesake provides a reliable employer.",
        "Identify signed spelling, original characters if recorded, and earliest work or appointment."),
    (337,16): Case("Alice K Nakajima",(0,0,0),"unresolved",ARCHIVE,
        "The unranked filing lacks a protected field. Exact and incomplete-name searches in Army and archival material did not establish an independent workplace or institutional bridge.",
        "Find signed full name, wartime agency or unit, and dated preceding work.",("mis-legend",)),
    (337,17): Case("Albert K Nakamura",(0,0,1),"unresolved",ARCHIVE,
        "The sole compatible first/last-name Army record has a different middle initial. The printed P-2 classification does not establish earlier employment.",
        "Identify signed full name, civilian appointment and prior employer; keep other Nakamuras separate.",("mis-legend",)),
    (337,19): Case("Chaste Y Nakamura",(0,0,0),"unresolved",ARCHIVE,
        "The render reads Chaste Y. Proposed expansions or OCR fixes are not documented variants and do not link this unranked entry to a named employer.",
        "Obtain signed name and any original characters or alias, first assignment and earlier work.",("mis-legend",)),
    (337,21): Case("Edward S Nakamura",(0,0,5),"probable",IDENTITY,
        "The reviewed April 1945 OSS travel order gives Edward Nakamura without a middle initial. The MIS registry lists several Edward Nakamura entries with other middle names or initials; none establishes this identity or earlier work.",
        "Use the original civilian appointment and signed middle name to connect or reject the travel-order lead.",("travel","mis-113")),
    (337,24): Case("George K Nakashima",(0,1,2),"ambiguous",IDENTITY,
        "The registry's George H. entry and its George Nakashima DLI 1952 entry do not establish the printed K or the earlier identity. Biography of a prominent namesake is not a bridge to OSS.",
        "Identify the signed full name, wartime appointment or service reference before assigning study or an employer.",("mis-116",)),
    (337,27): Case("James N Nancarrow",(0,0,1),"unresolved",ARCHIVE,
        "The exact Army field has no hit and the only literal name band entry differs on the middle initial. The printed T-5 grade does not match an independently identified unit.",
        "Compare the original reference and signed full middle name, then seek military or civilian predecessor work.",("hq",)),
    (337,28): Case("Gust Nanos",(0,0,0),"high_confidence",ARCHIVE,
        "The previously linked OSS roster lists T/5 Gus Nanos in Greek Group VII; rank and uncommon name agree. This is an OSS assignment, not a predecessor. Neither the exact Army field nor the literal name band gives an earlier record.",
        "Obtain unit or civilian history before OSS from the original and identify the earliest Army or OSS order.",("group","hq")),
}

# Name, name band, exact card date/code, visual codebook image and civilian category.
CARDS = {
    (336,43): ("Joseph E Nadeau",(5,2,28),"040343","316",172,"General farmhand"),
    (337,2): ("Donald P Naetzker",(1,0,0),"161044","992",304,"Student"),
    (337,12): ("Harold E Nail",(1,1,1),"170744","475",173,"Machinist"),
    (337,13): ("Robert J Naismith",(1,0,0),"270642","776",175,"Inspector, not elsewhere classified"),
    (337,18): ("Charles M Nakamura",(1,0,1),"120543","057",171,"Athlete, sports instructor, or sports official"),
    (337,23): ("Errol M Nakao",(1,0,0),"240343","137",171,"Stenographer or typist"),
    (337,25): ("Joe H Nakata",(1,0,0),"180841","318",172,"Poultry farmhand"),
    (337,26): ("Peter T Namkoong",(1,0,0),"140245","068",171,"Semiprofessional occupation, not elsewhere classified"),
}
# PDF image, entry number, name fragment, site, class notation and locator suffix.
MIS_MATCHES = {
    23: (116, 5868, "Nakao Errol M", "Camp Savage", "Sav43-07", "July 1943"),
    25: (117, 5920, "Nakata Joe H", "Fort Snelling", "Snel44-08", "August 1944"),
}
PADDED = {(336,45)}
UNMATCHED = {(337,5),(337,10),(337,27),(337,28)}


def validate_registry(db,registry):
    if sha256(registry.read_bytes()).hexdigest()!=MIS_SHA:
        raise ValueError("The MIS registry object changed; visually re-review it before reusing the evidence.")
    registry_text=subprocess.check_output(["pdftotext","-layout",str(registry),"-"]).decode().split("\f")
    checks={**MIS_MATCHES,18:(113,5734,"Nakamura Charles","Camp Savage","Sav44-02","February 1944")}
    for row,(img,ref,name,_,notation,_) in checks.items():
        line=[l for l in registry_text[img-1].splitlines() if re.match(rf"\s*{ref}\b",l)]
        private,=db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=337 AND source_row_number=?",(row,)).fetchone()
        if len(line)!=1 or name not in " ".join(line[0].split()) or notation not in line[0]:
            raise ValueError(f"Recheck MIS named row at page 337/{row}.")
        observed=re.findall(r"\b[0-9]{8}\b",line[0])
        if len(observed)!=1 or (observed[0]==private)!=(row in MIS_MATCHES):
            raise ValueError(f"Recheck private registry correspondence at page 337/{row}.")


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("The original 27 one-log Box 550 dispositions changed.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,336,337,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|PADDED|UNMATCHED:
        raise ValueError("Recheck eligible Box 550 service references.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],"enlistment")] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {k}.")
    names=[]
    for p,r,l,f,m,loc,rank in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,rank_raw FROM source_records WHERE box_number=?""",(BOX,)):
        if (p,r) not in selected:
            continue
        if loc!="230/86/37/04" or ((p,r) in PADDED and not re.fullmatch(r"[0-9]{7}",rank or "")):
            raise ValueError(f"Recheck printed location or unusual rank field at {(p,r)}.")
        names.append(((p,r),l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck pinned Army corpus or literal name bands.")
    for k,c in bands.items():
        expected=CARDS[k][1] if k in CARDS else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army-name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1289-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,43 if page==336 else 1,BOX),locator=f"Printed p. {page}, selected Box 550 cells"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; eight exact name and protected field crosswalks"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; Army card date and civilian code fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI July 1941; formal OSS establishment June 13, 1942",A),
    ]
    orgs=[]
    if page==337:
        docs.extend([
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives and Records Administration",None,"Box 100; branch and surname ranges, not individual inspection",A),
            source(p+"mis-legend",MIS+"#page=1","Military Intelligence Service Registry Merged (alphabetical)",MIS_COMPILERS,
                   "Japanese American Veterans Association",None,"Image 1, Z denotes MISLS students and the three school sites",B),
            source(p+"mis-113",MIS+"#page=113","Military Intelligence Service Registry Merged (alphabetical)",MIS_COMPILERS,
                   "Japanese American Veterans Association",None,"Image 113, entry 5734 and Edward entries; unlinked namesake records",B),
            source(p+"mis-116",MIS+"#page=116","Military Intelligence Service Registry Merged (alphabetical)",MIS_COMPILERS,
                   "Japanese American Veterans Association",None,"Image 116, entry 5868; Sav43-07, exact name and protected reference verified",B),
            source(p+"mis-117",MIS+"#page=117","Military Intelligence Service Registry Merged (alphabetical)",MIS_COMPILERS,
                   "Japanese American Veterans Association",None,"Image 117, entry 5920; Snel44-08, exact name and protected reference verified",B),
            source(p+"nps",NPS,"Fort Snelling: Breaking the Code",None,"National Park Service",
                   None,"Camp Savage and the August 1944 move of the same school to Fort Snelling; no person-specific OSS transfer",B),
            source(p+"travel",ORDER,"Invitational Travel Orders, Shipment IJ-B857-HY","Office of Strategic Services, HQ and HQ Detachment",
                   "History of Japanese in New York digital documents","1945-04-30",
                   "Image 11, previously reviewed civilian roster, Edward Nakamura without middle initial",A),
            source(p+"group",GROUP,"Office of Strategic Services Operational Groups: Personnel","OSS Operational Groups project","OSS Operational Groups",
                   None,"Greek Operations, Group VII, T/5 Gus Nanos; existing wartime identification only","C_reputable_contemporary_or_scholarly"),
            source(p+"honolulu",HONOLULU,"Nisei songs catch new ears","John Berger","Honolulu Star-Bulletin","2001-04-06",
                   "Club Nisei review names Errol Nakao in a postwar recording context; not earlier work","C_reputable_contemporary_or_scholarly"),
        ])
        orgs=[existing_org(db,p+"school",SCHOOL),existing_org(db,p+"army-org",ARMY_ID)]
    for img in sorted({card[4] for k,card in CARDS.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}, checked civilian category"))
    prior=lambda row: 3 if page==336 and row<46 else 1
    cases={r:(c.name,BOX,OLD,prior(r),c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,_,entry,code,img,label) in CARDS.items():
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        note=f"The indexed name and nonshared protected reference match the Army enlistment card dated {day}."
        identity="high_confidence"
        follow="Find the named employer or school and its dates, and verify the first OSS posting."
        ctx=["army","tech","timeline",f"code-{img}"]
        roles=[]
        early=(page,r)==(337,25)
        if (page,r)==(337,18):
            note+=(" A Charles Nakamura appears in the MIS registry without middle initial M and with a different protected reference. "
                   "The training entry was not attached.")
            ctx.append("mis-113")
        if early:
            roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                f"Enlistment recorded {day}","documented_prewar",f"The matched Army card records Joe H. Nakata's enlistment on {day}.",
                "Enlistment predates formal OSS but not COI. This does not establish his final unit before OSS or a direct transfer.",
                ("army",),("tech","timeline"),start=day))
        if page==337 and r in MIS_MATCHES:
            im,ref,_,site,notation,month=MIS_MATCHES[r]
            identity="confirmed"
            note+=f" The separate MIS registry independently matches the exact full initialized name and protected reference at {site}."
            roles.append(result("school","Military Intelligence Service Language School",f"{site} class member","military_assignment","high",B,
                f"Registry class notation {notation} ({month})","temporal_relation_uncertain",
                f"The Military Intelligence Service registry lists {name} as a student in the {site} class marked {notation}.",
                "The date is a registry class label, not the personal start, graduation, or OSS transfer date. The sequence relative to the person's first OSS assignment is not established.",
                (f"mis-{im}",),("mis-legend","nps","army","timeline"),location=(site,"Minnesota","United States")))
            ctx.extend((f"mis-{im}","mis-legend","nps"))
            follow="Obtain the training and OSS assignment orders to establish individual chronology, and find the named civilian workplace."
            if r==23:
                note+=" The later Honolulu recording review is not evidence of pre-OSS musical work."
                ctx.append("honolulu")
        kind="student" if code=="992" else "unknown"
        roles.append(result(None,None,label if kind=="student" else f"{label} (Army civilian category)",kind,"medium",A,
            f"Recorded {day}","documented_prewar" if early else "temporal_relation_uncertain",
            f"The matched Army card records category {code} for {name}: {label.lower()}. No workplace or school is named in this field.",
            ("The recording date is before formal OSS creation, but the card does not name a workplace or give dates of work." if early else
             "The recording date is after OSS creation; it does not establish dates of work or study or its relationship to the first OSS assignment."),
            ("army",f"code-{img}"),("tech","timeline")))
        status=TEMPORAL if page==337 and r in MIS_MATCHES else OCCUPATION
        cases[r]=(name,BOX,OLD,prior(r),identity,status,None,note,f"Box {BOX}: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 550 documentary recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, literal and eligible protected Army comparison, period work or training and official-source review.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Army literal name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial; records, not unique people.",
                 rejection_reasons=cases[r][7])
    for u in out["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority in {"high","critical"}:
            u["archival_review_priority"]=priority
    return out


def build(db,archive,registry,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_registry(db,registry)
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (336,337))
    left["bundle_version"]="b1289-box550-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[key].extend(right[key])
    return left


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--mis-registry",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.mis_registry,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
