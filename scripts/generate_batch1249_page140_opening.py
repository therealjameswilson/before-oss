"""Review first-source evidence on page 140; separate work, union and transfers."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 140, "2026-12-01", "b1249-p140-open-"
REVIEWER = "Before OSS: first page 140 inspections, Fajans and Falnes"
OUT = ROOT / "research/evidence-page140-opening_batch-1249_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1249_page140_opening.csv"
I, W, F = "needs_identity_review", "in_progress", "candidate_found"
DRIVERS = "Chauffeurs and drivers: bus, taxi, truck or tractor"
EXACT = {
    3: Case("Robert E Fairbanks",226,"300643","992",alignment="name_conflict",
            extra="None of thirteen literal Army name candidates gives E. The two saved newspaper leads do not repair this mismatch."),
    9: Case("Allen Falbe-Hansen",227,"160343","105",alignment="name_conflict",
            extra="Do not attribute the other name’s Army category or normalize the original compound surname."),
    11: Case("Knute J Falck",227,"050842","530",alignment="name_conflict",
             extra="Keep the original corporal’s name and the nonmatching entry separate."),
    13: Case("August Falduti",227,"061042","340",occupation="Gardeners and groundskeepers",image=172,
             extra="The only literal name and the exact field point to the same dated entry. No park, cemetery or other employer is named."),
    17: Case("Raymond L Falkenstein",227,"170144","992",alignment="name_conflict",
             extra="The separate literal first-and-family name candidate gives G., not L. Neither source makes the adjoining Falkenthal row an alias."),
    22: Case("Thomas N Fall",227,"040943","992",alignment="name_conflict",
             extra="One of three literal Army candidates gives N.; no independent identifier links it to the printed filing."),
    29: Case("Joseph Famiglietti",228,"161142","619",occupation="Textile manufacturing occupations, not elsewhere classified",image=173,
             extra="Six literal name cards make the exact nonshared protected-field match essential. No specific mill, trade or firm is established."),
    37: Case("Victor C Fanfoni",228,"041142","048",layout=RESERVE,occupation="Draftsmen",image=171,
             extra="The reserve entry is as a private; the later index grade is separate. The category does not identify a drawing specialty or workplace."),
    43: Case("James Faraci",228,"121042","878",layout=RESERVE,
             occupation="Machine-shop and related occupations, not elsewhere classified",image=174,
             extra="Three literal-name candidates; only the exact nonshared field anchors the category. It does not establish a named machine shop or title."),
    44: Case("Joseph Faraguna",228,"171142","736",occupation=DRIVERS,image=174,
             extra="The dated civilian category does not identify the vehicle, duties or employer."),
    45: Case("Jack Farash",228,"270841","736",occupation=DRIVERS,image=174,
             extra="The 1941 entry predates OSS. The record does not establish the vehicle, duties or employer."),
    46: Case("Ruwin Farber",228,"100543","039",
             extra="The May 1943 entry records a residual professional category, not a specific occupation. A possible prewar Polish occupational lead lacks independent identification of the indexed man."),
}
HOLDS = {
    8:("Archie D Falardeau Jr.",227,W,
       "A single Army card has the complete Archie D. Falardeau Jr. name, but no protected-field correspondence has been verified. The August 1943 card's grade token is malformed. The exact date of the indexed Pfc.'s first assignment is not corroborated.",
       "Obtain the signed filing, date and place of first military duty; do not transfer the civilian code yet."),
    18:("Raymond L Falkenthal",227,W,
        "No literal Army-name hit. The nearby Raymond L. Falkenstein has a different printed surname and a conflicted identifier. No original evidence makes these filings interchangeable.",
        "Compare the signed surnames, complete L., first posting and service number or other distinct identifier before linking either original."),
    19:("Frank B Falkner",227,F,
        "Neither of two literal first-and-family-name Army cards gives B. The 1939 newspaper candidate and the separate Lieutenant Colonel Falknor filing do not establish an identity or job for this row.",
        "Verify signed surname and B., then compare the original service or civilian role and the saved 1939 newspaper page."),
    20:("Frank B Falknor",227,W,
        "One literal Army card gives Frank B. Falknor Jr. but dates from July 1946 and records a lower entry grade. It is not a contemporaneous crosswalk to the printed Lieutenant Colonel without Jr. Neighboring Falkner remains separate.",
        "Obtain the dated Lieutenant Colonel commission and signed surname; do not apply postwar entry fields or the other filing’s employer."),
    38:("Paul P Fanning",228,F,
        "One of ten literal Army candidates gives P.; it records a private in 1941, and the exploratory padded field did not match the later First Lieutenant filing. The wartime newspaper lead and the officer’s commission have not established the link.",
        "Check the complete P., original officer number and commission, then the saved 1945 page before using the earlier civilian code."),
}
PRESS = {
    3:("sn83020847/1943-04-15/ed-1/?sp=14","sn92070146/1939-12-12/ed-1/?sp=1"),
    19:("sn91068401/1939-06-23/ed-1/?sp=4",),
    38:("sn83025247/1945-06-22/ed-1/?sp=2",),
}
LITERAL = {
    6:("FAJANS IRVING","150442","PVT","097",1),
    8:("FALARDEAU ARCHIE D JR","050843","7VT","583",1),
    17:("FALKENSTEIN RAYMOND G","090141","PVT","316",1),
    19:("FALKNER FRANK H","140744","PVT","992",2),
    20:("FALKNOR FRANK B JR","170746","PV0","480",1),
    38:("FANNING PAUL P","020441","PVT","044",10),
}


def documentary(db, b, started, completed):
    docs=list(b["sources"])
    refs=(
        ("fajans-nash","https://albavolunteer.org/wp-content/uploads/2019/11/Volunteer2006-december-lowres.pdf#page=9",
         "Irving Fajans Papers Acquired by Tamiment","Michael Nash","Abraham Lincoln Brigade Archives, The Volunteer","2006-12",
         "Printed p. 7, PDF image 9; Tamiment director describes stock-clerk work, union activity, Spanish service and infantry-to-OSS transfer",B,None),
        ("fajans-christ","https://albavolunteer.org/2023/02/the-working-class-legacy-of-the-abraham-lincoln-brigade/",
         "The Working-Class Legacy of the Abraham Lincoln Brigade","Charlie Christ","Abraham Lincoln Brigade Archives, The Volunteer","2023-02-17",
         "Opening career paragraphs; Macy’s work in 1932 and retail union organizing",C,None),
        ("fajans-tamiment","https://findingaids.library.nyu.edu/tamwag/alba_069/all/",
         "Veterans of the Abraham Lincoln Brigade: Complaints of Discrimination during World War II",None,
         "Tamiment Library and Robert F. Wagner Labor Archives",None,"Box 1, Folder 43; wartime Irving Fajans papers, 1942–1944",A,"ALBA.069, Box 1, folder 43"),
        ("fajans-veterans","https://albavolunteer.org/2021/11/veterans-day/","Veterans Day",None,
         "Abraham Lincoln Brigade Archives, The Volunteer","2021-11","Roster of Spanish Civil War veterans; Isidore Irving Fajans, Army before OSS",B,None),
        ("fajans-roster","https://worldwartwoveterans.org/wp-content/uploads/2020/08/7th-Infantry-Regiment-3rd-Infantry-Division.pdf#page=12",
         "History of the Third Infantry Division in World War II: 7th Infantry Regiment roster","Donald G. Taggart, editor",
         "Infantry Journal Press; digitized by World War Two Veterans","1947",
         "Printed p. 456, PDF image 12; 7th Infantry Regiment roster gives Irving Fajans, Second Lieutenant",A,None),
        ("falnes-nyu","https://findingaids.library.nyu.edu/archives/mc_135/",
         "Oscar J. Falnes Papers: finding aid",None,"New York University Archives",None,
         "Biographical note; 1927 history appointment, 1941 leave and wartime intelligence work",B,"MC.135"),
        ("falnes-capital","https://oregonnews.uoregon.edu/lccn/sn90066132/1940-08-02/ed-1/seq-2/ocr/",
         "Woodburn: New York University Faculty Member Is Guest",None,"Capital Journal; Historic Oregon Newspapers","1940-08-02",
         "Image 2; contemporary notice gives Oscar J. Falnes’s NYU history faculty role",C,None),
        ("oss-timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
         "Office of Strategic Services: Timeline","National Archives and Records Administration","National Archives",None,
         "July 1941 Coordinator of Information and 13 June 1942 formal OSS creation; not a personal appointment record",A,None),
    )
    for key,url,title,creator,publisher,date,locator,quality,archive in refs:
        entry=source(P+key,url,title,creator,publisher,date,locator,quality)
        if archive:
            entry["archival_identifier"]=archive
        docs.append(entry)
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("macy","478afb16-55ec-5281-8176-c51953a05355","R. H. Macy & Company"),
        ("brigade","1d9fe664-af20-5819-85ba-f2c4a0623bd5","Abraham Lincoln Brigade"),
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("nyu-wsc","11a16f80-0316-5ea4-8d6b-3fca10651510","Washington Square College (New York University)"),
    )]
    orgs.append(organization(P+"retail-union","Department Store Employees Union","labor union","labor_nonprofit_and_religion",
                            city="New York",state_or_region="New York",
                            normalization_notes="Source name retained; no merger, local number, or successor assumed."))
    cases={r:(n,box,old,1,"ambiguous",I,None,note,f"Box {box}: {follow}",("army",),[])
           for r,(n,box,old,note,follow) in HOLDS.items()}
    cases[6]=("Irving Fajans",227,W,1,"high_confidence","documented_prewar_employer_found",
        ["Isidore Irving Fajans","Irv Fajans"],
        "The distinctive name and Second Lieutenant grade agree between the printed OSS filing and the 7th Infantry Regiment roster. Tamiment identifies the same man by a name-bearing wartime file, and Nash and the veterans’ register independently place him in the Army before his OSS transfer. The April 1942 literal Army card is supporting context, not an exact enlisted-field match.",
        "Box 227: compare original regimental transfer orders and first OSS duty. Request the union records to establish whether organizing after Spain was paid and whether any other civilian employer succeeded Macy’s.",
        ("army","fajans-tamiment","fajans-veterans","fajans-roster"),[
            result("macy","Macy’s","Stock clerk","employment","high",B,
                   "Reported hired around 1932; last date unknown","documented_prewar",
                   "Irving Fajans worked as a stock clerk at Macy’s in Manhattan in the early 1930s.",
                   "The archival acquisitions article and Christ’s labor history agree on Macy’s. Neither documents it as his last civilian employer, and later paid work is not inferred.",
                   ("fajans-nash","fajans-christ"),("fajans-tamiment",),field="named",location=("New York","New York","United States")),
            result("retail-union","Department Store Employees Union","Organizer and shop steward","professional_affiliation","high",B,
                   "Organizing began in the 1930s; union work resumed after his 1938 return from Spain","documented_prewar",
                   "Fajans organized for the Department Store Employees Union and resumed union work after returning from Spain.",
                   "Union work and shop-steward duties are documented. An employer relationship, pay and precise end dates are not.",
                   ("fajans-nash","fajans-christ"),location=("New York","New York","United States")),
            result("brigade","Lincoln Brigade","International Brigades volunteer in Spain","military_assignment","high",B,
                   "Went to Spain in 1937; returned to the United States in 1938","documented_prewar",
                   "Fajans served with the Lincoln Brigade in the Spanish Civil War before returning to the United States in 1938.",
                   "This was earlier service, not the military unit from which he transferred to OSS.",
                   ("fajans-nash","fajans-veterans"),location=(None,None,"Spain")),
            result("army-us","U.S. Army infantry","Second Lieutenant, infantry","military_assignment","high",B,
                   "Infantry before transfer in Italy; an exact transfer day is unverified","explicit_immediate",
                   "Fajans transferred from U.S. Army infantry service in Italy into the OSS.",
                   "Nash describes a transfer from the infantry. The 1947 published roster identifies him with the 7th Infantry Regiment, but no signed order establishes a specific subunit at the moment of transfer.",
                   ("fajans-nash","fajans-veterans"),("fajans-roster","fajans-tamiment"),location=(None,None,"Italy"),immediate=True),
        ])
    cases[25]=("Oscar Falnes",227,W,1,"high_confidence","documented_prewar_employer_found",
        ["Oscar J. Falnes","Oscar Julius Falnes"],
        "NYU’s faculty papers name Oscar Julius Falnes and describe his subsequent Scandinavian and Baltic intelligence work with OSS. The 1940 press independently corroborates the distinctive name, university and research field; no literal Army name candidate competes.",
        "Box 227: verify dated leave, the initial Coordinator of Information appointment or other government detail, and any separate order transferring Falnes to the newly created OSS.",
        ("army","falnes-nyu","falnes-capital","oss-timeline"),[
            result("nyu-wsc","New York University’s Washington Square College","History faculty member","employment","high",B,
                   "Joined faculty in 1927; NYU reports wartime leave beginning in 1941","documented_prewar",
                   "Oscar J. Falnes was a history faculty member at New York University’s Washington Square College before wartime intelligence service.",
                   "The 1940 newspaper confirms his faculty position. NYU describes a 1941 leave to join wartime intelligence but calls the destination OSS, which was formally founded in June 1942. No separate appointment establishes his exact title or direct predecessor on the first OSS day.",
                   ("falnes-nyu","falnes-capital"),("oss-timeline",),field="named",location=("New York","New York","United States")),
        ])
    extra=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    b["sources"]=extra.pop("sources")
    for key,items in extra.items():
        if isinstance(items,list):
            b.setdefault(key,[]).extend(items)
    return b


def build(db, comparison, census, context, started, completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Use the pinned sources.")
    printed=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    counts=census["counts_by_printed_row"]
    if len(printed)!=46 or {str(r) for r,_,_ in printed}!=counts.keys():
        raise ValueError("Recheck the complete compound-name census.")
    for r,expected in LITERAL.items():
        got=context["matches_by_printed_row"][str(r)]
        if len(got)!=expected[-1] or expected[:-1] not in [
            tuple(x[f] for f in ("name","entry_date_code","grade","occupation_code")) for x in got
        ] or sum(counts[str(r)].values())!=len(got):
            raise ValueError(f"Recheck literal candidate set at {PAGE}/{r}.")
    if counts["18"] or counts["25"] or counts["19"].get("middle_agrees",0):
        raise ValueError("Recheck exclusions and their original spellings.")
    pending=select_gaps(db,page=PAGE,limit=46)
    chosen=EXACT.keys()|HOLDS.keys()|{6,25}
    if pending["people_matching"]!=43 or not chosen <= {x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck the first-inspection queue.")
    for r,pointers in PRESS.items():
        urls=[u for u, in db.execute("""SELECT c.candidate_url
            FROM candidate_matches c JOIN person_source_links USING(person_id)
            JOIN source_records s USING(source_record_id) WHERE source_page=? AND source_row_number=?
            AND candidate_type='source' AND match_assessment='unreviewed'""",(PAGE,r))]
        if not all(any(u.endswith(p) for u in urls) for p in pointers):
            raise ValueError(f"Recheck saved press leads at {PAGE}/{r}.")
    # The exact-field helper predates compound given-name support; it expects
    # the legacy literal-name population. Validate the full census above first.
    eligible={str(r) for r,s,g in printed if literal_name_prefix(s,g) is not None}
    legacy=dict(census,counts_by_printed_row={r:counts[r] for r in eligible})
    b,decisions=build_exact_page(db,comparison=comparison,census=legacy,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    b=documentary(db,b,started,completed)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HOLDS:
            a["rejection_reasons"]=HOLDS[r][3]
        if r in PRESS:
            a["research_notes"]+=" Saved newspaper leads remain unverified and are not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(19,11,12):
        raise ValueError("Recheck exact first-inspection, finding and decision counts.")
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
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
