"""Recheck Box 722 identities and historical Army card classifications."""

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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 722, "2026-12-06", "b1458-box722-"
OUT = ROOT / f"research/evidence-box722-closeout_batch-1458_{DATE}.json"
EVERETT = ("The exact nonshared protected field agrees with the name on row 38. The Army card dates reserve entry and "
           "records an automobile-manufacturing grouping. Row 39 has a different protected field and a different-name hit; "
           "it does not corroborate this record.")
CONFLICT = ("The exact comparison for row 39 returns an Army card with an incompatible given name. "
            "No occupation, reserve record or personal data from that card or from row 38 are assigned to this filing.")
GLENNARD = ("The exact uncommon name and protected field agree on the Army entry card. The Department of Veterans Affairs "
            "memorial independently supports the wartime service and matching birth year. The sales category does not identify "
            "a company or product, and later same-name results cannot be used as evidence of earlier work.")
FOY = ("Contemporary city directories give a dated occupation for one same-name candidate, but there is no independent bridge "
       "to this OSS filing. The directory run distinguishes two people of the same name. Do not attribute the workplace.")
HORATIO = ("Columbia documents a professor named Horatio Smith; another institutional source identifies him as Horatio Elwin "
           "Smith. The E initial does not agree with the indexed B. Columbia identifies a different professor as the OSS participant; "
           "the Columbia career is not assigned to this filing.")

# Printed forename and middle field, old disposition, identity, new
# disposition, row-specific evidence and archival follow-up, sources.
ROWS = {
    (433,26): ("Edith B",ARCHIVE,U,ID,"The identically named Box 721 row is filed separately. Three literal Army candidates lack a protected link to either jacket.",
               "Request both jackets from their printed locations and compare signed work and identity records.",()),
    (433,33): ("Elizabeth",ARCHIVE,U,ID,"Two bounded Army literal hits do not independently identify the bare-name filing or connect it to row 34.",
               "Find signed full name and dated recruiting institution or locality before matching a namesake.",()),
    (433,34): ("Elizabeth H",ARCHIVE,U,ID,"One literal Army lead has no protected field to test. Similar Elizabeth Smith biographies do not establish a dated employer for this filing.",
               "Check signed middle name, service branch and work history.",()),
    (433,35): ("Elmer E",ARCHIVE,U,ID,"The common name produced 31 literal comparisons. None is supported by a protected field or a second independent index identifier.",
               "Check original birthplace or middle name and earlier assignment before screening candidates again.",()),
    (433,36): ("Ethel F",ARCHIVE,U,ID,"The Ethel and initial searches yielded three literal Army leads without a protected match or independently linked employer.",
               "Obtain full name and dated initial assignment or employment.",()),
    (433,37): ("Eugene H",OCC,H,OCC,"The exact nonshared protected field distinguishes one Army intake from many literal names. The civilian grouping covers aircraft manufacture without naming a company.",
               "Identify the aircraft workplace and any intervening assignment before OSS.",()),
    (433,38): ("Everett H",OCC,H,OCC,EVERETT,"Find the actual automobile employer, active-duty orders and first posting. Compare both original jackets.",()),
    (433,39): ("Everett H",ID,"conflicting",ID,CONFLICT,"Inspect both original jackets and corroborate the printed field with an independent signature or duty record.",()),
    (433,40): ("F T",ARCHIVE,U,ARCHIVE,"The printed fields are F and T. The initials give no reliable expansion, literal candidate or earlier employer.",
               "Read the signed full name before any expanded initials search.",()),
    (433,41): ("Florence M",ARCHIVE,U,ID,"Two literal Army leads have no protected linkage. General namesake results do not locate a dated employer.",
               "Obtain full middle name and an initial posting or work statement.",()),
    (433,42): ("Foy E",ARCHIVE,U,ID,FOY,"Compare the signed identity and geographic history with the two directory subjects. Keep the oil-trade lead private until corroborated.",
               ("moultrie37","moultrie39","moultrie51")),
    (433,43): ("Frank R",ARCHIVE,U,ID,"The literal Army search returned 38 leads. The index has no protected field, rank or corroborating identifier for choosing among them.",
               "Find the signed middle name plus two independent period clues.",()),
    (433,44): ("Fulton E",ARCHIVE,U,ID,"The one literal Army lead is a name-only result. Neither the indexed row nor related name searches establish a dated workplace.",
               "Obtain a signed name and employment or assignment history before using the card.",()),
    (433,45): ("Glennard L",OCC,H,OCC,GLENNARD,"Find the named sales employer and first duty or assignment orders. Keep the later service and same-name athlete separate.",
               ("va","emu")),
    (433,46): ("Gordon M",ARCHIVE,U,ID,"Eleven literal Army leads remain unverified. A similar published OSS biography uses a different full name; no work is attributed from it.",
               "Compare signed middle name, age range and first duty before accepting any candidate.",()),
    (434,1): ("Harley E",ARCHIVE,U,ID,"Three literal Army leads lack a protected identification and no documented earlier employer is linked.",
              "Check signed identity and recruiting circumstances against wartime records.",()),
    (434,2): ("Harrison V",ARCHIVE,U,ID,"One literal Army lead is uncorroborated. Modern journalism by a same-given-name author is not evidence about this filing.",
              "Find signed middle name and a first service or employer reference.",()),
    (434,3): ("Harry B",OCC,H,OCC,"The exact protected field identifies the Army intake despite 30 literal names. The miscellaneous civilian code indicates no particular occupation or company.",
              "Find the signed work history and early posting rather than narrowing the code to a job.",()),
    (434,4): ("Harry P",ARCHIVE,U,ID,"Fifteen literal Army names have no protected field against which to compare. Do not borrow Harry B Smith's record.",
              "Compare original signed middle name, locality and prior employment.",()),
    (434,5): ("Helen E",ARCHIVE,U,ID,"Four literal leads lack a protected or independently verified match. Preserve the separate initialed filing.",
              "Find the original service application and earlier work or institution.",()),
    (434,6): ("Helen L",ARCHIVE,U,ID,"Five literal leads are unlinked. No source establishes a named workplace for this Helen L filing.",
              "Obtain signed full name and an independent wartime identifier.",()),
    (434,7): ("Helen A",ARCHIVE,U,ID,"Three literal leads do not identify this person. The other Helen entries have different printed initials and cannot supply her occupation.",
              "Verify signed name and first appointment separately from the other Helen records.",()),
    (434,8): ("Henry G",ARCHIVE,U,ID,"Twenty-six literal matches and no protected field make this a common-name filing. Henry N's Army employer grouping is unrelated.",
              "Find signed information and two corroborators before selecting a Henry Smith record.",()),
    (434,9): ("Henry N",OCC,H,OCC,"The exact protected field distinguishes his Army intake. The financial-institution clerical category identifies neither a specific bank nor a particular job title.",
              "Check the name of the institution and obtain his first assignment or OSS orders.",()),
    (434,10): ("Henry E",ARCHIVE,U,ID,"The bounded literal probe saturates. The initial E is explicit; do not infer the identity from the adjacent Henry G or Henry N entries.",
               "Resolve the full middle name, contemporary locality and service branch from the original jacket.",()),
    (434,11): ("Horace E",ARCHIVE,U,ID,"The comparison-only padded field misses. Thirteen literal leads cannot establish an employer or validate the printed service field.",
               "Check the original unpadded field and signed name before testing comparable civilian records.",()),
    (434,12): ("Horatio B",ARCHIVE,U,ARCHIVE,HORATIO,"Find the signed full name and wartime assignment. Do not attach the differently initialized Columbia professor's career.",
               ("columbia","mla")),
}
CARDS = {
    (433,37): ("name_agrees","030142","503",ENTRY,"SMITH EUGENE H",174,"Aircraft-building occupations, not elsewhere classified"),
    (433,38): ("name_agrees","280742","902",RES,"SMITH EVERETT H",174,"Automobile-manufacturing occupations, not elsewhere classified"),
    (433,39): ("name_conflict","210842","781",RES,None,None,None),
    (433,45): ("name_agrees","011042","185",ENTRY,"SMITH GLENNARD L",175,"Sales agents, except to consumers"),
    (434,3): ("name_agrees","041043","789",ENTRY,"SMITH HARRY B",175,"Miscellaneous occupations, not elsewhere classified"),
    (434,9): ("name_agrees","030342","106",ENTRY,"SMITH HENRY N",171,"Financial institution clerks, not elsewhere classified"),
}
SLUG = {(433,37):"eugene-h",(433,38):"everett-h",(433,45):"glennard-l",(434,3):"harry-b",(434,9):"henry-n"}
LITERAL = {(433,26):3,(433,33):2,(433,34):1,(433,35):31,(433,36):3,(433,37):23,(433,38):13,(433,39):13,
           (433,41):2,(433,42):1,(433,43):38,(433,44):1,(433,45):1,(433,46):11,
           (434,1):3,(434,2):1,(434,3):30,(434,4):15,(434,5):4,(434,6):5,(434,7):3,(434,8):26,(434,9):7,(434,11):13}


def verify(db,archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows] == [(g,r,v[0]+" Smith","","","230/86/41/01") for (g,r),v in ROWS.items()]
    ids,diag=plan(db,433,434,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if k in keys}
    padded=(434,11)
    assert len(selected)==7 and set(selected.values())==set(CARDS)|{padded}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos==padded else "exact_eight_digit") for k,pos in selected.items())
    actual={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos is not None:
            assert pos not in actual
            actual[pos]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,
                         card.army_name if card.alignment=="name_agrees" else None)
            if pos==(433,45):
                assert card.birth_year_code=="19"
    assert actual=={pos:v[:5] for pos,v in CARDS.items()}
    actual_counts={}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for g,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        actual_counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                              if h.leads or h.saturated})
    assert actual_counts==({f"{g}-{r}":(v,False) for (g,r),v in LITERAL.items()}|{"434-10":(0,True)})


def roles(pos):
    if pos not in SLUG:
        return []
    _,dt,_,layout,_,_,_=CARDS[pos]
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    when=historical_entry_date(dt)
    context=("va",) if pos==(433,45) else ()
    early=pos in {(433,37),(434,9)}
    timing=("This dates reserve entry, not activation or any OSS posting." if layout==RES else
            "This intake predates formal OSS, but dates neither a first unit nor any Coordinator of Information service." if early else
            "The intake date does not establish the first unit or when the person entered OSS.")
    return [result("army","U.S. Army",f"{event}; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The matched Army card records {event} on {when}.",
                   timing,("army","tech"),context,start=when)]


def docs(g,p,old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,p,g,26 if g==433 else 1,BOX),
              locator=f"Printed p. {g}, "+("row 26 and rows 33–46" if g==433 else "rows 1–12")+"; protected fields withheld"),
         dict(army,key=p+"army",locator="Bounded Box 722 comparisons; private identifiers withheld"),
         dict(tech,key=p+"tech",locator="PDF images 44–46; civilian grouping and date fields")]
    for n in ((174,175) if g==433 else (171,175)):
        out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; coded civilian grouping"))
    if g==433:
        original,=(s for b in old for s in b["sources"] if s["key"]=="va-vlm-glennard-l-smith-b887")
        out.append(dict(original,key=p+"va",locator="Memorial overview; matching birth year and wartime branch context"))
        urls=(
            ("emu","https://www.huddle.org/wp-content/uploads/2017/08/17emu_guide.pdf#page=204",
             "Eastern Michigan Football Media Guide","Eastern Michigan University Athletics","2017","PDF image 204; 1987 season, later namesake",B),
            ("moultrie37","https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1937-38",
             "Miller's Moultrie, Georgia Miscellaneous Directory, 1937–38","Digital Library of Georgia","1937–1938",
             "Alphabetical business entry Atlantic Service Station and personal entry Foy E Smith; identity lead only",C),
            ("moultrie39","https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1939-40",
             "Miller's Moultrie, Georgia Miscellaneous Directory, 1939–40","Digital Library of Georgia","1939–1940",
             "Alphabetical personal entry Foy E Smith; identity lead only",C),
            ("moultrie51","https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1951-52",
             "Miller's Classified Buyers Guide of the City of Moultrie, Georgia, 1951–52","Digital Library of Georgia",
             "1951–1952","Alphabetical personal entries for Foy E Smith and Foy E Smith Jr.; disambiguation only",C),
        )
    else:
        urls=(
            ("columbia","https://maisonfrancaise.columbia.edu/content/world-war-ii","World War II",
             "Columbia University, Maison Française",None,"French department leadership and wartime personnel distinguished",B),
            ("mla","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/67E4C6D4A5E5868105EA57128A8DED7A/S0030812900065184a.pdf/mla_volume_38_issue_4_cover_and_back_matter.pdf#page=184",
             "Modern Language Association list of members, volume 38","Modern Language Association / Cambridge University Press",
             "1923","PDF image 184; published full name Horatio Elwin Smith",B),
        )
    out.extend(source(p+k,url,title,None,pub,date,loc,q) for k,url,title,pub,date,loc,q in urls)
    return out


def revise(b,old,g,p,pids):
    def copy(kind,key,**edits):
        prior,=(v for bundle in old for v in bundle[kind] if v["key"]==key)
        b[kind].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=p+k) for k in keys]
    for pos,slug in SLUG.items():
        if pos[0]!=g:
            continue
        number=887 if g==433 else 888
        who=slug+"-smith"
        _,dt,_,layout,_,n,label=CARDS[pos]
        why=ROWS[pos][4]
        timing=("The category is recorded on a reserve card; it does not date activation, the job or any OSS assignment." if layout==RES else
                "It is a reported category on the intake card. It does not name an employer, exact job or any date of work or OSS transfer.")
        copy("affiliations",f"{who}-occupation-b{number}",occupation=label,pre_oss_temporal_basis=OPEN,
             start_date=None,end_date=None,date_precision=f"Army card dated {historical_entry_date(dt)}; civilian tenure not established",
             research_notes=timing)
        copy("claims",f"occupation-{who}-b{number}",claim_text=f"The Army civilian classification is {label.lower()}.",
             evidence_excerpt=None,evidence_paraphrase=f"The exact Army record and code list support the category {label.lower()}.",
             identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
        copy("claims",f"identity-{who}-b{number}",identity_match_assessment=why,match_notes=why,
             sources=links("index","army",*(("va",) if pos==(433,45) else ())))
    if g==433:
        copy("claims","identity-everett-h-smith-conflict-b887",evidence_excerpt=None,evidence_paraphrase=CONFLICT,
             identity_match_assessment=CONFLICT,match_notes=CONFLICT,
             temporal_assessment="The conflicting card establishes no earlier event for the indexed person.",sources=links("index","army"))
        b["claims"].append(dict(key=p+"foy-station-candidate",person_id=pids[42],claim_type="other_pre_oss_affiliation",
            claim_text="A candidate named Foy E Smith managed Atlantic Service Station in Moultrie in the 1937–38 directory.",
            evidence_paraphrase="The 1939–40 directory also associates the name with the station; the later directory distinguishes two people named Foy E Smith.",
            identity_match_assessment=FOY,match_notes=FOY,temporal_assessment="This dated occupational lead has not been linked to the OSS filing.",
            source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",
            sources=links("moultrie37","moultrie39")+[dict(source_key=p+"moultrie51",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(f"evidence-page{g}-smith-review_batch-{n}_2026-10-18.json") for g,n in ((433,887),(434,888))]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 722 documentary review")
    for g in (433,434):
        p=P+f"p{g}-"
        # Each page assembly uses a local key for the existing Army organization.
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        cases={r:(name+" Smith",BOX,prior,1,identity,status,None,why,f"Box {BOX}: {follow}",
                  (*refs, "army") if (g,r) in CARDS or (g,r) in LITERAL else refs,roles((g,r)))
               for (page,r),(name,prior,identity,status,why,follow,refs) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p,old),orgs,cases,prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_,refs=ROWS[(g,r)]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box722_documentary_review",
                     query_text=f'"{name} Smith" (OSS OR "Office of Strategic Services" OR wartime) earlier work and service; '
                     "index, bounded Army, literal names and dated sources or variants."
                     +(" Sources: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,
                     candidate_sources_rejected=max(0,LITERAL.get((g,r),0)-int((g,r) in SLUG))+
                     int((g,r) in {(433,39),(433,42),(433,45),(433,46),(434,12)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,g,p,pids)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
