"""Document Neumann's Allied postings, Missal's COI assignment, and Box 529 follow-ups."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE,index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, OCCUPATION, TEMPORAL, Case, existing_org

DATE = "2026-12-01"  # Local research date.
BOX = 529
OUT = ROOT / f"research/evidence-box529-recheck_batch-1278_{DATE}.json"
NEGATIVE = "no_reliable_result_after_protocol"
COI_ID = "7717ee63-f94b-59b6-a06e-5b0f44350338"
VHU = "https://www.vhu.cz/pred-ctyriceti-lety-zemrel-general-neumann-ucastnik-tri-odboju/"
SRDCE = "https://mocr.mo.gov.cz/assets/multimedia-a-knihovna/publikace/utvary-zarizeni/09-srdce-armady---2---rozrirene---ce.pdf"
CIA = "https://www.cia.gov/static/38233029d79c8b5f44b7ca3f85b5b39d/Fighting-Doctors-of-OSS.pdf#page=15"

CASES = {
 (323,43): Case("Walter P Mischuk",(0,0,0),"unresolved",ARCHIVE,
     "The exact eligible Army reference and literal-name band yield no match. Walter Daniel Mischuk of Manitoba has a different middle name and was a child during WWII. Variant Mischuck and Mishuk evidence remains unlinked.",
     "Confirm the signed name, middle name, Army or other branch, and first posting. If Army, compare the HQ enlisted roll 9 surname range.",("walter-daniel","hq")),
 (323,44): Case("Harvey N Misenheimer",(0,0,0),"unresolved",ARCHIVE,
     "The rendered N is clear. A 1953 Salisbury directory gives Harvey G. Misenheimer, not N, and other leads lack an independent OSS identity bridge or an earlier occupation.",
     "Check the signed middle name, residence at recruitment and prior assignments in the jacket before assigning a similarly named worker.",("salisbury",)),
 (323,46): Case("Harold Mishkin",(0,0,0),"unresolved",ARCHIVE,
     "The no-initial row remains distinct from the adjacent Bernard Mishkin record. A later University of Southern California film catalog records Lee Mishkin and gives no wartime bridge for Harold.",
     "Request a full name, signed role, civilian work and first assignment. Do not borrow Bernard's anthropology career or a later film credit.",("usc",)),
 (324,4): Case("Andrew S Mitchell II",(0,11,23),"unresolved",ARCHIVE,
     "The render confirms II, not Jr., and middle initial S. No literal Army return agrees on S; eleven omit a middle initial. Wider same-name and surname-order searches have no distinct suffix-and-identity bridge.",
     "Get the signed suffix and full middle name, branch or civilian grade, and dated earlier work; do not remove the suffix to accept a war-directory namesake."),
 (324,5): Case("Barbara B Mitchell",(0,0,2),"unresolved",ARCHIVE,
     "The index shows Caf-5. Neither Army name-band candidate has matching B. A postwar census index lead was not a stable wartime source and does not attach an earlier employer or prove continuity.",
     "Request the signed full or alternate name, wartime program, job title and predecessor employer from the civil-service application."),
}

EXACT = {
 # page/row: name, earlier attempt, date code/date, occupation code/image, layout, label, kind
 (323,40): ("Miguel A Miro",1,"160343","1943-03-16","232",172,"enlistment","Barber, beautician, or manicurist","unknown"),
 (323,42): ("Edward F Mischler",1,"070942","1942-09-07","992",304,"enlisted_reserve_corps","Student","student"),
 (324,3): ("Joseph W Missenda",1,"010443","1943-04-01","992",304,"enlistment","Student","student"),
 (324,8): ("Denis M Mitchell",5,"100843","1943-08-10","992",304,"enlistment","Student","student"),
 (324,11): ("Earl L Mitchell Jr.",5,"090343","1943-03-09","992",304,"enlistment","Student","student"),
 (324,17): ("Mack C Mitchell",5,"260543","1943-05-26","175",171,"enlisted_reserve_corps","Salesperson","unknown"),
}


def validate_baseline(db, archive):
    flagged={(r["source_page"],r["source_row_number"]) for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
             if r["box_number"]==BOX}
    if flagged!=CASES.keys():
        raise ValueError("Recheck the Box 529 one-log selection.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,323,324,True,True)["rows"]
            if (r["page"],r["row"]) in CASES.keys()|EXACT.keys()}
    if fields.keys()!=EXACT.keys()|{(323,43)}:
        raise ValueError("Recheck the eligible Box 529 references.")
    for k,f in fields.items():
        if f["shared_identifier"] or f["comparison_basis"]!="exact_eight_digit":
            raise ValueError(f"Unexpected comparison basis for {k}.")
        actual=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],
                 h["private_card_context"]["layout"]) for h in f["matches"]]
        expected=[("name_agrees",EXACT[k][2],EXACT[k][4],EXACT[k][6])] if k in EXACT else []
        if actual!=expected:
            raise ValueError(f"Recheck the exact-field match for {k}.")
    rows=[((p,r),s,f,m) for p,r,s,f,m in db.execute("""
        SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial
        FROM source_records WHERE box_number=?""",(BOX,)) if (p,r) in CASES]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as data:
        counts,n,sha=count_candidate_prefixes(rows,data)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army bulk input.")
    for k,c in CASES.items():
        got=counts[k]
        if (got["middle_agrees"]+got["middle_not_required"],got["middle_absent"],got["middle_differs"])!=c.counts:
            raise ValueError(f"Recheck the literal name band for {k}.")


def military_org(p,key,name,historical,location,notes=None,aliases=()):
    city,country=location
    return dict(key=p+key,canonical_name=name,historical_name=historical,organization_type="Czechoslovak military command",
                sector="military",city=city,country=country,normalization_notes=notes,aliases=list(aliases))


def page_bundle(db,page,started,completed):
    p=f"b1278-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,40 if page==323 else 2,BOX),locator=f"Printed p. {page}, selected Box 529 name and rank cells visually checked"),
        dict(army,key=p+"army",locator="Pinned file: eligible nonshared exact fields and Box 529 names; protected values withheld"),
        dict(tech,key=p+"tech",locator="Images 44–46: layout-dependent dates and civilian field, regular and Enlisted Reserve cards"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "OSS established June 13, 1942, succeeding COI; date does not prove individual transfer",A),
    ]
    for n in sorted({v[5] for k,v in EXACT.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{n}",stable_url=codes["stable_url"]+f"#page={n}",
                         locator=f"Image {n}; applicable civilian classification checked visually"))
    cases={r:(c.name,BOX,NEGATIVE,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,n,_,day,_,image,layout,label,kind) in EXACT.items():
        if pg!=page:
            continue
        service="Army reserve" if layout=="enlisted_reserve_corps" else "Army"
        note=f"An exact nonshared name-and-reference match identifies the {day} {service} entry. Its civilian field records the category {label.lower()}; it names no employer or school."
        todo=("Request signed school name, dates of attendance and first OSS appointment; the code does not identify a school."
              if kind=="student" else "Request the signed earlier employer, exact occupation and first OSS appointment; do not turn the category into a named job.")
        claim=result(None,None,f"{label} (Army civilian category)",kind,"medium",A,
                     f"Category recorded on {day}","temporal_relation_uncertain",
                     f"{name}'s matched {service} entry records the civilian category {label.lower()} on {day}.",
                     "Timing is the card date only. The specific employer or school, and its relation to first OSS service, remain unverified.",
                     ("army",f"code-{image}"),("tech","timeline"))
        cases[r]=(name,BOX,ARCHIVE,n,"high_confidence",OCCUPATION,None,note,f"Box {BOX}: {todo}",
                  ("army","tech",f"code-{image}"),[claim])

    if page==323:
        docs.extend([
            source(p+"vhu",VHU,"Před čtyřiceti lety zemřel generál Neumann, účastník tří odbojů",None,
                   "Military History Institute Prague","2014-07-16",
                   "Wartime cover name Bohuš Miroslav, Paris and Agde appointments, and British brigade chronology",B),
            source(p+"srdce",SRDCE+"#page=45","Srdce armády: Generální štáb 1919–2009","Eduard Stehlík",
                   "Czech Ministry of Defence","2009",
                   "PDF image 45, General Bedřich Neumann biographical panel: 5th Division, Paris, Agde, Britain",B),
            source(p+"ministry","https://www.mo.gov.cz/en/armed-forces/history/gallery/1940--72086/",
                   "Brigadier General Bedrich Neumann (1940)",None,"Ministry of Defence & Armed Forces of the Czech Republic",None,
                   "Chronology; interwar Army commands and exile Military Administration in France",B),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives and Records Administration",None,"Box 100, Army enlisted roll 9 surname range; not a discovered individual card",A),
            source(p+"walter-daniel","https://www.sneathstrilchuk.com/obituary/Walter-Mischuk",
                   "Walter Daniel Mischuk obituary",None,"Sneath-Strilchuk Funeral Services","2022",
                   "Different middle name and 1935 birth year, ruling out this namesake as an adult in WWII",C),
            source(p+"salisbury","https://ldsgenealogy.com/NC/books/Nelsons-Baldwins-Salisbury-North-Carolina-City-Directory-1953-part-31.htm",
                   "Nelson's Baldwin's Salisbury, North Carolina City Directory, 1953",None,"Nelson's Baldwin (digitized transcription)", "1953",
                   "Namesake listing for Harvey G.; not evidence for N",C),
            source(p+"usc","https://hmharchive.com/non-student-films-i-z/","Non-Student Films I–Z",None,
                   "USC HMH Foundation Moving Image Archive",None,"Separate Lee Mishkin later film credit; no identity link to Harold",B),
        ])
        orgs=[
            military_org(p,"fifth","5th Division, Czechoslovak Army","5. divize",("České Budějovice","Czechoslovakia")),
            military_org(p,"paris","Czechoslovak Military Administration in France","Československá vojenská správa",("Paris","France")),
            military_org(p,"agde","1st Czechoslovak Division in France","1. československá divize",("Agde","France"),
                         "Distinct division within the Czechoslovak forces in France."),
            military_org(p,"brigade","1st Czechoslovak Mixed Brigade","1. československá smíšená brigáda",(None,"United Kingdom"),
                         "The institutional account records its July 1941 designation as the 1st Czechoslovak Independent Brigade.",
                         ("1st Czechoslovak Independent Brigade","1. československá samostatná brigáda")),
        ]
        roles=[
            result("fifth","5. divize","Division commander","military_assignment","high",B,"1935–1939",
                   "documented_prewar","Bedřich Neumann commanded the Czechoslovak Army's 5th Division in České Budějovice, 1935–1939.",
                   "An interwar appointment, not an immediate OSS predecessor.",("srdce",),("vhu","ministry"),
                   start="1935",end="1939",location=("České Budějovice",None,"Czechoslovakia")),
            result("paris","Československá vojenská správa","Chief of staff","military_assignment","high",B,
                   "1940; exact appointment and end dates not established here","documented_prewar",
                   "In 1940 Neumann served as chief of staff of the Czechoslovak Military Administration in Paris.",
                   "Dates to the France exile administration before his June 1940 division command.",("vhu","ministry","srdce"),
                   start="1940",end="1940",location=("Paris",None,"France")),
            result("agde","1. československá divize","Division commander","military_assignment","high",B,
                   "June 1940; sources say June 13 and 14","documented_prewar",
                   "Neumann took command of the 1st Czechoslovak Division in France in June 1940.",
                   "Stehlík's official biography gives June 13; the Military History Institute account gives June 14. Exact day omitted; both establish the June appointment.",
                   ("vhu","srdce"),start="1940-06",location=("Agde",None,"France")),
            result("brigade","1. čs. smíšená / samostatná brigáda","Brigade commander","military_assignment","high",B,
                   "1940–1942; brigade designation changed in July 1941","documented_prewar",
                   "Neumann commanded the Czechoslovak brigade in Britain from 1940 to 1942, including under its Independent Brigade designation from July 1941.",
                   "The command began before OSS, but the exact temporal relationship of his departure and the indexed OSS association is unknown.",
                   ("vhu","srdce"),start="1940",end="1942",location=(None,None,"United Kingdom")),
        ]
        notes=("The index's distinctive cover name and general-officer grade agree with the Ministry and Military History "
               "Institute biographies of Bedřich Neumann, alias Bohuš Miroslav. Their French and British appointments support his "
               "Allied career; neither source says he transited directly from a particular command into OSS.")
        cases[41]=("Bohus Miroslav",BOX,OCCUPATION,1,"high_confidence",TEMPORAL,None,notes,
                   "Box 529: request the jacket and Allied liaison chronology to determine whether the listing reflects contact, assignment, or transfer, and when.",
                   ("vhu","srdce","ministry"),roles)
    else:
        docs.extend([
            source(p+"missal",CIA,"The Fighting Doctors of the Office of Strategic Services",
                   "Lester E. Bush; edited by Randy P. Burkett","Central Intelligence Agency, Studies in Intelligence",
                   "2018-09","Printed p. 33, Beginnings in OSS: May 1942 COI support, June reorganization, March 1943 chief surgeon appointment",B),
        ])
        orgs=[existing_org(db,p+"coi",COI_ID)]
        coi=result("coi","Coordinator of Information (COI)","Physician supporting COI","government_assignment","high",B,
                   "May 1942 arrival, before the June succession; exact assignment date unknown","strongly_date_bounded",
                   "Sylvester C. Missal arrived in May 1942 as an otolaryngologist among the physicians supporting COI, the immediate institutional predecessor of OSS.",
                   "The CIA history places him in the predecessor program a month before OSS succeeded COI. No intervening appointment is reported. This is a government assignment, not his last civilian employer or a claim that he was already chief surgeon in 1942.",
                   ("missal","timeline"),start="1942-05",immediate=True)
        cases[2]=("Sylvester C Missal",BOX,OCCUPATION,1,"high_confidence",ARCHIVE,None,
                  "The CIA institutional history ties the exact-name May 1942 physician to the later OSS chief surgeon and supports COI service before the reorganization, but does not name his previous civilian employer or military post.",
                  "Box 529: request the May 1942 appointment and earlier hospital, practice or military assignments; specify historical employment documents, not clinical files.",
                  ("missal","timeline"),[coi])
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,
                 reviewer="Before OSS: Allied officer and Box 529 documentary review")
    if page==323:
        who=next(a["person_id"] for a in out["research_attempts"] if a["key"].endswith("-41"))
        next(u for u in out["person_updates"] if u["person_id"]==who).update(
            commissioned_officer=True,allied_or_foreign_personnel=True,personnel_category="foreign_or_allied_military_personnel")
    for s in out["sources"]:
        s["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if (page,r) in CASES:
            c=CASES[page,r]
            a.update(query_text=f"{c.name}: visual index, literal Army name band, eligible private references and targeted variant, wartime and employment searches.",
                     query_variant_type="single_log_disposition_manual_revisit",
                     research_notes=f"Literal Army name band: {sum(c.counts)} records, not identified people.",
                     rejection_reasons=c.assessment)
        elif (page,r) in EXACT:
            a["query_variant_type"]="exact_army_category_documentary_revisit"
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    a,b=(page_bundle(db,n,started,completed) for n in (323,324))
    a["bundle_version"]="b1278-box529-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        a[key].extend(b[key])
    return a


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
