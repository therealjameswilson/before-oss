"""Review the 33 Box 598 filings without treating neighboring Box 599 rows as duplicates."""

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

DATE, BOX, LOC = "2026-12-03", 598, "230/86/38/04"
OUT = ROOT / f"research/evidence-box598-closeout_batch-1334_{DATE}.json"
PRIOR = ROOT / "research/evidence-page365-persons-peters-review_batch-749_2026-10-11.json"
P = "b1334-p"
U, H, PR, CF = "unresolved", "high_confidence", "probable", "conflicting"
ID = "needs_identity_review"
PERUSEK, PERUTZ, PERZ, GEORGE, FRED = 36504, 36506, 36508, 36510, 36517

# Literal indexed names/grades; public research assessment and concrete retrieval question.
CASES = {
    36436:("Robert Perry",None,U,"The ungraded Extract fr filing lacks an independent bridge to Robert L Perry or the other Robert Perry.",
           "Find the originating extract and its signed identity and work history."),
    36437:("Robert L Perry","Cpl",U,"The exact protected field yields no matching card in the Army file consulted. The L and corporal grade distinguish this filing from the two uninitialled Perry rows.",
           "Use the recorded identifier and grade to find the original assignment record."),
    36438:("Robert Perry",None,U,"The ungraded Also in B note distinguishes this row as printed but does not expand to a known jacket or corroborate a shared identity.",
           "Find the full cross-reference and a wartime posting before linking either Perry."),
    36439:("Thomas F Perry",None,U,"The name and F are present, but candidate names do not independently establish the same wartime person.",
           "Find a second identifier and a signed previous-employment statement."),
    36440:("William E Perry","Capt",U,"The E and captain grade distinguish the nearby William R. Perry. The extract does not identify a branch or employer.",
           "Follow the originating extract for branch and earlier duty."),
    36441:("William R Perry","Pvt",H,"The exact name and nonshared field support a March 1944 Army entry and the compositors and typesetters category, not the name of a printer.",
           "Find the print shop or other employer, first posting and OSS effective date."),
    36442:("Albert O. J. Persechino",None,U,"The distinctive indexed initials are useful, but outside Persechino leads do not establish earlier employment for this filing.",
           "Find the complete signed given names and dated work or appointment history."),
    36443:("Anthony Perseo","Pvt",H,"The exact name and nonshared field support November 1942 Army entry and the motor-vehicle mechanics and repairmen category.",
           "Retrieve the full extract, identify the garage or other employer and establish first OSS duty."),
    36444:("James R Pershall",None,U,"The middle initial alone does not distinguish earlier employment candidates or establish the wartime link.",
           "Find a branch, rank or dated work statement from the jacket."),
    36445:("William R Pershing",None,H,"The exact name and nonshared field support November 1943 Army entry. The grouped machine-shop code gives neither an exact trade nor an employer.",
           "Find the shop's name, confirmed job and subsequent orders."),
    36446:("Helen Persky","CAF-7",U,"The civilian grade identifies neither an occupation nor a preceding employer. Newspaper-name leads lack a corroborating wartime bridge.",
           "Locate wartime appointment, signed employment history and any documented name variants."),
    36501:("Edmund Persons","Pvt",H,"The exact nonshared Army field and compatible name support the existing variant Edmund C Persons, May 1942 entry and general office clerks category.",
           "Find the name of the office and determine whether duty preceded COI or OSS work."),
    36502:("Claude Perthius","S/Lt",U,"The printed French note and S/Lt are compatible with a Claude de Perthuis wartime lead, but do not independently establish that this is the same filing. The spelling is preserved.",
           "Compare the original signed jacket with the cited French service papers; establish units and earlier career separately."),
    36503:("Lillian Perugia",None,U,"The index prints Also 013 without a reliable expansion or a second identifier. Name variants do not supply a preceding employer.",
           "Resolve the literal cross-reference from the jacket, then locate the appointment papers."),
    PERUSEK:("Cyril J Perusek",None,PR,"The nonshared field agrees with an Army card for Cyril J Penusek. The surname disagreement remains unresolved, so the card is not adopted as career evidence.",
           "Read the original signature and compare first wartime orders before linking the card."),
    36505:("Sam Perusso","T/5",H,"The exact nonshared card dates the Army entry to June 11, 1942, shortly before formal OSS creation; category 999 does not supply a specific occupation.",
           "Seek a signed employment history and first assignment or transfer orders."),
    PERUTZ:("Carl S Perutz","Capt",H,"The scanned 306th Bomb Group roster agrees on the distinctive exact name and protected officer reference. Photography sources use Carl Perutz without an independently matched officer reference or middle initial.",
           "Verify first OSS orders and compare the signed résumé with the photography archive before attributing any civilian work."),
    36507:("Herman Perveslin","M/Sgt",U,"The exact field has no Army bulk match. Postwar educational references are consistent with the unusual name but do not establish work before OSS.",
           "Find the originating extract and dated entry or employment statement."),
    PERZ:("Albert Perz","Pfc",CF,"The same protected field appears on the separately linked Albert Perez row in Box 595 and the Army card spells Perez. Neither filing is assigned that card's career evidence.",
           "Compare original Box 595 and 598 jackets plus signed orders before resolving the shared reference."),
    36509:("Victor C Petchul","Sgt",H,"The exact nonshared Army card dates August 1942 entry, with no specific job in category 999. The existing Tilden evidence documents school activity, not an employer.",
           "Find any job between school and Army entry, and date the earliest OSS order."),
    GEORGE:("George Petemezas",None,H,"The distinctive exact name and nonshared Army field support March 1941 entry and general clerks. TIME independently places Army service before documented OSS duty but does not date the transition.",
           "Find the last civilian employer, the prior unit and the first effective OSS order."),
    36511:("Jane P Peterkin",None,U,"Exact and initial-expanded leads did not furnish an independent wartime identity bridge or a dated occupation.",
           "Find the signed full name, hiring dates and pre-appointment work history."),
    36512:("Carl B Peters","Maj",U,"The major grade and initials have not been tied to an independently identified same-name officer.",
           "Find branch and protected field in the original file before attributing any posting."),
    36513:("David L Peters",None,H,"The exact nonshared card dates August 1942 Army entry and the cranes, derricks, hoists and shovels occupational category.",
           "Find the company and specific job, and confirm first duty before OSS."),
    36514:("Emerson E Peters","Sgt",H,"The exact nonshared card dates May 1943 Army entry and a residual transportation group. It names no railway, employer or worksite.",
           "Obtain a signed work history and a dated unit-to-OSS trail."),
    36515:("Franklin A Peters",None,U,"The initial and common name are insufficient to accept any candidate's previous employment.",
           "Find signed full name and corroborating wartime appointment."),
    FRED:("Fred W Peters","CSP(X)",H,"This Box 598 row and the printed Box 599 row 365/16 already link to the same person and share a protected field. Both rows and grades remain unchanged; the field is not an Army match or an employer.",
           "Compare the two physical filings for earlier duty and civilian work; do not infer a specialty from the grade."),
    36519:("Harry L Peters","Pfc",H,"The exact nonshared card dates October 1942 Army entry and the general farm hands category, not a particular farm or employing arrangement.",
           "Locate the name of the farm or operator, exact work dates and first OSS orders."),
    36520:("Heinz F Peters",None,U,"The indexed middle initial distinguishes some variant searches but no candidate had a corroborating wartime link to earlier work.",
           "Recover signed full name and first appointment before attributing education or employment."),
    36521:("Horace W Peters","CAF-14",U,"The grade is not a job or employer. Postwar tax-executive references do not establish the CAF-14 person's earlier employment.",
           "Find the original civilian appointment and pre-appointment résumé."),
    36522:("James R Peters",None,U,"The seven-digit Army comparison is negative; no name-only lead meets the independent-identifier requirement.",
           "Find branch and another corroborating identifier before assigning earlier work."),
    36523:("John Peters",None,U,"The row gives neither middle initial nor grade; same-name candidates cannot be distinguished responsibly.",
           "Get a signature and wartime assignment before linking any earlier occupation."),
    36524:("Joseph C Peters",None,U,"The common name and C do not corroborate an earlier career in accessible material.",
           "Use the jacket to identify the complete name, wartime appointment and earliest employer."),
}
NOTES = {36436:"Extract fr",36438:"Also in B",36440:"Extract fr",36443:"Extract fr",
         36502:"French",36503:"Also 013",36507:"Extract fr"}
M = "name_agrees"
MATCHES = {
    36441:(M,"300344","444"),36443:(M,"211142","581"),36445:(M,"231143","678"),
    36501:(M,"190542","105"),PERUSEK:("name_conflict","100243","992"),36505:(M,"110642","999"),
    PERZ:("name_conflict","010743","595"),36509:(M,"040842","999"),GEORGE:(M,"240341","104"),
    36513:(M,"100842","573"),36514:(M,"060543","949"),36519:(M,"021042","316"),
}
PADDED = {PERUTZ,FRED,36522}
EMPTY = {36437,36507,*PADDED}
OCCUPATIONS = {
    36441:("Compositors and typesetters",173),36443:("Motor-vehicle mechanics and repairmen",175),
    36445:("Machine shop and related occupations, not elsewhere classified",174),36501:("General office clerks",171),
    GEORGE:("General clerks",171),36513:("Crane, derrick, hoist and shovel operators",175),
    36514:("Transportation occupations, not elsewhere classified",174),36519:("General farm hands",172),
}
ATTEMPTS = {36442:5,PERZ:3,36524:3}
TIMING = (MATCHES.keys() - {PERUSEK,PERZ,GEORGE}) | {PERUTZ}


def validate(db,archive):
    rows={100*p+r:(rank,loc,note) for p,r,rank,loc,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if rows!={k:(d[1],LOC,NOTES.get(k)) for k,d in CASES.items()}:
        raise ValueError("Recheck Box 598 coverage, grade, notes and routing.")
    for k,expected in ((FRED,[(365,16,599,"Fred W Peters",1)]),
                       (PERZ,[(363,28,595,"Albert Perez",0)])):
        other=db.execute("""SELECT o.source_page,o.source_row_number,o.box_number,p.display_name,l.person_id=x.person_id
            FROM source_records r JOIN person_source_links x ON x.source_record_id=r.source_record_id
            JOIN source_records o ON o.serial_number_normalized=r.serial_number_normalized AND o.source_record_id<>r.source_record_id
            JOIN person_source_links l ON l.source_record_id=o.source_record_id JOIN person_entities p ON p.person_id=l.person_id
            WHERE r.source_page=? AND r.source_row_number=?""",divmod(k,100)).fetchall()
        if other!=expected:
            raise ValueError(f"Recheck reference comparison at {k}.")
    items={100*r["page"]+r["row"]:r for r in compare(db,archive,364,365,True,True)["rows"]
           if 100*r["page"]+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Army comparison coverage.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"])
               for m in r["matches"] if m["private_card_context"]["layout"]=="enlistment"]
        if len(cards)!=len(r["matches"]) or cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k==PERZ) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")


def findings(k):
    if k==PERUTZ:
        return [result("ordnance","1628 Ord Co","Ordnance officer (attachment in wartime roster)","military_assignment","medium",A,
            "Roster entry dates March 29, 1943; first OSS date not established","temporal_relation_uncertain",
            "The 306th Bomb Group roster records Carl S. Perutz as an ordnance officer attached to the 1628th Ordnance Company on March 29, 1943.",
            "The officer reference agrees with the index. The roster does not date OSS entry, so this is not an established immediate predecessor.",
            ("perutz-roster",),("perutz-echoes",),start="1943-03-29")]
    if k not in MATCHES or k in {PERUSEK,PERZ}:
        return []
    _,raw,code=MATCHES[k]
    day=historical_entry_date(raw)
    known=k==GEORGE
    basis="documented_prewar" if known else "temporal_relation_uncertain"
    out=[result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if known else "medium",A,
            f"Entry recorded {day}; first assignment and transfer date not known",basis,
            f"The exact name-matching Army record dates enlistment to {day}.",
            ("TIME independently places Army entry before his wartime OSS service, without identifying an immediate predecessor unit."
             if known else "The Army card records entry, not the first OSS assignment."),
            ("army-data","time") if known else ("army-data","tech"),("timeline",),start=day)]
    if k in OCCUPATIONS:
        label,img=OCCUPATIONS[k]
        out.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded at Army entry on {day}; civilian dates not fixed",basis,
            f"The Army card records civilian category {code}: {label.lower()}.",
            "The group does not establish the exact job, a named employer or final civilian work.",
            ("army-data",f"code-{img}"),("tech",)))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    prev={s["key"]:s for s in prior["sources"]}
    idx,army,tech,codes=official()
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (364,365):
        p=f"{P}{page}-"
        docs=[
            dict(index_doc(idx,p,page,36 if page==364 else 1,BOX),
                 locator=("Printed p. 364, rows 36–46" if page==364 else "Printed p. 365, rows 1–15, 17, 19–24")+"; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Exact and comparison-only padded Army field review; protected fields withheld"),
            dict(tech,key=p+"tech",locator="Army enlistment card layout and civilian occupation fields"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI, formal OSS establishment and dissolution",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}")
              for im in sorted({v[1] for k,v in OCCUPATIONS.items() if k//100==page})],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==365:
            docs.extend([
                source(p+"perutz-roster","https://306bg.us/archives/officers_rosters.pdf#page=61",
                       "306th Bomb Group Officer Rosters","U.S. Army","306th Bomb Group Historical Association",None,
                       "PDF image 61, dated entry for Carl S. Perutz on March 29, 1943; protected field withheld",A),
                source(p+"perutz-echoes","https://306bg.us/Echoes%20files/056-91jul.pdf#page=5",
                       "306th Echoes, issue 56",None,"306th Bomb Group Historical Association","1991",
                       "Printed p. 5, 1628th Ordnance Company listing; retrospective corroboration",C),
                source(p+"photographer","https://www.si.edu/object/archives/components/sova-aaa-downgall-ref2010",
                       "Perutz, Carl",None,"Smithsonian Institution, Archives of American Art",None,
                       "Downtown Gallery records, same-name artist lead, not a confirmed identity bridge",B),
                dict(prev["time-petemezas-b749"],key=p+"time"),
                dict(prev["tilden-yearbook-petchul-b749"],key=p+"school"),
                dict(index_doc(idx,p,363,28,595),key=p+"perez"),
                dict(index_doc(idx,p,365,16,599),key=p+"fred-other"),
            ])
            orgs.append(dict(key=p+"ordnance",canonical_name="1628th Ordnance Company",
                             historical_name="1628th Ordnance Company",organization_type="military unit",sector="military",
                             normalization_notes="Wartime roster abbreviation 1628 Ord Co; no later unit or predecessor inferred."))
        context={PERUTZ:("photographer",),PERZ:("perez",),FRED:("fred-other",),36509:("school",)}
        cases={}
        for k,(name,_,identity,match,follow) in CASES.items():
            if k//100!=page:
                continue
            old=ID if k in {PERUSEK,PERZ} else ARCHIVE
            refs=context.get(k,())+(("army-data",) if k in MATCHES or k in EMPTY else ())
            cases[k%100]=(name,BOX,old,ATTEMPTS.get(k,4 if page==364 else 1),identity,
                          TEMPORAL if k in TIMING else old,None,match,f"Box {BOX}, {LOC}: {follow}",refs,findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 598 documentary review")
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            name,_,_,match,_=CASES[page*100+int(attempt["key"].rsplit("-",1)[-1])]
            attempt.update(query_variant_type="box598_documentary_review",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: review the printed index, eligible Army fields, earlier occupations and available identity evidence.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in bundle:
            bundle[key].extend(part[key])
    # Correct the sequence in place: Army entry is documented, immediacy is not.
    old_aff="george-petemezas-us-army-b749"
    old_claim="george-petemezas-army-path-b749"
    aff=next(a for a in bundle["affiliations"] if a["key"]=="b1334-p365-10-1")
    claim=next(c for c in bundle["claims"] if c["affiliation_key"]==aff["key"])
    aff["key"]=old_aff
    claim.update(key=old_claim,affiliation_key=old_aff)
    return dict(bundle_version="b1334-box598-closeout-v1",reviewer="Before OSS: Box 598 documentary review",**bundle)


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
