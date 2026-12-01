"""Review page 136 Army comparisons and independently documented career leads."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


P = "b1241-p136-open-"
PAGE = 136
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page136-opening_batch-1241_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1241_page136_opening.csv"
REVIEWER = "Before OSS: page 136 Army comparisons, student status and documentary identity review"
I, R, W = "needs_identity_review", "requires_archival_review", "in_progress"
CASES = {
    4: Case("Claude V Emery",219,"051142","736",alignment="name_conflict",
            extra="Do not attribute a prewar occupation from the other name. The saved newspaper page was not accessible."),
    8: Case("Frederick A Emke",219,"260542","633",occupation="Semiskilled general woodworking, not elsewhere classified",image=173,
            extra="The codebook groups woodworking by skill prefix; it does not identify a particular shop, trade or product."),
    10: Case("George N Emmanuel",219,"211043","097",occupation="Manager or official, not elsewhere classified",image=171,
             extra="The Army entry and the printed lieutenant grade are different observations, not proof of when or where he was commissioned."),
    17: Case("Richard C Emswiler",219,"080241","814",occupation="Knit-goods manufacturing, historical unskilled category",image=173,
             extra="The separately indexed Richard C. Elmswiller on p. 135 does not inherit this Army field or category. No mill or firm is named."),
    23: Case("Don Y Eng",220,"200542","583",occupation="Mechanic or repair worker, not elsewhere classified",image=175,
             extra="The Army record predates OSS formation. It does not identify a specific shop, and the later Master Sergeant grade does not date his promotion."),
    30: Case("Roderick M Engert",220,"120244","992",occupation="Student",image=304,
             extra="A separately reviewed obituary identifies the full name, birth year and wartime Army/OSS service."),
    31: Case("William A Engibous",220,"040144","992",occupation="Student",image=304,
             extra="The card establishes a coded report, not a school or continuous attendance."),
    32: Case("George W Engl",220,"270343","105",occupation="General office clerk",image=171,
             extra="Apply this exact field only to the separately filed George W. Engl; the adjacent George W. England filing has no identifying field."),
    34: Case("Robert J Englehart",220,"020545","266"),
    36: Case("Blair E English",220,"260743","170",occupation="Sales clerk",image=171,
             extra="No retailer, which type of shop, or timing relative to the first OSS day is established."),
    37: Case("Charles M English",220,"110942","027"),
    39: Case("Gilbert D English",220,"090743","992",occupation="Student",image=304,
             extra="The two other literal given-name hits do not give the D. marker. The matched card does not name a school."),
}
CENSUS = {
    3:(1,1,0),4:(0,0,0),8:(1,1,0),10:(1,1,0),14:(0,0,0),15:(0,0,0),16:(13,2,1),17:(2,1,0),
    21:(0,0,0),22:(12,4,1),23:(1,1,0),28:(2,0,1),29:(1,1,0),30:(1,1,0),31:(1,1,0),32:(2,1,0),
    34:(2,1,0),35:(2,1,0),36:(2,1,0),37:(48,2,3),39:(3,1,0),45:(0,0,0),
}
PRESS = {
    4:"sn98058951/1942-07-04/ed-1/?sp=1",
    23:"sn85025570/1921-06-29/ed-1/?sp=7",
    37:"sn83045462/1941-07-18/ed-1/?sp=7 sn83045499/1938-06-11/ed-1/?sp=4 sn84026688/1920-01-01/ed-1/?sp=4 sn86075272/1924-01-03/ed-1/?sp=11 sn91068401/1937-02-10/ed-1/?sp=4",
}
HELD_EXACT = {
    34:("The exact nonshared field and name lead to a May 1945 Army card, but no separate dated evidence establishes the first posting or a civilian public-service employer. The differently initialized Navy filing remains separate.",
        "Check the signed full J., Army entry and unit, and ascertain whether a civilian job preceded the first OSS assignment."),
    37:("Two of 48 literal Army names give M. and three omit the middle. The exact field alone, with an Army private grade different from the index grade and no independent locality or workplace, does not support assigning the Army occupation. The five saved press pages were inaccessible.",
        "Compare the signed M., two independent dated identifiers and commission history, then identify the actual employer from a separate record."),
}
EXTRA = {
    3:("Stanley G Emert",219,I,"Stanley G./Stanley Emert, early service, field format and period work.",
       "One literal Army name gives G., but the comparison-only padded field did not match. No second early duty or employer identifier ties the candidate to this filing.",
       "Verify the signed full G., field type, period locality and first posting.",()),
    14:("Rudolphe J Emond",219,I,"Rudolphe J. Emond and Enond, wartime and earlier occupations.",
        "The padded field did not match and there is no literal Army name hit. Enond is a separate original elsewhere on this page, not a verified correction.",
        "Compare the signed spellings, field and dates in boxes 219 and 221 before merging or assigning earlier work.",()),
    15:("Samuel T Emory",219,I,"Samuel T./Samuel Tilden Emory, academic and wartime records.",
        "No exact literal Army name or independently verified wartime linkage to an academic candidate. The public North Carolina war-record inventory did not supply the linkage.",
        "Seek a signed wartime appointment and dated locality or institutional marker; compare education and teaching records only after a crosswalk.",("nc-war",)),
    16:("William C Emory Jr.",219,I,"William C. Emory Jr., infantry and possible prewar employment, shortened field.",
        "Two of thirteen base-name Army entries give C. and one has no middle marker. The comparison-only padded field returned no hit. Infantry and the suffix do not identify a particular unit or employer.",
        "Request expanded C., suffix, branch date, signed field and unit before selecting a candidate.",()),
    21:("Sam Guy Endore",220,I,"Sam Guy/S. Guy Endore, UCLA papers, dated film credits and wartime employment.",
        "UCLA and AFI document a distinctive author and screenwriter but no signed wartime service or other index marker independently ties him to this original. A film credit also does not prove a studio employment contract.",
        "Compare the signed full name and dated occupation in box 220 to wartime contracts and correspondence in the UCLA papers.",("endore-ucla","endore-afi")),
    22:("Robert J Endres",220,I,"Robert J./Robert Endres, short field, wartime unit and older employment.",
        "Four of twelve literal Army names give J. and one omits the middle. The comparison-only padded field gave no hit. Public wartime leads do not independently match both a dated posting and the original filing.",
        "Obtain the full J., field type, first duty and contemporaneous locality before linking any career.",()),
    28:("Samuel G Engel",220,I,"Samuel G. Engel and Sam Engel, film employment and wartime records.",
        "The AFI catalog identifies a prewar filmmaker with the same name, but the two literal Army entries do not corroborate G. and neither dates an OSS affiliation. The studio attribution of a film does not establish a particular person's employment agreement.",
        "Confirm signed G., first assignment and a separate dated identity anchor; compare the actual studio contract rather than transferring a credit.",("engel-afi",)),
    29:("Frederick J Engell",220,I,"Frederick J./Frederick Engell, literal Army candidate and dated employer.",
        "The one literal Army name gives J., but there is no field or period posting that links it to this original. Dickinson's later notice mentions an office; it does not date employment before OSS.",
        "Recover signed J., first duty, and period work evidence before relating the later insurance-office notice to this person.",("engell-dickinson",)),
    35:("Robert W Englehart",220,I,"Robert W./Robert Englehart, Navy yeoman and prewar civilian employment.",
        "One of two literal Army names gives W., but the padded field did not match and the Navy-associated printed grade does not corroborate the Army candidate. Facts from the J. filing do not apply.",
        "Verify naval enlistment, first station, signed W. and dated prior occupation before choosing any candidate.",()),
    45:("Rudolphe J Enond",221,I,"Rudolphe J. Enond and Emond, separate index filing and search spellings.",
        "No literal Army hit. The unnumbered Enond filing and the numbered Emond filing are plausible variants but lack a shared independently documented identifier.",
        "Examine box 221 and compare the independently signed box 219 original before assigning a career or correcting either spelling.",()),
}


def build(db,comparison,census,started,completed):
    gaps=select_gaps(db,page=PAGE,limit=46)
    if gaps["people_matching"]!=43 or not (CASES.keys()|EXTRA.keys()) <= {r["row_in_page"] for r in gaps["people"]}:
        raise ValueError("Recheck the 43 uninspected profiles and the opening batch.")
    names=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    eligible={str(r) for r,s,g in names if literal_name_prefix(s,g) is not None}
    counts=census["counts_by_printed_row"]
    if set(counts)!={str(r) for r,_,_ in names} or set(counts)-eligible!={"1","2","18","21","25","42"}:
        raise ValueError("Recheck the literal-name population and multi-token exceptions.")
    for r,triple in CENSUS.items():
        c=counts[str(r)]
        if (sum(c.values()),c.get("middle_agrees",0),c.get("middle_absent",0))!=triple:
            raise ValueError(f"Recheck the literal-name comparison at {PAGE}/{r}.")
    rows={v["row"]:v for v in comparison["rows"] if v["page"]==PAGE}
    padded={r for r,v in rows.items() if v["comparison_basis"]=="seven_digit_zero_padded_lead"
           and not v["shared_identifier"] and not v["matches"]}
    if padded!={3,14,16,22,35} or rows[30]["matches"][0]["private_card_context"]["birth_year_code"]!="25":
        raise ValueError("Recheck comparison-only fields and the Engert identity marker.")
    for p1,p2 in ((14,45),(32,33)):
        a,b=db.execute("""SELECT p.person_id,p.possible_duplicate_group FROM source_records s
                            JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
                            WHERE s.source_page=? AND s.source_row_number IN (?,?) ORDER BY s.source_row_number""",
                       (PAGE,p1,p2)).fetchall()
        if a[0]==b[0] or not a[1] or a[1]!=b[1]:
            raise ValueError("Keep the existing possible-duplicate groups and their independent profiles.")
    for r,ps in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in ps.split()):
            raise ValueError(f"Recheck press pointers at {PAGE}/{r}.")
    projected=dict(census,counts_by_printed_row={r:counts[r] for r in sorted(eligible)})
    b,decisions=build_exact_page(db,comparison=comparison,census=projected,page=PAGE,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for r,(reason,action) in HELD_EXACT.items():
        hit=rows[r]["matches"][0]
        pid=rows[r]["person_id"]
        cid,=db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (pid,hit["record_ordinal"])).fetchone()
        u,= [v for v in b["person_updates"] if v["person_id"]==pid]
        a,= [v for v in b["research_attempts"] if v["person_id"]==pid]
        follow=f"Box {CASES[r].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,archival_review_priority="high",next_action=follow)
        a.update(research_notes=reason,rejection_reasons="Do not transfer an occupation from the held match.",next_action=follow)
        decisions=[(k,"plausible",reason) if k==cid else (k,s,m) for k,s,m in decisions]
    return add_documents(db,b,decisions,rows,started,completed)


def add_documents(db,b,decisions,rows,started,completed):
    docs=[source(P+k,url,title,creator,repo,date,loc,grade) for k,url,title,creator,repo,date,loc,grade in (
        ("nc-war","https://appx.archives.ncdcr.gov/findingaids/WWII_COWARREC_North_Carolina_Co_.html",
         "North Carolina County War Records, WWII","State Archives of North Carolina","State Archives of North Carolina",None,
         "Public finding aid and literal name check; no verified appointment from this collection-level view",A),
        ("endore-ucla","https://guides.library.ucla.edu/blacklist/black-listed-persons-collections",
         "Blacklist Materials in UCLA Library Special Collections: Archival Collections of Blacklisted Persons",
         "UCLA Library Special Collections","UCLA Library",None,"S. Guy Endore papers, 1925–1970; writer and scripts, no OSS linkage",B),
        ("endore-afi","https://catalog.afi.com/Person/64074-Guy-Endore?isMiscCredit=False",
         "Guy Endore","American Film Institute","AFI Catalog of Feature Films",None,"Dated credits including Mad Love (1935)",B),
        ("engel-afi","https://catalog.afi.com/Person/138375-Samuel-G-Engel?isMiscCredit=False",
         "Samuel G. Engel","American Film Institute","AFI Catalog of Feature Films",None,
         "Professional names and dated prewar screen credits; no military connection",B),
        ("engell-dickinson","https://archives.dickinson.edu/sites/default/files/files-dmagazine/DCAM_044_1.pdf#page=30",
         "Dickinson Alumnus, volume 44, number 1","Dickinson College","Dickinson College Archives & Special Collections",None,
         "PDF image 30, alumni notes; later office, not a dated pre-OSS role",B),
        ("engert-obit","https://www.legacy.com/us/obituaries/washingtonpost/name/roderick-engert-obituary?id=1644117",
         "Roderick Morrison Engert obituary",None,"The Washington Post, syndicated by Legacy","2018-01",
         "Biographical paragraph, Harrow education, full name, birth year and Army/OSS service; no school dates",C),
        ("engert-army-history","https://achh.army.mil/history/book-wwii-civilaffairs-preface/",
         "Civil Affairs/Military Government Public Health Activities: Preface",None,
         "U.S. Army Center of Military History / Army Medical Department history",None,
         "Preface names Roderick M. Engert on the later Army historical staff; identity context only",A),
    )]
    extra={}
    for r,(n,box,status,q,m,f,ctx) in EXTRA.items():
        p,=db.execute("""SELECT person_id FROM source_records JOIN person_source_links USING(source_record_id)
                         WHERE source_page=? AND source_row_number=?""",(PAGE,r)).fetchone()
        if db.execute("""SELECT source_adapter,outcome,sources_reviewed FROM research_attempts
                         WHERE person_id=? ORDER BY attempt_number""",(p,)).fetchall()!=[("loc","no_result",0)]:
            raise ValueError(f"Recheck the prior source history at {PAGE}/{r}.")
        extra[r]=(n,box,W,1,"ambiguous",status,None,m,"Box "+str(box)+": "+f,("army",*ctx),[])
    extra[30]=("Roderick M Engert",220,W,1,"high_confidence","occupation_only_found",["Roderick Morrison Engert"],
        "The uncommon printed name and nonshared field match a February 1944 Army entry. The obituary independently identifies the complete name, matching birth year and wartime Army/OSS service. The Army history independently credits the same name in the later military-historian role.",
        "Box 220: find Harrow entry and departure dates, initial Army posting and separate OSS appointment. Do not infer which school the 1944 card refers to or a civilian employer from attendance.",
        ("army","tech"),[
            result("harrow","Harrow School","Pupil","student","medium",C,
                "Earlier schooling reported; dates of attendance are not given","temporal_relation_uncertain",
                "Engert's obituary reports that he was educated at Harrow School in England.",
                "The February 1944 Army entry records a student category but does not identify a school. The obituary does not date Harrow attendance or establish that it immediately preceded Army or OSS service.",
                ("engert-obit",),("army","engert-army-history"),location=("Harrow",None,"United Kingdom")),
        ])
    orgs=[dict(key=P+"harrow",canonical_name="Harrow School",historical_name="Harrow School",
               organization_type="secondary school",sector="academia_and_research",city="Harrow",
               country="United Kingdom",normalization_notes="School attendance only; no employment or university affiliation inferred.")]
    partial=assemble(db,started,completed,docs,orgs,extra,prefix=P,reviewer=REVIEWER,page=PAGE)
    a=next(x for x in b["research_attempts"] if x["key"]==P+"attempt-30")
    u=next(x for x in b["person_updates"] if x["person_id"]==rows[30]["person_id"])
    additional=next(x for x in partial["research_attempts"] if x["key"]==a["key"])
    complete=next(x for x in partial["person_updates"] if x["person_id"]==u["person_id"])
    u.update(complete)
    a.update(research_notes=complete["identity_evidence"],next_action=complete["next_action"],
             query_text=a["query_text"]+" Harrow School, obituary and official corroboration of identity.",
             sources_reviewed=a["sources_reviewed"]+2)
    claim=next(x for x in b["claims"] if x["key"]==P+"30-category-claim")
    claim.update(identity_match_assessment=u["identity_evidence"],match_notes=u["identity_evidence"])
    for k in ("engert-obit","engert-army-history"):
        claim["sources"].append(dict(source_key=P+k,support_type="context_only"))
    for k in ("sources","organizations","affiliations","claims"):
        b.setdefault(k,[]).extend(partial[k])
    b["research_attempts"].extend(a for a in partial["research_attempts"] if a is not additional)
    b["person_updates"].extend(u for u in partial["person_updates"] if u is not complete)
    for at in b["research_attempts"]:
        r=int(at["key"].rsplit("-",1)[-1])
        if r in PRESS:
            at["last_error_redacted"]=f"{len(PRESS[r].split())} saved newspaper page request(s) inaccessible; not counted as inspected."
        if r in EXTRA:
            at.update(query_text=f"p. {PAGE}/{r}: "+EXTRA[r][3],rejection_reasons=EXTRA[r][4])
    for d in b["sources"]:
        d["access_date"]=DATE
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(22,10,12):
        raise ValueError("Recheck the count of reviewed originals, citations and Army decisions.")
    return b,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",x,state,reason,REVIEWER,b["bundle_version"]) for x,state,reason in decisions)
