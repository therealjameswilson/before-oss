"""Box 614: document Pot's earlier chronology and preserve the Posniak ambiguity."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOCATION = "2026-12-05", 614, "230/86/38/06"
PREFIX = "b1350-box614-"
OUT = ROOT / f"research/evidence-box614-closeout_batch-1350_{DATE}.json"
U,H = "unresolved","high_confidence"
EMP,ID = "verified_employer_found","needs_identity_review"
EARLY, UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
ENTRY, RESERVE = "enlistment","enlisted_reserve_corps"
POSNI_1, POSNI_2, POT, POTTBERG = 37426,37427,37434,37439
RANGES = {374:(*range(25,36),*range(37,47)),375:(1,2,3)}
ARMY = {
    37425: ("080743","1943-07-08","097","Managers and officials, not elsewhere classified",171,ENTRY),
    POSNI_1: ("110843","1943-08-11","039","Professional occupations, not elsewhere classified",171,ENTRY),
    37428: ("031142","1942-11-03","475","Machinists",173,RESERVE),
    37432: ("191042","1942-10-19","992","Students",304,RESERVE),
    37435: ("101142","1942-11-10","048","Draftsmen",171,RESERVE),
    POTTBERG: ("050541","1941-05-05","006","Authors, editors and reporters",170,ENTRY),
    37503: ("300742","1942-07-30","286","Porters, not elsewhere classified",172,ENTRY),
}
PADDED = {37433,37440}
PROBES = {
    37425:'"Philip Poskanzer" "Office of Strategic Services" prewar; "Philip Poskanzer" 1913 Army manager 1940',
    POSNI_1:'"Edward G Posniak" "Office of Strategic Services" occupation; "Edward G Posniak" "OSS" Greenbelt Army Lt 1944',
    POSNI_2:'"Posniak, Edward" officer register U.S. army 1945 OR 1946 OR 1947; "Edward G. Posniak" "second lieutenant" OR "first lieutenant" World War II Army register',
    37428:'"Donald L Posson" "Office of Strategic Services" before employer; "Donald Posson" 1920 1942 jeweler mechanic',
    37429:'"August A Post" OSS "British" 1943',
    37430:'"Harry W Post" "Office of Strategic Services" captain',
    37431:'"Larry Post" "Office of Strategic Services" wartime prewar',
    37432:'"Lloyd F Postel" OSS WWII employer prewar; "Lloyd F Postel" 1940 1941 student university',
    37433:'"Virgil Postlethwait" "Office of Strategic Services"',
    POT:'"Leendert Pot" Cemsto Bureau Inlichtingen 1942 1943 Nederland; "Leen Pot" "SROBA" Delft NIOD engineering studies; "Leen Pot" "verbindingsdienst" 1943 Stockholm Bureau Inlichtingen NIOD',
    37435:'"Harry M Pote" "Office of Strategic Services" WWII; "Harry M Pote" 1940 1942 draftsman employed',
    37437:'"Stanley Potochnik" "Office of Strategic Services"; "Stanley Potochnik" WWII 1940 employment Army',
    37438:'"James H Pott" "Office of Strategic Services"',
    POTTBERG:'"Alric" "Pottberg" OSS WWII employer; "Alric Pottberg" 1915 1941 editor author newspaper',
    37440:'"David Potter" "Office of Strategic Services" before 1943; "David Morris Potter" OSS Yale Office of Strategic Services Research Analysis',
    37441:'"Gail M Potter" "Office of Strategic Services" prewar',
    37442:'"Genevieve Potter" "Office of Strategic Services" Civilian 1943',
    37443:'"George E Potter" "Office of Strategic Services"',
    37444:'"George R Potter" "Office of Strategic Services" wartime',
    37445:'"James L Potter" "Office of Strategic Services" wartime',
    37446:'"John F Potter" "Office of Strategic Services" WWII',
    37501:'"John M Potter" "Office of Strategic Services" WWII',
    37502:'"Judith D Potter" "Office of Strategic Services"',
    37503:'"Julius A Potter" "Office of Strategic Services"; "Julius A Potter" 1940 1942 porter Army',
}
CASES = {
    37425:("Philip Poskanzer",H,TEMPORAL,"The exact name and linked Army card date July 1943 entry and the broad managers-and-officials category. Same-surname historical and family leads do not name the appointee's employer.",
           "Recover earliest OSS assignment and a named civilian management role.",()),
    POSNI_1:("Edward G Posniak",H,TEMPORAL,"The exact Army card verifies only the first filing. A contemporary Greenbelt report independently places an Edward Posniak in OSS after describing his November 1944 commissioning from Pfc. A later issue corroborates the middle initial. The report does not date his first OSS duty or show that both index fields belong to him.",
           "Compare the original enlisted card and signed commission or transfer. Do not project later economics positions back onto this Army classification.",("posniak-cooperator","posniak-initial","posniak-frus")),
    POSNI_2:("Edward G Posniak",U,ID,"Both printed entries have the same name and different protected references. The Greenbelt account makes a two-stage military career plausible but supplies neither reference. An officer appointment register with a direct bridge was not found.",
           "Compare both jackets and seek the original signed officer appointment before using the first row's card or merging the entities.",("posniak-cooperator","posniak-initial","posniak-frus")),
    37428:("Donald L Posson",H,TEMPORAL,"The exact reserve card records November 1942 entry and the machinists category. A later same-name faculty page does not establish the earlier company or training status.",
           "Find reserve activation, first OSS posting and named machining employer.",()),
    37429:("August A Post",U,ARCHIVE,"British A is a truncated printed note, not a branch, nationality or named employer. Searches did not recover an individually linked Allied posting.",
           "Read the complete note and locate a dated signed appointment before expanding the affiliation.",()),
    37430:("Harry W Post",U,ARCHIVE,"A captain's grade and same-name military results do not identify an individual employer or a matching commission.",
           "Locate a signed full name, branch and dated preceding unit.",()),
    37431:("Larry Post",U,ARCHIVE,"The unnumbered name and wartime search results lack a person-specific index bridge. No common-name biography is accepted.",
           "Confirm the fuller name and earliest appointment before searching a particular named employer.",()),
    37432:("Lloyd F Postel",H,TEMPORAL,"The October 1942 reserve card places him in the student category; it names no school or civilian employer. Education and time of activation require separate records.",
           "Find admissions or registration corroboration and the dated activation or transfer.",()),
    37433:("Virgil Postlethwait",U,ARCHIVE,"The padded Army comparison has no hit. Exact-name results do not show that another military record concerns the indexed person.",
           "Confirm the original protected field type and individual appointment.",("army-data",)),
    POT:("Leendert Pot",H,EMP,"Museum Engelandvaarders and Tony Bijkerk identify the same Leen Pot through the distinctive name, Cemsto work and wartime escape. Bijkerk records earlier schooling, the military recall and the resistance sequence. The Wassenaar narrative corroborates cooperation with OSS, not a dated individual transfer.",
           "Find an original enlistment or reserve commission, the engineering school and a dated liaison or secondment order. Leave August 1943 as arrival evidence only.",("pot-museum","bijkerk","wassenaar")),
    37435:("Harry M Pote",H,TEMPORAL,"The exact November 1942 reserve card gives a drafting category. Later or same-name Navy and trade results do not prove an earlier employer.",
           "Find a named drafting workplace, reserve activation and personal OSS start.",()),
    37437:("Stanley Potochnik",U,ARCHIVE,"The Box 614 and Box 615 entries are unnumbered and remain separate filings. WWII namesakes and cemetery-derived results do not bridge either to the other.",
           "Pull both boxes and compare corroborating identifiers before assigning one biography.",()),
    37438:("James H Pott",U,ARCHIVE,"The uncommon name without a shared field is not enough to accept the veteran lead. No prior workplace was verified.",
           "Check original full names and individual service or hiring documents.",()),
    POTTBERG:("Alric C. T. Pottberg",H,TEMPORAL,"The exact Army card dates May 1941 entry and records a broad authors, editors and reporters category. Postwar institutional and business references do not supply the earlier employer.",
              "Find a dated byline, employer or independent record of the earlier work; find the first unit and OSS reporting date.",()),
    37440:("David Potter",U,ARCHIVE,"The shortened-field comparison did not match. Sources on the historian David Morris Potter do not confirm that he is this indexed person.",
           "Identify the signed name and appointment before assigning the historian's work history.",("army-data",)),
    37441:("Gail M Potter",U,ARCHIVE,"Same-name results do not link the person to an OSS appointment or prior role. The middle initial alone is insufficient.",
           "Read the initial appointment and personnel questionnaire for the full name and dates.",()),
    37442:("Genevieve Potter",U,ARCHIVE,"The CAF-5 grade is indexed, but no source checked identifies the exact appointee and pre-OSS job.",
           "Compare the signed appointment, middle or prior surname, and dated civilian work.",()),
    37443:("George E Potter",U,ARCHIVE,"Published exact-name wartime and civilian candidates do not match two independent identifiers to the OSS filing.",
           "Identify individual branch and filing context before selecting any candidate.",()),
    37444:("George R Potter",U,ARCHIVE,"No corroborated assignment was found for this unnumbered row; the neighboring George E Potter row differs in its initial.",
           "Compare personnel files and dated individual roles without merging the different initials.",()),
    37445:("James L Potter",U,ARCHIVE,"Historical hits with other middle initials or no corroborating details were not accepted; no appointment established.",
           "Check signed first placement and a second identifier before any employer attribution.",()),
    37446:("John F Potter",U,ARCHIVE,"The earlier congressman and other exact-name leads lack a corroborated WWII match to this filing.",
           "Recover a wartime identifier and appointment in the jacket before selecting a namesake.",()),
    37501:("John M Potter",U,ARCHIVE,"The unnumbered name and historical searches are insufficient to identify a particular appointment. John F on the preceding page is not treated as the same person.",
           "Look for a signed original with full middle name, branch or civilian grade.",()),
    37502:("Judith D Potter",U,ARCHIVE,"CAF-4 and Extract fr do not identify the parent record or a prior employer. Name results provide no verified appointment.",
           "Trace the original extract and date the appointment without expanding the printed short note.",()),
    37503:("Julius A Potter",H,TEMPORAL,"The exact July 1942 card gives the broad porters category. Death and later-service references do not distinguish the civilian workplace of this appointee.",
           "Look for period employment and first dated OSS duty; do not infer a particular kind of porter or employer.",()),
}


def check_scope(db,archive):
    members=db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",(BOX,))
    schedule={p*100+r for p,rows in RANGES.items() for r in rows}
    if [r for r, in members]!=list(CASES) or schedule!=set(CASES) or set(CASES)!=set(PROBES):
        raise ValueError("Box 614 index scope changed.")
    paired={r["page"]*100+r["row"]:r for r in compare(db,archive,374,375,True,True)["rows"]
            if r["page"]*100+r["row"] in CASES}
    if set(paired)!=set(ARMY)|PADDED:
        raise ValueError("Box 614 Army comparison membership changed.")
    for r,item in paired.items():
        expected="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"])!=(expected,False):
            raise ValueError(f"Changed protected-field comparison at {r}.")
        observed=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                  for m in item["matches"]]
        if r in ARMY:
            raw,_,code,_,_,layout=ARMY[r]
            wanted=[("name_agrees",raw,code,layout)]
        else:
            wanted=[]
        if observed!=wanted:
            raise ValueError(f"Changed Army evidence at {r}.")
    n_people,n_fields=db.execute("""
        SELECT count(DISTINCT person_id),count(DISTINCT serial_number_normalized)
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=614 AND source_page=374 AND source_row_number IN (26,27)
    """).fetchone()
    if (n_people,n_fields)!=(2,2):
        raise ValueError("The Posniak filings need a fresh review.")


def roles(r):
    if r==POT:
        return [
            result("sroba","SROBA","Reserve artillery officer trainee","military_assignment","medium",C,
                   "Attended in 1929; commissioning date not established",EARLY,
                   "Tony Bijkerk documents Pot's 1929 attendance at the school for reserve officers of the mounted artillery at Ede.",
                   "School attendance is not a dated commission.",("bijkerk",),location=("Ede",None,"Netherlands")),
            result(None,None,"Engineering student in Delft","student","medium",C,
                   "After earlier military training and before Cemsto; exact dates unknown",EARLY,
                   "Bijkerk reports that Pot pursued engineering studies in Delft but did not finish the course.",
                   "The source does not name the institution or establish graduation or university employment.",("bijkerk",),
                   location=("Delft",None,"Netherlands")),
            result("dutch-army","Dutch reserve artillery","Recalled reserve artillery officer","military_assignment","high",C,
                   "Recalled in 1939; demobilized in 1940",EARLY,
                   "Bijkerk documents Pot's reserve-artillery background and says he left Cemsto on recall in 1939 and was demobilized in 1940.",
                   "The sources corroborate that he had been an officer before the resistance. No specific battery or precise order date is identified.",
                   ("bijkerk",),("wassenaar","pot-museum"),start="1939",end="1940",location=(None,None,"Netherlands")),
            result("kees","Group-Kees","Resistance member and later group leader","volunteer","high",B,
                   "Joined the earlier group in 1942; led the successor group before leaving in 1943",EARLY,
                   "Museum Engelandvaarders describes Pot joining the resistance group in 1942; Bijkerk documents his subsequent leadership and handover of the Kees group.",
                   "The predecessor and later group name denote stages of activity, not employment. No compensation or exact individual appointment date is inferred.",
                   ("pot-museum","bijkerk"),("wassenaar",),start="1942",end="1943",location=(None,None,"Netherlands")),
            result("bi","Bureau Inlichtingen","Reported liaison in Sweden","government_assignment","medium",C,
                   "Reported in Sweden before August 1943 travel to England",UNCERTAIN,
                   "A Wassenaar local-history account reports that Pot worked as a Bureau Inlichtingen liaison in Sweden before traveling to England.",
                   "The museum confirms the route but dates the described liaison duties to England. A direct Swedish posting order and exact relation to OSS are not established.",
                   ("wassenaar",),("pot-museum",),location=(None,None,"Sweden")),
        ]
    if r not in ARMY:
        return []
    _,day,code,label,img,layout=ARMY[r]
    basis=EARLY if r==POTTBERG else UNCERTAIN
    title="Enlisted Reserve Corps entry" if layout==RESERVE else "U.S. Army enlistment"
    note=("Reserve entry is not a date of activation or first posting." if layout==RESERVE else
          "The card dates Army entry, not an individual OSS transfer.")
    if r==POSNI_1:
        note+=" The November 1944 local report documents commissioning, not necessarily initial OSS assignment."
    return [
        result("army","U.S. Army",title,"military_assignment","high" if r==POTTBERG else "medium",A,"day",basis,
               f"The linked Army card records {title} on {day}.",note,("army-data","tech"),
               ("posniak-cooperator",) if r==POSNI_1 else (),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,"unknown",basis,
               f"The linked Army card gives civilian category {code}: {label}.",
               "The code does not identify a named employer or school, a particular title within the category, or a period of activity.",
               ("army-data",f"code-{img}"),("tech",)),
    ]


def revise_pot(out,old):
    """Add the 1939 recall and correct an arrival/appointment-date conflation in place."""
    p=PREFIX+"374-"
    keys={"leendert-pot-cemsto-b769","leendert-pot-bi-liaison-b769"}
    employer_note="Pot was manager at Cemsto by the outbreak of war. Bijkerk reports that the job ended on military recall in 1939; no exact departure date or later civilian employer is documented."
    liaison_note="Museum Engelandvaarders dates arrival in England to August 17, 1943, not the formal start of his liaison appointment. The local account describes OSS cooperation, not a demonstrably separate or earlier start date."
    for item in (a for a in old["affiliations"] if a["key"] in keys):
        if item["relationship_type"]=="employment":
            updated=dict(item,end_date="1939",date_precision="At outbreak of war; recall year only",
                         pre_oss_temporal_basis=EARLY,research_notes=employer_note)
        else:
            updated=dict(item,start_date=None,date_precision="After arrival in England on August 17, 1943; appointment date unknown",
                         research_notes=liaison_note)
        out["affiliations"].append(updated)
    for claim in (c for c in old["claims"] if c.get("affiliation_key") in keys):
        is_employer=claim["claim_type"]=="last_civilian_pre_service"
        note=employer_note if is_employer else liaison_note
        out["claims"].append(dict(claim,claim_text=note if is_employer else claim["claim_text"],
            temporal_assessment=note,evidence_paraphrase=note,
            sources=[*claim["sources"],dict(source_key=p+("bijkerk" if is_employer else "wassenaar"))]))
    out["organizations"].extend(o for o in old["organizations"] if o["key"] in {"cemsto-b769","bureau-inlichtingen-b769"})
    out["sources"].append(next(d for d in old["sources"] if d["key"]=="museum-engelandvaarders-leendert-pot-b769"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    older=json.loads((ROOT/"research/evidence-page374-poskanzer-potter-review_batch-769_2026-10-13.json").read_text(encoding="utf-8"))
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer="Before OSS: Box 614 documentary review"
    for page,rows in RANGES.items():
        p=f"{PREFIX}{page}-"
        locator="Printed p. 374, rows 25–35 and 37–46" if page==374 else "Printed p. 375, rows 1–3"
        images=sorted({m[4] for r,m in ARMY.items() if r//100==page})
        docs=[
            dict(index_doc(idx,p,page,rows[0],BOX),locator=locator+"; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Box 614 matched and comparison-only Army field review"),
            dict(tech,key=p+"tech",locator="Army entry, reserve-layout and civilian-classification fields"),
            *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                   locator=f"Physical codebook image {img}") for img in images],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==374:
            museum=next(d for d in older["sources"] if d["key"]=="museum-engelandvaarders-leendert-pot-b769")
            docs.extend([
                dict(museum,key=p+"pot-museum"),
                source(p+"bijkerk","https://www.olympischeerziehung.de/media/modul/m1_6_1.pdf#page=10",
                       "From Olympian to Secret Agent: The Remarkable Career of Jonkheer Ernst W. de Jonge","Tony Bijkerk",
                       "Olympische Erziehung, Module 1/6, hosted copy",None,
                       "Appendix profile of Leen Pot: 1929 schooling, later studies, Cemsto, recall, demobilization and Group-Kees leadership",C),
                source(p+"wassenaar","https://wassenaarders.nl/2025/04/16/wassenaarse-verhalen-uit-de-tweede-wereldoorlog-afl-15-leen-pot-een-bijzonder-persoon-uit-het-verzet/",
                       "Wassenaarse verhalen uit de Tweede Wereldoorlog (afl. 15): Leen Pot, een bijzonder persoon uit het verzet",None,
                       "Wassenaarders.nl","2025-04-16","Sections on resistance and England; retrospective timing, not a personnel order",C),
                source(p+"posniak-cooperator","https://www.greenbeltnewsreview.com/issues/coop19441124.pdf#page=3",
                       "Greenbelt Cooperator, November 24, 1944",None,"Greenbelt Cooperator / Greenbelt News Review archive","1944-11-24",
                       "Printed p. 3, Greenbelters column; enlisted discharge, second-lieutenant commission and OSS posting; personal contact details excluded",C),
                source(p+"posniak-initial","https://www.greenbeltnewsreview.com/issues/coop19460301.pdf#page=3",
                       "Greenbelt Cooperator, March 1, 1946",None,"Greenbelt Cooperator / Greenbelt News Review archive","1946-03-01",
                       "Printed p. 3, same-name middle initial and locality, context only; no personal details reproduced",C),
                source(p+"posniak-frus","https://history.state.gov/historicaldocuments/frus1948v04/d346",
                       "Memorandum of Conversation, by Mr. Edward G. Posniak of the Division of Investment and Economic Development",
                       "Edward G. Posniak","U.S. Department of State, Office of the Historian","1948-06-01",
                       "FRUS 1948, vol. IV, doc. 346; postwar departmental role, not evidence of an earlier employer",A),
            ])
            bi=next(o for o in older["organizations"] if o["key"]=="bureau-inlichtingen-b769")
            orgs.append(dict(bi,key=p+"bi"))
            for key,name,kind,sector,city in (
                ("sroba","School for Reserve Officers of the Mounted Artillery (SROBA)","military training school","military","Ede"),
                ("dutch-army","Royal Netherlands Army","military branch","military",None),
                ("kees","Groep Kees (Dutch resistance)","wartime resistance group","labor_nonprofit_and_religion",None),
            ):
                matching=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
                orgs.append(existing_org(db,p+key,matching[0]) if matching else dict(
                    key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                    city=city,country="Netherlands",normalization_notes="Historical organization or group documented for Pot; earlier or successor institutions are not substituted."))
        cases={}
        for row in rows:
            r=page*100+row
            name,identity,target,assessment,follow,context=CASES[r]
            cases[row]=(name,BOX,EMP if r==POT else ARCHIVE,5 if r==POTTBERG else 4 if page==374 else 3,
                        identity,target,None,assessment,f"Box {BOX}, {LOCATION}: {follow}",context,roles(r))
        b=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for attempt in b["research_attempts"]:
            r=page*100+int(attempt["key"].rsplit("-",1)[-1])
            attempt.update(query_text=PROBES[r],query_variant_type="box614_documentary_review",
                           research_notes=CASES[r][3],rejection_reasons=CASES[r][3])
        for update in b["person_updates"]:
            update["archival_review_priority"],update["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (update["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    revise_pot(out,older)
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
