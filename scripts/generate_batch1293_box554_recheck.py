"""Recheck the Box 554 one-log profiles and correct their archival routing."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
PAGE, BOX = 339, 554
P = "b1293-p339-"
OUT = ROOT / f"research/evidence-box554-recheck_batch-1293_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
NICHOLAS, NEGRE, NEILL, NEILSON, NELLER = 3, 4, 13, 15, 21
BROADCASTING = "https://www.worldradiohistory.com/Archive-BC/BC-1942/1942-05-11-BC.pdf#page=69"
RADIO_BOOK = "https://device.report/m/8c3fe5e51b326f228d4a0d9f1da7004fd30e6b317a7957b7340dcdd76997d57a"
NEFOPULAS_LEAD = "https://www.sonsoflibertymuseum.org/usarmy/29thinfantrydivisionww2/nefopulas-nicholas-n2182802700.cfm"
NEIGH_LEAD = "https://flatheadgenweb.weebly.com/uploads/1/8/0/6/18068851/1944_military_n.pdf#page=1"
MINUTES = "https://cms4files1.revize.com/concordianew/1939.pdf#page=18"
WRONG_ROUTE = "Inspect Box 553 for direct identity evidence and the immediate pre-OSS affiliation or last civilian employer."
ROUTING_ONLY = {5:"Stanley Nehmer",17:"Julian M Neimczylc",22:"Gerhardt Nellhaus"}

CASES = {
    NEGRE: Case("Leonard Negre",(0,0,0),"unresolved",ARCHIVE,
        "The page image prints Lt in the M I column, with the rank cell blank. The normalized grade reads Lt; the raw layout is preserved. Exact and accented name checks supplied no signed identity or branch, and the searched Army register had no literal surname hit.",
        "Inspect the signed name, commission or nominal roll, national service and preceding work. Verify the interpretation of the displaced Lt.",("register","hq")),
    8: Case("Bert D Neiber",(0,0,0),"unresolved",ARCHIVE,
        "The unranked filing has no protected reference. The modern exact-name regulatory record supplies no wartime linkage or dated earlier workplace.",
        "Request signed full name, original appointment and dated work history."),
    9: Case("Jack S Neidorff",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army card agrees on S, but the padded comparison is empty. A later exact-name memorial list does not establish the captain's branch, earlier posting or employer.",
        "Get the signed middle name, commission and dated predecessor unit or work history.",("register","hq")),
    11: Case("Charles L Neil",(2,0,15),"ambiguous",IDENTITY,
        "Two literal Army candidates agree on L; neither is selected by the comparison-only padded field. The Army register did not corroborate the printed reference. Similar Neil, Neill and O'Neil names cannot supply this lieutenant's work.",
        "Verify signed full name, original service reference and first dated commission or posting.",("register","hq")),
    12: Case("Lenoore M Neil",(0,0,0),"unresolved",ARCHIVE,
        "The image confirms Lenoore, not Lenore, and a blank rank field. Alternate vowel and surname spellings were discovery leads only; no dated employer was linked.",
        "Request signed spelling, original appointment or service and earlier work."),
    14: Case("Eugene A Neilson",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army candidate agrees on A, but neither a protected field nor rank is present in this index row. Newspaper and professional leads do not identify one person with this filing.",
        "Request signed name and military or civilian appointment before using an Army namesake's work."),
    18: Case("Gabrielle Neiss",(0,0,0),"unresolved",ARCHIVE,
        "Neither the exact protected field nor the literal Army search yielded a match. The field and Capt notation are retained together; neither later exact namesakes nor Gabriel/Niess alternatives establish this indexed identity.",
        "Locate the signed name, original reference and source of the grade, then confirm branch and earlier work. Do not infer branch or gender from name or rank.",("register","hq")),
    NELLER: Case("Jack F Neller",(0,0,0),"ambiguous",IDENTITY,
        "The print gives Capt and a seven-digit field. The padded lookup and checked Army register supplied no match. Contemporary Neller leads have no concordant full name and rank or service field.",
        "Verify signed commission and the earliest dated posting. Specifically request the printed Box 554 shelf location 230/86/37/04.",("register","hq")),
}

# Printed name, literal band, date code, civilian code, codebook image, label and layout.
CARDS = {
    NICHOLAS: ("Nicholas Nefopulas",(1,0,0),"070643","992",304,"Student","enlistment"),
    6: ("Bernard R Nehring",(1,0,0),"280842","138",171,"Stock clerk","enlisted_reserve_corps"),
    10: ("Leroy A Neigh",(1,0,0),"050443","105",171,"General office clerk","enlistment"),
    NEILL: ("Malcolm W Neill",(1,0,0),"100642","583",175,"Mechanic or repairer, not elsewhere classified","enlisted_reserve_corps"),
    NEILSON: ("John W Neilson",(3,0,17),"060641","799",175,"Apprentice to other trades","enlistment"),
    19: ("Ben Neivert",(1,0,0),"180942","662",173,"Leather-products work, other than boots and shoes","enlisted_reserve_corps"),
    20: ("Harold Nelchin",(1,0,0),"141042","736",174,"Chauffeur or driver: bus, taxi, truck or tractor","enlistment"),
}
EARLY = {NEILL, NEILSON}
PADDED = {9,11,NELLER}


def validate_baseline(db,archive):
    selected={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if (r["source_page"],r["box_number"])==(PAGE,BOX)}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 15 original one-log Box 554 dispositions.")
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected}
    if fields.keys()!=CARDS.keys()|PADDED|{18}:
        raise ValueError("Recheck protected-field eligibility.")
    for r,f in fields.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[r][2:4],CARDS[r][-1])] if r in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected field at {PAGE}/{r}.")
    names=[]
    for r,l,f,m,loc,raw_mi,raw_rank in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,middle_initial_raw,rank_raw FROM source_records WHERE box_number=? AND source_page=?""",(BOX,PAGE)):
        if r not in selected:
            continue
        if loc!=("230/86/37/04" if r==NELLER else "230/86/37/05") or (r==NEGRE and (raw_mi,raw_rank)!=("Lt",None)):
            raise ValueError(f"Recheck the printed column or shelf location at {PAGE}/{r}.")
        names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck the pinned corpus or literal name-band eligibility.")
    for r,c in bands.items():
        expected=CARDS[r][1] if r in CARDS else CASES[r].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal name band at {PAGE}/{r}.")


def routing_updates(db):
    """Correct only the known template, with an unambiguous single printed filing."""
    updates=[]
    for r,name in ROUTING_ONLY.items():
        pid,actual,status,current,box,loc,count=db.execute("""
            SELECT p.person_id,p.display_name,p.research_status,p.next_action,s.box_number,s.archive_location,
                (SELECT count(*) FROM person_source_links f WHERE f.person_id=p.person_id)
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.source_row_number=?
        """,(PAGE,r)).fetchone()
        if (actual,status,current,box,loc,count)!=(name,"completed",WRONG_ROUTE,BOX,"230/86/37/05",1):
            raise ValueError(f"Recheck the scope of the routing-only correction at {PAGE}/{r}.")
        updates.append(dict(person_id=pid,next_action=(
            "Inspect Box 554, location 230/86/37/05, for direct identity evidence and the immediate "
            "pre-OSS affiliation or last civilian employer.")))
    return updates


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,3,BOX),locator="Printed p. 339; selected Box 554 lines, including different shelf location at row 21"),
        dict(army,key=P+"army",locator="Pinned 9,200,232-record extract; seven exact nonshared protected fields with compatible names"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment and Enlisted Reserve Corps layouts"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI July 1941; OSS June 13, 1942",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; general rank and surname ranges, not an individual jacket",A),
        source(P+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
               "Government Printing Office (Internet Archive scan)","1945","Searched transcription; no concordant surname and protected reference for these officers",A),
        source(P+"broadcast",BROADCASTING,"Broadcasting: The Week","Broadcasting",
               "Broadcasting (World Radio History digital copy)","1942-05-11","PDF image 69; separate adjacent notices for Malcolm Neill and Ralph Hatcher",C),
        source(P+"radio-book",RADIO_BOOK,"List of Canadian radio stations and staff",None,"Digitized radio directory (device.report copy)",
               "1963","CFNB listing uses D. Malcolm Neill; context for rejecting the radio namesake",C),
        source(P+"division-lead",NEFOPULAS_LEAD,"Nicholas Nefopulas: 29th Infantry Division profile",None,"Sons of Liberty Museum",
               None,"WWII roster summary with December 1944 date, no individual OSS assignment or predecessor sequence",D),
        source(P+"neigh-lead",NEIGH_LEAD,"1944 Flathead County military newspaper references: surnames N",None,"Flathead County GenWeb",
               None,"Research index and transcription for January 27 page 4 and May 16 page 3; original newspaper images not verified",D),
        source(P+"minutes",MINUTES,"Regular meeting of the Concordia city commission: July 3, 1939","City of Concordia",
               "City of Concordia, Kansas","1939-07-03","PDF image 18; confirmation of a John W. Neilson on the zoning commission without a wartime identity bridge",A),
    ]
    for img in sorted({v[4] for v in CARDS.values()}):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually checked civilian categories"))
    cases={r:(c.name,BOX,OLD,1,c.identity,c.status,None,c.assessment,
              f"Box 554: {c.follow}",("army",*c.refs),[]) for r,c in CASES.items()}
    rejection={
        NICHOLAS:"The roster summary identifies a December 1944 division lead, not a predecessor to OSS. No school or relationship to first OSS posting is documented.",
        10:"The 1944 Flathead transcription describes a compatible T/4 wartime lead, not an inspected original or a pre-OSS employer.",
        NEILL:"The adjacent announcement of Army entry in the May 1942 trade paper names Ralph Hatcher, not Neill. The Canadian broadcaster identified as D. Malcolm Neill is not linked to Malcolm W. Neill.",
        NEILSON:"Concordia's 1939 minutes name John W. Neilson but supply neither a service bridge nor sufficiently distinguishing identifiers.",
    }
    for r,(name,_,entry,code,img,label,layout) in CARDS.items():
        day=historical_entry_date(entry)
        reserve=layout=="enlisted_reserve_corps"
        card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
        ctx=["army","tech","timeline",f"code-{img}"]
        ctx+= {NICHOLAS:["division-lead"],10:["neigh-lead"],NEILL:["broadcast","radio-book"],NEILSON:["minutes"]}.get(r,[])
        identity=f"The indexed name and nonshared protected reference agree with the {day} {card}."
        roles=[]
        if r in EARLY:
            role="Enlisted Reserve Corps entry" if reserve else "Army enlistment"
            timing=("This documents a reserve entry three days before formal OSS creation, not active-duty induction, first OSS assignment or a direct handoff."
                    if reserve else "This dated entry predates COI and OSS. No preceding unit at OSS accession or direct transfer is established.")
            roles.append(result("army-org","Enlisted Reserve Corps" if reserve else "United States Army",role,
                                "military_assignment","high",A,f"Recorded {day}","documented_prewar",
                                f"The matching {card} records {name}'s {role.lower()} on {day}.",
                                timing,("army",),("tech","timeline"),start=day))
        timing=("The category was recorded before formal OSS creation; it does not name a workplace or date the work or apprenticeship."
                if r in EARLY else "The card postdates formal OSS creation; it names no workplace or school and does not establish the relation to this person's first OSS entry.")
        if reserve:
            timing+=" The reserve record does not give an active-duty induction date."
        roles.append(result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown",
                            "medium",A,f"Recorded {day}","documented_prewar" if r in EARLY else "temporal_relation_uncertain",
                            f"The matched {card} records civilian category {code}: {label.lower()}.",
                            timing,("army",f"code-{img}"),("tech","timeline")))
        follow=("Request the named school and enrollment dates" if code=="992" else "Request a named civilian workplace and dates")
        follow+= ", active-duty orders" if reserve else ""
        follow+= " and first dated OSS assignment."
        cases[r]=(name,BOX,OLD,1,"high_confidence",TEMPORAL if r in EARLY else OCCUPATION,None,identity,
                  f"Box 554: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,[existing_org(db,P+"army-org",ARMY_ID)],cases,page=PAGE,prefix=P,
                 reviewer="Before OSS: Box 554 documentary recheck")
    out["bundle_version"]="b1293-box554-v1"
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        band=CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, protected and literal Army searches, and exact and variant earlier employment and service searches.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differs; records, not people.",
                 rejection_reasons=rejection.get(r,cases[r][7]))
    for u in out["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority in {"high","critical"}:
            u["archival_review_priority"]=priority
    out["person_updates"].extend(routing_updates(db))
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
