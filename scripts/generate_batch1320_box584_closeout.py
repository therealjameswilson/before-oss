"""Review Box 584 and retain the chronology around the dated Army and civilian records."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1152_page242_greek import ROSTER_URL

DATE, BOX, LOC = "2026-12-03", 584, "230/86/38/02"
OUT = ROOT / f"research/evidence-box584-closeout_batch-1320_{DATE}.json"
PRIOR = ROOT / "research/evidence-page357-papouschek-parent-review_batch-733_2026-10-04.json"
ABMC = "https://www.abmc.gov/news-events/news/american-battle-monuments-commission-changes-seven-headstones-stars-david/"
OHIO = "https://trustees.osu.edu/sites/default/files/documents/2018/11/archived_minutes_1930-1935.pdf#page=162"
GUARD = ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
         "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
         "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-p")
U,H,AMB,PROB,CONF,CF,CS="unresolved","high_confidence","ambiguous","probable","confirmed","conflicting","conflicting_sources"
SILVIA,ART,PAPOUS,NICK,PAPURT=35645,35646,35701,35708,35715
PREWAR="documented_prewar_employer_found"
CASES={
    SILVIA:("Silvia Papini","Sgt",CS,2,CF,CS,
            "The printed given name is Silvia; the exact protected Army field reaches Silvio Papini. Neither a spelling correction nor an alias is supported by the repeated reference alone.",
            "Compare signed original name and enlistment orders before assigning any Army occupation.",()),
    ART:("Arthur D Papoulias","T-4",ARCHIVE,2,CONF,ARCHIVE,
         "The wartime roster and index support the same protected reference and D initial. The Army card gives J and a June 1946 date, after OSS ended. No case chronology or earlier trade is imported.",
         "Find the signed 1942–1945 predecessor orders and a named civilian workplace; preserve the qualified group pathway.",("greek",)),
    PAPOUS:("Charles A Papouschek","T-4",ARCHIVE,2,H,TEMPORAL,
            "The exact nonshared Army record dates August 1942 entry and a broad repair category. A 1999 obituary of Charles A. Palmer gives compatible OSS context but no documented change of name; its later occupation does not identify earlier work.",
            "Find the signed earliest OSS assignment and repair employer. Treat Palmer as a lead pending a contemporary name bridge.",("palmer-lead",)),
    35702:("Charles S Pappageorge","Pfc",CS,2,CF,CS,
           "The protected field matches George L. Pappageorge in a separate filing; it does not reach an Army record. Separate forename and initial differences preclude a casual merge.",
           "Pull both original files and obtain signed identification and earlier work.",("george-folder",)),
    35703:("George L Pappageorge","Pvt",CS,2,CF,CS,
           "The printed 'folder se' is incomplete. The protected field repeats under Charles S. and does not establish which person it identifies.",
           "Request the complete cross-reference and both signed personnel files before assigning any chronology.",("charles-folder",)),
    35704:("Lazar Pappapostoli",None,ARCHIVE,2,U,ARCHIVE,
           "Printed Pappapostoli and Lazar remain intact. Transliterated and separated variants produced no independent identity bridge.",
           "Find the signed spelling, country, branch or civilian office and prior dates.",()),
    35705:("Angelo Pappas","1st Lt",ARCHIVE,4,AMB,IDENTITY,
           "An OSS Greek memorial names an Angelo Pappas without the matching military rank or printed reference. The same-name Navy evidence does not identify this lieutenant.",
           "Locate officer orders and a second corroborating identifier before attributing the memorial or a predecessor.",("angelo",)),
    35706:("Anthony G Pappas","T-5",ARCHIVE,3,PROB,IDENTITY,
           "A Greek operational roster names T/5 Anthony G. Pappas, consistent with the filing, but the protected Army comparison is empty. The same-initial Navy ensign is a separate candidate, not identifying evidence.",
           "Find the original wartime muster with protected reference and earlier enlistment or civilian work.",("groups",)),
    35707:("George J Pappas","T-4",ARCHIVE,2,CONF,ARCHIVE,
           "The wartime OSS roster supports the identity and T-4 grade. The exact Army comparison is empty; an oral-history catalog listing a George Pappas does not identify an occupation for this person.",
           "Find the signed first posting and earlier service or civilian work; treat the specific preceding battalion as qualified.",("greek","oral-history")),
    NICK:("Nicholas G Pappas","1st Lt",ARCHIVE,2,CONF,TEMPORAL,
          "The declassified roster confirms the officer. His memorial biography names Morris High School and personal Greek Battalion service. A 1939 New York Guard same-initial candidate has a conflicting reported birthplace and no verified enlisted-to-officer reference bridge.",
          "Verify the early unit and commission in signed orders, and corroborate the school dates. Do not assign the 244th Coast Artillery candidate.",
          ("greek","nick-memorial","guard")),
    35709:("Sallie Pappas","Caf-3",ARCHIVE,2,U,ARCHIVE,
           "The print gives Sallie, no middle initial, and CAF-3. Broadened Sally and other Pappas names do not establish earlier federal or civilian work.",
           "Pull the civilian appointment for complete name, office and dated predecessor.",()),
    35710:("Spiro V Pappas","Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared Army record dates March 1941 entry and gives a waiting-tables group. It does not identify a particular restaurant or the first military unit.",
           "Find the named workplace, service assignment and OSS transfer date.",()),
    35711:("Zeff Pappas","T-5",ARCHIVE,2,H,TEMPORAL,
           "The exact Army card dates March 1943 entry and records the miscellaneous-manufactured-products group. A later student yearbook names Zeff but provides no wartime identifier or earlier employer.",
           "Check the signed employer and first military and OSS assignments.",()),
    35712:("Frixos P Pappitsas","T-5",ARCHIVE,2,H,TEMPORAL,
           "The exact Army card dates October 1942 and lists shipping and receiving clerks. The memorial corroborates wartime identity, not a transportation firm or precise transfer.",
           "Find the named workplace and initial OSS orders.",("frixos",)),
    35713:("Roland A Papucci","Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact name and protected field give November 1942 reserve entry and the Students category, not active-duty date, school name, work or first OSS transfer.",
           "Find the named school, reserve activation and initial OSS assignment.",()),
    35714:("Stephen F Papula","Pfc",ARCHIVE,2,H,TEMPORAL,
           "The exact Army match records February 1943 and a group for mechanical treatment of metals. The card names neither a steel company nor the particular process.",
           "Find the named factory, actual job and first OSS assignment.",()),
    PAPURT:("Maxwell J Papurt","Maj",PREWAR,2,CONF,PREWAR,
            "Ohio State trustees and ABMC corroborate the earlier degree; ABMC dates OSS recruitment to 1942. The 1941 paper names his latest documented civilian workplace, but does not show when he left it, whether he held other work, or the transition into Army service.",
            "Seek the first signed Army or OSS appointment and dated end of his children's home directorship.",
            ("osu","abmc","herald")),
    35716:("Georgia K Papworth",None,ARCHIVE,2,U,ARCHIVE,
           "The index reads Georgia K, not the other historic Georgia Papworth names without an OSS bridge. No grade or signed chronological link establishes earlier work.",
           "Obtain the full signed civilian name, original appointment or second independent identifier.",()),
}
M="name_agrees"
MATCHES={
    SILVIA:("name_conflict","180842","905","enlistment"),
    ART:("middle_disagreement","170646","065","enlistment"),
    PAPOUS:(M,"310842","583","enlistment"),
    35710:(M,"050341","227","enlistment"),
    35711:(M,"100343","513","enlistment"),
    35712:(M,"071042","134","enlistment"),
    35713:(M,"091142","992","enlisted_reserve_corps"),
    35714:(M,"020243","688","enlistment"),
}
SHARED, EMPTY, PADDED = {35702,35703},{35706,35707},{NICK}
LABELS={
    PAPOUS:("Repairers and mechanics, not elsewhere classified",175,"unknown"),
    35710:("Waiting tables outside private households",172,"unknown"),
    35711:("Miscellaneous products manufacturing occupations",174,"unknown"),
    35712:("Shipping and receiving clerks",171,"unknown"),
    35713:("Student; institution not named",304,"student"),
    35714:("Mechanical treatment of metals, not elsewhere classified",174,"unknown"),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=584"""))
    if {r[0] for r in rows}!=CASES.keys() or len(rows)!=18:
        raise ValueError("Recheck Box 584 coverage.")
    if any(r[1:]!=(CASES[r[0]][1],LOC,"folder se" if r[0]==35703 else None) for r in rows):
        raise ValueError("Recheck printed rank or routing.")
    c=db.execute("""SELECT count(DISTINCT r.serial_number_normalized),count(DISTINCT l.person_id)
                    FROM source_records r JOIN person_source_links l USING(source_record_id)
                    WHERE r.source_page=357 AND r.source_row_number IN (2,3)""").fetchone()
    if c!=(1,2):
        raise ValueError("Recheck shared field and separate filings.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,356,357,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|SHARED|EMPTY|PADDED:
        raise ValueError("Recheck comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if (cards!=([MATCHES[k]] if k in MATCHES else []) or
                r["shared_identifier"]!=(k in SHARED) or
                r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")):
            raise ValueError(f"Recheck Army comparison at {k}.")


def findings(k):
    if k==PAPURT:
        return [result("osu","The Ohio State University","Graduate student in psychology","student","high",B,
                       "Trustees approve 1931 doctoral award; exact enrollment dates unknown","documented_prewar",
                       "Ohio State trustees listed Maxwell Jerome Papurt for a 1931 doctoral award, and the ABMC identifies the OSS officer as the university’s psychology graduate.",
                       "The degree and study are not an employment claim or a recruiting affiliation.",
                       ("osu",),("abmc",),end="1931",location=("Columbus","Ohio","United States"))]
    if k==NICK:
        return [result("morris","Morris High School","High school student","student","medium",C,
                       "Graduation reported before wartime military service; calendar dates unverified","documented_prewar",
                       "The Nicholas G. Pappas memorial biography identifies Morris High School in New York as the officer’s earlier school.",
                       "The wartime roster corroborates identity, not high school attendance. A same-initial National Guard candidate does not establish an additional pre-OSS assignment.",
                       ("nick-memorial",),("greek",),location=("New York","New York","United States"))]
    if k not in LABELS:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    before=k==35710
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    label,im,kind=LABELS[k]
    return [
        result("army","U.S. Army",title,"military_assignment","high" if before else "medium",A,
               f"Recorded {day}; first assignment unknown",basis,
               f"The matching Army card dates {title.lower()} to {day}.",
               ("The entry predates formal OSS establishment but does not establish a direct transfer."
                if before else "Army or reserve entry does not establish active duty, an earlier unit or first OSS assignment."),
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)",kind,"medium",A,
               f"Category recorded at Army entry on {day}; individual dates unknown",basis,
               f"The Army card gives civilian category {code}: {label.lower()}.",
               "The field does not identify a named employer, institution, dates of work or exact duties.",
               ("army-data",f"code-{im}"),("tech",)),
    ]


def docs_for(page,p,idx,army,tech,codes,prior):
    docs=[
        dict(index_doc(idx,p,page,45 if page==356 else 1,BOX),locator=f"Printed p. {page}; Box 584 rows; protected fields withheld"),
        dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(tech,key=p+"tech",locator="Army card layout, date and civilian category"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives",None,"Finding aid; no original jacket examined",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
        dict(source(p+"greek",ROSTER_URL,"Roster of Officers and Men Who Entered Greece","Office of Strategic Services",
                    "Hellenic Literary and Historical Archive",None,"Wartime roster; identity and grade only",A),
             archival_identifier="RG 226, Entry 99, Box 45, Folder 5 (ELIA file label)"),
    ]
    if page==356:
        return docs
    return docs+[
        dict(index_doc(idx,p,page,2,BOX),key=p+"charles-folder"),
        dict(index_doc(idx,p,page,3,BOX),key=p+"george-folder"),
        source(p+"angelo","https://uswarmemorials.org/html/people_details.php?PeopleID=24777","Angelo Pappas memorial entry",
               None,"American War Memorials Overseas",None,"Named OSS-group candidate; no matching officer reference",C),
        source(p+"groups","https://ossog.info/personnel.html","OSS Operational Groups personnel",None,
               "OSS Operational Groups historical roster",None,"T/5 Anthony G. Pappas; rank and wartime context only",C),
        source(p+"oral-history","https://www.mgsa.org/Resources/port.html","Greek American World War II Oral History Project finding aid",
               None,"Modern Greek Studies Association",None,"State Historical Society of Missouri S0644, tape T644.13; no bridge to the indexed T-4",B),
        source(p+"nick-memorial","https://www.uswarmemorials.org/html/people_details.php?PeopleID=24778","Nicholas G. Pappas memorial biography",
               None,"American War Memorials Overseas",None,"Earlier schooling paragraph and Greek Battalion context",C),
        source(p+"guard",GUARD,"27th Infantry Division: Men Federalized in 1940, names beginning P",
               "New York State Military Museum","New York State Military Museum and Veterans Research Center",None,
               "Nicholas G. Pappas, 244th Coast Artillery candidate; birthplace conflict, not assigned",A),
        source(p+"palmer-lead","https://www.genealogybuff.com/fl/volusia/webbbs_config.pl/noframes/read/36",
               "Charles A. Palmer obituary transcription",None,"GenealogyBuff",None,
               "1999 obituary; OSS and Army context, but no documented surname change","D_correlative_or_secondary"),
        source(p+"osu",OHIO,"The Ohio State University Board of Trustees minutes, 1930–1935","Ohio State University Board of Trustees",
               "Ohio State University", "1931","PDF image 162, June commencement degrees approved; Maxwell Jerome Papurt",B),
        source(p+"abmc",ABMC,"American Battle Monuments Commission: seven World War II commemoration updates",
               "American Battle Monuments Commission","American Battle Monuments Commission","2022-04",
               "Maxwell J. Papurt biographical section; Ohio State education and recruitment year",A),
        *[dict(s,key=p+key) for s in prior["sources"] for old,key in (
            ("us-war-memorials-frixos-b733","frixos"),("jewish-herald-papurt-b733","herald")
        ) if s["key"]==old],
        *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in sorted({a[1] for a in LABELS.values()})],
    ]


def annotate_papurt_employer(part,p,prior):
    key="maxwell-papurt-pride-judea-b733"
    aff=next(a for a in prior["affiliations"] if a["key"]==key)
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==key)
    orgkey=aff["organization_key"]
    part["organizations"].append(next(o for o in prior["organizations"] if o["key"]==orgkey))
    source_keys={s["source_key"] for s in claim["sources"]}
    part["sources"].extend(s for s in prior["sources"] if s["key"] in source_keys)
    qualifier="The latest civilian job documented so far is the December 1941 directorship. ABMC dates OSS recruitment to 1942; the sources do not date his departure from the Home or disprove an intervening appointment."
    part["affiliations"].append(dict(aff,date_precision=qualifier,research_notes=qualifier))
    part["claims"].append(dict(claim,temporal_assessment=qualifier,
                              sources=claim["sources"]+[dict(source_key=p+"abmc",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    whole=dict(bundle_version="b1320-box584-closeout-v1",reviewer="Before OSS: Box 584 documentary closeout",
               **{k:[] for k in fields})
    for page in (356,357):
        p=f"b1320-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        orgs=[]
        if page==357:
            osu=db.execute("SELECT organization_id FROM organizations WHERE canonical_name IN ('Ohio State University','The Ohio State University') ORDER BY organization_id LIMIT 1").fetchone()
            orgs=[
                existing_org(db,p+"army",ARMY_ID),
                existing_org(db,p+"osu",osu[0]) if osu else dict(key=p+"osu",canonical_name="Ohio State University",
                    historical_name="The Ohio State University",organization_type="university",sector="academia_and_research",
                    city="Columbus",state_or_region="Ohio",country="United States"),
                dict(key=p+"morris",canonical_name="Morris High School (New York City)",historical_name="Morris High School",
                    organization_type="secondary school",sector="academia_and_research",city="New York",
                    state_or_region="New York",country="United States",normalization_notes="Historic New York City secondary school, not an employing institution."),
            ]
        packed={k%100:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box {BOX}, {LOC}: {v[7]}",
                        ("army-data","hq",*v[8]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs_for(page,p,idx,army,tech,codes,prior),orgs,packed,page=page,prefix=p,reviewer=whole["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        for a in part["research_attempts"]:
            v=local[page*100+int(a["key"].rsplit("-",1)[-1])]
            a.update(query_variant_type="box584_closeout",research_notes=v[6],rejection_reasons=v[6],
                     query_text=f"{v[0]}: original grade and routing; eligible Army field comparison; cited institutional and archival evidence as applicable.")
        for u in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority in {"high","critical"}:
                u["archival_review_priority"]=priority
        if page==357:
            annotate_papurt_employer(part,p,prior)
        for k in fields:
            whole[k].extend(part[k])
    return whole


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
