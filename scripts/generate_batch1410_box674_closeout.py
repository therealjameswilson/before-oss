"""Recheck all Box 674 filings, including the two after the page break."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN

DATE,BOX,P="2026-12-05",674,"b1410-box674-"
OUT=ROOT/f"research/evidence-box674-closeout_batch-1410_{DATE}.json"
REVIEWER="Before OSS: Box 674 military record comparisons, independent roster and job chronology"
H,U,F,AMB="high_confidence","unresolved","confirmed","ambiguous"
ID="needs_identity_review"
SAMP=("The complete unshared Army field gives Anthony G. with a one-vowel difference in the uncommon surname. "
      "The Denver Public Library roster independently gives Anthony G. Sampatacacus, matching the indexed surname and initials.")
SANBORN=("The contemporary obituary and the Congressional Record agree on the initialized name and wartime fire-protection background. "
         "The obituary dates Army entry; the Senate account does not place War Department work before or after OSS accession.")

# Row key, printed name and grade, identity, disposition, evidence inspected and next source.
ROWS={
 (407,31):("Michael J Sammarco","PVT",H,TEMPORAL,("code171",),
    "The exact nonshared field and single initialized literal hit agree on the April 1943 Army card. The transportation code has three alternative types of agent, not a named railroad.",
    "Find the signed early unit and a transportation directory that names his workplace."),
 (407,32):("Sara L Sammon","CAF-5",U,ARCHIVE,(),
    "No located authority bridges this initialized name and grade to a dated pre-OSS civilian employer. Similar Sammon and Sammons names do not resolve it.",
    "Request the signed CAF-5 application and earlier position."),
 (407,33):("William Samolin","CAPT",AMB,ID,("uhart",),
    "The later University of Hartford record identifies a faculty member with this exact name, not a wartime captain. A nearby military biography in the same bulletin is another faculty member.",
    "Find independent evidence connecting the captain to a signed commission and dated earlier work; do not assign the postwar academic biography."),
 (407,34):("A G Sampatacacus","T-5",H,TEMPORAL,("tenth","code174","lowell"),
    SAMP,"Check service orders for the start and end of the 85th Infantry posting and the OSS transfer. The directory's 1946 schooling is not a pre-OSS employer."),
 (407,35):("Joseph S Sample","2ND LT",U,ID,(),
    "Two literal, initialized Army leads do not supply a comparable full field or a dated commission for this filing.",
    "Locate the commission and a second independent identifier before attributing a candidate's occupation."),
 (407,36):("Bryan T Samples","PVT",H,ARCHIVE,("code172",),
    "The agreeing unshared field and distinct initialized name date Army entry to March 1942. The farmhand code names neither a farm nor an owner.",
    "Find a signed workplace, later military unit, and dated OSS accession."),
 (407,37):("Herbert A Sampson","T SGT",U,ID,(),
    "The shortened field probe misses. One initialized literal Army lead does not independently bridge the printed Technical Sergeant filing.",
    "Find the original field, grade and transfer papers. Leave the literal lead's job unassigned."),
 (407,38):("Paul W Sampson","LT JG",U,ID,("council",),
    "A literal Army lead lacks a Naval commission bridge. The Los Angeles Council index also names Paul W. Sampson; it does not establish this Navy officer's identity or career.",
    "Obtain a Navy appointment, service unit and dated identity corroboration before assigning civilian work."),
 (407,39):("Alexander Z Samu","PVT",H,TEMPORAL,("code173",),
    "The full protected field and initialized name agree on August 1942 Army intake. The leather-manufacturing category names no tannery or specific duty.",
    "Find a period occupational directory, employer or contract and the OSS movement order."),
 (407,40):("Richard M Samuel","M SGT",U,ID,(),
    "One initialized literal Army lead does not establish this Master Sergeant filing. The initials and grade alone do not date a posting.",
    "Find two independent identifiers, the earliest unit and named civilian employer."),
 (407,41):("Nicholas Sanabria","PVT",H,TEMPORAL,("code177",),
    "The exact nonshared field and single literal hit agree on March 1943 Army intake. A residual manufacturing code neither names a workplace nor identifies a product.",
    "Find the wartime employment statement and original orders before assigning a factory or unit."),
 (407,42):("Albert W Sanborn","M SGT",U,ID,(),
    "The full field misses. An initialized literal lead differs by one digit; no second clue independently selects it.",
    "Check the handwritten field, dated rank and earliest Army assignment before attaching the near match."),
 (407,43):("Arlene Sanborn","CAF-3",U,ARCHIVE,(),
    "The exact name and civilian grade have no verified pre-OSS workplace or independently matched appointment in the reviewed material.",
    "Request the signed application; do not infer a link to the adjacent military filings."),
 (407,44):("Forrest J Sanborn","MAJ",F,TEMPORAL,("obit","senate","mutuals"),
    SANBORN,"Date both reported insurer relationships with contemporary NFPA or employer records and compare the dated War Department appointment to the OSS accession."),
 (407,45):("Eunice W Sanches","CAF-3",U,ARCHIVE,(),
    "No independent career or appointment record bridges the printed Sanches spelling to a Sanchez candidate.",
    "Read the signed CAF-3 application and name variants; do not normalize the surname to the adjacent filing."),
 (407,46):("Armando Sanchez","T-4",H,TEMPORAL,("code171",),
    "The exact unshared field selects one of seven literal name results and dates April 1943 Army intake. The residual agent-or-appraiser category does not name an industry.",
    "Confirm original posting and OSS sequence; find a source naming the earlier workplace."),
 (408,1):("Charles A Sanchez","2ND LT",U,ARCHIVE,("index408",),
    "The page-start filing is in Box 674. No reviewed document independently ties a dated commission and earlier employer to this initialized name.",
    "Retrieve the commission and corroborate identity before assigning any military or civilian role."),
 (408,2):("Erie Y Sanchiomi","T-4",U,ARCHIVE,("index408",),
    "The first name is Erie as printed. The full field and bounded literal name probes miss, without proof of another spelling.",
    "Find the signed name and a dated service document; do not infer a transliteration."),
}
CARDS={
 (407,31):("name_agrees","150443","144",ENTRY),
 (407,34):("name_conflict","100343","513",ENTRY),
 (407,36):("name_agrees","280342","316",ENTRY),
 (407,39):("name_agrees","030842","659",ENTRY),
 (407,41):("name_agrees","100343","963",ENTRY),
 (407,46):("name_agrees","210443","148",ENTRY),
}
MISSES={(407,37),(407,42),(408,2)}
LITERALS={31:1,35:2,36:1,37:1,38:1,39:1,40:1,41:1,42:1,46:7}
OCCUPATIONS={
 31:("code171","Ticket, station and express agents in transportation"),
 34:("code174","Skilled miscellaneous-products manufacturing, not elsewhere classified"),
 36:("code172","Farmhand on a general farm"),
 39:("code173","Semiskilled leather-manufacturing occupational category"),
 41:("code177","Nonprocess manufacturing occupations, not elsewhere classified"),
 46:("code171","Agent or appraiser, not elsewhere classified"),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],"","230/86/40/01") for k,v in ROWS.items()]
    indexed,review=plan(db,407,408,True)
    selected={k:(v["page"],v["row"]) for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES
    assert {key for k,key in selected.items() if review[k]["comparison_basis"]!="exact_eight_digit"}=={(407,37)}
    assert not any(review[k]["shared_identifier"] for k in selected)
    seen={}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if k:=selected.get((card.source_record_id,card.person_id)):
            assert k not in seen
            seen[k]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if k==(407,34):
                assert tuple(_tokens(card.army_name))==("SAMPATACUCUS","ANTHONY","G")
    assert seen==CARDS
    probes={f"{p}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
            for p,r,last,first,mi,suffix,field in db.execute("""SELECT source_page,source_row_number,last_name,
            first_name,middle_name_or_initial,suffix,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,))}
    results=scan_name_leads_bounded(archive,probes)
    assert {int(k.split("-")[1]):len(v.leads) for k,v in results.items() if v.leads and k.startswith("407-")}==LITERALS
    assert not any(v.saturated or (v.leads and k.startswith("408-")) for k,v in results.items())
    assert results["407-42"].leads[0].digit_differences==1


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,407,31,BOX),locator="Printed p. 407, rows 31–46; Box 674"),
          dict(index_doc(idx,P,408,1,BOX),key=P+"index408",locator="Printed p. 408, rows 1–2; Box 674"),
          dict(army,key=P+"army",locator="Exact, shortened and bounded literal comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46; entry and civilian occupation fields")]
    for pg,label in ((171,"Transportation agents; agents and appraisers"),(172,"General farmhands"),
                     (173,"Leather manufacturing"),(174,"Miscellaneous products manufacture"),(177,"Nonprocess manufacturing")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    earlier=json.loads((ROOT/"research/evidence-page407-salz-sanchez-review_batch-835_2026-10-16.json").read_text())
    for ref,key in (("obit","loc-evening-star-sanborn-b835"),("senate","govinfo-sanborn-b835"),("mutuals","phcp-fire-air-war-sanborn-b835")):
        d,=(d for d in earlier["sources"] if d["key"]==key)
        docs.append(dict(d,key=P+ref))
    for ref,url,title,creator,publisher,date,locator,quality in (
      ("tenth","https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf#page=796","Members of the 10th Mountain Division","10th Mountain Division Resource Center","Denver Public Library",None,
       "PDF image 796, Sampatacacus, Anthony G., Company G, 85th Infantry; dates not listed",B),
      ("lowell","https://ldsgenealogy.com/MA/books/Lowell-MA-City-Directory-1946-part-93.htm","Lowell, Massachusetts City Directory, 1946",None,"Lowell city directory (transcribed copy)","1946",
       "Surname section, Anthony G. Sampatacacus; postwar student entry, no address retained",C),
      ("uhart","https://www.uhartnews.com/Vol2No20.pdf#page=8","University of Hartford News, vol. 2, no. 20","University of Hartford","University of Hartford News","1970-03-11",
       "Printed p. 8, chair of the Committee on Scholarly Publications; not a wartime appointment",B),
      ("council","https://ens.lacity.org/clk/rmdroot/clkrmdroot325980332_12102012.pdf#page=18","Los Angeles City Council subject index, T","Office of the City Clerk","City of Los Angeles",None,
       "PDF image 18, Tunnels; names a Paul W. Sampson but does not establish military identity or employment",A),
    ):
        docs.append(source(P+ref,url,title,creator,publisher,date,locator,quality))
    return docs


def roles(k):
    p,r=k
    if k not in CARDS and k!=(407,44):
        return []
    if r==44:
        return [
            result("army","U.S. Army","Army entry","military_assignment","high",C,
                "Entry year reported in obituary; month and unit not given",OPEN,
                "The obituary reports that Sanborn entered the Army in 1942.",
                "The source establishes Army entry, not the dated handoff into OSS.",("obit",),start="1942"),
            result("war","War Department","Industrial plant-protection work","government_assignment","high",A,
                "During part of World War II; assignment dates not stated",OPEN,
                "A 1947 Senate account identifies Sanborn's plant-protection work for the War Department during part of the war.",
                "The account does not establish timing relative to OSS or whether a separate employment contract existed.",("senate",),("obit",)),
        ]
    ref,occupation=OCCUPATIONS[r]
    date=historical_entry_date(CARDS[k][1])
    basis=EARLY if r==36 else OPEN
    context=("tenth",) if r==34 else ()
    parts=[
        result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
            "Date of Army card; not the start of a named posting",basis,
            f"The attributable Army card dates intake to {date}.",
            "The Army card does not date a specific posting or the OSS accession.",("army","tech"),context,start=date),
        result(None,None,occupation,"unknown","medium",A,
            "Civilian occupational code on the matching intake card",basis,
            f"The matching Army card records the civilian occupational category: {occupation}.",
            "The recorded category does not identify an employer, job dates, or specific duties.",("army",ref),context),
    ]
    if r==34:
        parts.append(result("army","Company G, 85th Infantry Regiment, 10th Mountain Division",
            "Company G, 85th Infantry Regiment","military_assignment","high",B,
            "Wartime roster entry; no posting or departure date",OPEN,
            "The Denver Public Library roster assigns Anthony G. Sampatacacus to Company G, 85th Infantry.",
            "This unit is not assigned to his Army intake date or represented as the immediate OSS predecessor.",("tenth",),("army",)))
    return parts


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    war_id,=db.execute("""SELECT organization_id FROM organizations WHERE lower(canonical_name)
        IN ('u.s. war department','war department','united states war department') ORDER BY
        CASE canonical_name WHEN 'United States War Department' THEN 0 ELSE 1 END, organization_id LIMIT 1""").fetchone()
    docs=documents()
    orgs=[existing_org(db,P+"army",ARMY_ID),existing_org(db,P+"war",war_id)]
    b=None
    for page in (407,408):
        subset={r:(name,BOX,ARCHIVE,5,who,status,
            ["Anthony G Sampatacacus","Anthony G Sampatacucus"] if (pg,r)==(407,34) else None,
            match,f"Box 674: {follow}",("army",*refs),roles((pg,r)))
                for (pg,r),(name,_,who,status,refs,match,follow) in ROWS.items() if pg==page}
        out=assemble(db,started,completed,docs,orgs,subset,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for a in out["research_attempts"]:
            r=int(a["key"].rsplit("-",1)[1])
            row=ROWS[(page,r)]
            a.update(key=P+f"attempt-{page}-{r}",query_variant_type="box674_documentary_review",
                query_text=f"{row[0]}: Box 674 printed row; applicable Army field and bounded literal-name probes; "+", ".join(row[4]),
                candidate_sources_rejected=int(row[3]==ID or (page,r)==(408,2)),rejection_reasons=row[5])
            if (page,r)==(407,34):
                out["claims"].append(dict(key="identity-anthony-sampatacucus-b835",person_id=a["person_id"],claim_type="identity",
                    claim_text=SAMP,evidence_paraphrase=SAMP,identity_match_assessment=SAMP,match_notes=SAMP,
                    temporal_assessment="The sources resolve the spelling difference but do not date his posting or OSS transfer.",
                    source_quality=A,claim_confidence="high",publication_status="published",
                    sources=[dict(source_key=P+x) for x in ("index","army","tenth")]))
        if b is None:
            b=out
        else:
            for key in ("research_attempts","person_updates","affiliations","claims"):
                b[key].extend(out[key])
    assert len({a["key"] for a in b["research_attempts"]})==len(ROWS)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
