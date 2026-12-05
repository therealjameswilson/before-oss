"""Box 627 documentary closeout, with separate Quereau and Quentel filings."""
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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 381, 627, "230/86/39/01"
P = "b1363-box627-"
OUT = ROOT / f"research/evidence-box627-closeout_batch-1363_{DATE}.json"
OLD = ROOT / "research/evidence-page381-pye-quereau-review_batch-782_2026-10-13.json"
LUTHER = ROOT / "research/evidence-page381-quertermous-quinney-review_batch-783_2026-10-13.json"
REVIEWER = "Before OSS: Box 627 documentary review"
UT1931 = "https://www.utsystem.edu/sites/default/files/offices/board-of-regents/board-meetings/board-minutes/1931minutes.pdf#page=95"
SHD = "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf"
SHD_16 = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_Q.pdf#page=14"
NARA_1953 = "https://www.archives.gov/files/research/jfk/releases/docid-32361960.pdf#page=3"
OBIT = "san-antonio-quereau-b782"
UT1929 = "ut-regents-quereau-b782"

CASES = {
    8: ("Patsy A Quagliato","T/5",2,"conflicting","conflicting_sources","army-data",
        "The exact protected-field Army card names another person. A separate exact-name lead has a different protected field. Neither date nor occupation is attributed.",
        "Compare both original identifiers and the signed Army and OSS papers."),
    9: ("Thomas W Quaife","Pvt",2,"unresolved",IDENTITY,"army-data",
        "A name-agreeing Army lead depends on restoring a leading zero not supported by the printed row. That card is dated after OSS and supplies no pre-OSS role.",
        "Verify the original protected field, earlier enlistment and wartime work."),
    10: ("Donald L Quale","Pvt",4,"unresolved",ARCHIVE,"army-data",
        "The exact Army comparison returned no match. A near-name Army lead has a different middle initial and does not supply an independently matched identity.",
        "Seek the signed first assignment and earlier employment statement."),
    11: ("Marjorie B Quay","CAF-7",2,"unresolved",ARCHIVE,"index",
        "The civilian grade and reviewed name variants do not connect an accessible named employer to this filing.",
        "Read the appointment papers for full name, locality and prior employment."),
    12: ("Richard R Quay","CAF-13",1,"ambiguous",IDENTITY,"index",
        "The printed note reads Also 337. An agreeing name was not found in indexed Box 337. Neither the note nor the matching printed name connects this civilian filing to the major.",
        "Check the literal cross-reference against the signed civilian file and the separate major's papers."),
    13: ("Richard R Quay","Maj",2,"ambiguous",IDENTITY,"index",
        "Neither the printed name nor the rank links the major to the civilian filing. A historic politician's family namesake is not the indexed person.",
        "Find the original commission, branch and work chronology. Do not use the adjacent civilian record as identity evidence."),
    14: ("Emil J Quayle","Pvt",2,"high_confidence",TEMPORAL,"army-data",
        "The Army card agrees on the indexed name and nonshared protected field. It records July 1943 Army entry and a civilian category for draftsmen; it does not name an employer.",
        "Find the first OSS order and signed employment statement to establish chronology and workplace."),
    15: ("Paul P Quayle","Pfc",2,"conflicting","conflicting_sources","army-data",
        "The protected-field Army card gives the surname Quealy. No independent original connects that spelling with this filing; neither the Army date nor its occupation is attributed.",
        "Compare the original names and protected field; look for a documented spelling variant."),
    16: ("Elene C Queen","",2,"unresolved",ARCHIVE,"index",
        "The unranked filing gives a different middle initial from Elene S Queen. Similar given names do not support merging or borrowing a biography.",
        "Find the signed name and personnel chronology before pursuing employer leads."),
    17: ("Elene S Queen","CPC-3",2,"unresolved",ARCHIVE,"index",
        "The CPC-3 filing differs from Elene C Queen in initial and grade. The accessible name evidence does not connect either an alternate spelling or a workplace to the filing.",
        "Find the appointment and dated employment statement; keep the two filings separate."),
    18: ("Roberta L Queen","CPC-3",2,"unresolved",ARCHIVE,"index",
        "The printed grade does not identify duties or earlier work. The checked name leads supply no independent connection to this filing.",
        "Find the appointment date, full name and named prior workplace."),
    20: ("Jean Y Quentel","S/Lt",2,"ambiguous",IDENTITY,"quentel-28",
        "The French network and Resistance inventories cross-reference Jean Yves Jacques Marie Quentel. The OSS index prints the same abbreviated name, rank and French note in Boxes 627 and 628, without a row-specific bridge to the French dossiers.",
        "Compare both OSS files against SHD dossiers GR 28 P 4 168 / 10 and GR 16 P 494919. Do not merge the filings or assign an earlier affiliation from the finding aids."),
    21: ("Vincent J Quercia","Sgt",2,"high_confidence",TEMPORAL,"army-data",
        "The exact Army card agrees on the indexed name and nonshared protected field. It records April 1943 Army entry and a nonspecific automobile-manufacturing occupation, not a named maker.",
        "Obtain the first OSS order, prior-work statement and, if available, the name of the manufacturer."),
    22: ("Edmund P Quereau","Capt",1,"ambiguous",IDENTITY,"quereau-ut1931",
        "University minutes and an obituary identify Edmund Packard Quereau as a candidate. Neither they nor the later government staff list links his history to this captain filing rather than the identically named major.",
        "Compare the signed captain and major files with dated appointments to identify the candidate and establish the OSS entry sequence."),
    23: ("Edmund P Quereau","Maj",2,"ambiguous",IDENTITY,"quereau-ut1931",
        "The university record and obituary support a shared identity candidate, not a match to this major filing. The later government staff list gives no OSS rank.",
        "Compare the original files and dated promotion or transfer papers; no prior appointment is assigned to this rank."),
    24: ("John P Quertermous","S/Sgt",2,"high_confidence",ARCHIVE,"army-data",
        "The Army card agrees on the name and nonshared protected field, but its June 1946 date is after OSS. It does not establish a first entry or a wartime predecessor.",
        "Find the earlier orders, service chronology and signed civilian work history."),
    25: ("James L Quesada","",2,"unresolved",ARCHIVE,"index",
        "The unranked filing and accessible exact or near-name leads do not provide shared identifiers or dates adequate to attribute a successful match.",
        "Find the signed full name, country, branch if any, and first posting or occupation."),
    26: ("Georgia A Quesenberry","CAF-2",2,"unresolved",ARCHIVE,"index",
        "The grade and near-name results do not establish a pre-OSS job or connect a documented employer to this filing.",
        "Seek appointment and prior-work papers rather than deriving an occupation from the grade."),
    27: ("Glenford Quick","S/Sgt",4,"high_confidence",TEMPORAL,"army-data",
        "An exact name and nonshared protected field match the December 1940 Army entry. The civilian code supplies no named employer or attributable occupation.",
        "Find the original wartime unit, posting and OSS transfer orders and a named civilian employer."),
    28: ("Jean M Quick","CAF-3",2,"unresolved",ARCHIVE,"index",
        "The printed grade and shared surname do not link the accessible name leads to this civil personnel filing.",
        "Locate the signed name, locality and pre-appointment employment history."),
    29: ("Luther P Quick","Pfc",2,"conflicting","conflicting_sources","army-data",
        "The protected-field Army card gives different given-name evidence. No documentary bridge reconciles the names, so no Army date or occupation is attributed.",
        "Compare the original cards and signed enlistment and OSS papers, without assigning similar-name records."),
}

MATCHES = {8: ("name_conflict","050543","478"), 9: ("name_agrees","011145","341"),
           14: ("name_agrees","270743","048"), 15: ("name_conflict","140743","527"),
           21: ("name_agrees","230443","502"), 24: ("name_agrees","040646","227"),
           27: ("name_agrees","031240","999"), 29: ("name_conflict","141041","760")}
ROLES = {14: ("1943-07-27","048","Draftsmen",171),
         21: ("1943-04-23","502","Automobile manufacturing occupations, not elsewhere classified",175),
         27: ("1940-12-03",None,None,None)}
NOTES = {12: "Also 337", 20: "French"}


def verify_inputs(db, archive):
    rows = db.execute("""SELECT source_row_number,display_name,COALESCE(rank_raw,''),
                                COALESCE(notes_raw,'') FROM source_records
                        WHERE source_page=? AND box_number=? AND archive_location=?
                        ORDER BY source_row_number""",(PAGE,BOX,LOC)).fetchall()
    if rows != [(r,c[0],c[1],NOTES.get(r,"")) for r,c in CASES.items()]:
        raise ValueError("Recheck the visually confirmed Box 627 rows and notes.")
    adjacent = db.execute("""SELECT display_name,rank_raw,notes_raw,box_number FROM source_records
                             WHERE source_page=? AND source_row_number=19""",(PAGE,)).fetchone()
    if adjacent != ("Jean Y Quentel","S/Lt","French",628):
        raise ValueError("Recheck the separate Box 628 filing.")
    for cluster in ((12,13),(19,20),(22,23)):
        n = db.execute("""SELECT COUNT(DISTINCT person_id) FROM source_records
                          JOIN person_source_links USING(source_record_id)
                          WHERE source_page=? AND source_row_number IN (?,?)""",(PAGE,*cluster)).fetchone()[0]
        if n != 2:
            raise ValueError("Recheck separate entities before publishing candidate notes.")
    got={v["row"]:v for v in compare(db,archive,PAGE,PAGE,True,True)["rows"] if v["row"] in CASES}
    if set(got)!=set(MATCHES)|{10}:
        raise ValueError("Recheck which Box 627 rows have comparable Army fields.")
    for r,data in got.items():
        basis="seven_digit_zero_padded_lead" if r==9 else "exact_eight_digit"
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in data["matches"]]
        if (data["comparison_basis"],data["shared_identifier"],matches)!=(
            basis,False,[(*MATCHES[r],"enlistment")] if r in MATCHES else []
        ):
            raise ValueError(f"Recheck the bounded Army outcome at p. 381 row {r}.")


def roles(r):
    if r not in ROLES:
        return []
    day,code,label,image=ROLES[r]
    early=r==27
    temporal="documented_prewar" if early else "temporal_relation_uncertain"
    records=[result("army","U.S. Army","U.S. Army enlistment","military_assignment",
        "high" if early else "medium",A,"Day recorded on Army card",temporal,
        f"The exact Army record gives enlistment on {day}.",
        ("The entry predates COI and OSS; neither the first unit nor the OSS transfer is established."
         if early else "The Army card does not give the first OSS order or establish an immediate transfer."),
        ("army-data","tech"),start=day)]
    if code:
        records.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            "Occupation category at Army intake",temporal,
            f"The Army record has civilian occupation category {code}: {label}.",
            "The code does not identify a precise job, named employer or workplace.",("army-data",f"code-{image}")))
    return records


def documents():
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,8,BOX),locator="Printed p. 381, rows 8–18 and 20–29; row 19 is Box 628"),
        dict(army,key=P+"army-data",locator="Box 627 evidence on printed p. 381; protected fields withheld"),
        dict(tech,key=P+"tech",locator="Physical images 44–46, entry date and civilian occupation fields")]
    for image in (171,175):
        docs.append(dict(codes,key=P+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical codebook image {image}"))
    specs=[
        ("quereau-ut1931",UT1931,"Minutes of the Board of Regents of the University of Texas, 1931",
         "Board of Regents of the University of Texas","University of Texas System","1931-10-29",
         "Printed p. 449, PDF image 95, master of arts list",None),
        ("quereau-1953",NARA_1953,"Certification of TS Clearance for Attendance at Defense Colleges",
         "United States Department of Defense","National Archives","1953-12-04",
         "PDF image 3, appended staff listing; later name only","JFK release document 32361960"),
        ("quentel-28",SHD,"Dossiers des agents des réseaux","Service historique de la Défense",
         "Service historique de la Défense",None,"Individual file 168 / 10; dated 1943–1959","GR 28 P 4 168 / 10"),
        ("quentel-16",SHD_16,"Personnel de la Résistance intérieure, dossiers Q",
         "Service historique de la Défense","Service historique de la Défense (Musée de la Résistance en ligne mirror)",
         None,"PDF image 14; Quentel entry and dossier number","GR 16 P 494919"),
    ]
    for key,url,title,author,repo,date,locator,identifier in specs:
        doc=source(P+key,url,title,author,repo,date,locator,A)
        if identifier:
            doc["archival_identifier"]=identifier
        docs.append(doc)
    return docs


def revise_quereau(bundle, old, ids):
    claims=[c for c in old["claims"] if "quereau" in c["key"]]
    if len(claims)!=6 or {c["person_id"] for c in claims}!={ids[22],ids[23]}:
        raise ValueError("Recheck the stable keys for the two earlier qualified Quereau profiles.")
    used={s["source_key"] for c in claims for s in c["sources"]}
    for d in old["sources"]:
        if d["key"] in used:
            if d["key"]==UT1929:
                d=dict(d,publication_record_date="1929-06-08",
                       locator="June 8 minutes, printed p. 27, bachelor of arts list; education only")
            bundle["sources"].append(d)
    for c in claims:
        match=("Edmund Packard Quereau is a shared candidate for the two same-name filings. "
               "The inspected sources do not select the captain or the major or establish that the rows represent one person.")
        keys=list(c["sources"])
        kind=c["claim_type"]
        if kind=="identity":
            statement="University records support Edmund Packard Quereau as a candidate, not as a match to this individual filing."
            paraphrase="The Board of Regents records a bachelor of arts in 1929 and lists him among master of arts degrees in 1931. A 1953 government list gives the abbreviated name, but no OSS rank."
            timing="The degrees are early identity context; neither the university records nor the 1953 list establishes an OSS appointment."
            keys.extend(dict(source_key=P+k,support_type="context_only") for k in ("quereau-ut1931","quereau-1953"))
        elif kind=="last_civilian_pre_service":
            statement="The candidate's obituary reports French teaching at the University of Texas before doctoral study at the University of Chicago."
            paraphrase="French teaching is earlier named employment in the obituary. The university minutes corroborate a degree, not the teaching appointment."
            timing="Neither precise teaching dates nor a confirmed last civilian employer for this OSS filing has been established."
            keys.append(dict(source_key=P+"quereau-ut1931",support_type="context_only"))
        elif kind=="immediate_pre_oss_affiliation":
            statement="The candidate's obituary places Army Signal Security Service before OSS."
            paraphrase="The obituary describes leaving doctoral study for the Army in 1941 and names Signal Security Service and subsequent OSS service."
            timing="The sequence is reported, but the exact interval, intervening assignments and direct transfer are not established."
        else:
            raise ValueError(f"Unexpected earlier claim type: {kind}")
        bundle["claims"].append(dict(c,claim_type="identity" if kind=="identity" else "other_pre_oss_affiliation",
            evidence_excerpt=None,claim_text=statement,evidence_paraphrase=paraphrase,temporal_assessment=timing,
            identity_match_assessment=match,match_notes=match,sources=keys))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    old=json.loads(OLD.read_text(encoding="utf-8"))
    extra={20:("quentel-16",),22:("quereau-1953",),23:("quereau-1953",)}
    cases={r:(name,BOX,ARCHIVE,n,identity,status,None,note,
              "Box 627: "+follow,(context,)+extra.get(r,()),roles(r))
           for r,(name,_,n,identity,status,context,note,follow) in CASES.items()}
    b=assemble(db,started,completed,documents(),[existing_org(db,P+"army",ARMY_ID)],
               cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    ids={}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        ids[r]=a["person_id"]
        name,_,_,_,_,context,note,_=CASES[r]
        topic={"index":"printed grade, cross-reference and case record",
               "army-data":"Army comparison and original index",
               "quereau-ut1931":"UT minutes, obituary and later staff list",
               "quentel-28":"French network and Resistance inventories"}[context]
        a.update(query_text=f'Box 627 documentary review: "{name}"; {topic}',
                 query_variant_type="box627_documentary_review",research_notes=note,rejection_reasons=note,
                 candidate_sources_rejected=1 if r in {8,9,10,12,13,15,16,17,24,29} else 0)
        if r in (22,23):
            a["sources_reviewed"]+=3
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
    luther=json.loads(LUTHER.read_text(encoding="utf-8"))
    existing_luther=next(c for c in luther["claims"] if c["key"]=="identity-luther-p-quick-conflict-b783")
    if existing_luther["person_id"]!=ids[29]:
        raise ValueError("Recheck the original Luther Quick conflict key.")
    for r in (8,15,20,29):
        note=CASES[r][-2]
        conflict=r!=20
        b["claims"].append(dict(key=existing_luther["key"] if r==29 else P+f"identity-{r}",
            person_id=ids[r],claim_type="identity",
            claim_text=("An Army identity comparison conflicts with the printed filing." if conflict else
                        "Two French inventories support a shared Jean Yves Jacques Marie Quentel identity lead."),
            evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="No earlier service, employer or date has been attributed from this comparison.",
            source_quality=A,claim_confidence="conflicting" if conflict else "medium",
            publication_status="conflicting" if conflict else "publish_qualified",
            sources=[dict(source_key=P+k) for k in (("index","army-data") if conflict else ("index","quentel-28","quentel-16"))]))
    revise_quereau(b,old,ids)
    for d in b["sources"]:
        d["access_date"]=DATE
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
