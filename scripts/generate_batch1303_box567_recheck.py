"""Review all twenty remaining single-log dispositions in Box 567."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box567-recheck_batch-1303_{DATE}.json"
BOX, LOCATION = 567, "230/86/37/06"
COLUMBIA_ID = "87e3d52a-9ace-512a-9677-e966b7fbd5e5"
JUSTIN, MICHAEL, RICHARD, OCHRANEK = (346,38), (346,40), (346,41), (347,4)
MAISON = "https://maisonfrancaise.columbia.edu/content/world-war-ii"
CHICAGO = "https://campub.lib.uchicago.edu/text/?docId=mvol-0002-0024-0002"
FRENCH = "https://french.columbia.edu/content/brief-history"
FRENCH_DESK = "https://www.tandfonline.com/doi/abs/10.1080/02684527.2016.1248588"
AUSTRALIA = "https://adb.anu.edu.au/biography/obrien-justin-maurice-31177"

CASES = {
    (346,33): Case("John J Obrien",(196,18,453),"ambiguous",IDENTITY,
        "The unranked filing has no protected bridge. Nearly two hundred Army records agree on J; neither a namesake's service nor a namesake's civilian work selects this filing.",
        "Request the signed full name, birth cohort, exact OSS appointment and preceding employer."),
    (346,34): Case("John R Obrien",(32,18,617),"ambiguous",IDENTITY,
        "The short-field Army check did not match. A journalist and wartime finance candidate has the same initial but no matching protected reference, lieutenant grade or documented OSS appointment.",
        "Confirm the branch, signed commission, name expansion and dated duty before accepting the journalist candidate."),
    (346,35): Case("John L Obrien",(20,18,629),"ambiguous",IDENTITY,
        "Twenty literal entries align on L. The unranked source row does not supply two independent corroborators for any same-name military or occupational candidate.",
        "Obtain signed full name, civilian or military status and earliest appointment."),
    JUSTIN: Case("Justin M Obrien",(0,0,2),"high_confidence","documented_prewar_employer_found",
        "The 1931 Chicago alumni notice gives Justin McCortney O’Brien and his Columbia French position. Columbia identifies this professor as an OSS French Desk officer and an archival study cites his June 1944 OSS letter. The Australian artist Justin Maurice O’Brien has a different documented service history. The indexed grade is preserved; the protected officer field and promotion timing were not established independently.",
        "Retrieve the signed commission and first orders from Box 567, the French Desk letter at RG 226 Entry 210 Box 7, and dated Columbia faculty/payroll or leave records to establish the last civilian appointment.",
        ("maison","chicago","french","french-desk","australia")),
    (346,39): Case("Lewis C Obrien",(0,0,5),"unresolved",ARCHIVE,
        "Caf-3 is a grade, not a workplace. All five literal Army entries have another initial, and no checked exact or variant lead ties a civilian career to the filing.",
        "Obtain signed middle name and civilian application, appointment and work history."),
    (346,42): Case("Richard G Obrien",(1,2,96),"ambiguous",IDENTITY,
        "The G filing is unranked and lacks a cross-reference to the nearby sergeant. One G-compatible card and two missing initials do not identify this individual.",
        "Check the signed full name and appointment; compare both Richard filings without merging them."),
    (346,43): Case("Walter E Obrien",(4,4,43),"ambiguous",IDENTITY,
        "The short-field check has no hit. The earlier checked casualty lead has a different officer reference; four E-compatible Army cards do not supply a reliable bridge.",
        "Obtain signed commissioning branch, full name and first assignment, and retain the casualty namesake exclusion."),
    (346,44): Case("William G Obrien",(12,10,395),"ambiguous",IDENTITY,
        "The unranked filing has twelve G-compatible literal Army records. A retrospective diplomatic-service lead lacks independently corroborated commission or a protected linkage to this filing.",
        "Verify signed full name and original appointment before pursuing State Department or other military and civilian histories."),
    (346,45): Case("Elinor E Obryan",(0,0,0),"unresolved",ARCHIVE,
        "The original spelling Obryan and initial E remain, with no grade. Same-name historical and O’Brien spelling leads do not corroborate a wartime identity or prior work.",
        "Verify signed surname and middle name before researching an employer or educational affiliation."),
    (346,46): Case("Joseph D Obucina",(0,0,0),"unresolved",ARCHIVE,
        "The exact protected comparison did not identify an Army card. Wartime and later name leads do not independently establish the indexed staff sergeant or a dated earlier employer.",
        "Check the signed full name, suffix if present, strength return or transfer order, and prior civilian work."),
    (347,1): Case("Joseph P Obuckley",(0,0,0),"unresolved",ARCHIVE,
        "The unranked filing has no protected field. Later communications-related name leads do not establish the WWII appointment or work before it.",
        "Request the signed middle name, appointment and earlier work; search apostrophized surname variants only as leads."),
    (347,2): Case("Elvera A Obusen",(0,0,0),"unresolved",ARCHIVE,
        "The printed Caf-2 filing does not name an office or job. Exact and variant names did not corroborate a signed appointment, alternate spelling or prior work.",
        "Verify the submitted spelling, signed appointment and earlier civilian employer."),
    (347,5): Case("Blanche Oconnell",(0,0,0),"unresolved",ARCHIVE,
        "The filing supplies neither an initial nor a rank. Later mentions of a Blanche O’Connell do not link to the wartime appointment or establish prior employment.",
        "Identify signed middle name and appointment; verify any prior work independently."),
    (347,7): Case("James L Oconnell",(2,9,122),"ambiguous",IDENTITY,
        "The short-field Army comparison had no hit. Two L-compatible candidates and nine missing initials are not a branch or commission match. James D. O’Connell is not the printed name.",
        "Verify exact military branch, first commission and prior posting; require a second independent identifier."),
    (347,8): Case("Peter R Oconnell",(0,0,6),"unresolved",ARCHIVE,
        "No exact protected-field hit and all six literal Army candidates have different initials. T-4 is preserved without substituting a namesake’s service or workplace.",
        "Verify the full signed name and protected reference, then establish his initial duty and civilian work."),
}
# Name, literal band, date, code, manual image, civilian category, printed grade.
CARDS = {
    (346,36): ("John C Obrien",(17,18,632),"111242","006",170,"Author, editor, or reporter","Pfc"),
    (346,37): ("Joseph P Obrien",(26,5,204),"051242","471",173,"Jeweler, watchmaker, goldsmith, or silversmith","Cpl"),
    MICHAEL: ("Michael J Obrien",(25,5,21),"280342","170",171,"Sales clerk","T-5"),
    RICHARD: ("Richard Obrien",(99,0,0),"050342","031",171,"Secondary-school teacher or principal","Sgt"),
    OCHRANEK: ("Joseph S Ochranek",(1,0,0),"210442","770",174,"Fireman other than process fireman","Cpl"),
}
PADDED = {(346,34),(346,43),(347,7)}
EXACT_MISSES = {(346,46),(347,8)}
EARLY = {MICHAEL,RICHARD,OCHRANEK}
RANKS = {**{k:v[-1] for k,v in CARDS.items()},(346,34):"Lt",JUSTIN:"Maj",(346,39):"Caf-3",
         (346,43):"Capt",(346,46):"S/Sgt",(347,2):"Caf-2",(347,7):"Capt",(347,8):"T-4"}


def validate_baseline(db,archive):
    selected = {(r["source_page"],r["source_row_number"]) for r in
                audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"] == BOX}
    if selected != CASES.keys()|CARDS.keys():
        raise ValueError("Recheck original Box 567 one-log dispositions.")
    fields = {(r["page"],r["row"]):r for r in compare(db,archive,346,347,True,True)["rows"]
              if (r["page"],r["row"]) in selected}
    if fields.keys() != CARDS.keys()|PADDED|EXACT_MISSES:
        raise ValueError("Recheck protected-field eligibility for this audit.")
    for k,f in fields.items():
        hits = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                 m["private_card_context"]["layout"]) for m in f["matches"]]
        alignment = "name_conflict" if k == MICHAEL else "name_agrees"
        expected = [(alignment,*CARDS[k][2:4],"enlistment")] if k in CARDS else []
        mode = "seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        if f["shared_identifier"] or f["comparison_basis"] != mode or hits != expected:
            raise ValueError(f"Recheck exact results at {k}.")
    names = []
    for pg,r,l,f,m,rank,loc in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
        rank_raw,archive_location FROM source_records WHERE box_number=?""",(BOX,)):
        k = pg,r
        if k in selected:
            if (rank,loc) != (RANKS.get(k),LOCATION):
                raise ValueError(f"Recheck printed rank and location at {k}.")
            names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        for k,literal in ((MICHAEL,b"OBRIEN MICHEAL J"),(OCHRANEK,b"OCHRANEK JOSEPH S JR")):
            ordinal = fields[k]["matches"][0]["record_ordinal"]
            stream.seek((ordinal-1)*ARMY_RECORD_LENGTH)
            if stream.read(ARMY_RECORD_LENGTH)[8:32].strip() != literal:
                raise ValueError(f"Recheck literal Army variant at {k}.")
        stream.seek(0)
        bands,n,digest = count_candidate_prefixes(names,stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys() != selected:
        raise ValueError("Recheck pinned corpus and name-band selection.")
    for k,b in bands.items():
        count = b["middle_agrees"]+b["middle_not_required"],b["middle_absent"],b["middle_differs"]
        if count != (CARDS[k][1] if k in CARDS else CASES[k].counts):
            raise ValueError(f"Recheck literal Army band at {k}.")


def page_bundle(db,page,started,completed):
    p = f"b1303-p{page}-"
    idx,army,tech,codes = official()
    docs = [
        dict(index_doc(idx,p,page,33 if page==346 else 1,BOX),
             locator=f"Printed p. {page}; selected Box {BOX} rows; location {LOCATION}"),
        dict(army,key=p+"army",locator="Pinned Army extract; checked protected references, literal names and civilian categories"),
        dict(tech,key=p+"tech",locator="Images 44–46; Army entry and occupation fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Formal establishment in June 1942; not an individual first posting",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
               "Box 100 locating aid only; not the original signed application or appointment",A),
    ]
    for img in sorted({card[4] for k,card in CARDS.items() if k[0] == page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually checked Army civilian occupation categories"))
    orgs = [existing_org(db,p+"army-org",ARMY_ID)]
    if page == 346:
        orgs.append(existing_org(db,p+"columbia",COLUMBIA_ID))
        for key,url,title,creator,repo,date,locator,quality in (
            ("maison",MAISON,"World War II",None,"Maison Française, Columbia University",None,
             "Wartime Columbia faculty account; confirms professor O’Brien’s OSS French Desk service",B),
            ("chicago",CHICAGO,"University of Chicago Magazine: Alumni News",None,"University of Chicago","1931-12",
             "Vol. 24, no. 2; alumni entry for Justin McCortney O’Brien, class of 1928; instructor in French at Columbia",C),
            ("french",FRENCH,"A Brief History",None,"Department of French, Columbia University",None,
             "Department chronology of faculty; describes appointments after 1936 without confirming his exact initial hiring date",B),
            ("french-desk",FRENCH_DESK,"Operation Sussex: your worst enemy is your ally",None,"Intelligence and National Security","2016",
             "Note 89 cites O’Brien’s 14 June 1944 French Desk letter at NARA RG 226, Entry 210, Box 7; original letter not inspected",C),
            ("australia",AUSTRALIA,"O’Brien, Justin Maurice (1917–1996)","Flavia Scardamaglia","Australian Dictionary of Biography","2021",
             "Different namesake and trajectory: Australian painter and Australian Imperial Force",B),
        ):
            docs.append(source(p+key,url,title,creator,repo,date,locator,quality))
    cases = {r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army","hq",*c.refs),[])
             for (pg,r),c in CASES.items() if pg == page}
    if page == 346:
        r = JUSTIN[1]
        case = list(cases[r])
        case[6] = ["Justin McCortney O’Brien","Justin O’Brien"]
        case[-1] = [result("columbia","Columbia University","French instructor","employment","high",B,
            "Documented in 1931, before OSS service established by 1944","documented_prewar",
            "The 1931 Chicago alumni notice names Justin McCortney O’Brien as a French instructor at Columbia. Columbia’s history connects the professor to OSS.",
            "This is a named earlier teaching position. The exact faculty promotion and military entry dates and any intervening assignment remain unresolved; Columbia is not asserted as the last civilian employer.",
            ("chicago","maison"),("french","french-desk"),location=("New York","New York","United States"),field="named")]
        cases[r] = tuple(case)
    for k,(name,_,code_date,code,image,label,_) in CARDS.items():
        pg,r = k
        if pg != page:
            continue
        day = historical_entry_date(code_date)
        bridge = f"The index and the {day} Army entry record agree on the exact nonshared protected field and compatible name."
        variants = None
        if k == MICHAEL:
            bridge += " The Army entry gives Micheal J. with a transposition of Michael; the surname and initial agree. The original spelling and documented variant remain separate."
            variants = ["Micheal J Obrien"]
        if k == RICHARD:
            bridge += " The nearby Richard G Obrien filing remains separate and is not assigned this protected identity."
        if k == OCHRANEK:
            bridge += " The Army record includes the suffix Jr. not printed in the OSS index."
            variants = ["Joseph S Ochranek Jr."]
        early = k in EARLY
        timing = ("The card records a category before formal OSS establishment, not an employer or precise job dates."
                  if early else "The Army card records a category after formal OSS creation. The civilian title, employer and dates relative to the individual’s appointment are not established.")
        roles = [result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                        f"Recorded {day}","documented_prewar" if early else "temporal_relation_uncertain",
                        f"The Army entry records civilian category {code}: {label.lower()}.",timing,
                        ("army",f"code-{image}"),("tech","timeline"))]
        if early:
            roles.insert(0,result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                f"Recorded {day}","documented_prewar",
                f"The matched entry records Army enlistment on {day}, before formal OSS creation.",
                "The enlistment does not identify an Army unit, a direct OSS transfer or the date of the first OSS orders.",
                ("army",),("tech","timeline"),start=day))
        ask = f"Box {BOX}: find signed work history, first Army duty and dated OSS orders; no named civilian employer has been verified."
        cases[r] = (name,BOX,OLD,2,"high_confidence",TEMPORAL if early else OCCUPATION,variants,bridge,ask,("army","hq","tech"),roles)
    out = assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 567 documentary review")
    for doc in out["sources"]:
        doc["access_date"] = DATE
    for a in out["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[-1])
        k = page,r
        n = CARDS[k][1] if k in CARDS else CASES[k].counts
        rejection = ("A coded civilian category and Army entry do not identify a specific civilian employer or direct transfer."
                     if k in CARDS else cases[r][7])
        a.update(query_text=f"{cases[r][0]}: index context, eligible Army fields, exact and variant OSS and earlier-work searches, press and archives.",
                 query_variant_type="single_log_disposition_manual_revisit",rejection_reasons=rejection,
                 research_notes=f"Literal Army name band: {n[0]} compatible or initial not required, {n[1]} missing initial, {n[2]} differing initial. Records, not people.")
    for u in out["person_updates"]:
        old, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"] = old
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    left,right = (page_bundle(db,pg,started,completed) for pg in (346,347))
    left["bundle_version"] = "b1303-box567-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[key].extend(right[key])
    return left


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
