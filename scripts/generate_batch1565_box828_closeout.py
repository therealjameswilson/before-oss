"""Reconcile Box 828 across three pages without merging namesakes or overstating chronology."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.generate_batch1558_box821_closeout import verify_webster_link
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 828, "230/86/43/02", "2026-12-12", "b1565-box828-"
OUT = ROOT / f"research/evidence-box828-closeout_batch-1565_{DATE}.json"
OLD = (
    "evidence-page494-weber-to-weible-review_batch-1004_2026-11-03.json",
    "evidence-page498-werner-to-weston-review_batch-1008_2026-11-03.json",
)
WEBSTER = ("The separately printed Box 821 and Box 828 entries have an already verified matching "
           "protected field and person entity. This filing bears Major and a clipped movement note. "
           "Eight literal Army leads do not establish an officer career or civilian occupation.")
PAUL = ("The dated OSS Greece record identifies a Colonel Paul West in wartime, consistent with "
        "the indexed rank. Ten unlinked Army literals and other Paul West biographies do not "
        "date a preceding unit or prove a civilian employer.")
WESTGARD = ("The protected-field comparison in the prior review linked the wartime Norwegian "
            "operational-groups roster, which gives a grade different from the indexed Captain. "
            "The exact Army intake probe missed. Neither the miss nor a later roster establishes "
            "a promotion date, resolves the grade conflict, or names a pre-OSS workplace.")
GUY = ("The November 1918 Gazette names temporary captain Guy Randolph Westmacott of the "
       "Grenadier Guards. The July 1940 dispatch notice lists Captain G. R. Westmacott, D.S.O., "
       "in the same regiment's reserve context. The 1947 recognition is a separate retrospective "
       "record. These corroborate the officer's identity and earlier affiliations without proving "
       "continuous active service, a civilian job, or the exact attachment to OSS.")
LOGAN = ("A 1944 Yank profile names Lt. Logan E. Weston and the Transylvania Bible School "
         "before his Army career; the veteran biography from his memoir adds the 1939 start and "
         "early 1941 37th Infantry Division placement. The memoir gives January 3 orders, "
         "whereas the unlinked Army literal has a January 25 observation. They do not establish "
         "the same event date. The original OSS filing has neither protected field nor rank, "
         "and neither source independently dates an OSS appointment. The attribution remains probable.")

ROWS = {
    (494,12): row("John D Webster",WEBSTER,
        "Compare both original jackets for the movement note, commission and previous appointment; do not use eight name-only literals as officer evidence.",prior=F),
    (498,26): row("Paul West",PAUL,"Find the dated earlier commission and unit or prior civilian job with independent identifiers.",prior=H),
    (498,27): row("Robert C West","The two printed unnumbered Robert C West rows yield the same fourteen unlinked literal candidates. None assigns a career to this first filing.",
        "Compare signed originals and require at least two corroborators before attaching one Army observation.",identity="ambiguous",status=ID),
    (498,28): row("Robert C West","This second unnumbered filing has the same fourteen literal leads, none assignable to either jacket. No same-name employer is accepted.",
        "Keep both printed entries and person profiles separate pending a signed connection or different identifiers.",identity="ambiguous",status=ID),
    (498,29): row("Thomas M West","The short Major field is not an enlisted exact comparison. Four literal results and rank alone do not identify an employer or officer career.",
        "Match the original officer field with commission orders and a separate dated work document.",status=ID),
    (498,30): row("William West","Twenty literal Army candidates cannot distinguish an unnumbered filing under a common name.",
        "Require a signed full name, two independent identifiers and dated earlier work.",status=ID),
    (498,31): coded("Richard M Westberry","The concordant January 1943 Army observation supplies a checker category without an employer. The 1941–42 Florida roster names other Westberry individuals, not an independently matched posting.",
        "Find the named workplace and signed service record before choosing a Florida or other same-surname lead.",prior=F),
    (498,32): coded("Edwin P Westbrook","The concordant March 1943 Army record codes an acting occupation; no theater, troupe, station, studio or employment dates are stated.",
        "Find a period program or contract with a separate identity corroborator and date the first assignment.",prior=F),
    (498,33): coded("Alwood I Westerdahl","The concordant October 1942 Army intake records a mechanic or repairman category, not a specific shop, firm or pre-OSS station.",
        "Seek the signed work history or a contemporary employer listing; do not use a same-surname family entry.",prior=F),
    (498,34): row("Beatrice H Westerlind","No earlier dated employment or qualifying wartime marker independently established for this initialized unnumbered filing.",
        "Find the signed middle name, recruitment paperwork and dated earlier work."),
    (498,35): row("Raymond J Western","Surname and initialized-directory leads did not connect a dated earlier job to the OSS filing independently.",
        "Find signed full name, a second wartime identifier and an earlier work document."),
    (498,36): row("Tipton M Westfall","The protected Army check missed. Same-surname sources and later veterans material do not prove the identity or earlier job.",
        "Verify the original field and signed full name before attaching an Army career.",status=ID),
    (498,37): row("Wallace D Westfall","Later same-surname and local notices do not establish a pre-OSS chronology for this unnumbered filing.",
        "Verify signed full name and independently date the first earlier work or unit."),
    (498,38): row("Arthur J Westgard",WESTGARD,"Locate signed dated appointment or promotion orders and an independent record of earlier work; retain the grade conflict.",
        prior=F,old="conflicting_sources"),
    (498,39): row("F K Westlake","Two initials and a printed Major grade do not establish a full name, branch or earlier duty.",
        "Recover the signed expanded name and original officer or Allied assignment record.",status=ID),
    (498,40): row("Margaret A Westlake","One literal Army lead and the short printed field do not establish an exact linkage or a previous occupation.",
        "Compare the original branch and signed work statement against independent wartime corroborators.",status=ID),
    (498,41): row("Guy Westmacott",GUY,
        "Seek the actual OSS attachment orders and the original record for any earlier RAF staff billet; do not turn the 1940 reserve designation into an active posting.",
        prior=H,old=OCC,status="completed"),
    (498,42): row("Cecil R Weston","Similar-name military and directory references do not independently identify the undated and unnumbered filing.",
        "Verify the signed middle name, wartime placement and prior work."),
    (498,43): row("Joseph H Weston","A single unlinked literal cannot identify an earlier employer or unit for the unnumbered initialized name.",
        "Require two independent identity markers and a signed service or civilian chronology.",status=ID),
    (498,44): row("Logan E Weston",LOGAN,"Find the original OSS jacket and prior dated assignment order to bridge it to the documented soldier; verify any named civilian employer.",
        prior="probable",status=ID),
    (498,45): row("Oscar C Weston","A similar name or signature alone does not independently establish the wartime identity and earlier work.",
        "Compare original signature and dated first appointment against another source."),
    (498,46): row("T B Weston","The two initials and unnumbered filing do not warrant expanding the given name or attaching a prior career.",
        "Recover signed full name and two corroborators before researching a same-name candidate.",status=ID),
    (499,1): row("Westphal Mau M Weston","The rare printed string and short field do not establish an earlier role. Search variants of the given names without rewriting the index.",
        "Check both original signature and branch or agency field; preserve printed naming until corroborated.",status=ID),
}
FIELDS = {(494,12):("Major","? Move t"),(498,26):("Colonel",""),(498,29):("Major",""),
          (498,38):("Capt.",""),(498,39):("Major",""),(498,41):("Colonel","British A")}
PINS = {(498,r):("name_agrees",d,c,ENTRY) for r,d,c in (
    (31,"1943-01-14","103"),(32,"1943-03-02","002"),(33,"1942-10-22","783"),
)}
LITERALS = {(494,12):8} | {(498,r):n for r,n in (
    (26,10),(27,14),(28,14),(29,4),(30,20),(31,1),(32,1),(33,1),(40,1),(43,1),(44,1),
)}
ATTEMPTS = {(494,12):2}


def verify_fold(db,archive):
    verify_webster_link(db)
    west = db.execute("""
        SELECT person_id, coalesce(serial_number_normalized,'')
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=498 AND source_row_number IN (27,28)
    """).fetchall()
    if len(west)!=2 or len({p for p,_ in west})!=2 or any(field for _,field in west):
        raise ValueError("Robert C West filings must remain separate and unnumbered.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=frozenset({(498,36),(498,38)}),
        literal_observations={(498,44):(("1941-01-25","736",ENTRY),)})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_fold(db,archive)
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 828",
            locator="Printed p. 494 row 12, p. 498 rows 26–46 and p. 499 row 1; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 828 Army archive comparison. Weston name lead remains unlinked."),
        dict(tech,key=P+"tech",locator="Army intake and reserve layouts; dates are observations, not work history."),
        dict(codes,key=P+"codes",locator="Historical occupation labels, not a named workplace."),
        dict(prior_item(old,"sources","oss-greece-west-b1008"),key=P+"greece"),
        dict(prior_item(old,"sources","oss-operational-groups-westgard-b1008"),key=P+"westgard-roster"),
        dict(prior_item(old,"sources","london-gazette-westmacott-b1008"),key=P+"gazette-1947"),
        source(P+"gazette-1918","https://www.thegazette.co.uk/London/issue/30995/supplement/13114/data.pdf#page=1",
            "London Gazette: November 1918 supplement", "War Office","The London Gazette","1918-11-06",
            "Printed p. 13114; temporarily captain Guy Randolph Westmacott, Grenadier Guards.",A),
        source(P+"gazette-1940","https://www.thegazette.co.uk/London/issue/34904/supplement/4581/data.pdf#page=1",
            "London Gazette: July 1940 supplement","War Office","The London Gazette","1940-07",
            "Printed p. 4581; Captain G. R. Westmacott, D.S.O., Reserve of Officers, under Grenadier Guards.",A),
        source(P+"npg","https://www.npg.org.uk/collections/search/portrait/mw89314/Guy-Randolph-Westmacott",
            "Guy Randolph Westmacott",None,"National Portrait Gallery",None,
            "Catalog record identifies sitter by full name and Army career; no portrait republished.",B),
        source(P+"weston-yank","https://www.merrillsmarauderspd.org/LW_yank.htm",
            "Behind Japanese Lines in Northern Burma","Dave Richardson","Yank, The Army Weekly / veterans' site transcription","1944-06-09",
            "Opening biographical paragraphs; Lt. Logan E. Weston, Transylvania Bible School, and 37th Division before Burma.",C),
        source(P+"weston-memoir","https://www.merrillsmarauderspd.org/LW_biog.htm",
            "Colonel Logan Weston: biography based on The Fightin' Preacher","Logan E. Weston (memoir)",
            "Merrill's Marauders veterans' site","2000",
            "Early-life and Army paragraphs; 1939 enrollment, January 1941 orders, and initial 145th Infantry assignment.",C),
        source(P+"fl-roster","https://dma.myflorida.com/wp-content/uploads/2020/09/1941-42-Roster-inducted-WWII.pdf#page=25",
            "Roster of Florida National Guard inductees",None,"Florida Department of Military Affairs",None,
            "PDF image 25; a different given name in the Palmetto roster is not Richard M. Westberry.",A),
    ]
    orgs=[existing_org(db,P+"grenadier","d518e514-0e6a-5a8f-a28a-874d0146aac0")]
    orgs.extend([
        dict(key=P+"bible-school",canonical_name="Transylvania Bible School",historical_name="Transylvania Bible School",
            organization_type="religious school",sector="academia_and_research",city="Freeport",
            state_or_region="Pennsylvania",country="United States",
            normalization_notes="Historical title in Yank; no later successor name inferred."),
        dict(key=P+"army37",canonical_name="37th Infantry Division (U.S. Army)",historical_name="37th Infantry Division",
            organization_type="Army division",sector="military",country="United States",
            normalization_notes="Historical U.S. Army division, not a later namesake or a civilian employer."),
    ])
    career={
        (498,41):[
            result("grenadier","Grenadier Guards","Commissioned Army officer; temporary captain noted","military_assignment","high",A,
                "Named in the November 1918 public record; appointment and release dates not inferred.",EARLY,
                "The November 1918 Gazette identifies Guy Randolph Westmacott as a temporary captain of the Grenadier Guards.",
                "The dispatch notice verifies regiment and grade for the earlier period; it does not establish continuous active duty or an exact later transfer.",
                ("gazette-1918",),("npg",)),
            result("grenadier","Grenadier Guards, Reserve of Officers","Captain in the Reserve of Officers","military_assignment","high",A,
                "Reserve status recorded in July 1940; duty station and continuity unknown.",EARLY,
                "The July 1940 Gazette lists Captain G. R. Westmacott as a Grenadier Guards reserve officer.",
                "The record dates a specific reserve designation, not the last active posting before the OSS listing or the duration of reserve service.",
                ("gazette-1940",),("gazette-1918","npg")),
        ],
        (498,44):[
            result("bible-school","Transylvania Bible School","Student preparing for the ministry","student","medium",C,
                "Enrollment from 1939 to wartime Army entry reported in early 1941.",EARLY,
                "The likely candidate attended Transylvania Bible School before joining the Army, according to a 1944 contemporary profile and his later biography.",
                "Attendance is not paid ministry, graduation or a named civilian employer. Linkage to the unnumbered OSS file is still only probable.",
                ("weston-yank","weston-memoir"),("army",),start="1939",end="1941-01",
                location=("Freeport","Pennsylvania","United States")),
            result("army37","37th Infantry Division","Army service in the 145th Infantry Regiment","military_assignment","medium",C,
                "Early 1941 Army entry reported; the order date and name-only intake observation differ.",EARLY,
                "The likely candidate served in the 37th Infantry Division earlier in the war. The biography based on his memoir names the 145th Infantry Regiment as his initial assignment.",
                "The reported January 3 orders and January 25 literal Army observation are not interchangeable. Neither proves that the candidate joined OSS or that the division was his immediately preceding affiliation.",
                ("weston-yank","weston-memoir"),("army",),start="1941-01",location=(None,None,"United States")),
        ],
    }
    refs={(498,26):("greece",),(498,31):("fl-roster",),(498,38):("westgard-roster",),
          (498,41):("gazette-1918","gazette-1940","gazette-1947","npg"),(498,44):("weston-yank","weston-memoir")}
    scope=set(PINS)|set(LITERALS)|{(498,36),(498,38)}
    batch=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 828 cross-box, military and student evidence",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (494,498,499):
        cases={r:(v[0],BOX,v[2],ATTEMPTS.get((p,r),1),v[3],v[4],
                  ["Guy Randolph Westmacott"] if (p,r)==(498,41) else None,
                  v[5],v[6],(("army","tech","codes") if (p,r) in scope else ())+refs.get((p,r),()),
                  career.get((p,r),[])) for (p,r),v in ROWS.items() if p==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box828_documentary_review",
                query_text=f'"{cases[r][0]}": printed p. {page}, row {r}; official and wartime identity clues, earlier work and service.',
                rejection_reasons=ROWS[(page,r)][5],
                candidate_sources_rejected=int((page,r) in {(494,12),(498,26),(498,27),(498,28),(498,29),
                    (498,30),(498,31),(498,38),(498,40),(498,43),(498,44)}))
        for k in ("affiliations","claims","person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,primary,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,**fields,
              sources=[dict(source_key=P+k) for k in primary]+
                      [dict(source_key=P+k,support_type="context_only") for k in context])

    for r,slug,category in ((31,"richard-m-westberry","checker"),(32,"edwin-p-westbrook","actor"),
                            (33,"alwood-i-westerdahl","mechanic or repairman, not elsewhere classified")):
        note=ROWS[(498,r)][5]
        timing="Army intake dates the code observation, not that job's duration, civilian separation or OSS entry."
        amend("affiliations",f"{slug}-army-occupation-row{r}-b1008",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=note)
        revise(f"occupation-{slug}-row{r}-b1008",f"The Army intake dated {PINS[(498,r)][1]} reports the category {category}.",
               note,timing,("army","codes"),("tech",))
    revise("identity-paul-west-b1008","The 1944 OSS Greece material supports the indexed Colonel Paul West's wartime identity.",
           PAUL,"Wartime identification does not establish the preceding Army posting or earlier civil work.",("index","greece"))
    revise("identity-arthur-westgard-rank-conflict-b1008","The matching protected field does not reconcile the indexed and roster grades.",
           WESTGARD,"No dated original promotion or commission record reconciles the reported grades.",("index","westgard-roster"),("army",))
    amend("affiliations","guy-westmacott-grenadier-guards-b1008",organization_key=P+"grenadier",
          end_date=None,date_precision="Published 1947 recognition, not an active-duty interval or date of termination.",
          research_notes=GUY,publication_status="withheld_low_confidence")
    revise("military-guy-westmacott-grenadiers-b1008",
           "The 1947 Gazette is retained as contextual evidence, not as a separate verified pre-OSS posting.",
           GUY,"Publication in 1947 does not date pre-OSS duty. Cite the separate 1918 and 1940 records for earlier affiliations.",
           ("gazette-1947",),("gazette-1918","gazette-1940"),publication_status="withheld_low_confidence")
    revise("identity-guy-westmacott-b1008","The distinctive full name and regiment in the British records support the indexed Guy Westmacott identity.",
           GUY,"The 1918, 1940 and 1947 documents record different grade or service contexts, not one dated posting.",
           ("index","gazette-1918","gazette-1940"),("gazette-1947","npg"))
    revise("identity-logan-weston-b1008","The unnumbered Logan E. Weston filing is a probable, not confirmed, match to the officer profiled by Yank in 1944.",
           LOGAN,"The contemporary profile corroborates service and earlier study but does not mention a dated OSS placement.",
           ("index","weston-yank"),("weston-memoir","army"))
    return EvidenceBundle.model_validate(batch)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                      ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
