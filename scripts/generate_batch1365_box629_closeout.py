"""Box 629: review earlier education, reserve and military entry, and an uncertain Army spelling."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare, plan
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 382, 629, "230/86/39/01"
P = "b1365-box629-"
OUT = ROOT / f"research/evidence-box629-closeout_batch-1365_{DATE}.json"
OLD = ROOT / "research/evidence-page382-quintrell-radaszewski-review_batch-784_2026-10-13.json"
REVIEWER = "Before OSS: Box 629 documentary review"
RAAB, RABASSA, RACK, RACUSIN, RADA, RADAJ = 6,7,15,16,19,23
U,H,PROB = "unresolved","high_confidence","probable"
OCC = "occupation_only_found"
EARLY, OPEN = "documented_prewar","temporal_relation_uncertain"
RACUSIN_OBIT = "https://www.legacy.com/us/obituaries/legacyremembers/benjamin-racusin-obituary?pid=179097739"
RACUSIN_LOCAL = "https://johnsonburgcommunitytrust.org/blog/johnsonburgsjewishconnection"
RACUSIN_YEAR = "https://fultonhistory.com/my%20photo%20albums/Old%20Year%20Books/Oswego%20NY%20Year%20books%20donated%20by%20Oswego%20Public%20Library/Oswego%20High%20School%201942%20Yearbook/index.html"
TRUSTEES = "https://archive.dartmouthalumnimagazine.com/article/1945/5/1/trustee-meeting"
NY_MEDALS = "https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/20060160-dmna-medal-card-collection/R"
LOWRY_HISTORY = "https://media.defense.gov/2025/Jun/11/2003736644/-1/-1/0/AIRFORCE_BASES_US%20V1OPT.PDF#page=349"
RADA_NOTE = ("Both printed Radaszewski filings preserve the same rank, full indexed name and protected identifier "
             "and already link to one person. The matching Army field and given names support an Army candidate, "
             "but its surname reads RADASZE SKI: removing the space alone does not restore the missing W.")
RABASSA_NOTE = ("The matched 5 August 1942 Army card is an Enlisted Reserve Corps record, not an activation order. "
                "The Copyright Office independently describes Army service before wartime OSS duties, without a dated transfer.")
STUDENT_NOTE = ("The institutional profile and Copyright Office place study before military service. A contemporary trustee "
                "report records a BA awarded in April 1945 through a wartime academic adjustment. Neither the class year "
                "nor the degree award dates the end of pre-service attendance.")
CASES = {
    RAAB: ("Carl H Raab","1st Sgt",11,H,TEMPORAL,("army-data","code-304"),
        "The exact nonshared Army field and name agree. The October 1942 entry includes a student classification but gives no school, active unit, or OSS start date.",
        "Find the named school, initial wartime unit, and first OSS orders."),
    RABASSA: ("Gregory L Rabassa","",9,H,OCC,("army-data","tech","rabassa-loc","degree"),
        RABASSA_NOTE+" The class-of-1944 label is not the degree award date. College attendance and any coded civilian occupation remain distinct from a named employer.",
        "Seek the original reserve card, activation papers and first OSS appointment. Do not infer a named automobile company or a college job."),
    8: ("Stuart W Rabb","",8,U,ARCHIVE,(),
        "Exact and variant name leads did not supply a signed wartime identity or a dated earlier job for the unranked filing.",
        "Find full middle name, locality and application or assignment."),
    9: ("James A Rabbit","",8,U,ARCHIVE,(),
        "Rabbit is as printed. Rabbitt variants are search leads; neither spelling independently links a named earlier employer to this row.",
        "Find the signed surname, workplace and dated personnel history."),
    10: ("Gale W Rablin","Capt",10,U,ARCHIVE,("army-data",),
        "The bounded shortened-field Army comparison returned no hit. Nearby officer or veterans-index names do not prove the indexed captain's service identity.",
        "Seek the original commission and rank chronology, then compare signed civilian work evidence."),
    11: ("Orah A Rabon","CAF-5",9,U,ARCHIVE,(),
        "The CAF-5 grade does not identify an employer. Near-name Oklahoma and other regional leads have no independent wartime bridge.",
        "Read the signed appointment, locality and prior-work statement."),
    12: ("Carlo A Racano","T/5",10,H,TEMPORAL,("army-data","code-174"),
        "The exact name and private field agree with the March 1943 Army intake. The codebook gives a broad miscellaneous electrical-equipment manufacturing category.",
        "Find a named worksite and dated initial Army unit and OSS posting."),
    13: ("Janice V Race","",8,U,ARCHIVE,(),
        "No independently matched earlier work was located for the unranked indexed name; search hits with the surname as a common word do not identify her.",
        "Find the signed identity before comparing civilian employers or appointments."),
    14: ("Norman E Rachel","T/3",10,U,ARCHIVE,("army-data",),
        "The exact protected-field Army comparison returned no hit. A changed surname or differently initialed candidate is not substituted.",
        "Find the original name, branch and civilian history from the personnel jacket."),
    RACK: ("Melbourne L Rackett","S/Sgt",10,H,TEMPORAL,("army-data","rackett","code-174"),
        "An exact Army match dates enlistment to October 1942. The official Army history independently places the distinctive name in OSS by early 1944; it does not give the first OSS order or a civilian employer.",
        "Locate the earliest OSS order, pre-transfer unit and a named driving or transport employer if documented."),
    RACUSIN: ("Benjamin M Racusin","1st Lt",11,H,OCC,("racusin-obit","racusin-local","oswego-yearbook","lowry-history"),
        "The distinctive name, military officer status and explicit OSS service in the obituary strongly match Benjamin Max Racusin; the local history independently identifies the candidate's teaching and wartime officer service. The 1942 Oswego High School image gallery did not supply an inspectable faculty image. The printed No first n is left literal.",
        "Inspect original OSS recruitment and Army orders, then the Oswego yearbook, board minutes or payroll for the named school and exact dates."),
    17: ("John W Raczkiewicz","1st Lt",10,U,ARCHIVE,("army-data","ny-medals"),
        "The shortened-field Army comparison returned no hit. A New York medal-card index names John Raczkiewicz without the matching middle initial or a separate OSS link.",
        "Obtain full officer name and original paperwork before seeking a match to the medal-card listing."),
    18: ("Simon Rad","Cpl",10,H,TEMPORAL,("army-data","code-171"),
        "The complete name and exact nonshared field agree with the June 1943 Army entry and a general-office clerk code. The code names no employer.",
        "Find the clerk's workplace, first unit and OSS orders in dated personnel papers."),
    RADA: ("Edward J Rada","Sgt",10,H,TEMPORAL,("army-data","code-173"),
        "The exact Army card records June 1942 enlistment and a broad slaughtering and meat preparation category. It does not identify a company or precise job.",
        "Seek the signed employer statement and first OSS duty date."),
    20: ("Alex Radak","T/5",13,H,TEMPORAL,("army-data","code-174"),
        "The matched March 1943 Army card gives an aircraft-building category, not a named plant or occupational specialty.",
        "Check the first OSS order and original application for an identifiable aircraft employer."),
    21: ("Robert Radakovich","Cpl",10,U,ARCHIVE,(),
        "The protected field is outside this eight-digit or seven-digit comparison and is not transformed. Name-only reports cannot establish a match or chronology.",
        "Compare original protected field and signed personnel papers before attributing any similar-name wartime account."),
    22: ("David Radam","",9,U,ARCHIVE,(),
        "The protected field is outside the comparison layout and remains literal. The unranked filing gives no independent bridge to a dated job.",
        "Find the original full name, branch if any and signed application."),
    RADAJ: ("John M Radaszewski","Sgt",10,H,IDENTITY,("army-data","tech"),
        RADA_NOTE+" No Army date or occupation is attributed until the original card and both OSS filings can be compared.",
        "Inspect Box 629 and the cross-referenced Box 630 extract together. Verify the surname discrepancy against the original Army image before accepting its chronology."),
}
MATCH = {
    6:("name_agrees","081042","992","enlistment"),
    7:("name_agrees","050842","902","enlisted_reserve_corps"),
    12:("name_agrees","040343","700","enlistment"),
    15:("name_agrees","231042","736","enlistment"),
    18:("name_agrees","190643","105","enlistment"),
    19:("name_agrees","270642","609","enlistment"),
    20:("name_agrees","220343","903","enlistment"),
    23:("name_conflict","090441","999","enlistment"),
}
ARMY = {
    6:("1942-10-08","Students",304),
    7:("1942-08-05","Automobile manufacturing occupations, not elsewhere classified",174),
    12:("1943-03-04","Miscellaneous electrical equipment manufacturing occupations, not elsewhere classified",174),
    15:("1942-10-23","Chauffeurs and drivers, including bus, taxi, truck and tractor",174),
    18:("1943-06-19","General office clerks",171),
    19:("1942-06-27","Slaughtering and preparation of meat products occupations",173),
    20:("1943-03-22","Aircraft building occupations, not elsewhere classified",174),
}


def verify_inputs(db,archive):
    actual=db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,'')
                         FROM source_records WHERE box_number=? AND archive_location=? ORDER BY 1,2""",(BOX,LOC)).fetchall()
    if actual!=[(PAGE,r,c[0],c[1],"No first n" if r==RACUSIN else "") for r,c in CASES.items()]:
        raise ValueError("Recheck the visually verified printed Box 629 boundaries and notes.")
    linked=db.execute("""SELECT s.source_row_number,s.box_number,s.display_name,coalesce(s.notes_raw,''),l.person_id,
                           s.serial_number_normalized FROM source_records s JOIN person_source_links l USING(source_record_id)
                         WHERE s.source_page=? AND s.source_row_number IN (23,24) ORDER BY 1""",(PAGE,)).fetchall()
    if [r[:4] for r in linked]!=[(23,629,"John M Radaszewski",""),(24,630,"John M Radaszewski","Extract fr")] or linked[0][4:]!=linked[1][4:]:
        raise ValueError("Recheck the pre-existing two-row linked Radaszewski identity.")
    comparisons={v["row"]:v for v in compare(db,archive,PAGE,PAGE,True,True)["rows"] if 6<=v["row"]<=24}
    if set(comparisons)!=set(MATCH)|{10,14,17,24}:
        raise ValueError("Recheck which rows have eligible Army fields.")
    for r,v in comparisons.items():
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in v["matches"]]
        basis="seven_digit_zero_padded_lead" if r in {10,17} else "exact_eight_digit"
        expected=MATCH.get(RADAJ if r==24 else r)
        if (v["comparison_basis"],v["shared_identifier"],matches)!=(basis,False,[expected] if expected else []):
            raise ValueError(f"Recheck pinned Army result p. 382 row {r}.")
    # The distinction between a spaced surname and a missing letter matters.
    planned,rows=plan(db,PAGE,PAGE,True)
    ids={rid for (rid,_),v in rows.items() if v["row"] in {23,24}}
    targets={k:[r for r in members if r.source_record_id in ids] for k,members in planned.items()}
    found,*_= _verified_scan(archive,{k:members for k,members in targets.items() if members},ARMY_BULK_SHA256)
    if len(found)!=2 or any(m.army_name!="RADASZE SKI JOHN M" for m in found):
        raise ValueError("Recheck the Army surname as printed in the fixed-width record.")


def roles(r):
    if r==RACUSIN:
        return [
            result("alfred","Alfred University","Liberal arts student","student","medium",C,
                   "Before school teaching; dates not stated",EARLY,
                   "The obituary and local history report that Racusin graduated from Alfred University.",
                   "The available accounts do not give enrollment or graduation dates. Education is not employment.",
                   ("racusin-obit","racusin-local"),location=("Alfred","New York","United States")),
            result(None,None,"High school teacher and coach","employment","medium",C,
                   "After Alfred University; before the reported 1942 military entry",EARLY,
                   "The obituary places history and political science teaching and athletic coaching at a high school in Oswego, New York, before military service.",
                   "The local history corroborates teaching in Oswego. Neither source names the legal employer, and the contemporary faculty roster has not been confirmed.",
                   ("racusin-obit",),("racusin-local",),location=("Oswego","New York","United States"),last=True,field="unnamed"),
            result("air","Army Air Corps","Athletics noncommissioned officer","military_assignment","medium",C,
                   "First Army assignment reported in 1942",EARLY,
                   "The obituary reports an Army air service assignment in athletics at Miami Beach before officer training.",
                   "The Army Air Corps wording is preserved as found; neither a specific unit nor an exact appointment date is established.",
                   ("racusin-obit",),start="1942",location=("Miami Beach","Florida","United States")),
            result("lowry","Lowry Air Force Base","Army officer assignment (specific unit unknown)","military_assignment","medium",C,
                   "Before reported December 1944 recruitment; date of posting not given",EARLY,
                   "The obituary places Racusin at Lowry after officer training and before recruitment for OSS work.",
                   "Lowry Field is the wartime name. The obituary uses the later base name; it does not rule out an intervening assignment.",
                   ("racusin-obit",),("lowry-history",),location=("Denver","Colorado","United States")),
        ]
    if r not in ARMY:
        return []
    day,label,image=ARMY[r]
    refs=("rackett",) if r==RACK else ("rabassa-loc",) if r==RABASSA else ()
    result_rows=[]
    if r!=RABASSA:  # Revise the existing Army claim instead of duplicating service.
        result_rows.append(result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment","medium",A,
             "Exact day recorded on Army card",OPEN,
             f"The exact Army card dates enlistment to {day}.",
             ("An official history documents the same person with OSS by early 1944. The actual start and initial unit are not established."
              if r==RACK else "This entry does not establish the first OSS order, an intervening posting or an immediate transfer."),
             ("army-data","tech"),refs,start=day))
    code=MATCH[r][2]
    result_rows.append(result(None,None,label+" (Army civilian category)","student" if r==RAAB else "unknown","medium",A,
             "Category recorded at Army intake; other dates unknown",OPEN,
             f"The matched Army card records civilian category {code}: {label}.",
             ("The reserve card supplies a coded category, not a named company or dates. Dartmouth enrollment is separately attested."
              if r==RABASSA else "The code does not establish an employer, precise job or school."),
             ("army-data",f"code-{image}")))
    return result_rows


def documents(prior):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,6,BOX),locator="Printed p. 382, rows 6–23; compare the separate Box 630 filing at row 24"),
          dict(army,key=P+"army-data",locator="Box 629 protected-field comparisons; exact fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 44–46, entry and reserve layouts")]
    for image in (171,173,174,304):
        docs.append(dict(codes,key=P+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    prior_map={"army-sf-rackett-b784":"rackett","loc-copyright-rabassa-b784":"rabassa-loc"}
    docs.extend(dict(d,key=P+prior_map[d["key"]]) for d in prior["sources"] if d["key"] in prior_map)
    specs=[
        ("degree",TRUSTEES,"Trustee Meeting",None,"Dartmouth Alumni Magazine","1945-05",
         "April 13 executive committee report; special wartime awards for members of the class of 1944",B),
        ("racusin-obit",RACUSIN_OBIT,"Benjamin Racusin obituary",None,"Legacy Remembers","2013-08-11",
         "Biographical paragraphs: Alfred University, teaching, first Army assignment, officer training and OSS recruitment",C),
        ("racusin-local",RACUSIN_LOCAL,"Johnsonburg's Jewish Connection",None,"Johnsonburg Community Trust",None,
         "Max Racusin and Alex Kay section; brief account of Benjamin's teaching, education and wartime role",C),
        ("oswego-yearbook",RACUSIN_YEAR,"Oswego High School 1942 Yearbook: gallery",None,"Oswego Public Library (Fulton History mirror)","1942",
         "Gallery listing consulted; faculty images not inspectable, no attribution from the gallery",B),
        ("ny-medals",NY_MEDALS,"2006.0160 – DMNA Medal Card Collection, R",None,"New York State Military Museum",None,
         "Name index entry for John Raczkiewicz; not an independent identification of this filing",A),
        ("lowry-history",LOWRY_HISTORY,"Air Force Bases, Volume I: Within the United States",
         "Robert Mueller","United States Air Force Historical Research Center","1989",
         "PDF image 349, Lowry entry, previous names; corroborates installation name and not the personal posting",A),
    ]
    docs.extend(source(P+k,*args) for k,*args in specs)
    return docs


def amend(bundle,prior,ids):
    records=[a for a in prior["affiliations"] if a["key"].startswith("gregory-rabassa-")]
    if len(records)!=2 or any(a["person_id"]!=ids[RABASSA] for a in records):
        raise ValueError("Recheck the original Rabassa affiliation keys.")
    orgs={a["organization_key"] for a in records}
    bundle["organizations"].extend(o for o in prior["organizations"] if o["key"] in orgs)
    for a in records:
        army=a["relationship_type"]=="military_assignment"
        bundle["affiliations"].append(dict(a,
            role_title="Army servicemember (reserve intake documented)" if army else "student",
            occupation=None if army else a.get("occupation"),
            start_date="1942" if army else a.get("start_date"),end_date=None,
            date_precision=("Year of Army entry; reserve card records 5 August; activation unknown" if army
                            else "Before Army service; date of last attendance unknown"),
            pre_oss_temporal_basis="probable_immediate" if army else EARLY,
            research_notes=RABASSA_NOTE if army else STUDENT_NOTE))
    keys={"immediate-army-gregory-l-rabassa-b784","student-dartmouth-gregory-l-rabassa-b784","identity-john-m-radaszewski-b784"}
    claims=[c for c in prior["claims"] if c["key"] in keys]
    if len(claims)!=3:
        raise ValueError("Recheck the three stable claim keys.")
    refs={s["source_key"] for c in claims for s in c["sources"]}
    bundle["sources"].extend(d for d in prior["sources"] if d["key"] in refs)
    for c in claims:
        citations=list(c["sources"])
        if c["key"].startswith("identity-john"):
            if c["person_id"]!=ids[RADAJ]:
                raise ValueError("Recheck the existing cross-box identity claim.")
            bundle["claims"].append(dict(c,claim_text="The two indexed filings are linked, but the Army surname differs in spelling.",
                evidence_excerpt=None,evidence_paraphrase=RADA_NOTE,identity_match_assessment=RADA_NOTE,match_notes=RADA_NOTE,
                temporal_assessment="The Army date and occupation are not attributed from the spelling-conflicted card.",
                sources=[*citations,dict(source_key=P+"army-data",support_type="context_only")]))
            continue
        army=c["key"].startswith("immediate")
        refs=("army-data","tech") if army else ("degree",)
        statement=("The U.S. Army is Gregory L. Rabassa's best-supported pathway to the OSS; his 1942 Army card records entry to the Enlisted Reserve Corps."
                   if army else "Gregory L. Rabassa studied at Dartmouth before Army service. Dartmouth's trustees awarded his BA in April 1945 under wartime academic adjustments.")
        note=RABASSA_NOTE if army else STUDENT_NOTE
        bundle["claims"].append(dict(c,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=note,
            temporal_assessment=note,sources=[*citations,*(dict(source_key=P+k) for k in refs)]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    prior=json.loads(OLD.read_text(encoding="utf-8"))
    orgs=[existing_org(db,P+"army",ARMY_ID),existing_org(db,P+"air","27378252-f855-504f-b916-d3fb6fb40fd0"),
          dict(key=P+"alfred",canonical_name="Alfred University",historical_name="Alfred University",
               organization_type="university",sector="academia_and_research",city="Alfred",state_or_region="New York",country="United States"),
          dict(key=P+"lowry",canonical_name="Lowry Field",historical_name="Lowry Field",aliases=["Lowry Air Force Base"],
               organization_type="military installation",sector="military",city="Denver",state_or_region="Colorado",country="United States",
               normalization_notes="Wartime name retained canonically; the obituary uses the installation's later Air Force base name.")]
    cases={r:(name,BOX,OCC if r==RABASSA else ARCHIVE,n,id_status,status,
              ["Benjamin Max Racusin"] if r==RACUSIN else None,note,"Box 629: "+follow,refs,roles(r))
           for r,(name,_,n,id_status,status,refs,note,follow) in CASES.items()}
    bundle=assemble(db,started,completed,documents(prior),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    ids={}
    for item in bundle["research_attempts"]:
        r=int(item["key"].rsplit("-",1)[1])
        ids[r]=item["person_id"]
        name,_,_,_,_,refs,note,_=CASES[r]
        focus="; ".join(refs) if refs else "exact and variant names; index, OSS and pre-OSS occupation leads"
        item.update(query_text=f'Box 629 documentary review: "{name}"; {focus}',
                    query_variant_type="box629_documentary_review",research_notes=note,rejection_reasons=note,
                    candidate_sources_rejected=int(r in {9,10,11,14,17,21,RADAJ}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
        if u["person_id"]==ids[RADAJ]:
            u["manual_review_required"]=True
    note=CASES[RACUSIN][-2]
    bundle["claims"].append(dict(key=P+"racusin-identity",person_id=ids[RACUSIN],claim_type="identity",
        claim_text="The distinctive name and documented wartime OSS service support the identification of Benjamin Max Racusin.",
        evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,claim_confidence="high",
        source_quality=C,publication_status="published",
        temporal_assessment="The biographical sequence does not establish exact civilian appointment or OSS transfer dates.",
        sources=[dict(source_key=P+k) for k in ("index","racusin-obit","racusin-local")]))
    amend(bundle,prior,ids)
    for doc in bundle["sources"]:
        if doc["key"].startswith(P):
            doc["access_date"]=DATE
    return bundle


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
