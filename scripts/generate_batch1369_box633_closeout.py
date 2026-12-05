"""The Box 633 documentary checkpoint, without merging adjacent same-name filings."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan
from scripts.compare_reviewed_army_fields import compare, plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 384, 633, "230/86/39/02"
P = "b1369-box633-"
OUT = ROOT / f"research/evidence-box633-closeout_batch-1369_{DATE}.json"
PRIOR = ROOT / "research/evidence-page384-randazza-rapaport-review_batch-788_2026-10-13.json"
REVIEWER = "Before OSS: Box 633 documentary review"
H,U = "high_confidence","unresolved"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
CONFLICT,EARLIER = "conflicting_sources","documented_prewar_employer_found"
RANSMEIER,RANSOM,THOMAS,RAO,LIEUTENANT,LAW,RAPALYEA,SECOND,RAPAPORT,RAPF = 10,12,13,17,19,20,21,22,23,24
V_NOTE=(
    "The 1951 Dartmouth account starts his Vanderbilt teaching in 1940 but gives an end year that overlaps his military and Dartmouth chronology. "
    "The earlier account describes both Vanderbilt and the Office of Price Administration without dating the latter. "
    "No exact teaching end date, leave arrangement, or last civilian employer is established."
)
LAW_NOTE=(
    "The original city directory names Tobin & Tobin; the prior classified directory establishes legal practice but not independent self-employment. "
    "The source does not establish partnership, hire date, last civilian employer, Navy or Army transfer, or pre-OSS bank employment."
)
RANS_MATCH=(
    "The exact uncommon name and nonshared protected field match the Army card. Dartmouth identifies the same economist, with Vanderbilt employment "
    "and separate wartime service with OSS and the Army Service Forces."
)
LAW_MATCH=(
    "The protected field matches an Army card with the same given name and a single extra internal character in the hyphenated surname field. "
    "The same distinctive name appears in San Francisco legal directories and in the French OSS finding aid. The separate lieutenant filing remains unmerged."
)

CASES = {
    10:("Joseph S Ransmeier","Sgt",H,EARLIER,("army","dartmouth47","dartmouth51","vanderbilt"),
        RANS_MATCH+" The exact 1943 Army date does not date OSS. Vanderbilt is documented, but the final civilian job and the order of the Army and OSS assignments remain open.",
        "Seek Vanderbilt appointment and leave records, Office of Price Administration personnel documents, and the dated OSS transfer in the indexed jacket."),
    11:("Robert C Ransom","Capt",U,ARCHIVE,("army",),
        "The optional padded comparison finds no Army card; the adjacent Robert E. Ransom filing is not interchangeable.",
        "Find the captain's original commission, branch and prior work papers."),
    12:("Robert E Ransom","T/5","conflicting",CONFLICT,("army",),
        "Two Army cards use the protected field: one exact Robert E. Ransom, one with a different name. Neither earlier occupation nor a service date is assigned while the collision is open.",
        "Compare the signed intake and discharge records against both Army card leads; verify the person and unit before assigning biographical details."),
    13:("Thomas J Ransom","Pvt","conflicting",CONFLICT,("army",),
        "An unrelated index filing and a differently named Army card share the protected field. The clipped Honorab note is not read as a detailed service record.",
        "Compare both original boxes and their signed identifiers. Do not attach the other Army record to Ransom or infer a relationship to Thomas J. Ranson."),
    14:("Thomas J Ranson","T/5",H,TEMPORAL,("army","code-171"),
        "The exact named Army field gives February 1943 entry and a broad salespersons code. Ransom is a separate row, not a correction of Ranson.",
        "Find civilian employer, first unit and OSS transfer date from the signed records."),
    15:("Wesley E Ranta","Cpl",U,ARCHIVE,("army",),
        "The bounded exact-field check has no hit. Similar-name military candidates are not assigned to this corporal.",
        "Inspect the original field, unit and signed pre-service employment information."),
    16:("Charlotte M Rantoul","CAF-4",U,ARCHIVE,(),
        "The clipped photogra note is as printed. It might describe a record in the file, and does not establish a photographer occupation or earlier employer.",
        "Read the complete note and civilian appointment, then seek directories for the documented locality."),
    17:("Vincent P Rao","2nd Lt","conflicting",CONFLICT,("army",),
        "The unchanged protected field is shared by an unrelated index name, and the padded Army comparison gives no hit. The clipped photogra note supplies no occupation.",
        "Compare the original officer and cross-box file before resolving identity or previous work."),
    18:("* Raoul","",U,ARCHIVE,(),
        "The separate entry has no identified first name; its asterisk and clipped note are printed. It is not linked to either adjacent Raoul-Duval filing.",
        "Read the complete original jacket for a first name and at least one separate corroborating identifier."),
    19:("Richard Raoul-Duval","2nd Lt",H,ARCHIVE,("france",),
        "The French archives inventory identifies a lieutenant of the same distinctive name in OSS wartime records. The other Box 633 filing's Army card and civilian law evidence are not inherited.",
        "Compare the two Box 633 files and OSS/French service papers for a signed cross-reference and first appointment."),
    20:("Richard Raoul-Duval","",H,EARLIER,("army","code-171","france","directory","court"),
        LAW_MATCH+" The city directory names Tobin & Tobin; Hibernia as a pre-OSS employer remains unproved.",
        "Seek both original identifiers and a signed transfer or prior-employment declaration; examine separately the prewar Hibernia directors listing."),
    21:("Bergen B Rapalyea","",H,TEMPORAL,("army","code-171","loc"),
        "The protected Army entry matches the name with added Jr. suffix and records a stock-and-bond sales category. The undated Pan American finding-aid label is not proof of prewar employment.",
        "Retrieve the individual dated photograph/caption from the Library of Congress and compare the two army filing papers without moving career claims across them."),
    22:("Bergen B Rapalyea","", "ambiguous",IDENTITY,("army","loc"),
        "The separate protected field has no bounded padded Army hit. The matching name is not a direct link to the other filing's Army entry or earlier work.",
        "Find the commission or a cross-reference in the box. Do not assign the neighboring record's Jr. suffix or sales category."),
    23:("Michel Rapaport","",U,ARCHIVE,("maritain","moma","christies"),
        "The Maritain and MoMA records support Michel Rapaport/Gordey as a specific candidate; the reported 1942 broadcasting role is not linked to the OSS filing by an independent shared identifier.",
        "Compare the original personnel file with wartime French broadcasting appointments and the dated Maritain letters before using this candidate's employment."),
    24:("Maurice H Rapf","","probable",EARLIER,("rapf","film"),
        "Dartmouth supports an earlier freelance screenwriting occupation for the distinctive-name candidate. Later articles distinguish wartime information work from the OSS service of a colleague; no direct identity bridge or dated transfer into OSS was found.",
        "Inspect the original jacket and Rapf papers for a first OSS filing/appointment date; distinguish federal writing engagements and film credits from the employer."),
    25:("Erwin E Raphael","Cpl",H,TEMPORAL,("army",),
        "Exact Army name and field match November 1942 entry. Code 993 in this record is not decoded into an occupation, named employer or student status.",
        "Find signed detailed civilian work and the first military or OSS assignment rather than expanding an unclassified code."),
    26:("Andre L Rapicault","",U,ARCHIVE,(),
        "A civilian near-name in French sources has no independent bridge to the indexed middle initial or wartime filing.",
        "Seek the full signed name, wartime locality and actual civilian appointment."),
    27:("Anastas D Rapoff","Cpl",U,ARCHIVE,("army",),
        "No exact-field Army hit. Near-name individuals are not combined on the basis of transliteration alone.",
        "Check the full name, military branch, and dated prior occupation."),
    28:("Robert N Rapoport","2nd Lt",U,ARCHIVE,("army",),
        "The bounded padded comparison finds no Army card; similarly named people, including other spellings, have no verified rank or branch linkage.",
        "Find an original commission and independently corroborate the earlier civilian history."),
    29:("Milton J Raport","S/Sgt",H,TEMPORAL,("army","code-175"),
        "The exact Army match gives January 1943 entry and a broad photographic process category, not a photographer title, studio or assignment.",
        "Find the laboratory, employer or precise work from signed papers, and the first OSS date."),
    30:("Manuel C Raposa","Sgt",H,TEMPORAL,("army","code-174"),
        "The exact April 1943 Army entry records a carpenter category. It does not say whether he was employed by a contractor or self-employed.",
        "Find the employing firm or documented self-employment and the first Army or OSS appointment."),
    31:("Arthur F Rapp","T/5",U,ARCHIVE,("army",),
        "The see file instruction is retained. The bounded exact Army comparison did not identify a card.",
        "Read the cross-reference and original service number and occupation in the jacket."),
    32:("Milton A Rapp","",U,ARCHIVE,("army",),
        "Record is an index note; the optional padded Army comparison finds no corroborated match.",
        "Find the original record, division and signed prior employment or school declaration."),
}
NOTES={12:"Record",13:"Honorab",14:"Record",16:"photogra",17:"photogra",18:"no first n",31:"see file",32:"Record"}
M,X="name_agrees","name_conflict"
ENTRY="enlistment"
ARMY={
    10:("1943-04-01","039","Professional occupations, not elsewhere classified",171),
    14:("1943-02-19","175","Salespersons",171),
    20:("1942-06-12","022","Lawyers and judges",171),
    21:("1943-04-22","165","Stock and bond salespersons",171),
    25:("1942-11-18","993",None,None),
    29:("1943-01-20","786","Photographic process occupations",175),
    30:("1943-04-14","525","Carpenters",174),
}
SPECIAL={12:[(M,"240243","118",ENTRY),(X,"050343","117",ENTRY)],13:[(X,"070543","137",ENTRY)]}
PAD={11,17,22,28,32}
SHARED={13,17}
NO_HITS={11,15,17,22,27,28,31,32}
OLD_STATUS={RANSMEIER:"verified_employer_found",THOMAS:CONFLICT,RAO:CONFLICT,LAW:EARLIER,RAPF:EARLIER}


def verify_inputs(db,archive):
    actual=db.execute("""SELECT source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,''),archive_location
                         FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    if actual != [(i,v[0],v[1],NOTES.get(i,""),LOC) for i,v in CASES.items()]:
        raise ValueError("Recheck printed Box 633 bounds and index spellings.")
    matches={v["row"]:v for v in compare(db,archive,PAGE,PAGE,True,True)["rows"] if v["row"] in CASES}
    expected={r:[(X if r==LAW else M,datetime.fromisoformat(day).strftime("%d%m%y"),c,ENTRY)]
              for r,(day,c,*_) in ARMY.items()} | SPECIAL
    if set(matches)!=set(expected)|NO_HITS:
        raise ValueError("Recheck which Box 633 filings have comparable protected fields.")
    for r,v in matches.items():
        rows=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
               m["private_card_context"]["layout"]) for m in v["matches"]]
        kind="seven_digit_zero_padded_lead" if r in PAD else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"],rows)!=(kind,r in SHARED,expected.get(r,[])):
            raise ValueError(f"Recheck Army comparisons at row {r}.")
    # Only this reviewed near-name is used; the generic sanitized comparison
    # deliberately omits the candidate's raw name.
    index,_=plan(db,PAGE,PAGE,True)
    just_law={key:[a for a in entries if a.source_row_number==LAW]
              for key,entries in index.items() if any(a.source_row_number==LAW for a in entries)}
    found,*_=_verified_scan(archive,just_law,ARMY_BULK_SHA256)
    if len(found)!=1 or " ".join(found[0].army_name.split())!="RAOULIDUVAL RICHARD":
        raise ValueError("Recheck the one-character internal Army spelling variation.")


def roles(r):
    if r not in ARMY:
        return []
    day,code,label,image=ARMY[r]
    if r==LAW:
        # The protected field and name are a strong lead. Do not publish the
        # card's date or classification as conclusive across the adjacent rows.
        return []
    results=[result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment","medium",A,
                    "Exact Army entry date; first OSS date unknown",OPEN,
                    f"The matched Army card records U.S. Army entry on {day}.",
                    "An intake date does not establish the first wartime unit or the date or sequence of any OSS assignment.",
                    ("army","tech"),("dartmouth47",) if r==RANSMEIER else (),start=day)]
    if label:
        results.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                             "Civilian code at Army intake; earlier dates unknown",OPEN,
                             f"The matched Army record carries civilian category {code}: {label}.",
                             "The code does not establish a named employer, specific professional assignment or duration.",
                             ("army",f"code-{image}")))
    return results


def documents():
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,10,BOX),locator="Printed p. 384, rows 10–32; protected fields withheld"),
          dict(army,key=P+"army",locator="Box 633 protected-field comparisons; no full identifier reproduced"),
          dict(tech,key=P+"tech",locator="Physical images 44–46, standard enlistment layout")]
    for page in (171,174,175):
        docs.append(dict(codes,key=P+f"code-{page}",stable_url=codes["stable_url"]+f"#page={page}",locator=f"Physical codebook image {page}"))
    specs=[
        ("dartmouth47","https://archive.dartmouthalumnimagazine.com/article/1947/2/1/with-the-faculty","With the Faculty",
         None,"Dartmouth Alumni Magazine","1947-02","Joseph S. Ransmeier; Vanderbilt, Army with OSS and Army Service Forces, undated Office of Price Administration work",B),
        ("dartmouth51","https://archive.dartmouthalumnimagazine.com/article/1951/12/1/the-faculty","The Faculty",
         None,"Dartmouth Alumni Magazine","1951-12","Joseph S. Ransmeier; fellowship, reported Vanderbilt dates, Army entry",B),
        ("vanderbilt","https://ageconsearch.umn.edu/record/321308/files/giannini-misc-442.pdf#page=2","Papers of the Institute of Research and Training in the Social Sciences",
         "Vanderbilt University Press","AgEcon Search, University of Minnesota","1944","PDF image 2, series list; Ransmeier's Vanderbilt institute paper dated November 1941, not an appointment record",C),
        ("france","https://www.vd-communication.fr/wp-content/uploads/2022/06/exportIr_compressed-1.pdf#page=162",
         "Guerre de 1939–1945: archives du Comité d’histoire de la Deuxième Guerre mondiale","Archives nationales (France)","Archives nationales (France); public mirror",None,
         "Register FRAN_IR_054523, 72AJ/1941, printed p. 161; Lieutenant Richard Raoul-Duval in wartime records",A),
        ("directory","https://archive.org/details/polkscrockerlang1939dire/page/1070/mode/1up","Polk's Crocker-Langley San Francisco city directory",
         "R. L. Polk & Co.","San Francisco Public Library via Internet Archive","1939","Printed p. 1070, scan PDF image 1076; Richard Raoul-Duval, lawyer with Tobin & Tobin",C),
        ("court","https://law.justia.com/cases/california/supreme-court/2d/34/580.html","Mains v. City Title Insurance Co., 34 Cal. 2d 580",
         "Supreme Court of California","California Reports; Justia reproduction","1949-12-28","Counsel listing separately names Tobin & Tobin and Richard Raoul-Duval; later corroboration only",A),
        ("loc","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1597",
         "New York World-Telegram and the Sun Newspaper Photograph Collection, Biographical File, M to Z",
         "Prints and Photographs Division","Library of Congress",None,"PDF image 1597; Pan American and same-name Jr. photograph file descriptions, not dated employment records",A),
        ("maritain","https://www.bnu.fr/sites/default/files/media/2020-01/Fonds%20Maritain_BNU_Inventaire.pdf#page=154",
         "Fonds Jacques et Raïssa Maritain: inventaire","Bibliothèque nationale et universitaire de Strasbourg","Bnu Strasbourg",None,
         "Printed p. 153; names Michel Gordey-Rapaport, correspondence 1938–1967; candidate only",B),
        ("moma","https://www.moma.org/momaorg/shared/pdfs/docs/learn/archives/scan_on_demand/MoMAExhs_316-6.pdf#page=108",
         "Chagall prints from Paris","Margaret Miller","Museum of Modern Art Archives","1945-12-26",
         "MoMA Exhs. 316.6, image 108; Michel Rapaport mentioned; material is not a government appointment",B),
        ("christies","https://www.christies.com/zh-cn/lot/lot-6340623","Lot essay: Marc Chagall, L'Ange",None,"Christie's",None,
         "Provenance discussion reports candidate's broadcasting beginning in 1942; not independently matched to OSS",C),
        ("rapf","https://archives-manuscripts.dartmouth.edu/agents/people/930","Rapf, Maurice, 1914–2003",
         None,"Dartmouth Libraries Archives & Manuscripts",None,"Biographical note; Hollywood freelance career and wartime writing; no OSS transfer provided",B),
        ("film","https://hop.dartmouth.edu/events/winter-carnival","Winter Carnival",
         None,"Hopkins Center for the Arts at Dartmouth",None,"Film history names the screenwriters separately; the wartime OSS reference is to Schulberg, not Rapf",B),
    ]
    docs.extend(source(P+k,*args) for k,*args in specs)
    return docs


def revise_existing(db,b):
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    names={"joseph-ransmeier-vanderbilt-b788","richard-raoul-duval-private-law-b788"}
    affs={a["key"]:a for a in old["affiliations"] if a["key"] in names}
    v=affs["joseph-ransmeier-vanderbilt-b788"]
    firm=affs["richard-raoul-duval-private-law-b788"]
    old_org=next(o for o in old["organizations"] if o["key"]==v["organization_key"])
    b["organizations"].append(existing_org(db,old_org["key"],old_org["organization_id"]))
    b["organizations"].append(dict(key=P+"tobin",canonical_name="Tobin & Tobin",historical_name="Tobin & Tobin",
        organization_type="law firm",sector="law",city="San Francisco",state_or_region="California",country="United States",
        normalization_notes="San Francisco law firm from the 1939 directory, not the bank or a private-practice pseudonym."))
    b["affiliations"] += [
        dict(v,end_date=None,date_precision="1940 start reported; exact end disputed or unknown",last_civilian_pre_service=False,
             pre_oss_temporal_basis=EARLY,research_notes=V_NOTE),
        dict(firm,organization_key=P+"tobin",organization_name_as_found="Tobin & Tobin",relationship_type="employment",
             employer_name_status="named",occupation="lawyer",start_date="1939",date_precision="Listed in the 1939 directory; exact dates unknown",
             research_notes=LAW_NOTE),
    ]
    for c in old["claims"]:
        a=c.get("affiliation_key")
        if c["key"]=="identity-robert-e-ransom-b788":
            note=CASES[RANSOM][5]
            b["claims"].append(dict(c,claim_text="Two differently named Army cards use the protected field indexed for Robert E. Ransom.",
                evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="The alternative card prevents a reliable assignment of either entry date to the indexed person.",
                claim_confidence="conflicting",publication_status="conflicting",
                sources=[dict(source_key=P+"index"),dict(source_key=P+"army",locator_override="Two recorded matches to the Box 633 protected field; original identifier withheld")]))
            continue
        if a not in names and c["key"]!="identity-richard-raoul-duval-b788":
            continue
        ident=a not in names
        rans=a==v["key"]
        statement=(LAW_MATCH if ident else "Dartmouth documents Joseph S. Ransmeier as an economics instructor at Vanderbilt University beginning in 1940."
                   if rans else "The 1939 San Francisco city directory names Richard Raoul-Duval as a lawyer with Tobin & Tobin.")
        refs=(("index","army","france","directory") if ident else ("dartmouth47","dartmouth51","vanderbilt","army") if rans
              else ("directory","court","france"))
        context=set() if ident else {"vanderbilt","army"} if rans else {"court","france"}
        b["claims"].append(dict(c,claim_type="identity" if ident else "other_pre_oss_affiliation",
            claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
            identity_match_assessment=RANS_MATCH if rans else LAW_MATCH,match_notes=RANS_MATCH if rans else LAW_MATCH,
            temporal_assessment=V_NOTE if rans else LAW_NOTE,
            sources=[dict(source_key=P+k,support_type="context_only" if k in context else "supports") for k in refs]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    cases={r:(name,BOX,OLD_STATUS.get(r,ARCHIVE),3,identity,status,None,note,"Box 633: "+follow,refs,roles(r))
           for r,(name,_,identity,status,refs,note,follow) in CASES.items()}
    b=assemble(db,started,completed,documents(),[existing_org(db,P+"army",ARMY_ID)],cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,refs,note,_=CASES[r]
        detail="; ".join(refs) if refs else "printed index and prior candidate assessment"
        a.update(query_text=f'Box 633 documentary review: "{name}"; {detail}',query_variant_type="box633_documentary_review",
                 rejection_reasons=note,candidate_sources_rejected=int(r in (11,12,13,15,17,19,20,21,22,23,24,26,27,28,31,32)))
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if u["identity_status"]=="conflicting":
            u.update(manual_review_required=True,archival_review_priority="critical")
    revise_existing(db,b)
    for doc in b["sources"]:
        doc["access_date"]=DATE
    return b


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
