"""Review Box 750; preserve separate filings and date archival leads precisely."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan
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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 750, "2026-12-07", "b1486-box750-"
OUT = ROOT / f"research/evidence-box750-closeout_batch-1486_{DATE}.json"
OLD = ("evidence-page450-isabel-stokes-to-franklin-stone-review_batch-920_2026-10-26.json",
       "evidence-page451-franz-stone-to-william-stoppe-review_batch-921_2026-10-26.json")
TEMP = "needs_temporal_review"
FRANZ = ("The OPM caption names Franz T. Stone, special adviser in its Tools Section. The December 1945 OSRD report's "
         "distribution sheet names Dr. Franz Stone at the OSS address. A distribution label compiled with a report dated after "
         "OSS closed is not an appointment record, and neither source discriminates between the two identical printed lines.")
KIRK = ("Scholarly archival studies reproduce the exact initialized name and the July 1, 1942 letter reference, and identify "
        "Stone as a wartime OSS geographer. Pan American Airways supplied research materials, not evidence of a job. The "
        "University of Wisconsin Regents place its professorship after the war, and a reference to Naval Reserve service "
        "does not date the naval assignment or order it before OSS.")
OSCAR = ("The architect of this distinctive name had dated partnerships and government-client contracts, but no signed "
         "record yet ties him to this OSS filing. His separately reported 1943 military-government application does not "
         "establish commissioning or OSS employment. The two early practices remain private candidate affiliations.")

# Name, prior identity/status/attempt count, resulting identity/status, assessment, next step.
ROWS = {
    450:{
        43:("Everett L Stone",U,ARCHIVE,3,U,ARCHIVE,"Neither Army literal search nor wartime names and period work references supplied a corroborated identity.","Get his signed full name and work statement; match a dated job with an independent place or service marker."),
        44:("Frank D Stone",AMB,ARCHIVE,4,AMB,ID,"The padded search missed. Three literal candidates include the exact match belonging to the adjacent filing; this row has a different protected field.","Compare both signed personnel jackets with the distinct fields before assigning a work or service record."),
        45:("Frank D Stone",H,ARCHIVE,3,H,TEMP,"Only this row agrees with the nonshared January 1943 Army field. Grade is not safely interpretable and the civilian code 993 supplies no employer or occupation.","Locate the first posting and OSS appointment orders and a signed work statement; do not attach the neighboring row."),
        46:("Franklin M Stone",U,ARCHIVE,3,U,ARCHIVE,"The initialized search and literal Army comparison did not support a specific wartime work history. The two Frank D Stone filings are not alternate forms of this name.","Recover full signed middle name and compare dated pre-service employment or initial unit records."),
    },
    451:{
        1:("Franz T Stone",AMB,ID,3,AMB,ID,FRANZ,"Compare both Box 750 jackets and the earlier OPM appointment correspondence in RG 179; ask whether the OSRD distribution namesake is the same person."),
        2:("Franz T Stone",AMB,ID,3,AMB,ID,FRANZ,"Compare the second jacket directly against the first and the signed OPM appointment before attributing either chronology."),
        3:("George Stone",U,ARCHIVE,3,U,ID,"Six literal Army leads include a postwar entry. The uninitialized name does not support picking one military or civilian record.","Recover a full signed name plus at least two independent markers such as dated first assignment, branch or birthplace."),
        4:("Harry L Stone",U,ARCHIVE,4,U,ID,"Seven literal cards include both wartime and post-OSS dates. No protected or personnel-file bridge selects an intake or earlier occupation.","Verify signed middle name, first unit and employer with two independent sources."),
        5:("Jack W Stone",U,ARCHIVE,3,U,ID,"The padded field missed. Four literal Army candidates include a separate 1946 entry; none is attributed to the indexed record.","Verify the original protected field, signed name and dated wartime branch before considering a literal lead."),
        6:("Katherine T Stone",U,ARCHIVE,3,U,ARCHIVE,"The T initial is clear in the image. Searches did not substantiate a dated role or establish that the other unnumbered Katherine Stone filing is the same person.","Obtain signed middle name and dated hiring context from this filing and compare the separate D record without merging."),
        7:("Katherine D Stone",U,ARCHIVE,3,U,ARCHIVE,"The D initial is clear in the image. No independent wartime record identifies this filing's prior work.","Use the full signed middle name and first appointment to search for a documented employer; keep Katherine T separate."),
        8:("Kenneth S Stone",U,ARCHIVE,3,U,ID,"One July 1942 literal intake has no independent wartime bridge to the unnumbered filing.","Confirm signed name and first service locality or unit before attributing the candidate's work category."),
        9:("Kirk H Stone",H,ARCHIVE,3,H,TEMP,KIRK,"Request the initial appointment in Box 750, the July 1942 letter in RG 226 Entry 1, and any dated Navy commission or earlier departmental payroll. Do not backdate the 1947 faculty appointment."),
        10:("Martin R Stone",U,ARCHIVE,3,U,ID,"A January 1944 literal Army candidate lacks a signed match or independent work evidence. Its code 992 supplies no named job.","Compare the original signed dating and unit with the candidate first; find a dated employer independently."),
        11:("Norman Stone",U,ARCHIVE,3,U,ID,"The protected field returns a wholly different name. Six separate literal Army hits do not resolve the discrepancy and none is adopted.","Check the original field before any correction. Use signed middle name, wartime assignment and one more corroborating identifier."),
        12:("Orville C Stone",U,ARCHIVE,3,U,ARCHIVE,"The initialized and Army literal searches did not identify a plausible documented earlier job or unit for this person.","Use signed full name and first dated personnel action before distinguishing external employment records."),
        13:("Stone Stone",U,ARCHIVE,3,U,ARCHIVE,"The repeated name is printed in the separate last-name and first-name columns. The research did not establish a correction, an alias, or an independent workforce record.","Inspect the folder's original name and signature, then look for earlier employment. Do not expand or correct the index by guesswork."),
        14:("Ward S Stone",U,ARCHIVE,3,U,ID,"The padded field missed; a literal September 1941 candidate does not verify the protected field or an earlier workplace.","Compare the signed personnel record to the dated card; do not attach the occupation by name alone."),
        15:("William M Stone",U,ARCHIVE,3,U,ID,"Ten literal candidates include a 1946 intake and a 1942 Reserve accession. Neither an accession nor a name alone establishes an active posting or an employer.","Recover signed full name and two independent markers, then identify dated orders and workplace evidence."),
        16:("Donna M Stoner",U,ARCHIVE,3,U,ARCHIVE,"The initialized record did not bridge to a wartime directory, military card or earlier job. Different given names and initials are not adopted as aliases.","Request the signed middle name and first appointment and use an earlier employer's dated records if named."),
        17:("James B Stoner",U,ARCHIVE,3,U,ID,"The captain's grade is printed. One literal August 1942 Army intake does not link to the unnumbered captain or supply the commission or service chronology.","Seek branch, commission and signed posting orders before attributing the literal candidate's earlier civilian work."),
        18:("Edna F Stonesifer",U,ARCHIVE,3,U,ARCHIVE,"A Supreme Court entry records the exact initialized name. The underlying civil opinion establishes litigation context, not a wartime appointment, professional role or identity bridge.","Find a signed OSS application and dated civilian work evidence before assigning the court candidate."),
        19:("Catherine J Stonitsch",U,ARCHIVE,3,U,ARCHIVE,"Name variants and the Army literal comparison did not yield a matching wartime institutional record. Other people with this surname in naturalization and military records do not identify this filing.","Find signed spelling and first appointment. Do not infer nationality, branch or employer from surname alone."),
        20:("Oscar Stonorov",AMB,ID,3,AMB,ID,OSCAR,"Compare Box 750 signed biographical statements with AHC collection 4375, Box 51 folders 18 and 21 and Box 20 partnership and contract records; seek a direct wartime service or application link."),
    },
}
EXACT={(450,45),(451,11)}
PAD={(450,44),(451,5),(451,14)}
LITERAL={(450,44):3,(450,45):3,(451,3):6,(451,4):7,(451,5):4,(451,8):1,(451,10):1,(451,11):6,
         (451,14):1,(451,15):10,(451,17):1}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
        s.archive_location,s.source_record_id,p.person_id,p.identity_status,s.last_name,s.first_name,
        s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert len(rows)==len({x[7] for x in rows})==24
    assert [x[:6] for x in rows]==[(pg,r,v[0],"Capt" if (pg,r)==(451,17) else "","","230/86/41/05")
                                   for pg,band in ROWS.items() for r,v in band.items()]
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=451 AND source_row_number=21").fetchone()==(751,)
    assert rows[1][13]!=rows[2][13] and rows[1][13] and rows[2][13]
    plans,diag=plan(db,450,451,True)
    keys={x[6:8]:x[:2] for x in rows}
    assert {keys[k] for k in diag if k in keys}==EXACT|PAD
    assert all(not d["shared_identifier"] and d["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if keys[k] in PAD else "exact_eight_digit") for k,d in diag.items() if k in keys)
    selected={n:[v for v in group if (v.source_record_id,v.person_id) in keys] for n,group in plans.items()}
    found={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in found
        found[r]=(c.entry_date_code,c.occupation_code,c.alignment,c.card_layout)
    assert found=={(450,45):("060143","993","name_agrees",ENTRY),(451,11):("220243","682","name_conflict",ENTRY)}
    hits=scan_name_leads_bounded(archive,{x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows})
    assert not any(v.saturated for v in hits.values())
    assert {k:len(v.leads) for k,v in hits.items() if v.leads}==LITERAL


def documents(old,page,p):
    idx,army,tech,_=official()
    docs=[dict(index_doc(idx,p,page,min(ROWS[page]),BOX),locator="Printed p. 450 rows 43–46" if page==450 else "Printed p. 451 rows 1–20"),
          dict(army,key=p+"army",locator="Box 750 exact, padded and literal comparisons; protected fields omitted"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; Army date, card type and occupation fields")]
    if page==450:
        docs.append(dict(prior_item(old,"sources","army-codes-b920"),key=p+"code"))
        return docs
    inherited={"opm":"loc-opm-franz-stone-b921","opm-history":"nara-opm-history-b921","osrd":"loc-osrd-franz-stone-b921",
               "barnes-crampton":"barnes-crampton-kirk-stone-b921","sedaag":"sedaag-kirk-stone-b921"}
    fragments={"osrd":"#page=4","barnes-crampton":"#page=2","sedaag":"#page=3"}
    for k,v in inherited.items():
        d=prior_item(old,"sources",v)
        docs.append(dict(d,key=p+k,stable_url=d["stable_url"]+fragments.get(k,"")))
    docs.extend(source(p+k,url,title,author,publisher,date,loc,quality) for k,url,title,author,publisher,date,loc,quality in (
        ("barnes","https://blogs.ubc.ca/trevorbarnes/files/2015/01/PAPER_Geographical_Intelligence.pdf#page=17",
         "Geographical Intelligence: American Geographers and Research and Analysis in the Office of Strategic Services 1941–1945",
         "Trevor J. Barnes","Journal of Historical Geography; author's university-hosted copy","2006-01",
         "Vol. 32 no. 1, pp. 149–168, especially notes 30 and 65 on Stone's wartime assignments and correspondence",C),
        ("regents","https://www.wisconsin.edu/regents/download/meeting_materials/2002/october/october.pdf#page=66",
         "University of Wisconsin System Board of Regents agenda, October 2002",None,"University of Wisconsin System Board of Regents","2002-10",
         "PDF image 66, Kirk H. Stone fund item; faculty dates 1947–1965, not pre-OSS",A),
        ("stone-article","https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-8306.1979.tb01233.x",
         "Geography's Wartime Service","Kirk H. Stone","Annals of the Association of American Geographers","1979-03",
         "Vol. 69 no. 1, pp. 89–96; publisher metadata and accessible introduction, not dated induction evidence",C),
        ("navy-context","https://www.sciencedirect.com/topics/social-sciences/military-science",
         "Military and Geography","Matthew Farish","International Encyclopedia of Human Geography, vol. 7 / Elsevier","2009",
         "Publisher's chapter excerpt, The World Wars; identifies Stone as an OSS and Naval Reserve veteran without dates",C),
        ("scotus","https://www.govinfo.gov/content/pkg/USREPORTS-325/pdf/USREPORTS-325-BackMatter-7.pdf#page=31",
         "Stonesifer et vir v. Swanson et al., Executors, et al.","Supreme Court of the United States","United States Reports / Government Publishing Office","1945-06-18",
         "325 U.S. 880, case no. 1284; citation to Circuit opinion",A),
        ("stonesifer-opinion","https://www.flexlaw.co/case/1137057/1945-stonesifer-v-swanson-146-f-2d-671",
         "Stonesifer v. Swanson, 146 F.2d 671",None,"United States Court of Appeals for the Seventh Circuit; public opinion copy","1945-01-04",
         "Nos. 8546, 8547; civil litigation context does not establish employment",A),
        ("scotus-journal","https://www.supremecourt.gov/pdfs/journals/scannedjournals/1945_journal.pdf#page=32",
         "Journal of the Supreme Court of the United States, October 8, 1945",None,"Supreme Court of the United States","1945-10-08",
         "Printed p. 28; no. 1284 uses Edna F. Stonesifer's initialized name",A),
        ("caramellino","https://eahn.org/wp-content/uploads/2021/10/EAHN2012-Brussels-Proceedings.pdf#page=527",
         "Oskar Stonorov's Idea of Architecture as an ‘Art of Togetherness’ (1920s–1940s)","Gaia Caramellino",
         "European Architectural History Network, Second International Meeting proceedings","2012",
         "Printed pp. 523–527, especially notes 15, 21, 27–33; architects' partnership agreements, government-client contracts and separate military-government application",C),
        ("archive-west","https://archiveswest.orbiscascade.org/ark:/80444/xv927849","Oscar Stonorov papers",None,
         "American Heritage Center, University of Wyoming / Archives West",None,"Collection 4375; Box 20 partnership and contract documents; Box 51, folders 18 and 21",B),
        ("moma","https://www.moma.org/documents/moma_catalogue_3358_300062025.pdf#page=125","Built in USA: 1932–1944",None,
         "Museum of Modern Art","1944","PDF image 125; Kahn chronology names the wartime partnerships",C),
        ("oil-permit","https://ens.lacity.org/clk/rmdroot/clkrmdroot325980329_12102012.pdf#page=31","Los Angeles City Council subject index: oil drilling",None,
         "City of Los Angeles, Office of the City Clerk",None,"PDF image 31; same-name permit lead, no documented employer or filing tie",A),
        ("third","https://patents.google.com/patent/US3482652A/en","U.S. Patent 3,482,652",None,
         "U.S. Patent Office; public facsimile via Google Patents","1969-12-09","Title page; Franz T. Stone III, later Columbus patent, not evidence for the wartime adviser",A),
    ))
    return docs


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    merged={}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        docs=documents(old,pg,p)
        organizations=([existing_org(db,p+"army-org",ARMY_ID)] if pg==450 else [prior_item(old,"organizations",k)
                       for k in ("opm-b921","stonorov-kahn-b921")])
        if pg==451:
            organizations.append(dict(key=p+"kastner",canonical_name="Kastner & Stonorov",historical_name="Kastner & Stonorov",
                                      organization_type="architectural practice",sector="self_employed",city="Philadelphia",
                                      state_or_region="Pennsylvania",country="United States",
                                      normalization_notes="Separate 1930s practice. Partnership cited in the architect's papers; no claim assigned to the OSS row."))
        refs={45:("code","tech")} if pg==450 else {1:("opm","opm-history","osrd","oil-permit","third"),2:("opm","opm-history","osrd","oil-permit","third"),
            5:("tech",),9:("barnes-crampton","sedaag","barnes","regents","stone-article","navy-context"),11:("tech",),
            18:("scotus","scotus-journal","stonesifer-opinion"),20:("caramellino","archive-west","moma")}
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box 750: {v[7]}",("army",*refs.get(r,())),[]) for r,v in rows.items()}
        if pg==450:
            cases[45][-1].append(result("army-org","U.S. Army","Army intake; posting and OSS sequence not established","military_assignment","medium",A,
                "January 6, 1943 intake; first posting and OSS date unknown",OPEN,
                "The Army card identified by this filing's nonshared field dates the intake to January 6, 1943.",
                "The card does not place the Army record immediately before OSS, identify an employer or support an exact military grade. No evidence is assigned to the adjacent filing.",
                ("army","tech"),("code",),start="1943-01-06"))
        b=assemble(db,started,completed,docs,organizations,cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS Box 750: duplicate and archival evidence review")

        def edit(table,key,**updates):
            b[table].append(dict(prior_item(old,table,key),**updates))

        def cite(*keys,context=()):
            return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]

        if pg==450:
            next(x for x in b["sources"] if x["key"]==p+"code")["access_date"]="2026-10-26"
            edit("claims","identity-frank-d-stone-row45-b920",match_notes=rows[45][6],sources=cite("index","army",context=("tech","code")))
        else:
            for r in (1,2):
                edit("affiliations",f"franz-stone-row{r}-opm-b921",research_notes=FRANZ)
                edit("claims",f"identity-franz-stone-row{r}-b921",evidence_excerpt=None,identity_match_assessment=FRANZ,match_notes=FRANZ,
                     temporal_assessment="The December 1945 distribution label is not a date of recruitment or proof of an active OSS appointment.",
                     sources=cite("index","osrd",context=("opm",)))
                edit("claims",f"prewar-franz-stone-row{r}-opm-b921",evidence_excerpt=None,match_notes=FRANZ,
                     sources=cite("opm",context=("opm-history","osrd")))
            edit("claims","identity-kirk-stone-b921",evidence_excerpt=None,identity_match_assessment=KIRK,match_notes=KIRK,
                 sources=cite("index","barnes-crampton","barnes",context=("sedaag","regents","navy-context")))
            edit("claims","identity-oscar-stonorov-candidate-b921",identity_match_assessment=OSCAR,match_notes=OSCAR,
                 sources=cite("index",context=("archive-west","caramellino","moma")))
            edit("affiliations","oscar-stonorov-kahn-candidate-b921",date_precision="Early 1940s agreements; individual OSS date unknown",
                 immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,research_notes=OSCAR)
            edit("claims","prewar-oscar-stonorov-kahn-candidate-b921",match_notes=OSCAR,
                 temporal_assessment="Agreement evidence dates the work but not any transition to OSS; client funding is not employment.",
                 sources=cite("caramellino",context=("archive-west","moma")))
            aid=p+"20-kastner"
            pid=b["person_updates"][-1]["person_id"]
            b["affiliations"].append(dict(key=aid,person_id=pid,organization_key=p+"kastner",organization_name_as_found="Kastner & Stonorov",
                role_title="Architectural partner (unresolved candidate)",relationship_type="self_employment",start_date="1934-03-01",
                date_precision="Partnership agreement cited March 1, 1934; employment and OSS sequence not assigned",
                city="Philadelphia",state_or_region="Pennsylvania",country="United States",pre_oss_temporal_basis=EARLY,
                identity_confidence=AMB,claim_confidence="low",source_quality=C,publication_status="withheld_low_confidence",research_notes=OSCAR))
            b["claims"].append(dict(key=aid+"-claim",person_id=pid,affiliation_key=aid,claim_type="other_pre_oss_affiliation",
                claim_text="The architectural candidate signed the 1934 agreement with Alfred Kastner; assignment to this index row is not established.",
                evidence_paraphrase="Caramellino cites the March 1, 1934 partnership agreement in the Stonorov papers (Box 20, folder 8).",
                identity_match_assessment=OSCAR,temporal_assessment="The instrument predates OSS; it does not establish the indexed person's role or the final employer.",
                source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",match_notes=OSCAR,
                sources=cite("caramellino",context=("archive-west",))))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{v[0]}": printed p. {pg} row {r}; exact and literal Army comparison when available; wartime identity and pre-OSS work or assignment review.',
                     query_variant_type="box750_documentary_review",rejection_reasons=v[6],
                     candidate_sources_rejected=int((pg,r)==(450,44) or pg==451 and r in {1,2,3,4,5,8,9,10,11,14,15,17,18,19,20}))
        for k,v in b.items():
            if isinstance(v,list):
                merged.setdefault(k,[]).extend(v)
            else:
                merged[k]=v
    merged["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(merged)
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
