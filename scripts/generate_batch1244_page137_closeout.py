"""Close page 137's first inspections and preserve separate historical pathways."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE=137
DATE="2026-12-01"
P="b1244-p137-close-"
OUT=ROOT/"research/evidence-page137-closeout_batch-1244_2026-12-01.json"
REVIEWER="Before OSS: page 137 closeout and archived military and education crosschecks"
I,R,W,F="needs_identity_review","requires_archival_review","in_progress","candidate_found"
CENSUS={
    2:(0,0,0),6:(0,0,0),7:(1,1,0),13:(0,0,0),14:(3,0,0),16:(68,9,2),19:(2,0,0),
    20:(1,0,0),22:(0,0,0),23:(0,0,0),24:(0,0,0),25:(0,0,0),26:(0,0,0),27:(0,0,0),
    29:(1,1,0),30:(1,1,0),31:(0,0,0),33:(1,0,0),34:(0,0,0),35:(0,0,0),36:(0,0,0),
    37:(0,0,0),38:(0,0,0),39:(0,0,0),40:(1,0,0),41:(1,0,0),42:(1,0,0),43:(1,1,0),
    44:(0,0,0),45:(0,0,0),46:(0,0,0),
}
PRESS=("sn97063183/1942-10-29/ed-1/?sp=8","sn82016181/1937-04-07/ed-1/?sp=2")
EXPECTED_CARDS={
    7:("EPKE WILLARD J","211142","031","enlistment","13"),
    20:("ERICKSON LUVERNE D","300741","105","enlistment","18"),
    29:("ERLICK DAVID P","281042","127","enlistment","16"),
    30:("ERNE EDWARD W JR","301143","097","enlistment","10"),
    33:("ERNOUF EDUARDO","091140","105","enlistment","22"),
    **{r:("ERWIN WALLACE D","221042","799","enlisted_reserve_corps","22") for r in (40,41,42)},
    43:("ESCH ELMER B","230942","118","enlistment","21"),
}
HOLDS={
    2:("Lee W Ensel",221,I,"Lee W./Lee Ensel; Army legal promotions, school and earlier law practice.",
       "The Judge Advocate Journal lists a same-name major promotion in late 1944, but neither the filed index entry nor that notice gives a second independent link to OSS. Later legal practice and an office address do not establish a prior employer.",
       "Obtain the full name, dated wartime posting and childhood or professional locality, then check the prewar law-firm or government appointment.",
       ("ensel-jag",)),
    6:("John W Entz",221,I,"John W./John Entz, Navy specialty and earlier civilian work.",
       "Neither a literal Army name nor the comparison-only padded field matched. A Navy-associated index grade cannot independently establish an earlier civilian photographic job or employing studio.",
       "Read the Navy enlistment and muster record using the signed full W. and complete field, then locate the earlier civilian application.",()),
    7:("Willard J Epke",221,I,"Willard J./Willard Epke, 1942 Army card, wartime notices and 1940s employer.",
       "An Army card and a local wartime newspaper index give the same name, and the town memorial includes it. The very short OSS field was not corroborated. The 1961 chair-company role is postwar and does not prove employment before OSS.",
       "Compare signed field type and earlier Army and OSS orders, then seek the 1940 Wayland census image, school employment or personnel statement.",
       ("epke-town","epke-press","epke-dallas")),
    13:("Hans S Erichsen",221,R,"Hans S./Hans Erichsen, Erichsen/Erickson variants and period civil appointment.",
        "No literal Army name or securely linked wartime appointment. The PDF image reads Erichsen, not Erickson as in a web rendition; neither surname search supplies an independently linked occupation.",
        "Compare the signed civilian dossier with the visually verified printed spelling. Establish dated location and appointment before assigning a role.",()),
    14:("Arne F Erickson",221,I,"Arne F., Arne Erickson and Scandinavian spellings, dated civilian work.",
        "None of three literal Army names gives the printed F. A variant surname or another Erickson's posting does not establish an identity or earlier employer.",
        "Seek signed full F., service branch or first civilian appointment, and dated location before adopting a spelling variant.",()),
    16:("Arthur W Erickson",221,I,"Arthur W./Arthur Erickson, press pointers and separation from H. and C.",
        "Nine of 68 literal Army names give W. and two omit the middle. The two saved newspaper pages were inaccessible and are also leads for other Arthur Erickson filings. No employer transfers between them.",
        "Use the signed W., first unit and separate dated locality to distinguish Arthur W. from H. and C. before reviewing prior work.",()),
    19:("Franklin C Erickson",221,I,"Franklin C./Franklin Erickson, first wartime posting and earlier employment.",
        "Neither of two literal Army names gives C. No separate dated assignment or civilian occupation securely identifies the original.",
        "Verify signed full C., a dated wartime unit and a second independent locality or prior occupational record.",()),
    20:("Luverne J Erickson",222,I,"Luverne J./Luverne Erickson and comparative Army-name and exact-field checks.",
        "The exact field gave no hit and the only literal Army name records D., not J. Do not transfer the 1941 posting or civilian category from this candidate.",
        "Read original J., field type and signed earliest assignment before assigning any Army or civilian role.",()),
    22:("Shirley J Erickson",222,R,"Shirley J./Shirley Erickson, wartime agency or military records and earlier work.",
        "No literal Army match or separately corroborated first employment. Initial-only and later service names do not identify the original.",
        "Find the signed full J., dated locality and first assignment, then examine local employment sources.",()),
    23:("Sylvia Marie Erickson",222,R,"Sylvia Marie, Sylvia M. and Sylvia Erickson, prior civil or military assignments.",
        "No literal compound-name Army hit or independently corroborated wartime appointment. A similar first name is not an approved variant or employer match.",
        "Confirm the signed full given names and dated first assignment, then compare earlier work in the documented locality.",()),
    24:("Emily A Ericsson",222,R,"Emily A./Emily Ericsson, name variants and wartime civilian appointment.",
        "No literal Army hit or securely tied employer. Do not infer a clerical occupation or merge alternate surname spellings without evidence.",
        "Verify the signed A., original spelling, location and earliest duty before searching civil employment.",()),
    25:("H. Loyd Ericsson",222,I,"H. Loyd and Herman Lloyd Ericsson, compare two independent filings.",
        "No literal Army hit. The shortened name and similar middle spelling create a lead, not independent proof of duplication. No employer is attached from the other filing.",
        "Compare signed first names, offices, dates and any identifiers in both box 222 originals before treating H. as Herman.",()),
    26:("Herman Lloyd Ericsson",222,I,"Herman Lloyd, Herman L. Ericsson and the separate H. Loyd filing.",
        "No literal compound-name Army match. Department and dates remain uncorroborated; the alternate filing does not establish a name correction or a prior employer.",
        "Check both signed originals and matching dated duty or locality before attaching any candidate career.",()),
    27:("Samuel S Ericsson",222,R,"Samuel S./Samuel Ericsson; compare spellings and period civilian sources.",
        "No literal Army name or securely documented first employment on this original. Neither a surname variant nor an adjacent Ericsson entry establishes a workplace.",
        "Find the signed S., first appointment and dated location before researching an employer or checking a variant.",()),
    30:("Edward W Erne",222,I,"Edward W./Edward Erne; indexed civilian status and Army suffix candidate.",
        "The single related Army card gives a Jr. suffix absent from the OSS original and Army private status in 1943. Neither an independent signed crosswalk nor an order explains the civilian index grade; its coded managerial role is not attributed.",
        "Compare the signed full W. and suffix and determine the A1-224 civilian appointment date and earliest work.",()),
    31:("Elizabeth Amel Erne",222,R,"Elizabeth Amel, Elizabeth A. and Elizabeth Erne; wartime civilian position and earlier work.",
        "No literal compound-name Army record or independently linked wartime appointment. The neighboring Erne entry supplies no identity or employment corroboration.",
        "Recover the signed complete given names, first duty, and dated location or employer from box 222.",()),
    34:("Marvin A Ernst",222,I,"Marvin A./Marvin Ernst, exact field and wartime or civilian employment.",
        "No exact-field or literal Army name result. Later local mentions do not independently identify A. or an earlier work history.",
        "Establish the signed full A., original field type and first wartime posting before attaching period civilian work.",()),
    35:("Gerald J Erpelding",222,I,"Gerald J./Gerald Erpelding, exact field and early service or employer.",
        "Neither the exact field nor the literal name returned an Army hit. No independently dated service crosswalk supports an employer or a transfer.",
        "Verify the original handwritten field and complete J., service or civilian appointment and location.",()),
    36:("Herbert J Ersham",221,R,"Herbert J. Ersham and Ehrsam comparison, wartime and earlier work.",
        "No literal Army hit or securely dated appointment. The spelling variant is a search clue only, not a documented name change or proof of employment.",
        "Check the signed surname, J., box 221 locator and first posting, then compare dated civilian records for the correct spelling.",()),
    37:("Edwin G Ersson",222,R,"Edwin G./Edwin Ersson, period spelling and pre-OSS organization.",
        "No literal Army record or wartime appointment with independent G. and location. No employer is attributed from a different surname or later record.",
        "Confirm signed G., naming order and an independently dated first posting before searching earlier work.",()),
    38:("Anne J Erst",222,R,"Anne J., Ann J. and Anne Erst; period government or civil employment.",
        "No literal Army hit or independently corroborated wartime appointment. Anne and Ann remain search variants, not documented equivalents for this person.",
        "Obtain the signed full J., date and first assignment; check the employer or directory for the corresponding locale.",()),
    39:("Gloria M.L. Erwin",222,R,"Gloria M.L./Gloria M. and Gloria Erwin; wartime and earlier civilian records.",
        "No literal Army result or signed evidence linking both middle initials to a dated wartime or civilian role.",
        "Verify both middle names and original ordering, first assignment and a dated workplace or location.",()),
    40:("Wallace F Erwin",222,I,"Wallace F./Wallace Erwin; short field and wartime posting.",
        "The sole literal Army card has D., not F.; the printed short field falls outside these comparisons. Neither that card nor another Wallace filing gives a work history for F.",
        "Verify signed F., field type and first dates; compare any proposed D. variant against original personnel orders.",()),
    41:("Wallace M Erwin",222,I,"Wallace M./Wallace Erwin; earlier work and separate initials.",
        "The only literal Army card gives D.; nothing independently identifies it with this unnumbered M. filing. Do not substitute D. or either neighboring name.",
        "Compare signed full M. and a dated independent posting or workplace before selecting an Army candidate.",()),
    42:("Wallace R Erwin",222,I,"Wallace R./Wallace Erwin; wartime service and prior job.",
        "The only literal Army card gives D., not R. No field or dated posting identifies this as the same wartime person.",
        "Recover the signed R. and date and location of first appointment; then test the D. candidate from a second record.",()),
    44:("Robert L Eschback",222,I,"Robert L./Robert Eschback and cautious Eschbach spelling check.",
        "The padded comparison and literal Army name gave no hits. The alternative spelling and entries for different forenames are not permission to assign a workplace.",
        "Verify signed surname and L., full field type and dated posting before accepting a spelling alteration or earlier role.",()),
    45:("Verona Eschenbecker",222,R,"Verona Eschenbecker, possible spelling variants, wartime office and earlier occupation.",
        "No literal Army name or securely linked dated appointment. Unverified spelling similarities do not identify a civilian employer for this filing.",
        "Obtain the signed surname, earliest posting and period locality, then review independently dated employment records.",()),
    46:("Louis Eschweiler",223,R,"Louis Eschweiler and expanded given names, wartime and employer records.",
        "No literal Army name or securely attributed prior role. An earlier Dutch same-surname and expanded-name record gives no independently dated connection to the OSS person.",
        "Verify signed full names, early place and first wartime role before assigning any international namesake’s employment.",()),
}


def build(db,comparison,census,observations,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,PAGE) or (observations["payload_sha256"],observations["Army_records"])!=pin or (
        datetime.fromisoformat(started)>datetime.fromisoformat(completed)
    ):
        raise ValueError("Use the pinned inputs and chronological timestamps.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if (pending["people_matching"]!=31 or {x["row_in_page"] for x in pending["people"]}!=CENSUS.keys()
        or HOLDS.keys()|{29,33,43}!=CENSUS.keys()):
        raise ValueError("Recheck all 31 first-inspection gaps.")
    compared={r["row"]:(r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"]==PAGE and r["row"] in CENSUS}
    if compared!=({r:("exact_eight_digit",False,0) for r in (20,34,35)}
                   |{r:("seven_digit_zero_padded_lead",False,0) for r in (6,29,33,44)}):
        raise ValueError("Recheck the exact and exploratory field results.")
    for r,t in EXPECTED_CARDS.items():
        v,=observations["matches"][str(r)]
        if tuple(v[k] for k in ("name","entry_code","occupation","layout","birth"))!=t or v["grade"]!="PVT":
            raise ValueError(f"Recheck the redacted Army card context at {PAGE}/{r}.")
    h=db.execute("""SELECT s.source_row_number,a.attempt_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=? ORDER BY s.source_row_number,a.attempt_number""",(PAGE,)).fetchall()
    for r,want in CENSUS.items():
        c=census["counts_by_printed_row"][str(r)]
        if (sum(c.values()),c.get("middle_agrees",0),c.get("middle_absent",0))!=want or [
            (n,k,o,v) for row,n,k,o,v in h if row==r
        ]!=[(1,"loc","candidate_found" if r==16 else "no_result",0)]:
            raise ValueError(f"Recheck the dated discovery history at {PAGE}/{r}.")
    found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
        WHERE s.source_page=? AND s.source_row_number=16 AND c.candidate_type='source'""",(PAGE,)).fetchall()
    if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in PRESS):
        raise ValueError("Recheck the two already inaccessible Arthur namesake pointers.")
    a,b=db.execute("""SELECT p.person_id,p.possible_duplicate_group FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=? AND s.source_row_number IN(25,26) ORDER BY s.source_row_number""",(PAGE,)).fetchall()
    if a[0]==b[0] or not a[1] or a[1]!=b[1]:
        raise ValueError("Keep the unlinked Ericsson originals in their separate profiles.")
    hans=db.execute("""SELECT last_name_raw,first_name_raw,middle_initial_raw FROM source_records
                      WHERE source_page=? AND source_row_number=13""",(PAGE,)).fetchone()
    if hans!=("Erichsen","Hans","S"):
        raise ValueError("Recheck the visually verified name, not an alternate web rendering.")
    return document(db,started,completed)


def document(db,started,completed):
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=137",
             archival_identifier="RG 226, Entry A1-224, Boxes 221–223",
             locator="PDF page 137; separate printed entries; protected fields not retained"),
        dict(army,key=P+"army",locator="Pinned literal-name and applicable field comparisons; selected dated cards"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; separate Army enlistment and reserve layouts"),
        dict(codes,key=P+"codes",locator="PDF image 171; general office, industrial and post office clerk categories"),
    ]
    for k,url,title,author,repo,date,loc,q,aid in (
        ("ensel-jag","https://tile.loc.gov/storage-services/service/ll/llmlp/2007217013_JAG_I-3/2007217013_JAG_I-3.pdf#page=55",
         "The Judge Advocate Journal, vol. 1 no. 3",None,"Library of Congress Military Legal Resources","1944-12",
         "PDF image 55; promotion to major for Lee W. Ensel in the August–November 1944 listing",A,None),
        ("epke-town","https://townofclarksonny.gov/wp-content/uploads/2019/06/Honor-Roll.pdf#page=1",
         "Clarkson Honor Roll","Town of Clarkson","Town of Clarkson",None,"Willard J. Epke on municipal honor roll",B,None),
        ("epke-press","https://roccitylibrary.org/wp-content/uploads/BRD-marriages-1925-1953.pdf#page=74",
         "Brockport Republic-Democrat index, 1925–1953",None,"Rochester Public Library",None,
         "PDF image 74; entry for issue of July 29, 1943 places Pfc. Willard J. Epke in period press; no civilian role",B,None),
        ("epke-dallas","https://texashistory.unt.edu/ark%3A/67531/metapth806907/m1/825/",
         "Dallas City Directory, 1961",None,"University of North Texas, Portal to Texas History","1961",
         "Image 825, same-name chair-company executive; later date prevents using it for pre-OSS history",C,None),
        ("erlick-md","https://msa.maryland.gov/megafile/msa/speccol/sc5800/sc5881/000001/000000/000318/pdf/msa_sc_5881_1_318.pdf#page=14",
         "The Peales and Gas Lights in Baltimore","David P. Erlick","Maryland Historical Magazine; Maryland State Archives","1985",
         "Vol. 80 no. 1, printed p. 9; byline and contributor note on Harvard College and OSS in China",C,"MSA SC 5881-1-318"),
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=6",
         "OSS Personnel Board alphabetical interview index","Office of Strategic Services",
         "Hoover Institution Library & Archives, Millard Preston Goodfellow papers","1944",
         "PDF image 6; interview references for Eduardo Ernouf, Robert F. Erickson and Charles M. English; the cited numerals are interview page locators",
         A,"HIA-GOODFELLOW-4-A-9-10-7"),
        ("esch-army","https://arsof-history.org/oss/index.html","The Office of Strategic Services (OSS): A Primer",None,
         "U.S. Army Special Operations Command History Office",None,
         "D-Day 1944 and Beyond, archival photograph caption identifies T/Sgt. Elmer B. Esch in a dated wartime OSS role",A,None),
    ):
        item=source(P+k,url,title,author,repo,date,loc,q)
        if aid:
            item["archival_identifier"]=aid
        docs.append(item)
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("harvard","4b0261ed-1fe7-58cf-bbf3-c521c0b84164","Harvard College"),
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
    )]
    cases={}
    for r,(n,box,s,q,m,f,ctx) in HOLDS.items():
        cases[r]=(n,box,F if r==16 else W,1,"ambiguous" if s==I else "unresolved",s,None,m,
                  f"Box {box}: {f}",("army",*ctx),[])
    cases.update({
        21:("Robert F Erickson",222,I,2,"ambiguous",I,None,
            "A wartime OSS index identifies a technical sergeant of this name in Algiers, but does not transcribe the first posting or protected field. The selected surname has four Army hits with F.; the exact-field candidate remains on hold pending a service crosswalk.",
            "Box 222 and Hoover Goodfellow interview section XXXVII p. 15: compare signed full F., Army card and station before transferring a date or civilian category.",
            ("army","board"),[]),
        29:("David P Erlick",222,W,1,"high_confidence","occupation_only_found",None,
            "The Maryland Historical Magazine identifies its exact-name author and his wartime OSS service in China. A distinct Army card gives the unusual full name and initial but does not share the padded index field. This supports the OSS identity; the early Army card remains attributed with qualification.",
            "Box 222: verify the signed Army/OSS crosswalk and first assignment. Check Harvard matriculation and degree records, and request the named civilian employer instead of expanding an Army code.",
            ("army","tech"),[
                result("harvard","Harvard College","College student (graduation reported later)","student","medium",C,
                       "Harvard graduation reported; no dates of attendance or graduation given","temporal_relation_uncertain",
                       "The historical magazine’s contributor note identifies Erlick as a Harvard College graduate.",
                       "It is evidence of education, not employment. The sentence does not date his enrollment or establish that Harvard was immediately before service.",
                       ("erlick-md",),location=("Cambridge","Massachusetts","United States")),
                result(None,None,"Post office clerk (Army category)","unknown","medium",A,
                       "Reported on the October 1942 Army card; actual dates and location unknown","temporal_relation_uncertain",
                       "The October 1942 Army record for David P. Erlick gives a civilian post office clerk category.",
                       "Unusual exact name and initial support attribution, but the short-field comparison did not match. The occupational code names no hiring entity, date of prior work or first OSS date.",
                       ("army","codes"),("erlick-md","tech")),
            ]),
        33:("Eduardo Ernouf",222,W,1,"high_confidence","occupation_only_found",None,
            "The direct OSS interview index gives the unusual full name of the filed man and ranks him second lieutenant in the Marine Corps Reserve at Algiers. An earlier same-name Army card is reported separately and does not match the exploratory padded field. The two ranks and services are not assumed to be an uninterrupted path.",
            "Box 222 and Hoover Goodfellow section IV p. 25: obtain the interview and original commission or transfer papers. Compare the 1940 Army candidate, branch sequence and signed civilian employer.",
            ("board","army","tech"),[
                result("army-us","Army","Enlisted private (Army card)","military_assignment","medium",A,
                       "November 1940 Army entry; later branch change not documented","documented_prewar",
                       "A November 1940 Army card lists Eduardo Ernouf as an enlisted private.",
                       "Same distinctive name but separate identifiers. His later listing in the Marine Corps Reserve does not date any transfer or prove this was the last assignment before OSS.",
                       ("army",),("board","tech"),start="1940-11"),
                result(None,None,"General office clerk (Army category)","unknown","medium",A,
                       "Category recorded in November 1940; actual work dates unknown","documented_prewar",
                       "The November 1940 Army card records a general-office clerk category.",
                       "It gives no employer or details of duties. The printed record and dated Army entry are not joined by an exact field.",
                       ("army","codes"),("board","tech")),
            ]),
        43:("Elmer B Esch",222,W,1,"high_confidence","occupation_only_found",None,
            "The Army history office identifies the exact uncommon full name and a sergeant grade in wartime OSS service, consistent with the printed Sgt. designation. The pinned Army file contains one exact literal name and initial in its September 1942 entry; no signed transition or field is available.",
            "Box 222: compare dated Army and OSS assignment orders and civilian paperwork for employer and actual duties, not just the classification.",
            ("esch-army","army","tech"),[
                result(None,None,"General industry clerk (Army category)","unknown","medium",A,
                       "Recorded September 1942; earlier work interval and first OSS date unknown","temporal_relation_uncertain",
                       "A September 1942 Army entry for Elmer B. Esch records the general-industry clerical category.",
                       "This is not a particular clerkship or a named employer. The Army history establishes the later sergeant’s OSS service, not his first day or employer.",
                       ("army","codes"),("esch-army","tech")),
            ]),
    })
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    q={21:"Review official Algiers T/Sgt. interview index versus Army candidate; locate section XXXVII p. 15.",
       29:"David P. Erlick, contributor note, Harvard attendance, earlier occupation and Army entry.",
       33:"Eduardo Ernouf, Algiers interview index, early Army and commissioned Marine Reserve chronology.",
       43:"Elmer B. Esch, official wartime Army history, sergeant's identification and pre-service civilian category."}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_text=f"p. {PAGE}/{r}: "+(HOLDS[r][3] if r in HOLDS else q[r]),
                 query_variant_type="archival_and_identity_followup",rejection_reasons=cases[r][7])
        if r==16:
            a["last_error_redacted"]="2 saved newspaper pages inaccessible on retry; not counted as inspected."
    for d in b["sources"]:
        d["access_date"]=DATE
    if (len(b["research_attempts"]),len(b["claims"]))!=(32,5):
        raise ValueError("Recheck 31 first inspections, one follow-up and five qualified findings.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","observations"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.observations.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
