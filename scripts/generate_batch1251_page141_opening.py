"""First inspections on page 141: legal appointments and guarded Army matches."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 141, "2026-12-01", "b1251-p141-open-"
REVIEWER = "Before OSS: page 141 opening, Creekmore Fath’s legal and military sequence"
OUT = ROOT / "research/evidence-page141-opening_batch-1251_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1251_page141_opening.csv"
I, W, F = "needs_identity_review", "in_progress", "candidate_found"
DC = ("Washington","District of Columbia","United States")
TEXAS = ("Austin","Texas","United States")
EXACT = {
    1: Case("Edward L Farhat",228,"040144","992",occupation="Student",image=304,
            extra="One of two literal Army cards gives L.; the exact protected comparison distinguishes it. No school or dates of attendance are given."),
    8: Case("Donald W Farmer",228,"011144","736",occupation="Chauffeurs and drivers: bus, taxi, truck or tractor",image=174,
            extra="Two of twenty-four literal names give W.; only the exact protected field agrees with this record. None of the saved newspaper leads has established an employer."),
    12: Case("Oral E Farmer",228,"050542","999",
             extra="A single distinctive full-name card agrees with the index, but the uninformative civilian field does not establish a job or unemployment."),
    13: Case("Robert L Farmer",228,"050444","581",alignment="name_conflict",
             extra="Twenty-two of 103 literal names give L.; their entries do not resolve the different name returned by the exact printed field."),
    26: Case("John F Farrell",229,"151143","992",
             extra="The high-frequency middle-initial match still needs independent corroboration of service and earlier status."),
    27: Case("Joseph M Farrell",229,"080343","482",
             extra="The printed T/5 is not the Army entry grade. An independent first posting or locality is needed before using the civilian category."),
    28: Case("Luis O Farrell",229,"250742","653",occupation="Chemical-product production occupations, not elsewhere classified",image=176,
             extra="The only literal name gives O. and agrees with the protected field. The broad category identifies no process, title or company."),
    29: Case("Morris Farrell",228,"080942","993",alignment="name_conflict",
             extra="No literal name card independently resolves the nonmatching exact-field result."),
    30: Case("William T Farrell",229,"270142","105",
             extra="A private on the Army card and a master sergeant in the printed OSS index may be compatible, but no dated rank progression has been traced."),
    36: Case("James W Farris",229,"040542","536",
             extra="Nine of seventy-two literal records give W.; independent linkage matters even with an apparently exact field."),
    37: Case("Thomas H Farrow",229,"210543","992",occupation="Student",image=304,
             extra="Exact protected and name fields agree. The Army entry-grade token is malformed; it does not establish a commission start or school."),
    40: Case("Bruno F Fasinich",229,"290840","819",occupation="Textile manufacturing occupations, not elsewhere classified",image=173,
             extra="Only one literal candidate gives this distinctive full name. The 1940 entry precedes OSS and names neither a mill nor a particular trade."),
    41: Case("Charles E Fasolo",229,"030942","175",layout=RESERVE,alignment="surname_given_only",
             extra="The reserve-entry record omits the printed E.; no independent link justifies attributing a civilian category."),
}
COMMON = {
    26: (259,25,"The Army entry gives Pfc.; there is no printed rank. No school or claimed student status transfers from this match alone."),
    27: (123,6,"The Army entry is as a private; the index gives T/5. There is no dated corroboration of the grade progression or an employer."),
    30: (172,5,"The Army entry is as a private; the index gives Master Sergeant. No corroborating date, unit or locality for that progression was found."),
    36: (72,9,"The index does not give an independent unit or locality. No civilian category transfers from this comparison alone."),
}
HOLDS = {
    10:("John W Farmer",228,F,
        "The exploratory padded field did not match. Thirteen of 98 literal Army names give W. The printed CMP line and the uninspected press leads do not identify one of those candidates.",
        "Compare the signed Office or Corps designation, first posting and protected field, then review the saved press leads. Do not merge with John Peter Farmer.",()),
    11:("John Peter Farmer",228,W,
        "No literal Army record with both given names. The name John W. Farmer represents a separate original, not an abbreviation supported by the evidence.",
        "Locate the signed full name and earliest posting and verify a dated occupation or employer for this person.",()),
    16:("Glenn J Farnsworth",229,W,
        "One of two literal Army cards gives J. and a February 1941 entry. The exploratory padded field did not match. The printed infantry notation is not an independent crosswalk to that candidate’s civilian field.",
        "Verify the full signed J., Infantry posting and the exact field type before applying that Army entry and any work category.",()),
    18:("Pierre Faroux",230,W,
        "The printed filing is French and gives S/Lt. No literal Army result. Other Faroux or Farroux names and modern officers do not identify the indexed man.",
        "Find signed full French names, wartime commission and network dossier, then compare the earliest French or Allied assignment.",()),
    32:("LaRoyston C Farrington",229,F,
        "No literal Army record. Nothing inspected connects the unusual printed LaRoyston name with a dated department or employer; the saved 1943 press hit is unverified.",
        "Use the first posting and signed spelling to locate the right individual and check the saved Washington newspaper page.",()),
    42:("Raymond B Fass",226,W,
        "The original gives a naval-style lieutenant (senior grade) rank. No literal Army result, and a roster for another Fass does not establish this officer’s earlier appointment or job.",
        "Find the corresponding wartime Navy register or original service record with full B. and first dated duty.",()),
    43:("Robert C Fate",229,W,
        "One Army card gives the same initial but is dated February 1946 with a technical-sergeant grade. The unnumbered OSS record gives Staff Sergeant; there is no dated corroboration for a wartime role or earlier job.",
        "Find a dated wartime unit record with full C.; compare it to the postwar record before attributing earlier duties.",()),
    45:("Maurice Fatio",229,W,
        "No literal Army record. The Palm Beach archive and NPS document a Swiss-born architect of the exact name, his work for Lindeberg and a Treanor partnership, but neither establishes that he appears in this unnumbered OSS filing. Do not assign a civilian employer from the architectural biography alone.",
        "Verify first posting, signed identity and a dated connection to the architect before assigning Lindeberg, Treanor and Fatio, or any other design work.",("fatio-nps","fatio-archive")),
}
CARD_PRECHECK = {
    16:("FARNSWORTH GLENN J","030241",2),
    43:("FATE ROBERT C","160246",1),
    44:("FATH CREEKMORE W","200743",1),
}


def documentary(db,b,started,completed):
    docs=list(b["sources"])
    refs=(
        ("fath-ut","https://endowments.giving.utexas.edu/creekmore-and-adele-hay-fath-endowments/",
         "Creekmore and Adele Hay Fath Endowments",None,"The University of Texas at Austin",None,
         "Career chronology from legal education and Austin practice through federal offices and Army/OSS assignment",B),
        ("fath-ttu","https://www.depts.ttu.edu/swco/guide/f.php","Manuscripts Guide – F: Fath, Creekmore",None,
         "Southwest Collection, Texas Tech University",None,"Fath collection note; entered Austin law practice in 1939 and served in the Army during the war",B),
        ("fath-obit","https://www.legacy.com/us/obituaries/statesman/name/creekmore-fath-obituary?id=24210611",
         "Creekmore Fath obituary",None,"Austin American-Statesman","2009",
         "Career paragraphs; education, legal practice, federal legal positions and military chronology",C),
        ("fath-post","https://www.washingtonpost.com/archive/local/2009/06/29/tex-lawyers-activism-nurtured-by-new-deal/33ebc5b1-5da1-4d61-b8a1-44f5e09af559/",
         "Texas lawyer’s activism nurtured by New Deal","Joe Holley","The Washington Post","2009-06-29",
         "Identifies the full name Creekmore West Fath, his degree, law practice, Seaway appointment in 1941 and Army service",C),
        ("house-tolan","https://www.archives.gov/legislative/guide/house/chapter-22.html",
         "Guide to House Records: Chapter 22",None,"Center for Legislative Archives, National Archives",None,
         "Select Committee to Investigate Interstate Migration of Destitute Citizens and Select Committee Investigating National Defense Migration; mandate and committee succession",A),
        ("senate-patents","https://www.archives.gov/legislative/guide/senate/chapter-13.html",
         "Guide to Senate Records: Chapter 13",None,"Center for Legislative Archives, National Archives",None,
         "Patents Committee; Senator Homer Bone correspondence identifies committee counsel Creekmore Fath",A),
        ("bew-closure","https://www.archives.gov/research/guide-fed-records/groups/169.html",
         "Records of the Foreign Economic Administration [FEA]",None,"National Archives",None,
         "RG 169.4.1; establishes that the Board of Economic Warfare was abolished on July 15, 1943",A),
        ("fatio-nps","https://npgallery.nps.gov/NRHP/GetAsset/289465e2-2f08-40e8-b88a-556e8c5f8d17#page=20",
         "National Register of Historic Places nomination: historical context on Maurice Fatio",None,"National Park Service",None,
         "Maurice Fatio section and note 35; early Lindeberg and Treanor work, no documented OSS connection",A),
        ("fatio-archive","https://preservationfoundationofpalmbeach.libraryhost.com/agents/people/15",
         "Fatio, Maurice, 1897–1943",None,"Preservation Foundation of Palm Beach Architectural Archives",None,
         "Biographical note and finding aid for architectural drawings; does not identify the indexed OSS person",B),
    )
    docs.extend(source(P+k,*fields) for k,*fields in refs)
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("ut","b32bddda-c39e-5948-a605-0a2b0a1d3a97","University of Texas at Austin"),
        ("bew","c560e197-f162-5279-b2f2-b75de9c71872","Board of Economic Warfare"),
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
    )]
    for k,n,kind,note in (
        ("migration","House Select Committee to Investigate Interstate Migration of Destitute Citizens","House select committee",
         "Predecessor to the separate national defense migration mandate; contemporary name retained."),
        ("defense-migration","House Select Committee Investigating National Defense Migration","House select committee",
         "Successive Tolan committee appointment and mandate, not a separate private employer."),
        ("seaway","President’s Advisory Commission on the St. Lawrence Seaway and Power Project","presidential commission",
         "Name as reported by the University of Texas; not a present-day seaway authority."),
        ("patents","U.S. Senate Committee on Patents","Senate committee",
         "The contemporary Senate Committee named in the National Archives records; not the later Judiciary subcommittee."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=kind,sector="federal_government",
                         city=DC[0],state_or_region=DC[1],country=DC[2],normalization_notes=note))
    cases={r:(name,box,prior,1,"ambiguous",I,None,m,f"Box {box}: {n}",("army",*ctx),[])
           for r,(name,box,prior,m,n,ctx) in HOLDS.items()}
    cases[44]=("Creekmore W Fath",229,W,1,"high_confidence","documented_prewar_employer_found",
        ["Creekmore West Fath","Creekmore Fath"],
        "The distinctive full name is consistent across the OSS index, the July 1943 literal Army card, and the independent published biography. University of Texas records explicitly place his Army and subsequent OSS assignments in that sequence. The nine-character printed field was not treated as an enlisted identifier, and the discordant civilian code in the Army candidate is not substituted for documented legal work.",
        "Box 229: obtain the signed draft and OSS orders and look for a personal appointment record from the five-day interval between the Board’s abolition and the Army-card date. No successor-agency position or exact Army subunit has been inferred.",
        ("army","fath-ut","fath-post","fath-ttu","bew-closure","senate-patents","house-tolan"),[
            result("ut","The University of Texas","Liberal arts and law student","student","high",B,
                   "Attended from 1933; law degree recorded in 1939","documented_prewar",
                   "Fath studied at the University of Texas and completed his law degree in 1939.",
                   "The schools are educational institutions for this claim, not his employers.",
                   ("fath-ut","fath-post"),("fath-ttu",),location=TEXAS),
            result(None,None,"Attorney in private practice with Bob Eckhardt","self_employment","high",B,
                   "Opened an Austin practice in 1939; moved to Washington in September 1940","documented_prewar",
                   "Fath entered private law practice in Austin with Bob Eckhardt in 1939.",
                   "The sources identify the practice and partner, not a formal firm name. No continuous practice after the Washington move is asserted.",
                   ("fath-ttu","fath-ut","fath-post"),location=TEXAS),
            result("migration","Special Committee to Investigate the Interstate Migration of Destitute Citizens","Acting counsel","government_assignment","high",B,
                   "Moved to Washington for this role in September 1940","documented_prewar",
                   "Fath served as acting counsel to the House committee on interstate migration in 1940.",
                   "Separate appointment under the first Tolan mandate. The House guide confirms committee history rather than the individual appointment.",
                   ("fath-ut","fath-obit"),("house-tolan",),location=DC),
            result("defense-migration","Special Committee to Investigate National Defense Migration","Counsel","government_assignment","high",B,
                   "After the interstate migration role and before the 1942 Patents appointment","documented_prewar",
                   "The University of Texas chronology records Fath as counsel under the later national defense migration mandate.",
                   "Two names reflect successive mandates and the recorded sequence, not two unrelated businesses or an assumed second salary.",
                   ("fath-ut","fath-obit"),("house-tolan",),location=DC),
            result("seaway","President’s Advisory Commission on the St. Lawrence Seaway and Power Project","Counsel","government_assignment","high",C,
                   "Appointment reported in 1941","documented_prewar",
                   "Fath was appointed counsel to the presidential advisory commission on the St. Lawrence Seaway and Power Project.",
                   "A federal legal appointment preceding the Senate Patents work. No exact start or end day is asserted.",
                   ("fath-ut","fath-post"),location=DC),
            result("patents","U.S. Senate Committee on Patents","General Counsel","government_assignment","high",A,
                   "Named to the role in 1942 and documented in wartime correspondence","documented_prewar",
                   "Fath served as counsel to the Senate Patents Committee, working on its wartime investigation of cartels.",
                   "The archives explicitly identify Fath as committee counsel. The individual tenure and exact promotion dates are not given in the finding aid.",
                   ("senate-patents","fath-ut"),("fath-post",),location=DC),
            result("bew","Board of Economic Warfare","Assistant General Counsel","government_assignment","high",B,
                   "Reported after the Senate Patents work in 1943; the Board was abolished July 15","documented_prewar",
                   "The University of Texas chronology places Fath at the Board of Economic Warfare as Assistant General Counsel before his Army service.",
                   "The Board is the latest documented civilian agency in this sequence. The possible interval between its closure and his Army entry is not documented, so an exclusive last-employer or successor-agency claim is withheld.",
                   ("fath-ut","fath-obit"),("bew-closure","army"),location=DC),
            result("army-us","US Army","Army service before OSS assignment","military_assignment","high",B,
                   "Drafted in 1943; exact order and first OSS day unverified","explicit_immediate",
                   "Fath was drafted into the U.S. Army and subsequently assigned from Army service to the OSS.",
                   "The institutional chronology explicitly places the OSS assignment within Army service; it does not identify an immediate subunit or a separate dated White House predecessor appointment.",
                   ("fath-ut","fath-ttu"),("army","fath-post"),immediate=True),
        ])
    extra=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    b["sources"]=extra.pop("sources")
    for key,items in extra.items():
        if isinstance(items,list):
            b.setdefault(key,[]).extend(items)
    return b


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck source pins and times.")
    printed=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    counts=census["counts_by_printed_row"]
    if len(printed)!=46 or {str(r) for r,_,_ in printed}!=counts.keys():
        raise ValueError("Recheck complete name-census population.")
    chosen=EXACT.keys()|HOLDS.keys()|{44}
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=45 or not chosen <= {x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck first-inspection population.")
    for r,name_entry in CARD_PRECHECK.items():
        name,d,total=name_entry
        cards=context["matches_by_printed_row"][str(r)]
        if len(cards)!=total or sum(counts[str(r)].values())!=total or (
            name,d) not in [(x["name"],x["entry_date_code"]) for x in cards]:
            raise ValueError(f"Recheck literal name and date at {PAGE}/{r}.")
    if any(counts[str(r)] for r in (11,18,32,42,45)) or (
        sum(counts["10"].values()), counts["10"].get("middle_agrees"))!=(98,13):
        raise ValueError("Recheck absent candidates and collisions.")
    fath,=context["matches_by_printed_row"]["44"]
    if (fath["grade"],fath["occupation_code"],fath["layout"])!=("PVT","226","enlistment"):
        raise ValueError("Recheck the discrepant civilian code without assigning it.")
    padded={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in compare["rows"] if x["row"] in (10,16)}
    if padded!={r:("seven_digit_zero_padded_lead",0) for r in (10,16)}:
        raise ValueError("Recheck the exploratory padded fields.")
    eligible={str(r) for r,s,g in printed if literal_name_prefix(s,g) is not None}
    legacy=dict(census,counts_by_printed_row={r:counts[r] for r in eligible})
    b,decisions=build_exact_page(db,comparison=compare,census=legacy,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for r,(total,middle,context_note) in COMMON.items():
        seen=counts[str(r)]
        if (sum(seen.values()),seen.get("middle_agrees"))!=(total,middle):
            raise ValueError(f"Recheck name collision at {PAGE}/{r}.")
        i=sorted(EXACT).index(r)
        candidate,_,_=decisions[i]
        attempt,=[a for a in b["research_attempts"] if a["key"]==P+f"attempt-{r}"]
        update,=[u for u in b["person_updates"] if u["person_id"]==attempt["person_id"]]
        rationale=(f"The protected field agrees, but {middle} of {total} literal Army name records share the indexed initial. "
                   f"{context_note}")
        action=f"Box {EXACT[r].box}: trace signed full name, locality and a dated unit or civil record before assigning the Army occupation."
        decisions[i]=(candidate,"plausible",rationale)
        update.update(identity_status="ambiguous",identity_evidence=rationale,research_status=I,
                      archival_review_priority="high",next_action=action)
        attempt.update(research_notes=rationale,rejection_reasons="No occupational finding from a held common-name candidate.",
                       next_action=action)
    b=documentary(db,b,started,completed)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HOLDS:
            a["rejection_reasons"]=HOLDS[r][3]
        if r in (8,10,13,26,27,30,32,36):
            a["research_notes"]+=" Saved newspaper leads are not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(22,13,13):
        raise ValueError("Recheck numbers of inspections, claims and decisions.")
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
