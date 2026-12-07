"""Audit Box 755, including a two-filing identity bridge and early careers."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_SHA256, _field, _tokens, _verified_scan, historical_entry_date,
)
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 755, "2026-12-07", "b1491-box755-"
OUT = ROOT / f"research/evidence-box755-closeout_batch-1491_{DATE}.json"
OLD = (
    "evidence-page448-stern-to-stevens-review_batch-915_2026-10-25.json",
    "evidence-page454-richard-w-stubbs-to-anton-m-sturrett-review_batch-927_2026-10-27.json",
    "evidence-page454-donald-b-sturtevant-to-pearl-e-sugerman-review_batch-928_2026-10-27.json",
)
CF, TEMP, AMB = "conflicting_sources", "needs_temporal_review", "ambiguous"
PAIR = ("Pierre Tillet's archival compilation cites both protected fields for the same André Studler, identifying the shorter "
        "one as an officer reference. The exact card for row 8 gives a 1912 French birth and December 1942 U.S. Army intake. "
        "Kew's HS 9/1425/6 and the French resistance inventory independently give the distinctive full name and compatible "
        "birth details. The original commissioning record and both OSS folders have not been compared, so the entities remain separate.")
STUEHRMANN = ("The rare full initialized name, compatible age, May 1943 Army entry at Los Angeles, and the original nearby "
             "Monrovia school yearbook support the same person. The card's separately coded nativity is Ohio; the coded "
             "residence is not used as a California address. The 1941 Monrovian identifies his summer class. The later Raymond L "
             "Stuehrmann law records are not evidence about this person, and the Army stock-clerk category names no store.")
FRENCH = ("The 1999 family account says Studler returned from the United States after wartime mobilization and describes "
          "earlier service in the French Army. It supplies a sequence, not signed orders, exact dates or the immediate OSS assignment.")
DISTILLING = ("The Musée de Lorris description places work at an unnamed U.S. distillery in 1939. The family account separately "
              "describes cognac distilling in Charente after the outbreak of war while staying with the Rémy-Martin family. Neither "
              "establishes that the Rémy Martin company paid him, gives a signed employment record or proves the last civilian employer.")
TRADE = ("The 1999 account reports training in the wine trade, North American wine and spirits work before wartime disruption, "
         "and loss of that business on return to the United States. The trade journal verifies Browne Vintners distributed Cointreau "
         "and Rémy Martin in 1938, not that André Studler was on its payroll or owned it. His father's representation contracts are not his.")

# Printed name, rank-independent note, prior identity/status, next status, findings, follow-up.
ROWS = {
 453: {
 27:("James M Strueber","?move t","conflicting",CF,CF,
     "The printed move note remains incomplete. The same protected field occurs in the James M Steuber filing; the Army reserve card spells Stueber. The shared result cannot be assigned to either row.",
     "Pull both folders in Boxes 745 and 755 and check signatures and individual personnel actions. Do not transfer the reserve card's civilian category."),
 },
 454: {
 7:("Herbert L Studer","",H,OCC,OCC,"The exact November 1942 Army card lists clerks in trade; its label does not identify a store or trade firm.","Find the actual employer in his signed work statement. Keep Studer and both Studler entries separate."),
 8:("Andre Studler","",H,ARCHIVE,OCC,PAIR+" "+DISTILLING,
    "Order or inspect HS 9/1425/6 and GR 16 P 558127; compare the December 1942 intake, commissioning order and signed U.S. and French work chronology."),
 9:("Andre Studler","",AMB,ARCHIVE,ID,PAIR+" This filing's padded lead misses the enlisted bulk file; do not claim it is an active-duty or payroll record.",
    "Compare the officer field in original Kew and OSS paperwork against the directly linked enlisted record. No duplicate distillery claim is made here."),
 10:("Raymond E Stuehrmann","",H,OCC,OCC,STUEHRMANN,"Inspect school's enrollment and original Army and OSS orders; find a dated retail record independently identifying the earlier employer."),
 11:("Chester A Stull","",U,ARCHIVE,ARCHIVE,"No literal Army hit or prewar workplace connects the initialized name to this unnumbered record. Other Chester Stull results lack corroborators.","Find a full signed name, branch or wartime city and dated work statement."),
 12:("Thomas L Stuller","",U,ARCHIVE,ID,"A comparison-only padded field returns a May 1939 card with a name agreement and implausible birth cohort. Do not read the padded field or the date as an exact wartime match.","Inspect the unaltered protected field and independent birth and original accession records."),
 13:("Herbert Q Stump","",H,OCC,OCC,"The exact July 1942 Army card supports a mining occupation category without naming a particular mine, employer or position.","Obtain the employer and district from the original application; do not infer a mine from local industry."),
 14:("St. Claire D Stumper","",U,ARCHIVE,ARCHIVE,"The original punctuation and spaces are preserved. Punctuation variants supply no independently linked employer or literal Army card.","Check signature for the expanded name and the dated civilian appointment."),
 15:("* Stur","no first n",U,ARCHIVE,ARCHIVE,"The given-name marker and note confirm an incomplete filing. The single surname cannot be submitted as a meaningful literal Army name probe.","Use the original file label and appointment records to recover a name; do not append modern or adjacent Stur spellings."),
 16:("Melvin Sturcz","",U,ARCHIVE,ARCHIVE,"The unnumbered row has no independently linked namesake or Army card. Sturcz is not normalized to the adjacent Melvin Struz filing.","Compare signatures and wartime duty in both boxes before accepting any variant."),
 17:("Curtis E Sturgeon","",H,OCC,OCC,"The exact September 1942 Army record gives a general-office clerk category. A California census result for an uninitialized Curtis does not provide the printed initial or independent wartime bridge.","Find the original signed employment statement and confirm the dated office."),
 18:("Orvil D Sturgeon","",H,OCC,OCC,"The April 1942 Army card agrees with the printed one-L Orvil spelling and gives a general farm-hand category. No farm, location of work or owner is supplied.","Request the named employer and duration of work from the original file."),
 19:("Harry D Sturges","",H,OCC,OCC,"The exact March 1943 Army card lists a student category. The similarly named Harry W entry is a different filing and does not identify the school.","Compare an original enrollment or school document to the signed middle name."),
 20:("Harry W Sturges","",U,ARCHIVE,ARCHIVE,"Army literal checks do not link this spelling and initial. The preceding Harry D card is not an identity bridge.","Check full signed name and geographic or institutional evidence."),
 21:("Harriet M Sturgis","",U,ARCHIVE,ARCHIVE,"No original wartime or employment record links the initialized name. The Sturges spelling is not a correction.","Check the original appointment and signed identity; do not infer gender or duties."),
 22:("Norman R Sturgis","",U,ARCHIVE,ARCHIVE,"No corroborated identity or prewar role was established for the unnumbered listing.","Seek a signature, employment paper or independent branch evidence before matching a namesake."),
 23:("Anton M Sturrett","",U,ARCHIVE,ID,"The zero-padded comparison misses; one literal card and the expanded-name genealogy lead cannot establish a wartime employment claim.","Compare the signed middle name and original protected field with independently dated records."),
 24:("Donald B Sturtevant","",U,ARCHIVE,ID,"One literal Army card has no protected field from this unnumbered index line to confirm it. Warren B is not a variant.","Verify signed full name and an independent wartime assignment or location."),
 25:("Warren B Sturtevant","",U,ARCHIVE,ARCHIVE,"The printed middle initial and surname are legible. Neither literal Army fields nor another dated source establish the employer; Warren Stutler begins Box 756.","Seek the signed appointment and named workplace; do not combine with an adjacent name."),
 },
}

PINS = {
 (453,27):("1942-10-31","583","name_conflict",RES,"63","24"),
 (454,7):("1942-11-19","112","name_agrees",ENTRY,"63","15"),
 (454,8):("1942-12-15","993","name_agrees",ENTRY,"L2","12"),
 (454,10):("1943-05-12","138","name_agrees",ENTRY,"53","23"),
 (454,12):("1939-05-24","555","name_agrees",ENTRY,"32","55"),
 (454,13):("1942-07-31","721","name_agrees",ENTRY,"33","18"),
 (454,17):("1942-09-12","105","name_agrees",ENTRY,"54","22"),
 (454,18):("1942-04-14","316","name_agrees",ENTRY,"84","18"),
 (454,19):("1943-03-19","992","name_agrees",ENTRY,"95","23"),
}
PAD = {(454,9),(454,12),(454,23)}
LITERAL = {(454,r):1 for r in (7,8,9,10,12,13,17,18,19,23,24)}
OCCS = {7:"herbert-l-studer",10:"raymond-e-stuehrmann",13:"herbert-q-stump",
        17:"curtis-e-sturgeon",18:"orvil-d-sturgeon",19:"harry-d-sturges"}


def verify(db,archive,compilation):
    rows=db.execute("""
      SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
             s.archive_location,s.source_record_id,p.person_id,p.identity_status,
             s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    if len(rows)!=20 or len({x[7] for x in rows})!=20 or [x[:6] for x in rows]!=[
        (pg,r,v[0],"",v[1],"230/86/41/05") for pg,band in ROWS.items() for r,v in band.items()]:
        raise ValueError("Box 755 no longer matches the visually inspected index map.")
    if any(x[8]!=ROWS[x[0]][x[1]][2] for x in rows):
        raise ValueError("Box 755 baseline identity classifications changed.")
    positions={x[6:8]:x[:2] for x in rows}
    plans,info=plan(db,453,454,True)
    scoped={positions[k]:v for k,v in info.items() if k in positions}
    if set(scoped)!=(set(PINS)|PAD) or any(
        v["shared_identifier"]!=(k==(453,27)) or (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(k in PAD)
        for k,v in scoped.items()):
        raise ValueError("Box 755 protected comparison plan changed.")
    selected={k:[v for v in group if (v.source_record_id,v.person_id) in positions] for k,group in plans.items()}
    exact={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        pos=positions[c.source_record_id,c.person_id]
        if pos in exact:
            raise ValueError("Multiple exact Box 755 Army cards.")
        exact[pos]=(historical_entry_date(c.entry_date_code),c.occupation_code,c.alignment,c.card_layout,c.nativity_code,c.birth_year_code)
    if exact!=PINS:
        raise ValueError("Box 755 pinned Army comparison changed.")
    tokens={x[:2]:tuple(_tokens(" ".join(filter(None,x[9:13])))) for x in rows}
    literal=scan_name_leads_bounded(archive,{x[:2]:NameProbe(tokens[x[:2]],x[13],True)
                                           for x in rows if len(tokens[x[:2]])>=2})
    if set(tokens)-set(literal)!={(454,15)} or any(v.saturated for v in literal.values()) or {
        k:len(v.leads) for k,v in literal.items() if v.leads}!=LITERAL:
        raise ValueError("Box 755 bounded literal comparison changed.")
    # Compare the original downloaded text privately. Never print the matched fields.
    protected={x[:2]:x[13] for x in rows}
    if compilation is not None:
        pg=subprocess.run(["pdftotext","-f","149","-l","149","-layout",str(compilation),"-"],
                          check=True,capture_output=True,text=True).stdout
        pairs=re.findall(r"([0-9]{8})\s*/\s*[O0]\s*-\s*([0-9]{7})\s*-\s*Studler\s+A",pg,re.I)
        if pairs!=[(protected[454,8],protected[454,9])]:
            raise ValueError("Box 755 private Studler field comparison failed.")
    with ZipFile(archive) as zf, zf.open(ARMY_BULK_MEMBER) as records:
        places=[_field(line,37,41) for line in records if line[:8]==protected[454,10].encode("ascii")]
    if places!=["9141"]:
        raise ValueError("Box 755 pinned Stuehrmann Army place comparison changed.")


def documents(old,pg,p):
    index,army,tech,codes=official()
    span="453 row 27" if pg==453 else "454 rows 7–25"
    docs=[dict(index,key=p+"index",stable_url=index["stable_url"]+f"#page={pg}",archival_identifier="RG 226, Entry A1-224, Box 755",
               locator=f"Printed p. {span}; checked indexed names, box, notes, and location."),
          dict(army,key=p+"army",locator="Box 755 exact, padded and literal comparisons; no protected fields reproduced."),
          dict(tech,key=p+"tech",locator="PDF images 44–46; original card layout, Army-entry place and date, nativity, and occupation."),
          dict(codes,key=p+"codes",locator="PDF image 71 (Los Angeles station), images 157–158 (Ohio and France nativity), and the civilian occupation list.")]
    if pg==453:
        docs.append(dict(index,key=p+"other",stable_url=index["stable_url"]+"#page=448",
                         archival_identifier="RG 226, Entry A1-224, Box 745",locator="Printed p. 448, Steuber filing; shared protected field."))
        return docs
    docs.extend(dict(prior_item(old,"sources",key),key=p+short) for key,short in (
        ("lorris-andre-studler-b927","lorris"),("alliance-francaise-andre-studler-b927","alliance")))
    docs.extend([
       dict(source(p+"kew","https://discovery.nationalarchives.gov.uk/details/r/C9975205","André STUDLER — born 11.03.1912",
                   "Special Operations Executive","The National Archives, Kew","1939–1946",
                   "HS 9/1425/6. Public catalogue lists an open, non-digitised personnel file; file contents not reviewed.",A),
            archival_identifier="HS 9/1425/6; Discovery C9975205"),
       dict(source(p+"shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_S.pdf#page=546",
                   "GR 16 P: Résistance, dossiers individuels, S",None,"Service historique de la Défense; Musée de la Résistance en ligne",None,
                   "PDF image 546; full name, birth at Reims and French resistance file locator.",A),
            archival_identifier="GR 16 P 558127"),
       source(p+"tillet","https://www.plan-sussex-1944.net/en/pdf/infiltrations_into_france-2026.pdf#page=149",
              "History of WWII Infiltrations into France, rev. 113","Pierre Tillet","Plan Sussex historical compilation","2026-07-31",
              "PDF image 149; the same entry cites the two protected fields, one as an officer reference, together with the Kew docket.",C),
       source(p+"award","https://valor.defense.gov/Portals/24/Army%20DSC-%20WWII%20-%202020%2007%2002.pdf#page=158",
              "Distinguished Service Cross recipients, World War II","U.S. Department of Defense","Military Awards for Valor","2020-07-02",
              "PDF image 158, Studler, Andre, second lieutenant. The award roster itself does not print a protected identifier.",A),
       source(p+"quintin","https://bibliotheque.idbe.bzh/data/cle_287/Quintin_Le_Quintinais__Noel_1999__.pdf#page=13",
              "La famille Studler","Annick Studler","Le Quintinais; Bibliothèque numérique de l'Institut de documentation bretonne et européenne","1999",
              "Christmas number, printed pp. 21–23, PDF images 12–13. Full indexed item text was reviewed; the direct endpoint returned HTML, not a PDF.",C),
       source(p+"arizona","https://azmemory.azlibrary.gov/assets/displaypdf/338073#page=28",
              "Arizona Beverage Journal, May 1938",None,"Arizona Beverage Journal / Arizona Memory Project","1938-05",
              "Printed p. 27; Browne Vintners period distribution schedule, company identification only, not personal employment.",C),
       source(p+"school","https://ppolinks.com/monrovia/MHS%201941%201.pdf#page=33",
              "The Monrovian, 1941","Monrovia-Arcadia-Duarte High School","Monrovia Public Library local history digital collection","1941",
              "Printed p. 29, PDF image 33: Summer Class of 1941, Raymond E Stuehrmann; original page visually reviewed.",B),
       source(p+"school-history","https://www.monroviahistoricalmuseum.org/museum-musings-our-blog/monrovia-high-school-140-years-of-excellence",
              "Monrovia High School: 140 Years of Excellence",None,"Monrovia Historical Museum","2026",
              "School history describes the name Monrovia-Arcadia-Duarte High School in the prewar period.",B),
    ])
    return docs


def roles(pg,r):
    if pg!=454:
        return []
    items=[]
    if r in (7,8,10,13,17,18,19):
        day=PINS[pg,r][0]
        early=day<"1942-06-13"
        refs=("army","tech","codes") if r in (8,10) else ("army","tech")
        place=("Los Angeles","California","United States") if r==10 else None
        detail="Los Angeles Army entry; first posting unknown" if r==10 else "Army intake; first posting unknown"
        items.append(result("army-org","U.S. Army",detail,"military_assignment","high" if early else "medium",A,
                            "Dated Army card; posting and civilian work-end dates unknown",EARLY if early else OPEN,
                            f"The exact Army card dates accession to {day}"+(" in Los Angeles." if r==10 else "."),
                            "The card does not date OSS entry or identify the final Army posting.",refs,start=day,location=place))
    if r==8:
        items.extend([
           result(None,None,"Distillery worker (reported)","employment","medium",B,
                  "Reported in 1939; exact tenure, employer and plant unknown",EARLY,
                  "The Musée de Lorris biography places Studler at an unnamed U.S. distillery in 1939.",
                  "The named family account corroborates activity in the wine and spirits trade but does not identify a particular U.S. distillery.",
                  ("lorris",),("quintin","tillet","kew","army"),location=(None,None,"United States"),field="unnamed"),
           result(None,None,"Cognac distilling in Charente (reported)","unknown","medium",C,
                  "After the 1940 defeat and before December 1942 U.S. Army intake; exact dates unknown",EARLY,
                  "Annick Studler describes cognac distilling in Charente while he was staying with the Rémy-Martin family.",
                  DISTILLING,("quintin",),("arizona","lorris"),location=(None,"Charente","France")),
           result("fr-army","French Army","Earlier mobilized military service (reported)","military_assignment","medium",C,
                  "Reported after the 1939 outbreak of war and before U.S. Army intake; no original orders reviewed",EARLY,
                  "The Le Quintinais account describes a return to France for mobilization and earlier French Army service.",
                  FRENCH,("quintin",),("shd","kew","army"),location=(None,None,"France")),
        ])
    if r==10:
        items.append(result("school-org","Monrovia-Arcadia-Duarte High School","High school student","student","high",B,
                            "Listed in the 1941 summer class; first attendance and last date unknown",EARLY,
                            "The 1941 Monrovian lists Raymond E Stuehrmann in the school's summer class.",
                            "The yearbook describes education and student activities, not a degree, school employment, or the timing of his stock-clerk work.",
                            ("school",),("school-history","army","codes"),location=("Monrovia","California","United States")))
    return items


def build(db,archive,compilation,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive,compilation)
    old=[load_old(f) for f in OLD]
    combined={}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        orgs=[] if pg==453 else [existing_org(db,p+"army-org",ARMY_ID),
              existing_org(db,p+"fr-army","71c2f723-69fe-5ac5-915a-7218486ae95c"),
              dict(key=p+"school-org",canonical_name="Monrovia-Arcadia-Duarte High School",
                   historical_name="Monrovia-Arcadia-Duarte High School",aliases=["MAD High School"],
                   organization_type="public high school",sector="academia_and_research",city="Monrovia",
                   state_or_region="California",country="United States",
                   normalization_notes="Period name documented by Monrovia Historical Museum. No successor or later district is used as the 1941 institution.")]
        refs={453:{27:("other","tech")},454:{8:("kew","shd","lorris","tillet","award","alliance","quintin","arizona"),
                                             9:("kew","shd","tillet","award"),10:("school","school-history")}}[pg]
        cases={r:(name,BOX,prior,1,identity,new,None,note,"Box 755: "+follow,
                  ("army",*refs.get(r,()),*(("tech","codes") if pg==454 and r in OCCS else ())),roles(pg,r))
               for r,(name,_,identity,prior,new,note,follow) in rows.items()}
        bundle=assemble(db,started,completed,documents(old,pg,p),orgs,cases,prefix=p,page=pg,access_date=DATE,
                        reviewer="Before OSS: Box 755 documentary closeout")

        def amend(table,key,**changes):
            bundle[table].append(dict(prior_item(old,table,key),**changes))

        def cite(*support,context=()):
            return [dict(source_key=p+k) for k in support]+[dict(source_key=p+k,support_type="context_only") for k in context]

        if pg==453:
            amend("claims","identity-conflict-james-m-strueber-b915",evidence_excerpt=None,
                  evidence_paraphrase=rows[27][5],match_notes=rows[27][5],identity_match_assessment=rows[27][5],
                  temporal_assessment="The October 1942 reserve entry cannot be assigned to either filing; no job date inferred.",
                  sources=cite("index","other","army",context=("tech",)))
        else:
            for r,stem in OCCS.items():
                day=PINS[pg,r][0]
                timing=f"{day} dates the Army card, not the end of civilian work or enrollment."
                amend("affiliations",f"{stem}-occupation-b927",relationship_type="student" if r==19 else "unknown",
                      end_date=None,employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=timing)
                amend("claims",f"occupation-{stem}-b927",evidence_excerpt=None,temporal_assessment=timing,
                      sources=cite("army","codes",context=("tech",)))
            amend("claims","identity-andre-studler-row8-b927",evidence_excerpt=None,
                  evidence_paraphrase=PAIR,identity_match_assessment=PAIR,match_notes=PAIR,
                  temporal_assessment="December 1942 dates the enlisted card, not the subsequent commission or initial OSS orders.",
                  sources=cite("army","tillet","kew","shd",context=("index","tech","codes","award","alliance")))
            amend("claims","identity-andre-joseph-studler-candidate-row8-b927",
                  claim_text="The first André Studler filing is a high-confidence match to André Joseph Lucien Marie Studler.",
                  evidence_excerpt=None,evidence_paraphrase=PAIR,identity_match_assessment=PAIR,match_notes=PAIR,
                  claim_confidence="high",publication_status="published",
                  temporal_assessment="The birth details and both filing references support identity; the commission and OSS transition are not yet dated.",
                  sources=cite("army","tillet","kew","shd",context=("index","codes","award","lorris")))
            amend("claims","identity-andre-joseph-studler-candidate-row9-b927",
                  claim_text="The second André Studler filing likely relates to the commissioned officer in the first file, pending review of both originals.",
                  evidence_excerpt=None,evidence_paraphrase=PAIR,identity_match_assessment=PAIR,match_notes=PAIR,
                  claim_confidence="medium",publication_status="publish_qualified",
                  temporal_assessment="The published cross-reference does not give a date for the change of identifier or for OSS intake.",
                  sources=cite("tillet","kew",context=("index","army","award","shd")))
            for r in (8,9):
                update=bundle["person_updates"][list(rows).index(r)]
                update["name_variants"]=["André Studler","André Joseph Lucien Marie Studler"] if r==8 else None
                update["archival_review_priority"]="high"
            school_claim=next(c for c in bundle["claims"] if c["key"]==p+"10-2-claim")
            school_claim["evidence_paraphrase"]="The original Summer Class of 1941 listing gives his exact initialized name and tennis and chorus activities."
        for r,u,a in zip(rows,bundle["person_updates"],bundle["research_attempts"],strict=True):
            name,_,_,_,_,note,_=rows[r]
            if (pg,r) not in {(454,8),(454,9)}:
                u["archival_review_priority"],=db.execute(
                    "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{name}": checked printed row {pg}/{r}, prior evidence, protected Army comparison, and cited records.',
                     query_variant_type="box755_documentary_review",
                     rejection_reasons=note+(" "+TRADE if (pg,r)==(454,8) else ""),
                     candidate_sources_rejected=int(pg==453 or r in {8,9,10,12,15,16,17,20,23,24,25}))
        for k,v in bundle.items():
            if isinstance(v,list):
                combined.setdefault(k,[]).extend(v)
            else:
                combined[k]=v
    combined["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(combined)
    return combined


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive","compilation"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.compilation,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
