"""Finish page 149 first inspections, documenting Fogg's education separately from work."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

PAGE, DATE, P = 149, "2026-12-01", "b1263-p149-close-"
OUT = ROOT / "research/evidence-page149-closeout_batch-1263_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {4:5,5:5,14:1,31:5,32:5}
PENN = "https://archives.upenn.edu/media/2017/06/1940record.pdf#page=248"
IMBREY = "https://tile.loc.gov/storage-services/service/mss/mfdip/2007/2007imb01/2007imb01.pdf#page=17"
BECKERS = "https://wwii-netherlands-escape-lines.com/wp-content/uploads/2012/01/memoirs-of-robert-beckers-souvenirs-rc3a9sistant-including-ghost-train-with-photo.pdf#page=33"
CEGES = "https://www.cegesoma.be/sites/www.cegesoma.be/files/Publications/bibliografie_verzet_1_0.pdf#page=29"

HOLDS = {
    2:("Lon P Fletcher",240,W,1,1,I,
       "The single Army card with P. records a July 1942 entry as private. The unnumbered index lists First Lieutenant, but no dated promotion, first unit or second independent identifier bridges the two.",
       "Verify signed full P., dates of commission and first unit, and independently dated pre-service work.",()),
    4:("Thomas M Fletcher",240,F,54,6,I,
       "Six of 54 literal Army names agree on M. with no comparable indexed field or independent locality. Stored newspaper pointers do not identify a prior role.",
       "Require signed full M. and two period identifiers beyond the name before inspecting a candidate career.",()),
    5:("William G Fletcher",240,F,148,4,I,
       "Four of 148 Army candidates give G.; no dated prior assignment or workplace distinguishes them from the printed filing.",
       "Obtain signed full G., first posting and earlier locality before following newspaper or employment leads.",()),
    9:("George J Flieger",240,W,0,0,R,
       "Neither the exact field nor the literal name produced an Army card. No independent document establishes a spelling correction or prior work.",
       "Read the signed surname and J., verify the original protected field and first duty, and check the resulting locality.",()),
    12:("Elizabeth P Floding",240,W,1,1,I,
        "The only matching-name Army card dates to August 1946, after OSS. A six-character index field and later technician grade cannot establish a prior military or teaching career.",
        "Compare signed full P., wartime duty and field type before investigating earlier employment.",()),
    14:("James A.X. Flood",240,F,59,9,I,
        "Nine of 59 Army names give A. as the first middle initial; the inspected results offer no match for the full A.X. sequence. A saved press pointer cannot supply the missing identity or chronology.",
        "Check both signed middle names in the original and independent dated locality and assignment.",()),
    15:("Alejandro Flores",241,W,9,0,I,
        "Nine literal Army names with no indexed middle marker to distinguish them. The exact field did not return a hit. No artist or other namesake's profession is assigned.",
        "Verify the full signed name, field type, branch or civilian office and dated earlier locality.",()),
    16:("George P Flores Jr.",241,W,13,0,I,
        "None of 13 literal names supplies P.; the exploratory assumption that the exact field would distinguish the suffix was also unsupported by the comparison. Neither the initial nor Jr. is dropped.",
        "Find the original signed P. and suffix, verify the field and date of first appointment, then establish earlier work.",()),
    17:("Michael F Florin",241,W,0,0,R,
        "No literal Army result or contemporary identification that corroborates F. and dates earlier employment.",
        "Compare signed full F., earliest appointment and locality with independent work records.",()),
    18:("Henrique H Flor-Matthiess",240,W,0,0,R,
        "No literal Army card or inspected contemporary record confirms the printed full hyphenated surname and Major grade. Neither a Portuguese given name nor a short field establishes nationality, branch or earlier work.",
        "Read the signed names and field type, and obtain country, service branch and first dated assignment before using local sources.",()),
    19:("Peter J Floros",241,W,0,0,R,
        "No literal Army result; variant spellings and dates in namesake records do not establish J., branch or an earlier workplace.",
        "Verify full signed J., earliest appointment and country or locality before attributing paid work.",()),
    20:("Francois J.M.J. Flour",241,W,0,0,I,
        "Robert Beckers names a François Flour in Belgian resistance coordination in 1944; a CegeSoma bibliography points to a notice identifying a lieutenant of that name. The British catalogue lead names Franz Jacques, not the full J.M.J. sequence, and its original dossier was not inspected. Neither the first OSS date nor preceding paid work is known.",
        "Compare Box 241 with British file HS 9/522/3, Discovery C9005057, for the full signed name, first attachment and dated prior occupation.",
        ("flour-beckers","flour-cegesoma")),
    21:("Consuela Floyd",241,W,0,0,R,
        "No literal Army candidate or inspected evidence of a dated workplace. Consuelo is an exploratory spelling, not a documented correction.",
        "Check signed spelling, earlier locality and the first civilian or military appointment.",()),
    22:("Grace E Floyd",241,W,0,0,R,
        "No literal Army result. Other Grace Floyd entries are not independently linked to the wartime E. or to a prior employer.",
        "Obtain signed full E., first assignment and two time- and place-specific identifiers before selecting a directory entry.",()),
    23:("Oliver R Floyd",241,W,4,0,I,
        "None of four literal Army entries gives R.; the Oliver E. Jr. card and nearby index filing are separate unless direct evidence shows otherwise.",
        "Confirm the signed full R., first office or unit and earlier locality without importing the E. candidate.",()),
    24:("Oliver E Floyd Jr.",241,W,4,1,I,
        "One of four literal Army names has both E. and Jr., with July 1942 entry. The padded comparison did not match, and no separately dated locality or posting identifies the candidate with the index.",
        "Compare signed full E., original field type, unit and locality against the Army counterpart. Do not merge the Oliver R. filing.",()),
    28:("Annette L Flugger",241,W,0,0,R,
        "No literal Army name and no corroborated appointment or dated employment under the source spelling. Other spellings are search aliases only.",
        "Verify signed L., original spelling and earlier locality before selecting any employment source.",()),
    29:("Christine Earls Flynn",241,W,0,0,R,
        "No Army card for the complete printed name, including Earls. No independent work or appointment record verified the compound given column.",
        "Establish exact signed name, earliest OSS appointment and earlier locality or civilian application.",()),
    31:("James H Flynn",241,F,208,14,I,
        "Fourteen of 208 literal Army names agree on H. The padded field did not return a hit, and no independently dated location or unit resolves the candidates.",
        "Verify the original field and signed full H., then compare two independent identifiers before assigning a career.",()),
    32:("John H Flynn",241,F,334,17,I,
        "Seventeen of 334 literal names give H. The overlength original does not authorize dropping a digit to select an Army card, and no named employer is corroborated.",
        "Compare the signed protected field and name with period service and locality evidence; hold the saved newspaper links.",()),
    33:("Pauline H Flynn",241,W,0,0,R,
        "No literal Army card. Namesake discovery does not corroborate H., a dated service role or a prior workplace.",
        "Obtain signed full H., earlier locality, and first office or unit from the original.",()),
    34:("Raymond J Flynn",241,W,39,10,I,
        "Ten of 39 Army names agree on J.; the padded comparison did not match. The printed naval specialist rating is retained and no Army date or occupation is assigned.",
        "Check original rating, signed name and field in Navy records plus independently dated first ship, station or office.",()),
    35:("Stephen A Flynn",241,W,5,1,I,
        "One of five literal Army names gives A. and a December 1942 entry. No protected field or independently dated locality ties it to the unnumbered OSS filing.",
        "Match signed full A., first assignment and period locality before assigning a civilian category.",()),
    36:("Jason C Flynt",241,W,0,0,R,
        "Neither the literal Army name nor exploratory padded field yielded a match. The same-name genealogical lead supplies no independently reviewed service crosswalk or dated job.",
        "Verify signed full C., original field and earlier locality; inspect the corresponding dated work or service record.",()),
    38:("George H Fogarty",241,W,13,1,I,
        "One of thirteen Army candidates agrees on H., with a September 1942 entry. The short field and lack of dated locality leave the crosswalk unverified.",
        "Check signed name, kind of field, early service and earlier work records; keep the James Fogarty filings separate.",()),
    39:("Helen S Fogarty",241,W,0,0,R,
        "No literal Army result or dated employer for S. Other Fogarty originals do not establish this person's identity or work.",
        "Verify signed full S., first office and dated locality independently of nearby listings.",()),
    43:("Nancy C Fogarty",241,W,0,0,R,
        "No literal Army result or independently dated earlier position. The index does not expand C. or establish a prior workplace.",
        "Obtain complete signed name, first appointment and geographically specific period evidence.",()),
    45:("Maurice Fogel",242,W,5,0,I,
        "Five literal Army names, including two uninitialled entries. No independent identifier ties the printed filing to any of these or to the British entertainer of the same name.",
        "Verify signed full name, branch and earliest assignment before attributing wartime or prewar work.",()),
}


def documents():
    idx,army,tech,_=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=149",
               archival_identifier="RG 226, Entry A1-224, Boxes 240–242",locator="Printed p. 149; protected fields withheld"),
          dict(army,key=P+"army",locator="Pinned literal-card, exact-field and exploratory shortened-field comparisons"),
          dict(tech,key=P+"tech",locator="Enlistment and reserve layouts, dated entries and limits of the civilian categories")]
    for k,url,title,creator,pub,date,loc,q in (
        ("fogg-penn",PENN,"The Record: University of Pennsylvania Yearbook, 1940",None,
         "University of Pennsylvania Archives","1940","PDF image 248: Lennox C. Fogg Jr. appears under Class of 1942; this is not a graduation register",B),
        ("fogg-imbrey",IMBREY,"Interview with Howard Imbrey","Howard Imbrey; interviewed by Charles Stuart Kennedy",
         "Association for Diplomatic Studies and Training; Library of Congress",None,
         "PDF image 17: Imbrey identifies Lennox Fogg as a predecessor at his postwar diplomatic posting; no early employer",B),
        ("flour-beckers",BECKERS,"Souvenirs","Robert Beckers",
         "World War II Escape Lines retrospective archive",None,
         "PDF image 33, section François Flour: witness recalls his 1944 affiliation with the coordination mission and Belgium; no prior civilian work",C),
        ("flour-cegesoma",CEGES,"Bibliographie de la Résistance",None,"CegeSoma / State Archives of Belgium",None,
         "PDF image 29: bibliography identifies J. Fosty's notice for lieutenant François Flour; original notice not inspected",B),
    ):
        docs.append(source(P+k,url,title,creator,pub,date,loc,q))
    return docs


def build(db,comparison,census,context,earlier,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or any(
        (c["payload_sha256"],c["army_records_audited"])!=pin for c in (context,earlier)):
        raise ValueError("Recheck timestamps and pinned Army sources.")
    pending=select_gaps(db,page=PAGE,limit=46)
    target=HOLDS.keys()|{46}
    if pending["people_matching"]!=29 or target!={p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck all 29 remaining source inspections.")
    counts=census["counts_by_printed_row"]
    groups=dict(context["matches_by_printed_row"])
    for r in (18,20,29,34):
        if str(r) in groups:
            raise ValueError("Repeat context should not override separate page review.")
        groups[str(r)]=earlier["matches_by_printed_row"][str(r)]
    if set(groups)!={str(r) for r in target} or groups["46"] or counts["46"]:
        raise ValueError("Recheck page 149 literal-name populations.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        d=counts[str(r)]
        if (len(groups[str(r)]),sum(d.values()),d.get("middle_agrees",0))!=(n,n,m):
            raise ValueError(f"Recheck literal Army counts at {PAGE}/{r}.")
    for r,name,date in ((2,"FLETCHER LON P","070742"),(12,"FLODING ELIZABETH P","150846"),
                        (24,"FLOYD OLIVER E JR","060742"),(35,"FLYNN STEPHEN A","211242"),
                        (38,"FOGARTY GEORGE H","120942")):
        if [e["entry_date_code"] for e in groups[str(r)] if e["name"]==name]!=[date]:
            raise ValueError(f"Recheck Army dates at {PAGE}/{r}.")
    if any(e["name"].startswith("FLOOD JAMES A X") or e["name"].startswith("FLOOD JAMES AX") for e in groups["14"]):
        raise ValueError("Recheck any full dual-initial match before rejecting it.")
    checked={e["row"]:(e["comparison_basis"],len(e["matches"])) for e in comparison["rows"] if e["page"]==PAGE and e["row"] in target}
    if checked!=({r:("exact_eight_digit",0) for r in (9,15,16)} |
                 {r:("seven_digit_zero_padded_lead",0) for r in (24,31,34,36)}):
        raise ValueError("Recheck exact and exploratory field results.")
    flags=db.execute("""SELECT source_row_number,length(serial_number_normalized),rank_raw,notes_raw FROM source_records
                        WHERE source_page=? AND source_row_number IN (18,20,32,34) ORDER BY 1""",(PAGE,)).fetchall()
    if flags!=[(18,6,"Major",None),(20,None,"Lt.","Belgian"),(32,9,None,None),(34,7,"Sp2/c(P)",None)]:
        raise ValueError("Recheck the original grade, nationality note and protected field lengths.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE s.source_page=? AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1""",(PAGE,)))
    if {r:n for r,n in press.items() if r in target}!=PRESS:
        raise ValueError("Recheck pending newspaper pointers.")
    cases={r:(name,box,old,1,"probable" if r==20 else "ambiguous" if status==I else "unresolved",
              status,None,note,f"Box {box}: {follow}",("army","tech",*ctx),[])
           for r,(name,box,old,_,_,status,note,follow,ctx) in HOLDS.items()}
    cases[46]=("Lennox C Fogg Jr.",242,W,1,"high_confidence","occupation_only_found",None,
        "The university yearbook gives the same uncommon first and family names, C. and Jr. An independent diplomatic oral history describes a later colleague with the same uncommon first and last names. The yearbook verifies early education; the oral history alone does not establish the date of OSS entry or earlier work.",
        "Box 242: find paid employment or first service after the student listing; verify degree and dates independently before claiming graduation.",
        ("army","fogg-penn","fogg-imbrey"),[
            result("penn","University of Pennsylvania","University student","student","high",B,
                   "Listed in the 1940 yearbook under the class of 1942","documented_prewar",
                   "The University of Pennsylvania's 1940 yearbook lists Lennox C. Fogg Jr. with the class of 1942.",
                   "The university's contemporary listing identifies his class as of 1940. It does not establish the award of a degree or any paid post.",
                   ("fogg-penn",),("fogg-imbrey",),location=("Philadelphia","Pennsylvania","United States")),
        ])
    orgs=[dict(supplied_organization(db,"penn","40f6dffe-883f-58ac-8fd0-3f769bfd06fa","University of Pennsylvania"),key=P+"penn")]
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,
               reviewer="Before OSS: p. 149 closeout and documented Fogg education",page=PAGE)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a,u in zip(b["research_attempts"],b["person_updates"],strict=True):
        r=int(a["key"].rsplit("-",1)[1])
        a["query_text"]=cases[r][0]+": original printed names and office/rank fields; pinned Army comparisons and separately cited institutional review."
        if r in HOLDS:
            a["rejection_reasons"]=HOLDS[r][6]
        if r in PRESS:
            a["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
        if r in {14,18,20,32,34}:
            u["archival_review_priority"]="high"
    if (len(b["research_attempts"]),len(b["claims"]))!=(29,1):
        raise ValueError("Recheck recorded reviews and supported status findings.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context","earlier-context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        contents=(json.loads(p.read_text()) for p in (args.comparison,args.name_census,args.context,args.earlier_context))
        b=build(db,*contents,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
