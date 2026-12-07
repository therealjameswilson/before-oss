"""Preserve both Lillian filings and separate civilian staff work from intake codes."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE = 784, 472, "230/86/42/02", "2026-12-07"
P = "b1520-box784-"
OUT = ROOT / f"research/evidence-box784-closeout_batch-1520_{DATE}.json"
OLD = ("evidence-page472-harry-trainosky-to-william-treat-review_batch-963_2026-10-29.json",
       "evidence-page472-oliver-trechter-to-walter-treumann-review_batch-964_2026-10-29.json")
AMB, PROB, F, V = "ambiguous", "probable", "confirmed", "verified_employer_found"

# Index spelling, predecessor identity and status, resulting identity and status,
# documented assessment, archival follow-up.
TRAUGOTT = ("The 1941 AFSC report names Lillian Traugott among the Foreign Service Section's Relief Services "
            "administrative staff. The Library of Congress finding aid separately links the same distinctive spelling "
            "to AFSC correspondence, and an OSS office history names her in wartime service. Neither record "
            "proves a direct transfer, an exact staff term, or a link to the Lillian Trangott filing.")
TRAVIS = ("The protected index field selects an Army card that adds a suffix and truncates the given name. "
          "Three literal-name candidates do not resolve the difference. Treat the March 1942 card and its sales "
          "occupation as a qualified lead, not a confirmed full name, employer or work date.")
TREANOR = ("The wartime Board roster corroborates Owen E Treanor and identifies him as a lieutenant. "
           "The padded Army comparison missed, and two literal-name accessions in 1941 and 1942 are unlinked. "
           "Neither a later patent nor the roster establishes his first posting or a civilian employer.")
TREGOR = ("Contemporary reporting documents Nison Tregor making a commissioned portrait bust in 1933. "
          "The foundation describes artistic commissions before wartime Army service and identifies the Tregor and "
          "Treger spellings. Commission subjects do not establish a payroll employer, and the evidence does not date "
          "his last commission or show that sculpture was the immediate predecessor to OSS.")
TREMONTE = ("An official wartime record independently corroborates Liberty J Tremonte's service identity. "
            "The concordant Army intake card in March 1943 records a residual semiskilled metal-products "
            "fabrication category; it names no shop or employer and supplies no dates of civilian work.")

NO_FIELD = "No independently dated earlier role is tied to the printed name; rank and service field are blank."
SIGN = "Check the signed full name and earlier work statement in the filed personnel papers."

def pending(name, note=NO_FIELD, follow=SIGN, *, old=U, status=ARCHIVE, identity=U):
    return name,old,ARCHIVE,identity,status,note,follow

def occupation(name, note, follow, *, identity=H, status=OCC):
    return name,H if identity==PROB else identity,OCC,identity,status,note,follow

ROWS = {
    8:occupation("Anthony Tramuta","The protected field and name agree. January 1941 Army intake records general office clerks, not a named office.","Find the named office and first Army or OSS appointment."),
    9:pending("Jack Tranes","The padded comparison missed. A single March 1941 Army literal is not independently linked.","Verify the signed spelling and field type; compare the first posting.",status=ID),
    10:pending("Lillian Trangott","The printed surname is Trangott. The adjacent Traugott filing has distinctive exact-spelling evidence; none states that Trangott is the same person.","Compare both signed folders or obtain an explicit archival cross-reference; keep both rows.",old=AMB,identity=AMB,status=ID),
    11:pending("F W Trapwell","Initials and the unnumbered filing do not identify the person or an earlier employer.","Recover the full signature and a second independent identifier."),
    12:occupation("George M Trate","A concordant October 1942 Reserve card records insurance clerks outside specified groups. This is not proof of active duty or an insurer.","Find the named insurance employer and verify any suffix and activation date."),
    13:occupation("Alvin W Traub","A concordant September 1942 Reserve card records student status. It names no school or date of enrollment or activation.","Find the school and record of graduation or withdrawal, then check active duty."),
    14:pending("Lillian Traugott",TRAUGOTT,"Check AFSC personnel papers and the first OSS appointment for a possible intervening affiliation.",old=AMB,identity=H,status=V),
    15:occupation("Ralph C Traunecker","A concordant April 1943 intake records a machinery-operation category. A relative's employer cannot identify his workplace.","Find the actual role, employer and employment dates from signed papers."),
    16:pending("Marcella M Traut"),
    17:pending("Vincent D Travaglini","A later Commerce official is a possible namesake; no wartime link or dated earlier appointment was established.","Check the signed file and then seek an earlier personnel directory."),
    18:pending("Helen E Travers"),
    19:pending("Thomas J Travers","Four literal candidates lack an independent link; a 1946 card is too late to prove pre-OSS work.","Require two independently documented identifiers beyond the name before assigning work.",status=ID),
    20:occupation("George Travis",TRAVIS,"Compare the signed name and suffix, original field assignment, and a second independent service identifier.",identity=PROB,status=ID),
    21:pending("James Travis","Ten literal hits provide no independently matched identifiers. The common name is insufficient to choose among them.","Require full signed name plus two identifiers and a dated earlier work statement.",status=ID),
    22:pending("Leo M Traynor"),
    23:pending("Emerson Treacy","A same-name actor and wartime writer is a plausible lead, but no signed wartime identifier bridges that career to the index filing.","Check a signed OSS or Office of War Information cross-reference before assigning entertainment work.",status=ID),
    24:pending("Owen E Treanor",TREANOR,"Inspect the Board testimony through the repository if available and seek a dated first posting and earlier work statement.",old=H,identity=H),
    25:pending("William W Treat","An October 1942 Army Reserve literal records student status but lacks a matching protected field. Do not use later judicial or banking work as a match.","Check a dated source with full name plus independent identity evidence and earlier work.",status=ID),
    26:occupation("Oliver E Trechter","A concordant November 1942 Reserve card records student status. It establishes neither enrollment at a named institution nor active duty.","Check school, signed suffix and activation date."),
    27:pending("Barton G Treece"),
    28:pending("Charles J Trees","No adequately identified earlier workplace. Shared surname does not link the neighboring Jack Trees filing."),
    29:occupation("Jack R Trees","A concordant March 1943 Army card records student status. It provides no institution or employment.","Find the dated school record and first posting."),
    30:pending("John R Tregenza","One literal January 1941 Army candidate lacks a direct link, as does a modern banking namesake.","Check signed name, military entry and dated earlier work.",status=ID),
    31:occupation("Benny J Treglia","A concordant September 1942 Army card records a machinery-operation category, not an employer.","Locate the actual workplace and first assignment."),
    32:occupation("Nison A Tregor",TREGOR,"Check for dated commission contracts, an original hiring record, or a separate first wartime assignment."),
    33:occupation("Guillaume M Treguier","A concordant July 1942 Army card records cooks outside private households. It names no restaurant, hotel or other institution.","Find the signed occupation, employer, or work arrangement; preserve the indexed spelling."),
    34:pending("Richard W Treiber"),
    35:pending("John Treisner","The printed spelling is Treisner. Similar names are leads only without a second identifying document."),
    36:occupation("Raymond A Tremblay","A concordant June 1943 Army card records skilled boot or shoe manufacturing work. It names no factory.","Find an employer or dated shop record rather than inferring a company from this trade."),
    37:occupation("Liberty J Tremonte",TREMONTE,"Check the signed civilian employment line and first Army posting.",identity=F),
}

PIN = {(PAGE,r):("name_conflict" if r==20 else "name_agrees",date,code,kind) for r,date,code,kind in (
    (8,"1941-01-27","105",ENTRY),(12,"1942-10-14","108",RES),(13,"1942-09-28","992",RES),
    (15,"1943-04-16","773",ENTRY),(20,"1942-03-20","175",ENTRY),(26,"1942-11-05","992",RES),
    (29,"1943-03-02","992",ENTRY),(31,"1942-09-08","773",ENTRY),(33,"1942-07-25","226",ENTRY),
    (36,"1943-06-24","461",ENTRY),(37,"1943-03-08","693",ENTRY),
)}
HITS = {(PAGE,r):1 for r in (8,9,13,15,25,29,30,31,33,36,37)} | {(PAGE,19):4,(PAGE,20):3,(PAGE,21):10,(PAGE,24):2}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=472",
             archival_identifier="RG 226, Entry A1-224, Box 784",locator="Printed p. 472, rows 8–37; distinct Trangott and Traugott entries."),
        dict(army,key=P+"army",locator="Scoped exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46, layout and reserve accession data."),
        dict(codes,key=P+"codes",locator="Army civilian occupational classification; groups are not employer names."),
    ]
    for key,original,loc,suffix in (
        ("board","hoover-oss-board-index-b963","PDF image 19; index to the Board report, Algiers, entry 555, printed p. 37.","#page=19"),
        ("military","loc-ginny-mission-b964","Contemporary wartime evidence reproduced in the trial compilation; identity corroboration only.",""),
        ("sculptor","mmwf-nison-tregor-b964","Biographical chronology, early sculpture commissions, spelling variants and later Army service.",""),
    ):
        d=prior_item(old,"sources",original)
        docs.append(dict(d,key=P+key,stable_url=d["stable_url"]+suffix,locator=loc))
    for fields in (
        ("afsc","https://afsc.org/sites/default/files/documents/1941%20Annual%20Report.pdf#page=3",
         "Twenty-Fifth Annual Report of the American Friends Service Committee","American Friends Service Committee",
         "American Friends Service Committee","1941","PDF image 3, Relief Services column and Foreign Service Section administrative staff.",A),
        ("loc","https://findingaids.loc.gov/exist_collections/ead3pdf/music/2015/mu015003.pdf#page=50",
         "Sergei Rachmaninoff Archive: A Finding Aid",None,"Library of Congress, Music Division",None,
         "PDF image 50, correspondence, Box 43 Folder 23; Lillian Traugott, American Friends Service Committee.",B),
        ("oss","https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf#page=17",
         "OSS Secret Intelligence: Labor Division wartime history","Office of Strategic Services",
         "CIA Freedom of Information Act Electronic Reading Room",None,"PDF image 17; exact-name wartime OSS service; identity only.",A),
        ("newspaper","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/4bfc0f53-b1b6-43f5-a292-eb51ae2c0fc4/content#page=2",
         "Lubbock Morning Avalanche, August 14, 1933",None,"Lubbock Morning Avalanche; Texas Tech University Libraries",
         "1933-08-14","PDF image 2; contemporary report of Tregor's portrait sculpture.",C),
        ("portrait","https://portrait.gov.au/people/nison-tregor-1904",
         "Nison Tregor",None,"National Portrait Gallery, Australia",None,"Creator record and portrait work attributed to the 1930s.",B),
    ):
        docs.append(source(P+fields[0],*fields[1:]))
    afsc = existing_org(db,P+"afsc-org","9397d4b2-6db2-55d5-ba5d-c8c5f581b928")
    earlier = result("afsc-org","American Friends Service Committee",
                     "Administrative staff, Foreign Service Section (Relief Services)",
                     "employment","high",A,"Listed in 1941 report; start and end unknown.",EARLY,
                     "The 1941 annual report lists Lillian Traugott on the Relief Services administrative staff.",
                     "Documented earlier staff role; the report does not state pay, exact title, departure date, or the relationship immediately before OSS.",
                     ("afsc",),("loc","oss"),field="named")
    refs={10:("afsc","oss"),14:("afsc","loc","oss"),24:("board",),
          32:("sculptor","newspaper","portrait"),37:("military",)}
    variants={20:[],32:["Nison Tregor","Nison Treger"]}
    cases={r:(name,BOX,prior,1,identity,status,variants.get(r),note,f"Box 784: {follow}",
              (("army","tech","codes") if (PAGE,r) in PIN else ("army","tech"))+refs.get(r,()),
              [earlier] if r==14 else [])
           for r,(name,_,prior,identity,status,note,follow) in ROWS.items()}
    batch=assemble(db,started,completed,docs,[afsc],cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 784 staff evidence, intake categories and unresolved names")

    def amend(table,key,**updates):
        batch[table].append(dict(prior_item(old,table,key),**updates))

    def cite(key,statement,timing,support,context=(),**updates):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**updates)

    for (_,r),(_,_,_,kind) in PIN.items():
        name,_,_,identity,_,note,_=ROWS[r]
        slug=name.casefold().replace(" ","-")
        num=963 if r<26 else 964
        precision=("Civilian classification recorded at Reserve accession; work, enrollment and activation dates unknown."
                   if kind==RES else "Civilian classification recorded at Army intake; work or enrollment dates unknown.")
        amend("affiliations",f"{slug}-occupation-b{num}",end_date=None,start_date=None,
              relationship_type="student" if r in {13,26,29} else "unknown",employer_name_status=None,
              identity_confidence=identity,pre_oss_temporal_basis=OPEN,date_precision=precision,research_notes=note)
        cite(f"occupation-{slug}-army-b{num}",note,precision,("army","codes"),("tech",))
        cite(f"identity-{slug}-army-b{num}",note,precision,("index","army"),("tech",),
             **(dict(claim_confidence="medium",publication_status="publish_qualified") if r==20 else {}))

    cite("identity-owen-treanor-board-b963",TREANOR,"The Board roster is wartime evidence, not a pre-OSS posting.",
         ("index","board"),("army","tech"))
    cite("service-liberty-j-tremonte-ginny-b964",
         "The wartime record independently corroborates Liberty J Tremonte's service identity.",
         "Wartime identity context only; documents no earlier civilian employer.",("military",),("index",))
    cite("identity-nison-a-tregor-b964",TREGOR,"The sources establish earlier sculpture, not an immediate OSS transition.",
         ("index","sculptor"),("newspaper","portrait"))
    amend("affiliations","nison-a-tregor-sculptor-b964",relationship_type="professional_affiliation",
          end_date=None,start_date=None,role_title="Portrait sculptor; commissioned work",
          date_precision="Commissioned sculpture documented in 1933; full terms and chronology not established.",
          research_notes=TREGOR)
    cite("prewar-nison-a-tregor-sculptor-b964",TREGOR,"Documented earlier professional work, not proof of a named payroll employer.",
         ("newspaper","portrait","sculptor"))
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,identity,_,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {9,10,11,19,20,21,23,24,25} else priority
        if r in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box784_documentary_review",
                 query_text=f'"{name}": p. {PAGE}/{r}; evidence review and scoped identifier and literal comparisons where eligible.',
                 rejection_reasons=note,candidate_sources_rejected=int(r in {9,10,15,17,19,20,21,23,24,25,30,35}))
        if r==14:
            batch["claims"].append(dict(key=P+"identity-traugott",person_id=u["person_id"],claim_type="identity",
                claim_text=TRAUGOTT,evidence_paraphrase=TRAUGOTT,identity_match_assessment=TRAUGOTT,match_notes=TRAUGOTT,
                temporal_assessment="1941 administrative staff entry and independent wartime name; no direct transition is documented.",
                source_quality=A,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","afsc","oss","loc")]))

    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={(PAGE,r):PrintedRow(v[0],v[1]) for r,v in ROWS.items()},
                  pinned=PIN,literal=HITS,padded_misses=frozenset({(PAGE,9),(PAGE,24)}),
                  spelling_checks={(PAGE,20):("TRAVIS","GEORG","JR")})
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
