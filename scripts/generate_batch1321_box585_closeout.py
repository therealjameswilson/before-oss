"""Recheck all 25 Box 585 filings and preserve proven and unproven chronology separately."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, PAGE, LOC = "2026-12-03", 585, 357, "230/86/38/02"
P = "b1321-p357-"
OUT = ROOT / f"research/evidence-box585-closeout_batch-1321_{DATE}.json"
PRIOR = ROOT / "research/evidence-page357-papouschek-parent-review_batch-733_2026-10-04.json"
NEXT_PRIOR = ROOT / "research/evidence-page357-parent-parker-review_batch-734_2026-10-04.json"
STUDY = "https://hs-culture.or.kr/data/site3/ebook/hbook40.pdf#page=161"
U,H,PROB,CONF,CF,CS = "unresolved","high_confidence","probable","confirmed","conflicting","conflicting_sources"
PARK, PARE, JESSE, EVAN = 33,22,29,41
CASES = {
    17:("Alice T Paquette",None,U,
        "The index has no grade or protected Army field. Same-name results do not supply a wartime bridge or dated work.",
        "Obtain signed full name, appointment and civilian chronology.",()),
    18:("Gaston J Paquette","T-5",H,
        "The exact nonshared Army field and indexed name align. The March 1943 card records a broad warehousing and materials-handling category, not a named workplace.",
        "Find the actual employer and first military and OSS orders.",()),
    19:("Joseph R Paquette",None,U,
        "No grade or protected Army field is printed. The name and initial alone do not attach an Army or civilian biography.",
        "Obtain signed full name, branch and earlier employment.",()),
    20:("Jean L Pardimene",None,PROB,
        "French records index Jean Lucien Pardimene and list Jean Pardimene in a Resistance network. They support a plausible candidate, but do not directly link the candidate to this OSS filing.",
        "Compare the French resistance dossier and OSS file; require a documented bridge before assigning a network or occupation.",("shd","french-network")),
    21:("Gastone Pardo",None,PROB,
        "Italian state and naval sources support a same-name officer candidate, but the grade and protected field are blank in the OSS index and no personal OSS link is documented.",
        "Establish whether the OSS file concerns the Italian naval officer; do not assume the contemporary rank refers to the indexed person.",("italy","vespucci")),
    PARE:("Joseph A Pare","1st Lt",U,
        "A zero-padded comparison reaches a same-name 1946 Army card. Padding and a post-OSS date do not establish the lieutenant’s wartime identity or career.",
        "Find signed commission and earlier assignments; retain the 1946 record as a rejected chronology lead.",()),
    23:("Jean P Parent","SP 1/c",U,
        "The printed grade is SP 1/c. The comparison-only padded field is empty; similar civilian and military names lack an independent bridge.",
        "Obtain a wartime muster or appointment with protected reference, specialty and dates.",()),
    24:("Robert E Parent","Pvt",H,
        "The exact nonshared Army card records February 1943 Army entry and a generic chauffeur and driver group. Neither the vehicle type nor an employer is specified.",
        "Find the signed work history and first posting; establish the subsequent transfer date.",()),
    25:("Dominick F Parenta","Pfc",U,
        "The exact Army comparison is empty. Dominic/Dominick and related surname results did not identify an authenticated predecessor.",
        "Obtain original enlistment, predecessor assignment and signed name.",()),
    26:("Aurelius Parenti",None,U,
        "Surname and spelling leads do not corroborate this unnumbered filing. Distinctive spelling alone is not a wartime bridge.",
        "Check the full signed civilian or Allied appointment and earlier work.",()),
    27:("Rufus S Paret",None,U,
        "No grade or protected Army field appears. Directory and historical surname results did not bridge the exact index identity.",
        "Find a signed middle name and earliest appointment before adopting a directory entry.",()),
    28:("Ernest L Paris","Sgt",H,
        "An exact nonshared name-matching Army card dates entry to February 1941 and records a combined chauffeur and driver category. The 1941 military entry precedes OSS, but does not identify the last Army post.",
        "Find the civilian employer and military orders between enlistment and OSS.",()),
    JESSE:("Jesse Paris","Pfc",CF,
        "The exact protected Army field reaches a different name. No date or occupation from that card is attributed to Jesse Paris.",
        "Compare original signed identification and file routing before assigning any Army card.",()),
    30:("Nelson B Paris","CPHOM",CONF,
        "The National Park Service identifies the same-name naval photographer in OSS wartime context. The padded Army comparison is empty and the NPS account does not date an independently documented earlier posting.",
        "Obtain naval muster and posting immediately before joining OSS; do not count OSS photography as prior employment.",("nps",)),
    31:("Johnny E Parish","Caf-5",U,
        "Johnny is printed, not John. The civilian grade does not identify a prior federal agency or work location.",
        "Find the signed CAF appointment and prior federal or private employer.",()),
    32:("Bernard H Parisky","T-5",H,
        "The exact nonshared Army card dates entry to October 1942 and records the official pharmacist category. The category names no employer or pharmacy.",
        "Check signed work history, dated posting and name of pharmacy or institution.",()),
    PARK:("Ki B Park","T/Sgt",H,
        "The exact nonshared Army card agrees with the name and records the same March 1943 entry date as the Hoengseong study’s Ki Buck Park, which links him to OSS. The card’s civilian teaching category corroborates the general occupation, not the teaching language or school.",
        "Find signed OSS and Army orders, any intermediate postings, and named schools or employers. Neither Los Angeles geography nor a leads-only roster identifies his Bible institute.",("park-study",)),
    34:("Susan B Park",None,U,
        "The shared surname does not connect this filing to Ki Buck Park. Same-name institutional leads did not establish wartime identity.",
        "Obtain signed full name, appointment or transfer, and dated workplace.",()),
    35:("Alton B Parker","Caf-11",U,
        "The CAF-11 classification is not an employer. The name does not justify attribution to the jurist Alton B. Parker.",
        "Check the civilian appointment and distinguish each plausible namesake using dated documents.",()),
    36:("Ann M Parker","P-2",U,
        "The printed grade is P-2. Ann/Anne and equivalent middle-initial results do not supply a matching wartime identifier and earlier workplace.",
        "Obtain the civilian service history and signed full name.",()),
    37:("Barbara B Parker","Caf-5",U,
        "The CAF-5 grade and name are insufficient to attribute a same-name biographical account.",
        "Find the original personnel appointment and dated previous employer.",()),
    38:("Blanche V Parker",None,U,
        "The index lists Blanche V without a grade or protected Army field. Matching initials in unrelated directory or obituary material are insufficient.",
        "Obtain complete signed name and personnel chronology; do not transfer later work backward.",()),
    39:("Charles S Parker","T/Sgt",U,
        "The exact Army comparison is empty. The academic botanist with matching initials has no corroborated bridge to this T/Sgt filing.",
        "Review original enlistment, specialty and appointment before attaching any institution.",()),
    40:("Dema Parker","Caf-4",U,
        "Dema and CAF-4 are legible. Similar names and spelling variants do not identify the earlier appointment.",
        "Find the signed personnel action, office and prior civilian role.",()),
    EVAN:("Evan J Parker Jr.","Capt",H,
        "Cornell class notes and the Texas Tech interview catalog reinforce the earlier student and later OSS chronology. They do not establish his initial Army posting or a job with Parker Pen; later work is not pre-OSS evidence.",
        "Find signed first Army and OSS orders and evidence of civilian work, if any, after college. Preserve Cornell as education, not an employer.",("ttu","cornell","evan-context")),
}
MATCHES = {
    18:("name_agrees","040343","588","enlistment"),
    PARE:("name_agrees","160446","324","enlistment"),
    24:("name_agrees","270243","736","enlistment"),
    28:("name_agrees","240241","736","enlistment"),
    JESSE:("name_conflict","050842","306","enlistment"),
    32:("name_agrees","101042","025","enlistment"),
    PARK:("name_agrees","080343","031","enlistment"),
}
EMPTY,PADDED={23,25,30,39},{PARE,23,30}
OCCUPATIONS = {
    18:("Warehousing, storekeeping and materials handling",175),
    24:("Chauffeurs and other drivers",174),
    28:("Chauffeurs and other drivers",174),
    32:("Pharmacists",171),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_row_number,source_page,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=25 or {r[0] for r in rows}!=CASES.keys() or any(
        r[1:]!=(PAGE,CASES[r[0]][1],LOC,None) for r in rows
    ):
        raise ValueError("Recheck original page, row, grade or routing for Box 585.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 585 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Box 585 Army comparison at row {k}.")


def findings(k):
    if k==PARK:
        day=historical_entry_date(MATCHES[k][1])
        return [
            result("army","U.S. Army","Army service before OSS","military_assignment","high",A,
                   f"Army entry recorded {day}; study dates OSS assignment to December 1944","documented_prewar",
                   "The Army card records Park’s March 1943 entry. The Hoengseong study gives the same date, reports service in the China–Burma–India theater in 1943–44, and dates his OSS assignment to December 1944.",
                   "The sources support earlier Army service, not an individual unit, continuous theater posting, or a precise immediate predecessor.",
                   ("army-data","park-study"),("tech",),start=day),
            result(None,None,"Japanese- and Korean-language teacher","unknown","medium",C,
                   "Reported as earlier civilian background; teaching dates unverified","documented_prewar",
                   "The study reports that Park taught Japanese and Korean in Manchuria and Korea. The Army card separately records the secondary-teacher and principal category.",
                   "The card does not identify the language, school, employer, contract or scope of the teaching. No employer or immediate status is asserted.",
                   ("park-study",),("army-data","code-171","tech")),
            result(None,"Bible institute in Los Angeles (name not given)","Bible institute student","student","medium",C,
                   "Study reported in 1940–42; enrollment records unexamined","documented_prewar",
                   "The Hoengseong study describes Park studying at an unspecified Bible institute in Los Angeles in 1940–42.",
                   "The institution is described, not named. This is neither paid work nor proof of the last civilian activity.",
                   ("park-study",),("army-data",),start="1940",end="1942",location=("Los Angeles","California","United States")),
        ]
    if k not in OCCUPATIONS:
        return []
    label,image=OCCUPATIONS[k]
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    basis="documented_prewar" if k==28 else "temporal_relation_uncertain"
    return [
        result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if k==28 else "medium",A,
               f"Army entry recorded {day}; unit and transfer not given",basis,
               f"The exact name-matching Army card records entry on {day}.",
               "Army entry is not evidence of a specific unit, active duty on a later date or an immediate transfer to OSS.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded {day}; work dates unknown",basis,
               f"The Army record carries civilian category {code}: {label.lower()}.",
               "The work category identifies neither a specific employer nor the exact duties, their dates, or when the person joined OSS.",
               ("army-data",f"code-{image}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    prior={d["key"]:d for p in (PRIOR,NEXT_PRIOR) for d in json.loads(p.read_text(encoding="utf-8"))["sources"]}
    docs=[
        dict(index_doc(idx,P,PAGE,17,BOX),locator="Printed p. 357, rows 17–41; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(tech,key=P+"tech",locator="Army card layout, date and civilian category"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
        source(P+"park-study",STUDY,"Hoengseong’s Jang Seok-yun: His independence activities and life in America",
               "Kim Dong-jeong (annotator)", "Hoengseong Cultural Center","2022-03-24",
               "Local Historical Materials, vol. 40, ch. 4, printed p. 161; Ki Buck Park chronology; project paraphrase from Korean",C),
        source(P+"evan-context","https://strausscenter.org/wp-content/uploads/Barnett_James.pdf#page=49",
               "When Culture Eats Strategy","James Barnett","Robert Strauss Center, University of Texas at Austin",None,
               "PDF image 49; OSS Burma identity context, not earlier work",C),
        *[dict(prior[old],key=P+new) for old,new in (
            ("shd-resistance-index-b733","shd"),("pole-jean-moulin-networks-b733","french-network"),
            ("italian-state-archives-pardo-b733","italy"),("vespucci-commanders-pardo-b733","vespucci"),
            ("nps-nelson-paris-b734","nps"),("ttu-evan-parker-b734","ttu"),
            ("cornell-alumni-evan-parker-b734","cornell"),
        )],
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in (171,174,175)],
    ]
    packed={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        old=CS if k==JESSE else ARCHIVE
        status=TEMPORAL if k in OCCUPATIONS or k==PARK else old
        packed[k]=(name,BOX,old,4 if k==32 else 2,identity,status,["Ki Buck Park"] if k==PARK else None,match,
                   f"Box {BOX}, {LOC}: {follow}",("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
    orgs=[existing_org(db,P+"army",ARMY_ID)]
    bundle=assemble(db,started,completed,docs,orgs,packed,page=PAGE,prefix=P,reviewer="Before OSS: Box 585 documentary closeout")
    bundle["bundle_version"]="b1321-box585-closeout-v1"
    for s in bundle["sources"]:
        # Retain the original access date when carrying forward a prior citation.
        carried=next((d for d in prior.values() if d["stable_url"]==s["stable_url"]),None)
        s["access_date"]=carried["access_date"] if carried else DATE
    for attempt in bundle["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box585_closeout",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: original grade and routing; eligible Army field comparison; named archival and institutional evidence or prior research notes as applicable.")
    for update in bundle["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
        if priority in {"high","critical"}:
            update["archival_review_priority"]=priority
    return bundle


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
