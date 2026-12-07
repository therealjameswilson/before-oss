"""Record Box 746 with documentary paths separated from Army entry codes."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 746, "2026-12-07", "b1482-box746-"
OUT = ROOT / f"research/evidence-box746-closeout_batch-1482_{DATE}.json"
OLD=("evidence-page448-stevens-to-stewart-review_batch-916_2026-10-25.json",
     "evidence-page449-stewart-to-stiefel-review_batch-917_2026-10-26.json")
VERIFIED="verified_employer_found"
GRACE=("Ohio State's original minutes name Grace A. Stewart and explicitly link her geology appointment to leave "
       "for OSS work. The Geological Society memorial independently links Grace Anne Stewart of Ohio State to "
       "wartime OSS geography. Dack cites a same-initial OSS Map Intelligence termination file under a different "
       "box; check that catalog conflict rather than merging the holdings or assuming an exact file match.")
LEAVE=("Ohio State granted one year of unpaid leave effective October 1, 1944, specifically for OSS service. "
       "This supports Ohio State as the immediate civilian employer without supplying a resignation date or the day she reported.")
ARTHUR=("The nonshared field and initialized name identify the Arthur W. Stewart Jr. Army card. The Marion "
        "Military Institute archive gives the full name Arthur Walter Stewart Jr., a 1935 degree, and Army service "
        "as a painter. The art collections independently document his Alabama work and the Dixie Art Colony.")

# Indexed name, old identity/status, review identity/status, conclusion and next evidence.
ROWS={
    448:{
        23:("Mary E Stevens",U,ARCHIVE,U,ARCHIVE,
            "Exact initialized and wartime institutional searches supplied no independently matched work record for the first Box 746 filing.",
            "Get the signed full name and an independently dated employer or wartime posting."),
        24:("Rebecca B Stevens",U,ARCHIVE,U,ARCHIVE,
            "Neither the literal Army scan nor wartime name searches supplied a filing-specific work or posting match.",
            "Check signed middle name and prior workplace alongside the first appointment."),
        25:("Rowland P Stevens",U,ARCHIVE,U,ARCHIVE,
            "No initialized Army candidate or period employer could be tied to the index spelling. Alternate Roland or middle-name variants remain unverified.",
            "Find the signed spelling and service or civilian work records before assigning a variant."),
        26:("Alexander Stevenson",H,OCC,H,OCC,
            "One exact nonshared field distinguishes the April 1945 intake among five literal names. The professional occupation category identifies no position or employer.",
            "Seek the dated work history and original first OSS assignment; do not infer a profession within the category."),
        27:("Beatrice Ellen Stevenson",U,ARCHIVE,U,ARCHIVE,
            "The original middle name Ellen is printed in full. Neither the literal comparison nor wartime sources linked a dated earlier role.",
            "Find a signed appointment and corroborate a period workplace independently of same-name civil entries."),
        28:("Caroline S Stevenson",U,ARCHIVE,U,ARCHIVE,
            "The initialized name lacks a match in the bounded comparison or an independently dated work reference.",
            "Check the full signed middle name and a dated appointment or work reference."),
        29:("Chester Stevenson",U,ARCHIVE,U,ID,
            "A single literal Army lead lacks a protected-field link or independent wartime identity marker for the unnumbered filing.",
            "Get the signed middle name and corroborate any wartime posting or employer."),
        30:("Dorothy S Stevenson",U,ARCHIVE,U,ARCHIVE,
            "The initialized name was not matched to an independently dated appointment or workplace. Similar Stevens entries cannot supply the missing evidence.",
            "Check the signed surname and middle name, then seek contemporary work evidence."),
        31:("Harold R Stevenson",U,ARCHIVE,U,ID,
            "The exact protected comparison missed. Six initialized Army names remain with different intake evidence; no filing-specific corroboration selects one.",
            "Reread the original field and signed full name and corroborate a period unit or workplace."),
        32:("Thomas T Stevenson",U,ARCHIVE,U,ARCHIVE,
            "The literal Army scan missed. Contemporary results did not independently tie an appointment or earlier role to the filing.",
            "Find the signed full name and work or service chronology."),
        33:("Viola M Stevenson",U,ARCHIVE,U,ARCHIVE,
            "The initialized index name is not linked to a dated employer or first wartime appointment in the inspected material.",
            "Read signed names and original hiring papers before assigning a period namesake."),
        34:("Wayne J Stevenson",H,OCC,H,OCC,
            "The exact nonshared Army field dates September 1940 intake. The general office clerk category does not identify an organization.",
            "Locate a signed prior work statement and Army-to-OSS assignment records."),
        35:("Richard C Steward",H,OCC,H,OCC,
            "The original and exact Army match both support Steward, not Stewart. The decorators and window-dressers category does not name a store or client.",
            "Check period work references under the confirmed spelling and locate the wartime transfer order."),
        36:("Arthur W Stewart",H,OCC,H,OCC,ARTHUR,
            "Locate the later military orders before claiming a first OSS assignment and any dated contract before Army service."),
        37:("Charles L Stewart",H,OCC,H,OCC,
            "The exact nonshared field distinguishes the May 1943 intake from numerous literal names. The broad management category does not identify a named employer.",
            "Corroborate the employer and work dates in the signed application or a dated directory; verify the first duty assignment."),
        38:("Dean W Stewart",H,OCC,H,OCC,
            "The exact initialized name and field date March 1942 Army intake. A mail-carrier category does not prove employment by the U.S. Post Office.",
            "Seek a named organization from a dated employment or post office record independent of the category."),
        39:("Donald C Stewart",H,OCC,H,OCC,
            "The exact field distinguishes the July 1942 Army card among eleven literal names. The hotel and restaurant management category names no employer.",
            "Locate prior employment and Army posting evidence without choosing a particular business from the occupation code."),
        40:("Francis J Stewart",H,OCC,H,OCC,
            "The verified nonshared field and name date a July 1944 Army card. The broad guards and watchmen category gives no workplace or role specificity.",
            "Check the signed work statement, named employer and first wartime posting."),
        41:("George W Stewart",H,OCC,H,OCC,
            "An exact nonshared comparison distinguishes April 1942 intake among forty literal Army candidates. The farmer category does not identify a farm or establish self-employment.",
            "Find independent farm, employment and military records rather than assigning a common-name biography."),
        42:("Gordon Stewart",U,ARCHIVE,U,ID,
            "Two literal Army leads and the separately documented Gordon Matthews Stewart are not enough to identify the no-middle-name filing. No shared posting, identifier or dated work bridges this dossier.",
            "Read the signed full name and wartime posting and independently corroborate identity before attributing a career."),
        43:("Grace A Stewart",U,ARCHIVE,H,VERIFIED,GRACE,
            "Confirm the original personnel-file box reference and the signed OSS reporting date. The university minute dates leave, not resignation."),
        44:("Gretchen E Stewart",U,ARCHIVE,U,ARCHIVE,
            "Neither the literal Army search nor dated institutional references supplied a second identity marker or a named employer.",
            "Seek the full signed name and a dated civilian or military appointment."),
        45:("Harrison M Stewart",H,OCC,H,OCC,
            "The exact June 1943 Army card adds Jr. The suffix is a recorded variant, and the student category does not identify a school, degree or employer.",
            "Find a dated enrollment record and separate first wartime service or work evidence."),
        46:("Harvey S Stewart",H,OCC,H,OCC,
            "The exact nonshared Army card dates August 1942 intake. The public-service police category does not name a specific department, and indexed sergeant does not date an assignment.",
            "Find the police employer in a signed or official period record and verify the first OSS posting."),
    },
    449:{
        1:("Jack S Stewart",U,ARCHIVE,U,ID,
           "Two literal Army candidates lack an independent tie to the unnumbered filing. Neither their military dates nor occupations are attributed.",
           "Find signed full name, specific unit, and period geography or employment to distinguish the candidates."),
        2:("James R Stewart",U,ARCHIVE,U,ID,
           "The exact field comparison missed, and the literal-name search exceeded its cap. No truncated list is used to select an earlier role.",
           "Verify the signed whole name and field before narrowing to a unit, geography or occupation."),
        3:("John H Stewart",U,ARCHIVE,U,ID,
           "The literal-name band exceeded the cap; the unnumbered index filing has no second identifier to prioritize a candidate.",
           "Find a signed middle name plus branch and an independent period affiliation before interpreting candidate records."),
        4:("Joseph C Stewart",U,ARCHIVE,U,ID,
           "Eleven distinct literal Army records remain. None agrees on two file-specific identity markers for the indexed Joseph C.",
           "Check full signed middle name, wartime geography and unit before assigning a civilian or military role."),
        5:("Joseph E Stewart",H,OCC,H,OCC,
           "The exact field and initialized name identify one March 1943 card among nine literal Army results. Clerical coding does not name the employing firm.",
           "Find a dated employment statement and the first posted unit or OSS appointment."),
        6:("Margaret M Stewart",U,ARCHIVE,U,ARCHIVE,
           "The final Box 746 filing has no literal Army or independently dated period workplace match.",
           "Verify the signed full name and corroborate dated earlier employment or a wartime appointment."),
    },
}
PINS={
    (448,26):("030445","039",ENTRY),(448,34):("160940","105",ENTRY),
    (448,35):("090243","043",ENTRY),(448,36):("170741","004",ENTRY),
    (448,37):("290543","097",ENTRY),(448,38):("040342","128",ENTRY),
    (448,39):("170742","071",ENTRY),(448,40):("100744","261",ENTRY),
    (448,41):("280442","306",ENTRY),(448,45):("210643","992",ENTRY),
    (448,46):("240842","266",ENTRY),(449,5):("120343","105",ENTRY),
}
MISSES={(448,31),(449,2)}
LITERAL={(448,26):5,(448,29):1,(448,31):6,(448,34):1,(448,35):1,(448,36):3,
         (448,37):22,(448,38):1,(448,39):11,(448,40):3,(448,41):40,(448,42):2,
         (448,46):1,(449,1):2,(449,4):11,(449,5):9}
SATURATED={(449,2),(449,3)}
OCCS={
    (448,26):"alexander-stevenson",(448,34):"wayne-j-stevenson",(448,35):"richard-c-steward",
    (448,36):"arthur-w-stewart",(448,37):"charles-l-stewart",(448,38):"dean-w-stewart",
    (448,39):"donald-c-stewart",(448,40):"francis-j-stewart",(448,41):"george-w-stewart",
    (448,45):"harrison-m-stewart",(448,46):"harvey-s-stewart",(449,5):"joseph-e-stewart",
}
REFS={(448,36):("colony","foundation","portrait","mmi"),
      (448,42):("gordon",),(448,43):("board","faculty","gsa","ualberta","ags-history","dack")}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [x[:6] for x in rows]==[(pg,r,v[0],"SGT" if (pg,r)==(448,46) else "","","230/86/41/04")
                                    for pg,band in ROWS.items() for r,v in band.items()]
    assert len({x[7] for x in rows})==len(rows)==30
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    assert [x[11] for x in rows if x[:2]==(448,27)]==["Ellen"]
    plans,diag=plan(db,448,449,True)
    keys={x[6:8]:x[:2] for x in rows if x[6:8] in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]=="exact_eight_digit" for k in keys)
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    observed={}
    suffixes={(448,36):"STEWART ARTHUR W JR",(448,45):"STEWART HARRISON M JR"}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in observed
        assert c.alignment=="name_agrees"
        observed[r]=(c.entry_date_code,c.occupation_code,c.card_layout)
        if r in suffixes:
            assert c.army_name==suffixes[r]
        if r==(448,36):
            assert c.birth_year_code=="15"
    assert observed==PINS
    leads={}
    for i in (0,24):
        probes={f"{x[0]}/{x[1]}":NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[i:i+24]}
        leads.update(scan_name_leads_bounded(archive,probes))
    assert {k for k,v in leads.items() if v.saturated}=={f"{p}/{r}" for p,r in SATURATED}
    assert {k:len(v.leads) for k,v in leads.items() if v.leads}=={f"{p}/{r}":n for (p,r),n in LITERAL.items()}


def documents(old,page,prefix):
    i,a,t,_=official()
    docs=[
        dict(index_doc(i,prefix,page,min(ROWS[page]),BOX),
             locator=f"Printed p. {page}, "+("rows 23–46" if page==448 else "rows 1–6")),
        dict(a,key=prefix+"army",locator="Box 746 protected and initialized-name comparison; no protected values published"),
        dict(t,key=prefix+"tech",locator="Physical PDF images 44–46; Army intake, category and date fields"),
        dict(prior_item(old,"sources",f"army-codes-b{916 if page==448 else 917}"),key=prefix+"code"),
    ]
    if page!=448:
        return docs
    for k,key in (("colony","encyclopedia-alabama-arthur-stewart-b916"),
                  ("foundation","dixie-art-colony-arthur-stewart-b916"),
                  ("portrait","birmingham-museum-arthur-stewart-b916")):
        docs.append(dict(prior_item(old,"sources",key),key=prefix+k))
    for k,url,title,creator,repo,date,locator,grade in (
        ("board","https://trustees.osu.edu/sites/default/files/documents/2018/11/archived_minutes_1943-1946.pdf#page=388",
         "Ohio State University Board of Trustees, Record of Proceedings, 1943–1946",
         "The Ohio State University Board of Trustees","The Ohio State University Archives",None,
         "PDF image 388, printed p. 47, unpaid leave effective October 1, 1944; cf. image 76, 1943 appointment listing",A),
        ("faculty","https://earthsciences.osu.edu/earth-science-retrospective-grace-anne-stewart",
         "An Earth Science Retrospective: Grace Anne Stewart","The Ohio State University School of Earth Sciences",
         "The Ohio State University",None,"Faculty appointment, Canadian summer work and degrees; postwar retirement text differs internally",B),
        ("gsa","https://www.geosociety.org/documents/gsa/memorials/v02/Stewart-GA.pdf#page=3",
         "Memorial to Grace Anne Stewart","Edmund M. Spieker","Geological Society of America","1973",
         "PDF images 1–3, summer research, Ohio State appointment and wartime OSS geography",B),
        ("ualberta","https://www.ualberta.ca/en/earth-sciences/about-the-department/stewart-ga-speaker-series/about-grace-anne-stewart.html",
         "About Grace Anne Stewart","University of Alberta Department of Earth and Atmospheric Sciences","University of Alberta",
         None,"Biographical lead on degrees and earlier work; rely on the trustees for the wartime sequence",B),
        ("ags-history","https://ags.aer.ca/about-us/our-story/celebrating-100-years",
         "Celebrating 100 Years","Alberta Geological Survey","Alberta Energy Regulator",None,
         "Origin of the Scientific and Industrial Research Council of Alberta in 1921; chronology, not personal work evidence",B),
        ("dack","https://doi.org/10.11575/PRISM/27516",
         "Questioning the Past: The Fragebogen and Everyday Denazification in Occupied Germany",
         "William Mikkel Dack","University of Calgary","2016",
         "Footnote citing the Grace A. Stewart termination file, Entry 224, Box 724, and the OSS Map Intelligence Section",C),
        ("mmi","https://mmiarchivist.blogspot.com/2009/08/arthur-stewart-mmi-jc-35-world-renowned.html",
         "Arthur Stewart, MMI JC '35, World-Renowned Artist",None,"Marion Military Institute Archives","2009-08",
         "Opening paragraphs and 1934–1935 catalog photograph; degree and wartime painting assignment",B),
        ("gordon","https://books.google.com/books?id=y3ohEQAAQBAJ",
         "Spymaster: My Life in the CIA","Gordon Stewart","De Gruyter","2024",
         "Publisher description, Gordon Matthews Stewart; no file-specific bridge to the uninitialized index row",C),
    ):
        docs.append(source(prefix+k,url,title,creator,repo,date,locator,grade))
    return docs


def organizations(db):
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army-org",ARMY_ID),("ordnance","73886953-c611-5363-b627-575f199fa1d4"),
        ("osu","de52c90c-62bc-532e-a99e-a7d9ca019c09"),("uct","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        ("dixie","5ff8b974-76c0-5603-b741-2b7b6de2b7d5"),
    )]
    for k,n,sector,typ,city,region,country,note in (
        ("alberta","University of Alberta","academia_and_research","university","Edmonton","Alberta","Canada",
         "Degree-granting university; student status is distinct from summer research employment."),
        ("gsc","Geological Survey of Canada","federal_government","government geological survey","Ottawa","Ontario","Canada",
         "The early work at the National Museum is described as Geological Survey service; museum staff status is not inferred."),
        ("mmi-org","Marion Military Institute","academia_and_research","military college","Marion","Alabama","United States",
         "Cadet and degree evidence identifies study, not active military service or school employment."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,sector=sector,organization_type=typ,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    return orgs


def grace_roles():
    return [
        result("osu","Ohio State University","Associate Professor of Geology","employment","high",A,
               "Faculty from 1923; associate professor granted unpaid leave effective October 1, 1944",
               "explicit_immediate",
               "The Ohio State trustees granted Associate Professor Grace A. Stewart one year's leave specifically to serve with OSS in Washington.",
               LEAVE,("board","gsa"),("faculty","ualberta","dack"),start="1923",
               location=("Columbus","Ohio","United States"),immediate=True,last=True,field="named"),
        result(None,None,"Summer geological research in Alberta","professional_affiliation","medium",B,
               "Reported summers of 1919 and 1920; institutional relationship not established",EARLY,
               "The Geological Society memorial reports summer work in 1919 and 1920 under the name Research Council of Alberta.",
               "The named council's institutional history dates its formal origin to 1921. The earlier work is reported, but the "
               "legal employer or sponsoring body and terms are unverified; no precursor is assigned.",
               ("gsa","faculty"),("ags-history","ualberta"),start="1919",end="1920",location=(None,"Alberta","Canada")),
        result("gsc","Geological Survey of Canada","Summer geological research","government_assignment","high",B,
               "Summers of 1921 and 1922; the memorial also reports another summer around 1928",EARLY,
               "The Geological Society memorial and Ohio State's retrospective place Stewart with the Geological Survey of Canada in the summers of 1921 and 1922.",
               "Documented seasonal research, not continuous employment or a confirmed National Museum payroll post.",
               ("gsa","faculty"),("ualberta",),start="1921",end="1922",location=("Ottawa","Ontario","Canada")),
        result("alberta","University of Alberta","Geology student","student","high",B,
               "Bachelor's degree in 1918 and master's in 1920; first enrollment date unstated",EARLY,
               "The University of Alberta records Stewart's geology degrees in 1918 and 1920.",
               "Degrees establish earlier study, not university employment.",
               ("ualberta","gsa"),("faculty",),location=("Edmonton","Alberta","Canada")),
        result("uct","University of Chicago","Doctoral student in paleontology","student","high",B,
               "Doctoral degree received in 1922; start date unstated",EARLY,
               "The Geological Society memorial and both university accounts record Stewart's doctoral work at Chicago.",
               "The doctorate establishes a student affiliation, not employment by the university.",
               ("gsa","faculty"),("ualberta",),location=("Chicago","Illinois","United States")),
    ]


def roles(page,r):
    if (page,r)==(448,43):
        return grace_roles()
    if (page,r) not in PINS:
        return []
    date=historical_entry_date(PINS[page,r][0])
    early="documented_prewar" if date<"1942-06-13" else OPEN
    out=[result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                "Dated Army intake record; the first OSS appointment is not stated",early,
                f"The matched Army record dates intake to {date}.",
                "The dated intake does not identify the first posted unit, civilian work departure date or OSS transfer.",
                ("army","tech"),start=date)]
    if (page,r)!=(448,36):
        return out
    out.extend([
        result("mmi-org","Marion Military Institute","Cadet and associate degree student","student","high",B,
               "Cadet in the 1934–1935 catalog; degree in 1935",EARLY,
               "The Marion Military Institute archive identifies Arthur Walter Stewart Jr. as a cadet and 1935 associate-degree graduate.",
               "Earlier student affiliation; the school catalog photo does not establish military active duty or a paid position.",
               ("mmi",),("army",),location=("Marion","Alabama","United States")),
        result("ordnance","Army ordnance department","Painter in the Army ordnance department","military_assignment","medium",B,
               "Reported wartime role; unit and exact dates unstated",OPEN,
               "The school archive reports Arthur Stewart served as a painter in the Army ordnance department during the war.",
               "The reported role is consistent with the exact 1941 Army entry. The source does not date the assignment or place it immediately before OSS.",
               ("mmi",),("army",)),
    ])
    return out


def revise(b,old,page,prefix):
    def edit(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))
    for (pg,r),stem in OCCS.items():
        if pg!=page:
            continue
        batch=916 if pg==448 else 917
        date=historical_entry_date(PINS[pg,r][0])
        edit("affiliations",f"{stem}-occupation-b{batch}",relationship_type="student" if r==45 else "unknown",
             end_date=None,date_precision=f"Army card dated {date}; civilian work and enrollment dates unstated",
             research_notes=ROWS[pg][r][6])
        edit("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,
             temporal_assessment="The Army record date is not a civilian work end, enrollment end, or OSS reporting date.",
             sources=[dict(source_key=prefix+"army"),dict(source_key=prefix+"code"),
                      dict(source_key=prefix+"tech",support_type="context_only")])
    if page==448:
        edit("affiliations","arthur-w-stewart-dixie-art-colony-b916",organization_key=P+"dixie",
             date_precision="Participation documented beginning in 1936; end date unknown",end_date=None,
             research_notes="Dixie Art Colony participation is documented, not payroll or a last civilian job.")
        edit("claims","other-pre-oss-arthur-stewart-dixie-art-colony-b916",evidence_excerpt=None,
             identity_match_assessment=ARTHUR,match_notes=ARTHUR,
             sources=[dict(source_key=prefix+k) for k in ("colony","foundation")]
                     +[dict(source_key=prefix+k,support_type="context_only") for k in ("portrait","mmi","army")])


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    base={}
    for page,rows in ROWS.items():
        prefix=f"{P}p{page}-"
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],
                  ["Grace Anne Stewart"] if (page,r)==(448,43) else None,v[5],f"Box {BOX}: {v[6]}",
                  ("army",*REFS.get((page,r),()),*(("tech","code") if (page,r) in OCCS else ())),roles(page,r))
               for r,v in rows.items()}
        b=assemble(db,started,completed,documents(old,page,prefix),[],cases,prefix=prefix,page=page,access_date=DATE,
                   reviewer="Before OSS Box 746: dated employer, education and Army intake evidence")
        for a in b["affiliations"]:
            if a["organization_key"]:
                a["organization_key"]=P+a["organization_key"][len(prefix):]
        next(d for d in b["sources"] if d["key"]==prefix+"code")["access_date"]=prior_item(
            old,"sources",f"army-codes-b{916 if page==448 else 917}")["access_date"]
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            a.update(query_text=f'"{v[0]}": printed p. {page} row {r}; bounded Army name and eligible field comparison, '
                     "institutional and earlier-work evidence where applicable.",
                     query_variant_type="box746_documentary_review",rejection_reasons=v[5],
                     candidate_sources_rejected=int((page,r) in {
                         (448,26),(448,29),(448,31),(448,37),(448,39),(448,40),(448,41),
                         (448,42),(448,43),(449,1),(449,2),(449,3),(449,4),(449,5)}))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                       (u["person_id"],)).fetchone()
            if (page,r) in OCCS:
                a["sources_reviewed"]-=1  # inherited codebook reading
        revise(b,old,page,prefix)
        for k,v in b.items():
            if isinstance(v,list):
                base.setdefault(k,[]).extend(v)
            else:
                base[k]=v
    base.update(bundle_version=P+"v1",organizations=organizations(db))
    EvidenceBundle.model_validate(base)
    return base


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
