"""Inspect p. 147's exact Army results and the Fiske and Fistere documentary trails."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 147, "2026-12-01", "b1258-p147-open-"
REVIEWER = "Before OSS: p. 147, WNEW to OSS and Radcliffe education"
OUT = ROOT / "research/evidence-page147-opening_batch-1258_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1258_page147_opening.csv"
I, W, F = "needs_identity_review", "in_progress", "candidate_found"
BC42 = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-12-28-BC.pdf#page=50"
BC43 = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-09-27-BC.pdf#page=16"
RD42 = "https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1942/RD-1942-12.pdf#page=106"
RD43 = "https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-09.pdf#page=86"
OSS_STUDY = "https://kclpure.kcl.ac.uk/ws/portalfiles/portal/393093608/2026_de_Wit_Daniel_19080222_ethesis.pdf#page=134"
ARCH_RECORD = "https://www.usmodernist.org/AR/AR-1937-03.pdf#page=62"
ARCH_FORUM = "https://www.usmodernist.org/AF/AF-1935-01.pdf#page=125"
FISKE = "https://www.chicagotribune.com/2007/10/22/barbara-page-fiske-1917-2007/"
LWV = "https://www.lwvchicago.org/greensfelder-elam-award"
NY = ("New York","New York","United States")
PRESS = {6:5,7:5,8:1,11:3,15:5,18:5,31:5,33:5,37:3}

EXACT = {
    5:Case("Jean M Fisher",236,"161142","097",occupation="Managers and officials, not elsewhere classified",image=171,
           extra="One of five Army first-and-family names gives M. The dated category names no firm, office, or sector."),
    6:Case("John M Fisher",236,"280543","006"),
    7:Case("John Fisher",236,"040242","760"),
    8:Case("Kenneth A Fisher",237,"081043","992"),
    9:Case("Lonnie D Fisher",237,"080442","316",occupation="Farm hands on general farms",image=172,
           extra="The card agrees on D. and the field; this is a broad agricultural category, not a named farm or evidence of ownership."),
    11:Case("Paul A Fisher",237,"130842","902",layout=RESERVE),
    15:Case("Thomas M Fisher",237,"310144","068"),
    18:Case("William P Fisher",237,"171242","120"),
    23:Case("Albert C Fitch",237,"071043","097",occupation="Managers and officials, not elsewhere classified",image=171,
            extra="The one agreeing C. card has an entry grade distinct from the printed Sergeant. No specific firm, civil office or transfer date is supplied."),
    24:Case("Gifford S Fitch",237,"150441","316",occupation="Farm hands on general farms",image=172,
            extra="The sole literal name and exact field agree, but the coded category names no farm or employer."),
    26:Case("Clark D Fitts",237,"110543","457",occupation="Occupations in production of rubber goods",image=173,
            extra="The civilian group does not establish a factory, rubber product, specific trade or oil-company employer."),
    31:Case("John T Fitzgerald",237,"230643","048"),
    33:Case("William T Fitzgerald",238,"070843","097"),
    37:Case("Joseph G Fitzpatrick",238,"030343","893"),
    43:Case("Glenn S Flagg",238,"030343","553",occupation="Line and service workers, telegraph, telephone, and power",image=174,
            extra="The category does not determine the particular utility, industry or firm."),
}
# Exact field agreement is not a second independent identifier for these
# common names. The individual Army comparisons remain plausible only.
COMMON = {
    6:(407,19),7:(407,0),8:(85,4),11:(94,8),15:(90,4),18:(430,13),
    31:(326,17),33:(213,10),37:(94,6),
}
DOCUMENTARY = {19,20,21,22}


def documents(db,b,started,completed):
    docs=list(b["sources"])
    for key,url,title,author,publisher,date,locator,quality in (
        ("fistere-bc42",BC42,"Broadcasting and Broadcast Advertising: staff news",None,
         "Broadcasting Publications, Inc.; World Radio History","1942-12-28",
         "Printed p. 46: former CBS chief copywriter John Fistere joins WNEW as sales promotion manager",C),
        ("fistere-bc43",BC43,"Sill to WNEW",None,"Broadcasting and Broadcast Advertising; World Radio History",
         "1943-09-27","Printed p. 16: WNEW replaces John Fistere, who joined OSS in Washington",C),
        ("fistere-rd42",RD42,"Fistere to WNEW",None,"Radio Daily; World Radio History","1942-12",
         "Image 106: separately reports his CBS chief copywriter post and WNEW sales promotion appointment",C),
        ("fistere-rd43",RD43,"Jerry Sill Leaving CBS; Will Become WNEW Exec.",None,
         "Radio Daily; World Radio History","1943-09-16",
         "Printed pp. 1–2, continuation at image 86: successor to John Fistere, who joins the Army in a civilian capacity",C),
        ("fistere-thesis",OSS_STUDY,"Fake News for the Resistance: The Office of Strategic Services and the Nexus of Psychological and Unconventional Warfare During World War II",
         "Dan de Wit","King’s College London","2026",
         "Image 134, notes 10–11: documents John Fistere in wartime OSS at Cairo by December 1943; no earlier boss or fuller name",C),
        ("fistere-arch-record",ARCH_RECORD,"What the Consumer Demands of the Architect","John Cushman Fistere",
         "Architectural Record; USModernist archive","1937-03",
         "Image 62, caption: architectural editor of Ladies’ Home Journal, formerly a staff editor of Architectural Forum; potential different career linkage",C),
        ("fistere-arch-forum",ARCH_FORUM,"Building Money: editorial masthead",None,
         "The Architectural Forum; USModernist archive","1935-01",
         "Image 125, John Cushman Fistere identified by full name as editor of the Building Money section",C),
        ("fiske-tribune",FISKE,"Barbara Page Fiske: 1917–2007",None,"Chicago Tribune","2007-10-22",
         "Biographical paragraphs: English degree at Radcliffe followed by wartime OSS administrative work in Washington",C),
        ("fiske-lwv",LWV,"Greensfelder–Elam Award","League of Women Voters of Chicago","League of Women Voters of Chicago",
         None,"1989 recipient entry; later same-name civic affiliation, not evidence of wartime or earlier employment",B),
    ):
        docs.append(source(P+key,url,title,author,publisher,date,locator,quality))
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("radcliffe","8b718239-988a-55f0-a231-decd01eb0642","Radcliffe College"),
        ("cbs","8ca1ac9d-d2bb-52be-8317-b871153e531f","Columbia Broadcasting System"),
    )]
    orgs.append(dict(key=P+"wnew",canonical_name="WNEW (New York radio station)",historical_name="WNEW",
        organization_type="radio station",sector="journalism_and_media",city="New York",state_or_region="New York",
        country="United States",normalization_notes="The historical New York radio outlet, not a modern station with a reused call sign or a parent network."))
    cases={
        19:("Barbara Page Fiske",237,W,1,"high_confidence","occupation_only_found",None,
            "The full distinctive name exactly matches the obituary, which explicitly identifies her own wartime OSS administrative work in Washington. The education claim concerns her, not another family member; the League award is later context only.",
            "Box 237: find the first OSS appointment and a dated Radcliffe record; check any intervening employer without inferring one from later civic work.",
            ("army","fiske-tribune","fiske-lwv"),[
                result("radcliffe","Radcliffe College","English student","student","medium",C,
                       "Degree reported before wartime OSS service; degree date not yet verified","documented_prewar",
                       "The obituary reports an English degree at Radcliffe College before Fiske’s OSS administrative work.",
                       "The obituary places college before the move to Washington. Radcliffe is an educational institution, not an employer in this evidence.",
                       ("fiske-tribune",),location=("Cambridge","Massachusetts","United States")),
            ]),
        20:("Lawrence Fiskum",237,W,1,"ambiguous",I,None,
            "The only literal Lawrence Fiskum Army card is a February 1946 staff-sergeant entry after OSS. The exploratory shorter field did not match. No occupation or pre-OSS service is attributed.",
            "Box 237: confirm signed name and field type and obtain dated wartime posting and an independent earlier workplace.",
            ("army","tech"),[]),
        21:("John Fistere",237,W,1,"high_confidence","verified_employer_found",None,
            "Two contemporary trade papers follow the same distinctive New York broadcaster and his WNEW successor in September 1943; Broadcasting explicitly identifies the former manager’s new OSS work in Washington. The wartime archival study independently records the exact uninitialled name in OSS. No signed crosswalk to the adjacent C. filing was examined.",
            "Box 237: check the precise OSS appointment date and both signed originals. Do not duplicate evidenced broadcasting roles on the separate John C. record without a linkage.",
            ("army","fistere-bc42","fistere-bc43","fistere-rd42","fistere-rd43","fistere-thesis"),[
                result("cbs","CBS","Chief copywriter","employment","high",C,
                       "In the role before the December 1942 move to WNEW","documented_prewar",
                       "John Fistere was chief copywriter at CBS before taking the sales promotion role at WNEW in December 1942.",
                       "Broadcasting reports resignation and the new role, but does not give the start date at CBS. It was not the immediate predecessor to OSS.",
                       ("fistere-bc42","fistere-rd42"),("fistere-bc43","fistere-rd43"),location=NY,field="named"),
                result("wnew","WNEW","Sales promotion manager","employment","high",C,
                       "Joined by December 1942; successor named September 1943","explicit_immediate",
                       "WNEW’s sales promotion manager John Fistere joined the Office of Strategic Services in Washington by September 1943.",
                       "One trade paper explicitly names OSS when reporting his replacement. Radio Daily describes the move as civilian Army work, not a military commission or a separately established intervening assignment. The exact transfer date is unknown.",
                       ("fistere-bc42","fistere-bc43","fistere-rd42","fistere-rd43"),("fistere-thesis",),location=NY,field="named",immediate=True),
            ]),
        22:("John C Fistere",237,W,1,"ambiguous",I,None,
            "Contemporary mastheads identify John Cushman Fistere in architectural publishing, with the printed C. The wartime transition notices and published archival work name John Fistere without a middle initial and directly match the adjacent original. No independent evidence establishes that this filing is the broadcaster or that both originals can share the editor’s career.",
            "Box 237: compare signed full name, appointment date and career statement with the adjacent John Fistere dossier. Terms of earlier magazine work are not attributed until the identity is resolved.",
            ("army","fistere-arch-record","fistere-arch-forum","fistere-bc43","fistere-thesis"),[]),
    }
    supplement=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    b["sources"]=supplement.pop("sources")
    for key,items in supplement.items():
        if isinstance(items,list):
            b.setdefault(key,[]).extend(items)
    return b


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck the official literal-name context.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=46 or not (EXACT.keys()|DOCUMENTARY)<={x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck the first-inspection population.")
    counts=census["counts_by_printed_row"]
    groups=context["matches_by_printed_row"]
    if (set(groups)!={str(r) for r in EXACT.keys()|DOCUMENTARY} or groups["19"] or "19" in counts or
        any(sum(counts[k].values())!=len(v) for k,v in groups.items() if k!="19") or groups["6"]!=groups["7"] or
        groups["21"] or groups["22"]):
        raise ValueError("Recheck comparisons and printed literal names.")
    hit,=groups["20"]
    if (hit["name"],hit["entry_date_code"],hit["layout"])!=("FISKUM LAWRENCE","260246","enlistment"):
        raise ValueError("Recheck Fiskum: no occupation from a post-OSS lead.")
    if [(r["comparison_basis"],len(r["matches"])) for r in compare["rows"] if r["row"]==20]!=[("seven_digit_zero_padded_lead",0)]:
        raise ValueError("Recheck Fiskum's short lookup.")
    links=db.execute("""SELECT COUNT(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
        WHERE source_page=147 AND source_row_number IN (21,22)""").fetchone()[0]
    if links!=2:
        raise ValueError("Keep both Fistere originals separately auditable.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=147 AND source_row_number IN (6,7,8,11,15,18,31,33,37)
        AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if press!=PRESS:
        raise ValueError("Recheck uninspected newspaper pointers.")
    b,decisions=build_exact_page(db,comparison=compare,census=census,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for r,(total,middle) in COMMON.items():
        observed=counts[str(r)]
        if (sum(observed.values()),observed.get("middle_agrees",0))!=(total,middle):
            raise ValueError(f"Recheck the namesake census at {PAGE}/{r}.")
        i=sorted(EXACT).index(r)
        a,=[a for a in b["research_attempts"] if a["key"]==P+f"attempt-{r}"]
        u,=[u for u in b["person_updates"] if u["person_id"]==a["person_id"]]
        detail=(
            f"There are {total} first-and-family-name cards and no middle identifier in the index." if r==7 else
            f"{middle} of {total} literal Army first-and-family names have the indexed middle initial."
        )
        match=f"The exact protected field agrees. {detail} No independently dated locality or unit corroborates the match. No occupation is assigned."
        action=f"Box {EXACT[r].box}: verify signed full name, wartime unit and another independent dated identifier before using an Army category or a saved press pointer."
        decisions[i]=(decisions[i][0],"plausible",match)
        u.update(identity_status="ambiguous",identity_evidence=match,research_status=I,archival_review_priority="high",next_action=action)
        a.update(research_notes=match,rejection_reasons="The common-name candidate is held without assigning its date or civilian code.",next_action=action)
    b=documents(db,b,started,completed)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in PRESS:
            a["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(19,9,15):
        raise ValueError("Recheck batch totals.")
    return b,decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,status,note,REVIEWER,b["bundle_version"]) for cid,status,note in decisions)
