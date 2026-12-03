"""Validate Box 587 routing, Army comparisons, and Robert R. Parrish's earlier work."""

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

DATE, BOX, LOC = "2026-12-03", 587, "230/86/38/02"
OUT = ROOT / f"research/evidence-box587-closeout_batch-1323_{DATE}.json"
RKO_ID = "4d80c49f-2208-5c9e-8a25-c8da9544197e"
QUIGLEY = ("https://www.worldradiohistory.com/Archive-International-Television-Almanac/1974/"
           "International-Television-Almanac-1974-Whos-Who.pdf#page=179")
AFI = "https://catalog.afi.com/Film/5203-THE-INFORMER?cxt=filmography"
GLOBES = "https://goldenglobes.com/articles/filmmakers-autobiographies-robert-parrish-true-hollywood-child/"
NARA_FILM = ("https://unwritten-record.blogs.archives.gov/2014/12/03/"
             "its-no-citizen-kane-legendary-cinematographer-gregg-toland-directs-december-7th/")
PARRISH, PARSEN, PASHCOW = 35822,35828,35902
U,H,CF,CS = "unresolved","high_confidence","conflicting","conflicting_sources"
OCC,PREWAR = "occupation_only_found","documented_prewar_employer_found"
CASES = {
    35814:("Devereux Parle",None,H,
           "The nonshared exact Army card matches the indexed name and records November 1944 entry and a residual managers/officials category, not a specific workplace.",
           "Obtain signed civilian history, date of first service and order to OSS.",()),
    35815:("Mary J Parlink","Caf-5",U,
           "The civilian grade and matching or similar names do not identify a predecessor agency or employer.",
           "Find the signed civilian appointment and dated prior employment.",()),
    35816:("Maurice K Parnes",None,U,
           "The comparison-only padded field is empty. Names without the matching initial and corroborating wartime document are insufficient.",
           "Locate the signed full name, first appointment and dated earlier work.",()),
    35817:("William F Parobecher","T/Sgt",U,
           "The comparison-only padded field reaches a different name. Similar spelling to another indexed filing does not support a merge or assignment of its Army record.",
           "Inspect the original signed orders and reconcile the spelling using independent records.",()),
    35818:("Otmar B Parolla","Pfc",H,
           "The nonshared exact Army card records March 1943 entry and a secondary-school teaching/principal category. A Ritchie roster lists the same full name and initial, but does not date training or its relation to OSS.",
           "Find signed training and OSS orders and the specific school, if any; do not adopt the occupation or background of another Parolla.",("ritchie",)),
    35819:("William Parosbeck",None,U,
           "The padded field is empty. The distinct printed surname is retained; there is no direct link to the Parobecher filing.",
           "Verify the original spelling, branch and named predecessor in signed documents.",()),
    35820:("Lawrence E Parr","T-5",H,
           "The nonshared exact Army card dates February 1943 entry and gives a general-farm hand category. It does not identify a farm or a self-employed farmer.",
           "Find the exact civilian role, named farm and first duty orders.",()),
    35821:("Michael F Parrino","1st Lt",U,
           "The padded comparison reaches a different name; it supplies no biography for the indexed officer.",
           "Request commission documents and the first signed military and civilian history.",()),
    PARRISH:("Robert R Parrish","CSP P",H,
           "The trade almanac uses the complete indexed name and independently links it to Navy service and the same wartime films documented by NARA and Parrish's memoir account. RKO is named in the directory, but AFI corroborates a screen role, not an assistant-director payroll entry.",
           "Seek contemporary RKO personnel and pay records, dated later civilian roles, and first naval and OSS orders. Do not expand CSP P without a verified rating code.",("quigley","afi","globes","nara-film","la-times")),
    35823:("Marian A Parrott","Capt",U,
           "Marian and Capt are clear. Marion and other matching surnames have no independent officer or OSS bridge.",
           "Locate dated commission and original assignment; verify earlier branch and appointment.",()),
    35824:("Arthur J Parry","Pvt",H,
           "The exact nonshared Army card records February 1945 and a post-office clerks category. It does not identify a particular postal office or establish the person's earlier military pathway.",
           "Find the named postal office if supported and verify the first Army and OSS assignments.",()),
    35825:("George G Parry","Lt COM",U,
           "The print reads Lt COM. Other George Parry service records have different initials, rank, or no independent OSS connection.",
           "Find signed commission and naval orders and the earliest attested posting.",("ny-roster",)),
    35826:("Richard Parry","Lt",U,
           "No protected Army field is printed. The grade and common name cannot distinguish the multiple military namesakes or their earlier units.",
           "Verify branch, full name and commission in the original file.",()),
    35827:("William E Parry","M/Sgt",CF,
           "The exact protected field reaches a different name. No Army date, occupation or personnel identity is transferred to this filing.",
           "Compare signed records and the image behind the conflicting reference.",()),
    PARSEN:("Edward M Parsen","Cpl",H,
           "The exact nonshared Army record gives October 1942 Reserve Corps entry and an electricians category. The index separately prints Belgian; neither fact identifies a previous Belgian or U.S. organization.",
           "Verify reserve activation, civilian workplace and any earlier Allied service without guessing the chronology.",()),
    35829:("Edward D Parsons","Maj",U,
           "The name and grade alone do not connect the indexed officer with a particular same-name Army, commercial or educational biography.",
           "Obtain signed commission and dated predecessor orders.",()),
    35830:("Edwin O Parsons",None,H,
           "The nonshared exact Army card dates July 1942 entry and a primary-school and kindergarten teachers category. Directory leads do not establish a particular school.",
           "Find an exact school appointment and verify the first OSS posting.",()),
    35831:("Gustav A Parsons",None,U,
           "A First World War same-name officer lead lacks an independent link to the OSS filing. The printed OSS grade is blank.",
           "Verify whether the 1910s officer is the filed person; do not infer continuity.",()),
    35832:("Harvey Parsons",None,U,
           "The printed note stops at Norwegi; it is not a documented earlier military or civilian organization. No independent identifier confirms the Norwegian or other leads.",
           "Obtain the complete note and signed name, prior organization and assignment dates.",()),
    35833:("Ira H Parsons",None,H,
           "The nonshared exact Army card dates May 1943 entry and the authors, editors and reporters category; no publication, role within that category or employer is named.",
           "Find contemporary bylines or employment and original OSS orders.",()),
    35834:("Mimi Parsons",None,U,
           "Mimi is preserved as printed. A nickname expansion and unrelated later career leads do not identify this filing.",
           "Find a signed legal name and predecessor from the original appointment.",()),
    35835:("James I Partain",None,U,
           "The padded comparison is empty. The I initial and occurrence of other Partains in the index do not establish kinship, duplication or earlier work.",
           "Check the original signature, earlier role and branch.",()),
    35836:("Marvin F Partain","Cpl",CF,
           "Two exact-field Army candidates have different names. Their Army chronology and occupations are not assigned to Marvin F Partain.",
           "Review signed papers and both candidate card images; retain the conflict.",()),
    35837:("Joe M Partin","T-4",U,
           "Partin is distinct in print from Partain. The comparison-only padded field is empty, and no match to a dated workplace or earlier service unit is established.",
           "Find the signed original name, posting and full work history.",()),
    35838:("Allen V Partington","Sgt",H,
           "The exact nonshared Army card dates November 1943 and supplies a miscellaneous manufactured products category. Other Partingtons with different names do not supply earlier assignments.",
           "Find a contemporaneous named employer and first OSS transfer.",()),
    35839:("Yvette A Partington","Caf-4",U,
           "A similar surname near Allen V is not identity or employment evidence. The CAF-4 grade does not name a predecessor employer.",
           "Find the signed appointment, full name and documented civilian workplace.",()),
    35840:("Herman H Partnon","WAE",U,
           "Partnon and WAE are printed. A nearby spelling or grade expansion does not supply a documented prior institution.",
           "Inspect signed appointment and the work history without assuming a rank or organization.",()),
    35841:("Dominggus Pasalbessy",None,U,
           "Rare-name and spelling-variant leads lack an independent wartime OSS or Allied bridge. No military branch or employer is attributed from surname or geography.",
           "Seek a signed spelling and dated service or civilian record in the original file.",()),
    35842:("Jacintha Pascal","P-2",U,
           "The index reads Jacintha and P-2. Differently spelled modern and historical results do not prove the earlier civilian office or employer.",
           "Find the signed appointment and dated predecessor.",()),
    35843:("Norman S Pascal","Cpl",H,
           "The exact nonshared Army card dates December 1942 and records a telephone operators category, not a named carrier or workplace.",
           "Identify the named exchange or employer and original transfer order.",()),
    35844:("Paul A Pasco","S/Lt",U,
           "The source note says French and the grade S/Lt. Other French Pasco or Pascoe names and officer listings lack an independent link.",
           "Find original Allied service records, full name, branch and date of transfer.",()),
    35845:("John J Pascoe","2nd Lt",U,
           "The padded comparison is empty. The prior newspaper candidate has no documented enlisted-to-officer bridge and cannot supply an earlier unit or job.",
           "Compare signed names, enlistment and commission orders before adopting the candidate.",()),
    PASHCOW:("Arthur Pashcow",None,H,
           "The nonshared exact Army card dates January 1944 and gives the cooks category outside private households. His Box 587 filing occurs among Box 588 rows; later same-name business results do not establish earlier work.",
           "Find the actual civilian workplace and first duty orders; preserve out-of-sequence box routing.",()),
}
M="name_agrees"
MATCHES = {
    35814:[(M,"061144","097","enlistment")],
    35817:[("name_conflict","070340","000","enlistment")],
    35818:[(M,"150343","031","enlistment")],
    35820:[(M,"130243","316","enlistment")],
    35821:[("name_conflict","310541","268","enlistment")],
    35824:[(M,"200245","127","enlistment")],
    35827:[("name_conflict","071141","316","enlistment")],
    PARSEN:[(M,"201042","497","enlisted_reserve_corps")],
    35830:[(M,"170742","030","enlistment")],
    35833:[(M,"110543","006","enlistment")],
    35836:[("name_conflict","150643","770","enlistment"),("name_conflict","160643","316","enlistment")],
    35838:[(M,"081143","513","enlistment")],
    35843:[(M,"141242","142","enlistment")],
    PASHCOW:[(M,"270144","226","enlistment")],
}
EMPTY={35816,35819,PARRISH,35835,35837,35845}
PADDED=EMPTY|{35817,35821}
NOTES={PARSEN:"Belgian",35832:"Norwegi",35844:"French"}
OCCUPATIONS = {
    35814:("Managers and officials not elsewhere classified",171),
    35818:("Secondary-school teachers and principals",171),
    35820:("Farm hands on general farms",172),
    35824:("Post-office clerks",171),
    PARSEN:("Electricians",174),
    35830:("Primary-school and kindergarten teachers",171),
    35833:("Authors, editors and reporters",170),
    35838:("Miscellaneous products manufacturing occupations",174),
    35843:("Telephone operators",171),
    PASHCOW:("Cooks outside private households",172),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=33 or {r[0] for r in rows}!=CASES.keys() or any(
        r[1:]!=(CASES[r[0]][1],LOC,NOTES.get(r[0])) for r in rows
    ):
        raise ValueError("Recheck Box 587 coverage, printed grade, notes or routing.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,358,359,True,True)["rows"]
           if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 587 comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=MATCHES.get(k,[]) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")


def findings(k):
    if k==PARRISH:
        return [
            result("rko","RKO","Assistant director (as reported in the trade almanac)","employment","medium",C,
                   "Trade directory dates the reported appointment to 1933; end date not established","documented_prewar",
                   "The 1974 trade almanac identifies Robert R. Parrish and reports that he joined RKO in 1933 as an assistant director.",
                   "AFI independently links Parrish to an RKO film in 1935, as a performer, but does not confirm the appointment or its end date. No last civilian or immediate role is asserted.",
                   ("quigley",),("afi","globes","nara-film"),start="1933",field="named"),
            result(None,None,"Screen performer","unknown","high",B,
                   "Early screen work documented in films released in 1931 and 1935; not a continuous work interval","documented_prewar",
                   "Parrish recalled working on City Lights; the American Film Institute lists him as a performer in The Informer.",
                   "The named film credits and memoir-based account establish earlier work, not which production company was his direct employer or the end of his acting career.",
                   ("afi","globes"),("la-times","nara-film"),location=(None,None,"United States")),
        ]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k][0]
    day=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    label,image=OCCUPATIONS[k]
    basis="temporal_relation_uncertain"
    return [
        result("army","U.S. Army",title,"military_assignment","medium",A,
               f"Recorded {day}; first active-duty unit and OSS transition not established",basis,
               f"The exact name-matching Army card records {title.lower()} on {day}.",
               "This dated Army entry does not establish an earlier unit, initial active-duty date or the sequence of assignment to OSS.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded {day}; work dates unknown",basis,
               f"The Army record carries civilian category {code}: {label.lower()}.",
               "The category does not identify the exact duties, dates of work, workplace, or the last civilian job.",
               ("army-data",f"code-{image}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    bundle=dict(bundle_version="b1323-box587-closeout-v1",reviewer="Before OSS: Box 587 documentary closeout",
                **{k:[] for k in fields})
    for page in (358,359):
        p=f"b1323-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,14 if page==358 else 2,BOX),
                 locator=f"Printed p. {page}; Box 587; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, dates and occupation categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((170,171,172,174) if page==358 else (172,))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==358:
            orgs.append(existing_org(db,p+"rko",RKO_ID))
            docs += [
                source(p+"quigley",QUIGLEY,"1974 International Television Almanac: Who's Who",None,
                       "Quigley Publishing Company; digitized by World Radio History","1974",
                       "PDF image 179, Robert R. Parrish entry; named RKO and Navy years",C),
                source(p+"afi",AFI,"The Informer (1935)",None,"American Film Institute Catalog","1935",
                       "Production company, notes and cast; documented Parrish association with an RKO production",B),
                source(p+"globes",GLOBES,"Filmmakers' Autobiographies: Robert Parrish, a True Hollywood Child","Jean-Paul Chaillet",
                       "Golden Globes","2018-09-28","Parrish memoir-based film acting and editing paragraphs; wartime identity context",B),
                source(p+"nara-film",NARA_FILM,"It's No Citizen Kane: Legendary Cinematographer Gregg Toland Directs December 7th","Audrey Amidon",
                       "National Archives, The Unwritten Record","2014-12-03",
                       "Wartime film production account; Robert Parrish and John Ford identified; no prior studio employer",A),
                source(p+"la-times","https://www.latimes.com/archives/la-xpm-1995-12-09-mn-12153-story.html",
                       "Robert Parrish; Oscar-Winning Film Editor",None,"Los Angeles Times","1995-12-09",
                       "Obituary: child film work, editing and wartime identity context",C),
                source(p+"ritchie","https://www.theritchieboys.com/complete-roster/p-r-surnames",
                       "Ritchie Boys roster: surnames P–R",None,"The Ritchie Boys historical roster",None,
                       "Named Otmar B. Parolla entry; no date or assignment sequence","D_correlative_or_secondary"),
                source(p+"ny-roster",("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
                       "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
                       "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-p"),
                       "Men of the 27th Infantry Division federalized in 1940: P",None,"New York State Military Museum",None,
                       "Parry lines; George W. Parry is not attributed to the indexed George G. Parry",A),
            ]
        packed={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            old=CS if identity==CF else OCC if k==PARRISH else ARCHIVE
            status=TEMPORAL if k in OCCUPATIONS else PREWAR if k==PARRISH else old
            packed[k%100]=(name,BOX,old,4 if k in {35838,PASHCOW} else 2,identity,status,None,match,
                           f"Box {BOX}, {LOC}: {follow}",
                           ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,packed,page=page,prefix=p,reviewer=bundle["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box587_closeout",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: original grade and routing; eligible Army field comparison; cited archival, roster, trade or institutional evidence as applicable.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            if priority in {"high","critical"}:
                update["archival_review_priority"]=priority
        for k in fields:
            bundle[k].extend(part[k])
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
