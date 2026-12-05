"""Box 615: verify dated Army evidence, Poulsson's early record, and filing boundaries."""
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

DATE, BOX, LOCATION = "2026-12-05", 615, "230/86/38/06"
PREFIX = "b1351-box615-"
OUT = ROOT / f"research/evidence-box615-closeout_batch-1351_{DATE}.json"
U,H,CONF,X = "unresolved","high_confidence","confirmed","conflicting"
CON = "conflicting_sources"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
ENTRY,RESERVE = "enlistment","enlisted_reserve_corps"
PHILIP,WARWICK,ARRIS,JENS,POULTON,POVEROMO,JOTI = 37505,37507,37513,37515,37516,37519,37520
DAVIS_CIV,DAVIS_ARMY,JOHN,LOUIS = 37523,37524,37529,37530
GREEK = {37511,ARRIS,37514}
NEIGHBOR = {37436}
EARLIER = {POULTON,POVEROMO}
ARMY = {
    PHILIP: ("151242","1942-12-15","992","Students",304,RESERVE),
    37511: ("180343","1943-03-18","736","Chauffeurs and bus, taxi, truck or tractor drivers",174,ENTRY),
    37512: ("280643","1943-06-28","992","Students",304,ENTRY),
    ARRIS: ("280643","1943-06-28","736","Chauffeurs and bus, taxi, truck or tractor drivers",174,ENTRY),
    37514: ("090243","1943-02-09","788","Warehousing, storekeeping, handling or loading occupations",175,ENTRY),
    POULTON: ("030441","1941-04-03","736","Chauffeurs and bus, taxi, truck or tractor drivers",174,ENTRY),
    POVEROMO: ("200442","1942-04-20","204","Housemen and yardmen",172,ENTRY),
    37522: ("150543","1943-05-15","141","Telegraph operators",171,ENTRY),
    DAVIS_ARMY: ("060742","1942-07-06","602","Semiskilled production of bakery products, not elsewhere classified",173,RESERVE),
    37527: ("220643","1943-06-22","071","Hotel and restaurant managers",171,ENTRY),
    37534: ("141242","1942-12-14","175","Salespersons",171,ENTRY),
    37535: ("051242","1942-12-05","101","Bookkeepers and cashiers, except bank cashiers",171,ENTRY),
}
PADDED = {37521,37528,37537}
NO_HIT = {37518,37532,37536,*PADDED}

PROBES = {
    37436:'"Stanley Potochnik" "Office of Strategic Services"',
    37504:'"Margaret L Potter" "Office of Strategic Services"',
    PHILIP:'"Philip B. K. Potter" "Office of Strategic Services" earlier occupation; "P. B. K. Potter" "Military Medal" Gazette 1945 1946',
    37506:'"Virginia L Potter" "Office of Strategic Services"',
    WARWICK:'"Warwick Potter" "Office of Strategic Services" prior Navy civilian work; "Warwick Potter" "State Guard" "11th" New York 1941 newspaper',
    37508:'"Louis E Pottier" "Office of Strategic Services" WWII',
    37509:'"Benjamin R Potts" "Office of Strategic Services" wartime',
    37510:'"Addie" "Pougher" "Office of Strategic Services"',
    37511:'"Theodore J Poulakos" OSS Greek prior occupation; "Theodore J. Poulakos" 1940 school before Army',
    37512:'"John A Poulicos" OSS before war Army; "John Poulicos" 1940 1941 1942 WWII',
    ARRIS:'"Arris Poulos" OSS before war job; "Arris Poulos" "truck driver" OR "chauffeur" 1940 OR 1942',
    37514:'"Sam C Poulos" OSS before war Army employer; "Sam C. Poulos" "Army" 1942 1943 "Poulos" warehouse',
    JENS:'"Jens A Poulsson" employment before 1942 occupation; "Jens-Anton Poulsson" "examen artium" Forsvarets 1939 skole',
    POULTON:'"David C Poulton" OSS prior education 1940; "David C Poulton" "Poulton" 1913 1941 industry employer truck driver',
    37517:'"Willie S Pounds" OSS wartime civilian',
    37518:'"Daniel Pounovich" OSS war prewar',
    POVEROMO:'"Vincent V Poveromo" OSS prewar; "Vincent V. Poveromo" 1942 New York job WWII',
    JOTI:'"Joti Povnsobhon" Free Thai occupation student; "Joti" "Povnashon" OR "Povnsobhon" Thai military before OSS',
    37521:'"Edward A Povrasnik" OSS military before war',
    37522:'"Charles W Powell" "Office of Strategic Services" WWII',
    DAVIS_CIV:'"Davis B Powell" OSS earlier occupation journalist 1942',
    DAVIS_ARMY:'"Davis B. Powell" army OSS Tech sergeant; "Davis B Powell" 1921 1942 bakery Army Georgia',
    37525:'"Eleanor A Powell" "Office of Strategic Services"',
    37526:'"Ferdinand Powell" "Office of Strategic Services"; "Ferdinand Powell" wartime London SIS SOE 1940',
    37527:'"Garland W Powell" "Office of Strategic Services" before work; "Garland W Powell" 1921 1943 restaurant before service WWII',
    37528:'"James W Powell" "Office of Strategic Services" war',
    JOHN:'"John Powell" "Office of Strategic Services" WWII occupation',
    LOUIS:'"Louis G Powell" "Office of Strategic Services"',
    37531:'"Orville S Powell" "Office of Strategic Services"',
    37532:'"Robert G Powell" "Office of Strategic Services" WWII',
    37533:'"Robert I Powell" "Office of Strategic Services" lieutenant colonel; "Robert I Powell" before war Army economist OSS 1942',
    37534:'"Roy E Powell" "Office of Strategic Services"; "Roy E Powell" OSS Pritchard 1942 1940',
    37535:'"Sidney Powell" "Office of Strategic Services" WWII; "Sidney Powell" 1905 1942 Army accountant OSS',
    37536:'"Thomas A Powell" "Office of Strategic Services"',
    37537:'"Vernon B Powell" "Office of Strategic Services"',
}

CASES = {
    37436:("Stanley Potochnik",U,ARCHIVE,"The other unnumbered same-name entry is in Box 614. The two printed filings are not linked by a protected field or independent biographical evidence.","Compare both originals before attributing a career.",()),
    37504:("Margaret L Potter",U,ARCHIVE,"The CAF-4 grade and indexed name do not distinguish a period candidate or a prior workplace.","Locate the signed civilian appointment and full name.",()),
    PHILIP:("Philip B. K. Potter",H,TEMPORAL,"The December 1942 reserve card agrees on the full initials, protected field and Jr. suffix. A vendor's transcription of an award recommendation repeats the protected reference and the OSS affiliation. It identifies neither a school nor first OSS reporting date.","Find the original recommendation, reserve activation and school record rather than assuming 1943 training dates from the album description.",("philip-award",)),
    37506:("Virginia L Potter",U,ARCHIVE,"The indexed CAF-5 grade and same-name results do not link a particular prior employer to this civilian appointment.","Verify signed career and appointment records.",()),
    WARWICK:("Warwick Potter",H,ARCHIVE,"The official Special Operations history's 1942 leadership list and the exact rank identify the indexed officer. It names earlier New York State Guard service but does not date the end of that posting or record a civilian firm. The congressional name listing does not establish employment.","Find the preceding commission or a signed career statement. Distinguish Warwick Potter Scott and later same-name obituary leads.",("warwick-hoover",)),
    37508:("Louis E Pottier",U,ARCHIVE,"The indexed lieutenant rank lacks a numbered bridge to a candidate wartime appointment or earlier employer.","Obtain the officer appointment and full name from the original file.",()),
    37509:("Benjamin R Potts",U,ARCHIVE,"Common surname hits do not establish individual service and work sequence for the R initial.","Check full signed name and dated appointment before accepting a namesake.",()),
    37510:("Addie G. B. Pougher",U,ARCHIVE,"No accessible source established the indexed multi-initial name and wartime appointment together.","Recover the full given names and career statement; keep the printed initials unchanged.",()),
    37511:("Theodore J Poulakos",CONF,TEMPORAL,"The exact Army card dates March 1943 entry and the broad driving group. The previously reviewed Greek OSS roster independently corroborates identity; group recruitment alone does not establish a particular earlier posting.","Find the employer or vehicle duties and the individual transfer order.",("greek-roster",)),
    37512:("John A Poulicos",H,TEMPORAL,"The matched June 1943 Army card records the student category, without a school or workplace. No independently linked school roster was identified.","Find enrolment and dated personal assignment records.",()),
    ARRIS:("Arris Poulos",CONF,TEMPORAL,"The exact Army card dates June 1943 entry and the broad driving category. The declassified OSS roster identifies him. A Denver unit index has a matching name but does not date the 87th Infantry assignment relative to OSS.","Find the dated unit orders before adding a pre-OSS regiment; locate a named civilian employer.",("greek-roster","arris-denver")),
    37514:("Sam C Poulos",CONF,TEMPORAL,"The exact Army card records February 1943 entry and a combined warehouse handling group. The separately matched OSS roster establishes identity, not the named employer or expanded Extract fr note.","Find the parent extract, actual warehouse or other workplace, and first OSS assignment.",("greek-roster",)),
    JENS:("Jens A Poulsson",H,ARCHIVE,"The Norwegian museum and national encyclopedia identify Jens-Anton Poulsson and agree on his 1940 Østfold service and later Norwegian Independent Company 1 posting. The education source does not identify the school for examen artium. Neither source establishes the date or type of his individual OSS connection.","Locate the original school records and the indexed U.S. filing or liaison order. Do not use later Norwegian service as pre-OSS employment.",("nia","snl")),
    POULTON:("David C Poulton",H,TEMPORAL,"The exact Army card dates entry to April 1941 before OSS existed; the combined driving category does not name a specific employer or vehicle. Also in B is not expanded.","Find a dated individual transfer, civilian employer and the full cross-reference.",()),
    37517:("Willie S Pounds",U,ARCHIVE,"The CAF-4 filing does not have a corroborated earlier employer or individual appointment. A profession cannot be inferred from the grade.","Read the signed hiring and prior work documents.",()),
    37518:("Daniel Pounovich",U,ARCHIVE,"The exact protected field has no hit in the pinned Army file. Spelling variants are leads, not a separately corroborated person.","Check the original identifier and signed spelling before reusing geographic or surname leads.",("army-data",)),
    POVEROMO:("Vincent V Poveromo",H,TEMPORAL,"The exact card dates Army entry to April 1942 before OSS existed and gives a combined housemen and yardmen category. Later same-name leads name no earlier workplace.","Find a named employer and first OSS transfer independently.",()),
    JOTI:("Joti Povnsobhon",U,ARCHIVE,"The printed spelling reads Povnsobhon; the web transcription Povnashon is not an attested personal alias. The Hoover history does not identify Joti by that name, and a CIA counterpart was not available at the document URL. A Free Thai association remains an unverified lead.","Find the signed personnel record and contemporary Thai spelling before attributing university, military, or government affiliation.",("hoover-thai","cia-thai")),
    37521:("Edward A Povrasnik",U,ARCHIVE,"The seven-digit comparison has no hit. Rare surname alone does not link the indexed first lieutenant to an earlier occupation or assignment.","Recover the complete commission and first dated posting.",("army-data",)),
    37522:("Charles W Powell",H,TEMPORAL,"The matched May 1943 Army card records the telegraph operators category but gives no employer or date of appointment to OSS.","Check the original individual transfer and a named civilian telegraph or railroad employer; do not infer either industry.",()),
    DAVIS_CIV:("Davis B Powell",U,ARCHIVE,"The CAF-9 entry has no matching protected field. The adjacent T/Sgt's official Army match does not show whether both files concern the same person.","Examine both original files for a dated civilian appointment or a direct cross-reference before linking them.",()),
    DAVIS_ARMY:("Davis B Powell",H,TEMPORAL,"The exact field supports the T/Sgt filing only. His July 1942 reserve card records the semiskilled bakery production group, not a specific job title or employer.","Find reserve activation, the named bakery or manufacturer, and any signed link to the CAF-9 filing.",()),
    37525:("Eleanor A Powell",U,ARCHIVE,"There is no direct wartime bridge to the exact indexed name; similarly named public figures are not assigned.","Confirm the full name, appointment and employer in the original records.",()),
    37526:("Ferdinand Powell",U,ARCHIVE,"The unnumbered name and contextual wartime search results do not identify an individual appointment.","Find a full signed name, unit or civilian grade and a dated earlier role.",()),
    37527:("Garland W Powell",H,TEMPORAL,"The exact Army card gives June 1943 entry and a combined hotel and restaurant managers category. A management group does not give a named business; Also Ra remains incomplete.","Check the original cross-reference and a named pre-OSS establishment.",()),
    37528:("James W Powell",U,ARCHIVE,"The seven-digit comparison has no match. Same-name wartime records do not show a shared identifier or a matching assignment.","Locate the full original reference and commission before linking a biography.",("army-data",)),
    JOHN:("John Powell",X,CON,"The protected field yields an Army name conflict. Generic namesakes do not resolve it, and the candidate's dates and occupation were not imported.","Compare the original name, reference, and Army image before any attribution.",("army-data",)),
    LOUIS:("Louis G Powell",H,ARCHIVE,"The exact Army entry dates to August 1946 after OSS closed. The card is useful for identity but neither its entry nor its coded occupation is accepted as a pre-OSS history.","Find an earlier appointment, civilian employment or an independent wartime service record.",("army-data",)),
    37531:("Orville S Powell",U,ARCHIVE,"Extract fr is not a full citation; no source bridges a namesake to the parent document.","Recover the original extract, signed name and date before assigning work.",()),
    37532:("Robert G Powell",U,ARCHIVE,"The exact protected field has no match in the pinned Army file. The next indexed Robert Powell carries a different middle initial.","Obtain a signed service or civilian record rather than merging the next filing.",("army-data",)),
    37533:("Robert I Powell",H,ARCHIVE,"The French national-library service note corroborates his name and lieutenant-colonel rank in wartime France. It does not name a prior employer; Also in B remains unexpanded.","Trace the original signed note and a dated preceding appointment or civilian file.",("robert-bnf",)),
    37534:("Roy E Powell",H,TEMPORAL,"The exact December 1942 Army card gives a broad sales category. The printed Also Prit is not sufficient to establish an alias or workplace.","Recover the full cross-reference and named employer; date the individual transfer.",()),
    37535:("Sidney Powell",H,TEMPORAL,"The exact Army card gives December 1942 entry and the combined bookkeepers and cashiers group. Modern namesakes and unsupported industries do not identify the workplace.","Find the named employer and first dated OSS appointment.",()),
    37536:("Thomas A Powell",U,ARCHIVE,"The official bulk comparison has no match and the available exact-name search does not bridge an individual filing.","Find the original field and signed assignment.",("army-data",)),
    37537:("Vernon B Powell",U,ARCHIVE,"The padded comparison yields no hit. Also Elw remains a printed fragment, not an identity expansion.","Retrieve the underlying note and individual service documents.",("army-data",)),
}


def check_scope(db,archive):
    rows=db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",(BOX,))
    if [r for r, in rows]!=list(CASES) or set(CASES)!=NEIGHBOR|set(range(37504,37538)) or set(CASES)!=set(PROBES):
        raise ValueError("Box 615 index membership changed.")
    hits={r["page"]*100+r["row"]:r for r in compare(db,archive,374,375,True,True)["rows"]
          if r["page"]*100+r["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT|{JOHN,LOUIS}:
        raise ValueError("Box 615 Army comparison membership changed.")
    for r,item in hits.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"])!=(basis,False):
            raise ValueError(f"Changed comparison basis at {r}.")
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                 for m in item["matches"]]
        if r in ARMY:
            raw,_,code,_,_,layout=ARMY[r]
            if matches!=[("name_agrees",raw,code,layout)]:
                raise ValueError(f"Changed Army card at {r}.")
        elif r==JOHN and [v[0] for v in matches]!=["name_conflict"]:
            raise ValueError("Changed identity conflict.")
        elif r==LOUIS and matches!=[("name_agrees","270846","373",ENTRY)]:
            raise ValueError("Recheck the post-OSS card.")
        elif r in NO_HIT and matches:
            raise ValueError(f"New hit in previously unmatched row {r}.")
    n_people,n_fields=db.execute("""
        SELECT count(DISTINCT person_id),count(DISTINCT serial_number_normalized)
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=615 AND source_page=375 AND source_row_number IN (23,24)
    """).fetchone()
    if (n_people,n_fields)!=(2,1):
        raise ValueError("The Davis B. Powell pair needs fresh review.")


def roles(r):
    if r==JENS:
        return [
            result(None,None,"Completed the Norwegian examen artium","student","medium",B,
                   "Before beginning military training in 1939; exact examination date unknown",EARLY,
                   "The Norwegian national encyclopedia reports that Poulsson passed the examen artium before starting officer training in 1939.",
                   "No school or university employment is identified.",("snl",),location=(None,None,"Norway")),
            result("norway","Norwegian Army","Participant in the Østfold campaign","military_assignment","high",B,
                   "Attested in April 1940; exact initial and final posting dates unknown",EARLY,
                   "The museum and national encyclopedia place Poulsson on campaign in Østfold after the April 1940 invasion.",
                   "The accounts do not identify a particular company or a relationship to the later OSS filing.",("nia","snl"),
                   location=(None,"Østfold","Norway")),
        ]
    if r not in ARMY:
        return []
    _,date,code,label,image,layout=ARMY[r]
    basis=EARLY if r in EARLIER else UNCERTAIN
    title="Enlisted Reserve Corps entry" if layout==RESERVE else "U.S. Army enlistment"
    note=("Reserve entry is not activation or an OSS reporting date." if layout==RESERVE else
          "The card records Army entry, not the first unit or personal transfer to OSS.")
    extra=("greek-roster",) if r in GREEK else ("philip-award",) if r==PHILIP else ()
    return [
        result("army","U.S. Army",title,"military_assignment","high" if r in EARLIER else "medium",A,
               "day",basis,f"The linked Army card records {title} on {date}.",note,("army-data","tech"),extra,start=date),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "unknown",basis,f"The matched Army card gives civilian category {code}: {label}.",
               "An occupational classification does not supply a named employer, school, exact job, or employment dates.",
               ("army-data",f"code-{image}"),("tech",)),
    ]


def revise_poulsson(out,older):
    """Add bounded dates, preserve the same affiliation IDs and both readings of training."""
    school="jens-poulsson-officer-school-b770"
    company="jens-poulsson-nic1-b770"
    notes={
        school:"The national encyclopedia dates training to 1939 and describes his status as an officer candidate in April 1940. The museum says the training had just finished. Neither provides a precise graduation or commissioning date.",
        company:"The national encyclopedia dates entry into the company to November 1941. The museum separately documents the rank of second lieutenant; no personal OSS transfer is dated.",
    }
    for a in (x for x in older["affiliations"] if x["key"] in notes):
        key=a["key"]
        out["affiliations"].append(dict(a,start_date="1939" if key==school else "1941-11",
            end_date=None if key==school else a.get("end_date"),
            date_precision="Started in 1939; completion not precisely dated" if key==school else "month",
            research_notes=notes[key]))
    for c in (x for x in older["claims"] if x.get("affiliation_key") in notes):
        key=c["affiliation_key"]
        statement=("Jens-Anton Poulsson began the 2nd Division officer candidate school in Fredrikstad in 1939."
                   if key==school else "Jens-Anton Poulsson joined Norwegian Independent Company 1 in the United Kingdom in November 1941.")
        out["claims"].append(dict(c,claim_text=statement,evidence_paraphrase=statement,temporal_assessment=notes[key],
                                  sources=[*c["sources"],dict(source_key=PREFIX+"375-snl")]))
    org_keys={x["organization_key"] for x in older["affiliations"] if x["key"] in notes}
    out["organizations"].extend(v for v in older["organizations"] if v["key"] in org_keys)
    out["sources"].extend(v for v in older["sources"] if v["key"]=="nia-poulsson-b770")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    older=json.loads((ROOT/"research/evidence-page375-potter-powell-review_batch-770_2026-10-13.json").read_text(encoding="utf-8"))
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer="Before OSS: Box 615 documentary review"
    for page,lo,hi in ((374,36,36),(375,4,37)):
        p=f"{PREFIX}{page}-"
        docs=[dict(index_doc(idx,p,page,lo,BOX),locator=f"Printed p. {page}, rows {lo}–{hi}; protected fields withheld")]
        orgs=[]
        if page==375:
            orgs.append(existing_org(db,p+"army",ARMY_ID))
            name="Royal Norwegian Army"
            oid=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
            orgs.append(existing_org(db,p+"norway",oid[0]) if oid else dict(
                key=p+"norway",canonical_name=name,historical_name="Hæren",organization_type="military branch",sector="military",
                country="Norway",normalization_notes="Broad historical army branch; no unverified regiment inferred."))
            docs.extend([
                dict(army,key=p+"army-data",locator="Box 615 protected-field comparisons; historical numbers withheld"),
                dict(tech,key=p+"tech",locator="Army entry, reserve and civilian-classification fields"),
                *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                       locator=f"Physical codebook image {img}") for img in sorted({v[4] for v in ARMY.values()})],
            ])
            original={d["key"]:d for d in older["sources"]}
            for k,ref in (("nia","nia-poulsson-b770"),("greek-roster","elia-oss-roster-b770"),
                          ("warwick-hoover","hoover-so-history-b770")):
                docs.append(dict(original[ref],key=p+k))
            def doc(k,url,title,author,publisher,date,locator,quality):
                docs.append(source(p+k,url,title,author,publisher,date,locator,quality))
            doc("snl","https://snl.no/Jens-Anton_Poulsson","Jens-Anton Poulsson","Dag Leraand and Aksel Schreiner Brakestad",
                "Store norske leksikon",None,"Early life, examen artium, 1939 officer school, Østfold campaign and November 1941 enrolment",B)
            doc("philip-award","https://bid.candtauctions.co.uk/lot-details/index/catalog/184/lot/60054/Rare-and-Historically-Important-WW2-Special-Forces-Special-Allied-Airborne-Reconnaissance-Force-Operation-Violet-Military-Medal-",
                "Lot 124: Philip B. K. Potter military medal grouping",None,"C&T Auctioneers and Valuers",None,
                "Transcribed award recommendation repeats full initials and protected reference; not a pre-service education record",C)
            doc("arris-denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=559",
                "Members of the 10th Mountain Division",None,"Denver Public Library",None,
                "PDF image 559; exact-name entry in Company G, 87th Infantry, but individual posting dates not supplied",B)
            doc("hoover-thai","https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full#page=26",
                "[Notes on OSS Special Operations]",None,"Hoover Institution Library & Archives",None,
                "Free Thai context only. No verified individual Joti Povnsobhon match",A)
            doc("cia-thai","https://www.cia.gov/readingroom/docs/OSS%20LTC%20ELLERY%20HUNTINGTON%5B16182511%5D.pdf#page=26",
                "OSS LTC Ellery Huntington (candidate pointer)",None,"CIA Reading Room",None,
                "Unavailable in live reader; not used as individual identity or employment evidence",A)
            doc("robert-bnf","https://ccfr.bnf.fr/portailccfr/ark:/16871/004a2220122",
                "Service note signed by Lieutenant Colonel Robert I. Powell",None,
                "Bibliothèque nationale de France, Catalogue collectif de France",None,
                "Folio 783 finding-aid pointer, previously reviewed for wartime identity only",B)
        cases={}
        for row in range(lo,hi+1):
            r=page*100+row
            name,identity,target,assessment,follow,context=CASES[r]
            n=5 if r in (ARRIS,37527) else 4 if r>=37525 else 3
            cases[row]=(name,BOX,CON if r==JOHN else ARCHIVE,n,identity,target,None,assessment,
                        f"Box {BOX}, {LOCATION}: {follow}",context,roles(r))
        b=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_text=PROBES[r],query_variant_type="box615_documentary_review",
                     research_notes=CASES[r][3],rejection_reasons=CASES[r][3])
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    revise_poulsson(out,older)
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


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
