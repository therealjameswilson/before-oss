"""Review Box 838 while separating occupations, theaters, and employers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 838, "230/86/43/03", "2026-12-12", "b1576-box838-"
OUT = ROOT / f"research/evidence-box838-closeout_batch-1576_{DATE}.json"
OLD = (
    "evidence-page504-wiley-to-williams-review_batch-1014_2026-11-04.json",
    "evidence-page505-asa-e-williams-to-june-williams-review_batch-1015_2026-11-04.json",
)
STANLEY = ("Two printed filings have the same initialized name, but only one has the second lieutenant rank. "
           "The other filing's padded comparison did not match. No signed cross-reference or earlier job connects them.")
HARRIET = ("The surname forms Willetis and Willette are both printed. The first has a protected field not "
           "suitable for this Army comparison, and the second has no field. No original cross-reference establishes "
           "a shared identity, and unlinked directory names do not document earlier work for either.")
JACK = ("The protected field is shared with the separately filed William A. Jack at p. 226 row 33, Box 366. "
        "The Army name agrees with that spelling, not with Jack A. William. No occupation, military rank, "
        "or dated employment is assigned here from the shared field.")
WILLENZ = ("A scholarly citation gives the exact distinctive name and points to his Box 838 theater-service "
           "record. Earlier theater and screen sources independently support the Austrian performer's career. "
           "Their dated attributions do not identify a payer or the last civilian engagement, and the June 1944 "
           "file citation is not necessarily the date of initial OSS recruitment.")
GROUPS = {
    (504,33):"p504-stanley-e-willard-b838",
    (504,34):"p504-stanley-e-willard-b838",
    (504,37):"p504-harriet-a-willetis-willette-b838",
    (504,39):"p504-harriet-a-willetis-willette-b838",
}
ROWS = {
    (504,28):row("Hugo L Will","The padded field did not match and one literal Army lead is unlinked. Search results with a different initial do not establish earlier work.",
                 "Verify the original protected field, signed name and independent prior-work record."),
    (504,29):row("Martha G Will","The initialized name did not yield an independently matched wartime document and dated earlier job.",
                 "Recover and corroborate the full signed name and pre-OSS work statement."),
    (504,30):row("Phyllis Will","The unnumbered name is easily confused with prose containing the word will. Personal-name matches lack an independent wartime connection.",
                 "Verify the signed name and dated appointment before taking any directory candidate."),
    (504,31):coded("Richard V Will","The October 1942 reserve intake gives the broad telegraph, telephone or power line category; it names neither an employer nor a particular utility trade.",
                   "Verify the earlier employer and distinguish reserve intake from active duty.",prior=F),
    (504,32):row("Edwin A Willard","The padded field did not match. One Army name literal and similarly named officers do not identify the printed Major's workplace.",
                 "Check the signed commission, branch and protected field, then a dated earlier role."),
    (504,33):row("Stanley E Willard",STANLEY,"Compare both signed jackets, the protected field and rank history before considering any linkage.",prior="ambiguous"),
    (504,34):row("Stanley E Willard",STANLEY,"Verify the second lieutenant commission and obtain a direct cross-reference before linking the filings.",prior="ambiguous"),
    (504,35):coded("Max Willenz",WILLENZ,"Find original contracts or personnel records and the dated OSS appointment; do not infer a payer from a cast listing.",prior=H),
    (504,36):coded("Gordon E Willert","The November 1942 reserve card records general office clerk. A much later professional register cannot establish an earlier trade or employer.",
                   "Seek the contemporaneous office roster and first active-duty date.",prior=F),
    (504,37):row("Harriet A Willetis",HARRIET,"Check the original spelling and protected field against the separately filed Willette jacket.",prior="ambiguous"),
    (504,38):coded("Robert A Willett","The August 1944 card records a general mechanic or repairman category with no named employer. The additional literal is unlinked.",
                   "Identify a dated repair workplace and verify the service-to-OSS sequence.",prior=F),
    (504,39):row("Harriet A Willette",HARRIET,"Compare both signed surnames and independent wartime records before considering earlier work.",prior="ambiguous"),
    (504,40):row("Hazel M Willey","A later census namesake does not identify the unnumbered OSS filing or demonstrate dated earlier employment.",
                 "Find a signed name and dated earlier work with an independent wartime connection."),
    (504,41):row("Jack A William",JACK,"Compare both signed originals and contemporaneous service records before resolving the conflict.",
                 prior="conflicting",old="conflicting_sources"),
    (504,42):row("Joseph M William","The printed singular surname and Captain grade require a signed confirmation. Searches with both surname forms did not bridge prior work to this filing.",
                 "Check the rank, branch, signed surname and separate wartime identifiers."),
    (504,43):row("Alfred E Williams","Eleven Army name literals do not identify the unnumbered filing, and common-name leads supply no independent civilian-work link.",
                 "Require signed middle name and two independent corroborators before identifying a workplace."),
    (504,44):coded("Alvin H Williams","The March 1943 card records meat cutting outside slaughtering and packing houses. It does not name a store, union, or plant; other Army name literals are not linked.",
                   "Find a dated retail or trade record without inferring the kind of employer.",prior=F),
    (504,45):row("Anna G Williams","Directory entries with different initials or later dates do not link the printed name to wartime service and earlier employment.",
                 "Obtain the signed middle name and corroborate it in a contemporaneous work record."),
    (504,46):row("Arthur J Williams","The protected Army field did not match. Thirty-two literal names did not resolve the wartime identity or the last civilian employer.",
                 "Check the original protected field and require two independent matching identifiers."),
    (505,1):row("Asa E Williams","Two Army literals remain unlinked after earlier reviews. The initialized name did not independently connect a dated work record to this filing.",
                "Verify the signed middle name and corroborating wartime records before reopening namesakes."),
    (505,2):row("Barbara A Williams","An unnumbered common name and similar wartime names are insufficient to assign a prior workplace.",
                "Recover signed full name and a wartime appointment that links to dated civilian evidence."),
    (505,3):coded("Charles H Williams","The protected August 1944 Army card records student category, not a named school, job or school departure. The name-only search was saturated.",
                  "Obtain dated enrollment and any separate signed civilian employment record.",prior=F),
    (505,4):row("Charles L.L. Williams","The two printed middle initials are retained. Neither the joined initials nor their spaced variants yielded corroborated early work.",
                "Check the signed initials and seek an independent wartime record before expanding them."),
    (505,5):row("Charles S Williams","Thirteen literal Army names did not resolve the unnumbered filing. No named employer has independent wartime and temporal support.",
                "Require expanded signed name and two corroborators to separate initialized namesakes."),
    (505,6):coded("Charles W Williams","The protected May 1943 Army card has a broad textile-product fabrication code, not a named factory or employer. The literal search was saturated.",
                  "Find a contemporary factory roster and signed workplace history before assigning an employer.",prior=F),
}
PINS = {
    (504,31):("name_agrees","1942-10-03","553",RES),
    (504,36):("name_agrees","1942-11-04","105",RES),
    (504,38):("name_agrees","1944-08-15","583",ENTRY),
    (504,41):("name_conflict","1942-01-27","118",ENTRY),
    (504,44):("name_agrees","1943-03-22","558",ENTRY),
    (505,3):("name_agrees","1944-08-26","992",ENTRY),
    (505,6):("name_agrees","1943-05-11","827",ENTRY),
}
LITERALS = {(504,r):n for r,n in {28:1,31:1,32:1,36:1,38:2,43:11,44:3,46:32}.items()} | {(505,1):2,(505,5):13}
PADDED = frozenset({(504,28),(504,32),(504,33)})
EXACT = frozenset({(504,46)})
SATURATED = frozenset({(505,3),(505,6)})
OCCUPATIONS = {
    (504,31):("richard-v-will","telegraph, telephone, or power lineman or serviceman"),
    (504,36):("gordon-e-willert","general office clerk"),
    (504,38):("robert-a-willett","mechanic or repairman, not elsewhere classified"),
    (504,44):("alvin-h-williams","meatcutter outside slaughtering and packing houses"),
    (505,3):("charles-h-williams","student"),
    (505,6):("charles-w-williams","worker in textile-product fabrication, not elsewhere classified"),
}


def verify_box(db,archive):
    rank = {(504,32):"Major",(504,34):"2nd Lt.",(504,42):"Capt."}
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],rank.get(pos,"")) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,exact_misses=EXACT,
        shared_matches=frozenset({(504,41)}),saturated=SATURATED,
        spelling_checks={(504,41):("JACK","WILLIAM","A")})
    pairs = db.execute("""
        SELECT s.source_page,s.source_row_number,p.possible_duplicate_group,
               p.person_id,coalesce(s.serial_number_normalized,'')<>''
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=504 AND s.source_row_number IN (33,34,37,39)
    """).fetchall()
    if ({(p,n):g for p,n,g,_,_ in pairs}!=GROUPS or len({i for _,_,_,i,_ in pairs})!=4 or
        {n for _,n,_,_,protected in pairs if protected}!={33,37}):
        raise ValueError("Recheck independent filings and their possible duplicate groups.")
    shared = db.execute("""
        SELECT b.source_page,b.source_row_number,b.display_name,b.box_number,la.person_id=lb.person_id
        FROM source_records a JOIN source_records b USING(serial_number_normalized)
        JOIN person_source_links la ON la.source_record_id=a.source_record_id
        JOIN person_source_links lb ON lb.source_record_id=b.source_record_id
        WHERE a.source_page=504 AND a.source_row_number=41 AND a.source_record_id<>b.source_record_id
    """).fetchall()
    if shared!=[(226,33,"William A Jack",366,0)]:
        raise ValueError("Recheck the independent William and Jack filings.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=504",
             archival_identifier="RG 226, Entry A1-224, Boxes 838 and 366",
             locator="Box 838 p. 504 rows 28–46 and p. 505 rows 1–6; comparison at p. 226 row 33, Box 366."),
        dict(army,key=P+"army",locator="Scoped Box 838 Army comparisons. Protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army historical record layout and Reserve versus enlistment intake."),
        dict(codes,key=P+"codes",locator="Historical Army civilian occupation and status code definitions."),
        source(P+"halle","https://opendata2.uni-halle.de/retrieve/c478a50e-0244-4973-9e07-ba3a6dd369e5/16818778051919100403.pdf#page=1",
               "Saale-Zeitung: Stadttheater notice",None,"Saale-Zeitung / University and State Library Saxony-Anhalt",
               "1919-10-04","Evening edition, first supplement, PDF image 1, notice of visiting performers and Willenz's Vienna theater association.",C),
        source(P+"darmstadt","https://exist.ulb.tu-darmstadt.de/3/v/pa000232-0234",
               "Darmstädter Tagblatt: Wiener Operetten-Revue notice",None,
               "Darmstädter Tagblatt / University and State Library Darmstadt","1926-08-26",
               "Theater advertisement; cast list names Willenz and identifies him with the Berlin Metropoltheater.",C),
        source(P+"opera","https://operaslovakia.sk/mestske-divadlo-v-presporku-v-rokoch-1902-1920/",
               "Mestské divadlo v Prešporku v rokoch 1902–1920",None,"Opera Slovakia",None,
               "1911 season; Willenz as a visiting operetta tenor and the Vienna theater connection.",C),
        source(P+"billboard","https://device.report/m/c1d8540d431a36dbd709a7b9acc3d59ba4fb55a157d3a7b7b1c351db498fbc8f.pdf#page=21",
               "The Billboard: Casa Mañana, New York",None,"The Billboard","1939-02-04",
               "Printed p. 21, nightclub review; Max Willenz as emcee of the Refugee Revue.",C),
    ]
    carried = {"traussnig":"traussnig-max-willenz-b1014","wien":"wienbibliothek-max-willenz-b1014",
               "afi":"afi-overture-to-glory-max-willenz-b1014"}
    docs += [dict(prior_item(old,"sources",key),key=P+name) for name,key in carried.items()]
    orgs = [
        dict(organization(P+"vienna","Theater an der Wien","theater","arts_and_culture",city="Vienna",
                          normalization_notes="Historical Vienna venue; not the generic Vienna theater-production grouping."),country="Austria"),
        dict(organization(P+"metropol","Metropoltheater, Berlin","theater","arts_and_culture",city="Berlin",
                          normalization_notes="Berlin stage identified by contemporary Darmstadt billing; not the performance venue of the touring revue."),country="Germany"),
        organization(P+"casa","Casa Mañana, New York","nightclub and theater venue","arts_and_culture",city="New York",
                     state_or_region="New York",normalization_notes="New York venue, not the similarly named Fort Worth venue discussed in the same issue."),
    ]
    programs = [
        result("vienna","Theater an der Wien","Operetta singer and comic performer","professional_affiliation","high",C,
               "Attested in an October 1919 notice; exact terms and dates of the association not stated.",EARLY,
               "A 1919 newspaper identifies Willenz as a comic performer associated with Theater an der Wien.",
               "The 1919 notice identifies his usual affiliation while advertising a guest appearance elsewhere. The Opera Slovakia account separately describes early Vienna performances. Neither states his contractual terms.",
               ("halle","opera"),("traussnig",),location=("Vienna",None,"Austria")),
        result("metropol","Metropoltheater, Berlin","Performer associated with the theater","professional_affiliation","high",C,
               "Attested in August 1926 billing; no exact dates of engagement.",EARLY,
               "A 1926 Darmstadt revue advertisement identifies Max Willenz as coming from Berlin's Metropoltheater.",
               "The advertisement distinguishes his Berlin affiliation from the touring venue. It does not identify his contractual employer or the length of the association.",
               ("darmstadt",),("traussnig",),location=("Berlin",None,"Germany")),
        result("casa","Casa Mañana, New York","Refugee Revue emcee","professional_affiliation","high",C,
               "Documented by the February 4, 1939 review; no engagement interval established.",EARLY,
               "The Billboard documents Willenz as emcee in the Refugee Revue at New York's Casa Mañana.",
               "The review names the venue and performance, not the contracting employer or the subsequent wartime sequence.",
               ("billboard",),("traussnig",),location=("New York","New York","United States")),
    ]
    extra = {(504,35):("traussnig","wien","afi"),(504,41):("army","tech")}
    parts = []
    for page in (504,505):
        cases = {n:(v[0],BOX,v[2],3 if (p,n)==(505,1) else 1,v[3],v[4],None,v[5],v[6],
                    (("army","tech","codes") if (p,n) in {*PINS,*LITERALS,*PADDED,*EXACT} else ())
                    +extra.get((p,n),()),programs if (p,n)==(504,35) else [])
                 for (p,n),v in ROWS.items() if p==page}
        part = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE,
                        reviewer="Before OSS: Box 838 theater affiliations, Army intake and separate filings")
        for n,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            pos = (page,n)
            if pos in GROUPS:
                u["possible_duplicate_group"] = GROUPS[pos]
            if pos in GROUPS or pos in {(504,28),(504,32),(504,41),(504,42),(504,43),(504,46),(505,4),(505,5)}:
                u["archival_review_priority"] = "high"
            a.update(key=f"{P}p{page}-attempt-{n}",query_variant_type="box838_documentary_review",
                     query_text=f'"{cases[n][0]}": printed p. {page} row {n}; exact and variant names, Army and OSS references, period-work and archival sources.',
                     rejection_reasons=ROWS[pos][5],
                     candidate_sources_rejected=LITERALS.get(pos,0) if cases[n][5]==ARCHIVE else int(pos==(504,41)))
        parts.append(part)
    bundle = parts[0]
    for table in ("affiliations","claims","person_updates","research_attempts"):
        bundle[table].extend(parts[1][table])
    access_dates = {d["key"]:d["access_date"] for d in docs if d["key"] in {P+k for k in carried}}
    for doc in bundle["sources"]:
        if doc["key"] in access_dates:
            doc["access_date"] = access_dates[doc["key"]]

    def amend(table,key,**fields):
        bundle[table].append(dict(prior_item(old,table,key),**fields))

    S, CTX = "supports","context_only"

    def revise(key,statement,note,timing,links):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k,support_type=t) for k,t in links])

    for pos,(slug,category) in OCCUPATIONS.items():
        page,n = pos
        _,date,_,event = PINS[pos]
        label = "reserve intake" if event==RES else "enlistment intake"
        batch = 1014 if page==504 else 1015
        timing = f"The {date} Army {label} dates the category observation, not a civilian employment or enrollment interval."
        amend("affiliations",f"{slug}-army-occupation-row{n}-b{batch}",end_date=None,
              date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-row{n}-b{batch}",
               f"The {date} Army {label} records the category {category} without identifying an institution or employer.",
               ROWS[pos][5],timing,(("army",S),("codes",S),("tech",CTX)))
    revise("jack-william-identity-conflict-b1014",
           "Jack A. William and William A. Jack are separately indexed. The shared protected field does not resolve the identity.",
           JACK,"The January 1942 card is not assigned to the Jack A. William filing as career evidence.",
           (("index",S),("army",S)))
    revise("identity-max-willenz-b1014",
           "The indexed Max Willenz is a high-confidence match to the Austrian performer named in the cited Box 838 theater-service record.",
           WILLENZ,"The cited record is dated June 1944; the first OSS appointment date has not been verified.",
           (("index",S),("traussnig",S),("wien",CTX),("billboard",CTX),("afi",CTX)))
    for slug,precision in (
        ("vienna-theater","The programs establish activity in 1931–1932, not a continuous appointment or endpoint."),
        ("overture","AFI dates the New York opening to February 1940; the actor's engagement dates are unknown."),
    ):
        amend("affiliations",f"max-willenz-{slug}-b1014",end_date=None,date_precision=precision)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
