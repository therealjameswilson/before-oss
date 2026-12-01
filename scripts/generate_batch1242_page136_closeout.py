"""Close page 136's first inspections with a source-qualified Emker chronology."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


P = "b1242-p136-close-"
PAGE = 136
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page136-closeout_batch-1242_2026-12-01.json"
REVIEWER = "Before OSS: Emker’s earlier military assignment and page 136 first-inspection closeout"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
CENSUS = {
    1:(0,0,0),2:(0,0,0),5:(6,1,0),6:(25,2,4),7:(55,0,0),9:(0,0,0),11:(0,0,0),
    12:(2,0,0),13:(0,0,0),18:(0,0,0),24:(1,0,0),25:(0,0,0),26:(1,1,0),27:(1,0,1),
    33:(27,3,2),38:(20,2,1),40:(110,10,5),41:(81,0,0),43:(1,0,0),44:(0,0,0),46:(26,2,10),
}
PRESS = {
    6:"sn83020847/1941-03-20/ed-1/?sp=11",
    7:"sn83035189/1941-09-04/ed-1/?sp=4 sn83035189/1940-09-12/ed-1/?sp=1",
    26:"sn83045462/1937-10-18/ed-1/?sp=10 sn91064011/1911-08-26/ed-1/?sp=7",
    33:"sn88063294/1941-05-10/ed-1/?sp=18 sn78000533/1949-01-13/ed-1/?sp=4 sn90061457/1919-01-11/ed-1/?sp=8 sn87065528/1949-04-01/ed-1/?sp=4 sn86075189/1941-01-15/ed-1/?sp=3",
    38:"sn88063294/1941-10-25/ed-1/?sp=11 sn82014085/1943-05-13/ed-1/?sp=10 sn83045462/1945-12-07/ed-1/?sp=47 sn82014085/1942-09-21/ed-1/?sp=4 sn83045462/1946-01-25/ed-1/?sp=37",
    40:"sn88085187/1940-09-03/ed-1/?sp=12 sn90059182/1941-04-17/ed-1/?sp=4 sn82014085/1942-07-02/ed-1/?sp=18 sn91064011/1910-06-04/ed-1/?sp=13 sn83045462/1941-01-31/ed-1/?sp=13",
    41:"sn86075271/1940-11-07/ed-1/?sp=2 sn85053043/1940-11-08/ed-1/?sp=10 sn84029671/1894-01-05/ed-1/?sp=1",
    46:"sn82015679/1886-09-06/ed-1/?sp=6",
}
HOLDS = {
    1:("Betty Lou Emerson",219,W,R,"Betty Lou/Betty L. Emerson and wartime civilian appointment or earlier employment.",
       "No literal Army name or early appointment independently linked to the full compound given name. Initial-only and later names do not establish an earlier employer.",
       "Check the signed full given names, location and dated first civilian assignment, then search the corresponding payroll or local records.",()),
    2:("Charles Bert Emerson",219,W,R,"Charles Bert, Charles B. and Charles Emerson, wartime personnel and earlier careers.",
       "No literal Army full-name hit. The Army Staff finding aid did not establish a match, and different ordering or expansion of the middle name does not identify the same person.",
       "Obtain the signed middle name, dated wartime locality and first assignment before considering name-order variants or employment.",("army-staff",)),
    5:("Frederick S Emery",219,W,I,"Frederick S./Fred S. Emery, wartime enlistment and earlier civilian work.",
       "One of six literal Army names gives S.; no personnel field, independent place or dated entry confirms it belongs with this original. No employer is assigned from an abbreviated name.",
       "Verify full S., the first branch or civilian appointment, and a dated place or earlier workplace.",()),
    6:("George F Emery",219,F,I,"George F./George Emery, dated press and Pennsylvania namesakes.",
       "Two of 25 literal Army names give F., and four omit the middle. The 1941 newspaper pointer did not open. A later same-name career is not proof of an earlier role.",
       "Find signed F., dated locality and first posting, then use the locality to separate namesakes and check the 1941 press lead.",()),
    7:("William Emery",219,F,I,"William Emery, wartime service and both saved 1940–41 newspaper pages.",
       "Fifty-five literal Army names with no printed middle or other field to select a candidate. Neither earlier newspaper page opened. No early employment can be assigned to this filing.",
       "Look for full given names, a dated posting, and a second independently documented place or workplace.",()),
    11:("Pauline A Emmett",219,W,R,"Pauline A./Pauline Emmett, government personnel, wartime service and period occupational records.",
        "No literal Army entry or period appointment with independently matched A. and first duty. A later directory result does not establish where she worked before OSS.",
        "Verify the signed A., first civilian or service appointment and wartime locality before searching local directories.",()),
    12:("Henry T Emmons",219,W,I,"Henry T./Henry Emmons and wartime service directories or employment.",
        "Neither literal Army entry gives T. The Dartmouth directories returned Emmons as another person’s given name, not a matching appointment. No role was attributed from the directories.",
        "Obtain the full T., wartime locality, and dated appointment before assigning a namesake’s institution or job.",("dartmouth42","dartmouth43")),
    13:("Perry C Emmons",219,W,R,"Perry C./Perry Emmons, candidate short field and wartime employment.",
        "No literal Army name; the printed short field is outside the pinned comparison layouts. Neither a different middle initial nor a postwar directory name identifies an earlier occupation.",
        "Check what the short field denotes, the full C., and the date and place of first duty; then seek civilian work evidence.",()),
    18:("V. Ruth Emswiler",220,W,R,"V. Ruth, V. R. and Ruth Emswiler, government and local employment.",
        "No literal multi-token Army match or securely linked wartime appointment. The printed V. is not expanded and no work is borrowed from any other Emswiler record.",
        "Find the signed complete given names and dated first duty, then trace the earlier locale or employing institution.",()),
    24:("Horatius Eng",220,W,I,"Horatius Eng, historical name variants and wartime appointment.",
        "One literal name comparison does not confirm the unmarked original; spelling and initial limitations remain. No independent dated posting or former employer was securely identified.",
        "Seek a signed full name or transliteration, first assignment date and locality. Do not infer nationality or service branch from the printed name.",()),
    25:("Kai-Wah Geral Eng",220,W,R,"Kai-Wah, Kai Wah and Geral Eng, earlier work and wartime service records.",
        "No literal full given-name Army record; the short index field is outside these comparisons. No record independently corroborates all original name components and a dated first assignment.",
        "Verify original naming order, signed spelling, historical field type and first appointment before adopting a variant or an employer.",()),
    26:("Thomas F Eng",220,F,I,"Thomas F./Thomas Eng, Army names and period press.",
        "The sole literal Army hit agrees on F. but no protected field, independently dated place or appointment ties the entry to this filing. Both saved newspaper pages failed to open.",
        "Obtain the signed full F., wartime posting and first duty date; compare local employer records after disambiguation.",()),
    27:("Benjamin M Engel",220,W,I,"Benjamin M./Benjamin Engel, earlier job, wartime personnel and local service history.",
        "The sole literal Army entry omits the middle field; no rank or locality corroborates the filing and a later namesake’s occupation is not transferable.",
        "Ask for exact M., earliest assignment and period locality, then look for a second independent employment marker.",()),
    33:("George W England",220,F,I,"George W. England and the separately numbered George W. Engl, older service and press.",
        "Three of 27 literal Army names give W. and two omit the middle. All five press pointers were inaccessible. The printed Engl original has its own Army comparison; that civilian category cannot be repeated here.",
        "Compare both signed forms, the original field and date and locality before approving a variant, merger, or employment attribution.",()),
    38:("Frank J English",220,F,I,"Frank J./Frank English, Army names, wartime postings and five press pointers.",
        "Two of 20 literal Army names give J. and one omits the middle. All five press pointers were inaccessible and no independent crosswalk ties any posting or employer to this original.",
        "Find signed full J., first assignment and a second independent dated marker, then check local employers.",()),
    40:("John W English",220,F,I,"John W./John English, Army names, civil work and five dated press pointers.",
        "Ten of 110 literal Army names give W. and five omit the middle. The five press pointers did not open. Neither the initials nor a common-name military mention supports an occupation.",
        "Request the full W., specific unit or civilian appointment and dated locality before assigning namesake records.",()),
    41:("Robert English",220,F,I,"Robert English, different military contexts and three period-press pointers.",
        "Eighty-one literal given-name comparisons and no middle or protected field to select a match. The named British SOE candidate and the U.S. Navy admiral have different independently documented careers; neither is linked to this original. All three saved press pages were inaccessible.",
        "Recover signed full name and dated branch, nationality if documented, and locality before choosing any candidate or earlier employer.",
        ("english-soe","english-navy")),
    43:("Ralph Eno",221,W,I,"Ralph Eno, wartime assignments and earlier civilian history.",
        "One literal Army name appears, without a field or independent initial to attach it to the filing. The later name in local-government records does not establish wartime identity or work.",
        "Obtain a signed full name, first posting and dated locality. Do not associate the neighboring Eno record or later officials from surname or name alone.",()),
    44:("Takeo R Eno",221,W,I,"Takeo R./Takeo Eno, separately spelled names and the Fort Snelling class.",
        "The Military Intelligence Service registry records Takeo Eno in the September 1944 Fort Snelling cohort. It does not give the printed R., and the OSS index has no field to tie the records together. The likely training lead is retained but not assigned to the OSS filing or called the immediate predecessor.",
        "Use the signed full R., first OSS orders and the Army/Language School personnel files to test the candidate and establish sequence.",
        ("eno-mis",)),
    46:("John L Enos",221,F,I,"John L./John Enos, 26 literal Army names, wartime affiliation and the saved newspaper pointer.",
        "Two literal Army entries give L. and ten omit the middle. The short field is outside scope of the comparison and the sole saved newspaper page was inaccessible. A postwar MIT release does not establish an earlier employer or service assignment.",
        "Check the original short field, signed full L., dated wartime unit and locality before attaching any namesake’s history.",("enos-mit",)),
}


def build(db,comparison,census,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,PAGE) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned inputs and ordered review interval.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if ({p["row_in_page"] for p in pending["people"]}!=CENSUS.keys()
        or pending["people_matching"]!=21 or HOLDS.keys()|{9}!=CENSUS.keys()):
        raise ValueError("Recheck all remaining page 136 first-inspection gaps.")
    if any(r["row"] in CENSUS for r in comparison["rows"] if r["page"]==PAGE):
        raise ValueError("Do not disregard applicable comparisons in the selected population.")
    histories=db.execute("""SELECT s.source_row_number,a.attempt_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=? ORDER BY s.source_row_number,a.attempt_number""",(PAGE,)).fetchall()
    for r,want in CENSUS.items():
        c=census["counts_by_printed_row"][str(r)]
        if (sum(c.values()),c.get("middle_agrees",0),c.get("middle_absent",0))!=want or [
            (n,a,o,v) for row,n,a,o,v in histories if row==r
        ]!=[(1,"loc","candidate_found" if r in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck literal Army results and discovery history at {PAGE}/{r}.")
    for r,links in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in links.split()):
            raise ValueError(f"Recheck the saved press pointers at {PAGE}/{r}.")
    pair=db.execute("""SELECT p.person_id,length(s.serial_number_normalized),p.possible_duplicate_group
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=? AND s.source_row_number IN (32,33) ORDER BY s.source_row_number""",(PAGE,)).fetchall()
    if (pair[0][0]==pair[1][0] or [r[1] for r in pair]!=[8,None]
        or not pair[0][2] or pair[0][2]!=pair[1][2]):
        raise ValueError("Preserve the separate Engl and England originals and possible-duplicate group.")
    return document(db,started,completed)


def document(db,started,completed):
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=136",
             archival_identifier="RG 226, Entry A1-224, Boxes 219–221",
             locator="PDF page 136; each original retained separately",
             rights_notes="Protected index fields are withheld here."),
        dict(army,key=P+"army",locator="Literal public bulk-record name comparison; a namesake hit does not establish prior work"),
    ]
    for k,url,title,author,repo,date,loc,q,archive in (
        ("army-staff","https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files.html",
         "Records of the Army Staff (Record Group 319): Personal Name Files","National Archives",
         "National Archives and Records Administration",None,"Electronic list; context searched for Charles and Charles Bert Emerson",
         A,"RG 319 Personal Name Files"),
        ("dartmouth42","https://archive.dartmouthalumnimagazine.com/article/1942/8/1/dartmouth-war-directory",
         "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1942-08","Roster search; Emmons appears as another person’s given name",B,None),
        ("dartmouth43","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
         "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-08","Roster search; Emmons appears as another person’s given name",B,None),
        ("english-soe","https://carshaltonwallingtonwar.org.uk/armed-services/special-operations-executive-robert-william-english-of-force-136",
         "Special Operations Executive - Far East: Robert William English of Force 136",None,
         "Carshalton and Wallington’s War",None,"Biographical account of a British SOE namesake; not tied to this OSS index original",C,None),
        ("english-navy","https://v2.usnamemorialhall.org/honorees/radm-robert-h-english-usn/",
         "RADM Robert H. English, USN",None,"U.S. Naval Academy Virtual Memorial Hall",None,
         "Naval career and wartime death of a same-name candidate; no link to this unnumbered filing",B,None),
        ("eno-mis","https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=21",
         "Military Intelligence Service (MIS) Registry Merged (alphabetical)",None,
         "Japanese American Veterans Association",None,"PDF image 21, Takeo Eno and September 1944 Fort Snelling cohort; protected field excluded",B,None),
        ("enos-mit","https://cdn.libraries.mit.edu/dissemination/diponline/AC0069_NewReleases/NewsRelease_1950/AC0069_1952/AC0069_195207_003.pdf#page=1",
         "MIT News Office release listing John L. Enos",None,"MIT Institute Archives & Special Collections","1952-07",
         "PDF image 1, same-name individual in a postwar notice; no dated wartime crosswalk",B,"AC0069, 195207_003"),
        ("eucker-review","https://www.auschwitz.be/images/_bulletin_trimestriel/dt54-55.pdf#page=59",
         "Bulletin trimestriel 54–55: notice on Zwischen den Welten",None,"Fondation Auschwitz","1997",
         "PDF image 59, notice on the Ulshöfer volume; earlier Spanish service and nonvoluntary work before OSS recruitment",C,None),
        ("eucker-geppert","https://www.academia.edu/332272/_Dear_Adolf_Locating_Love_in_Nazi_Germany",
         "‘Dear Adolf!’: Locating Love in Nazi Germany","Alexander C. T. Geppert","Berghahn Books","2010",
         "Printed p. 161 and note 10; identifies Wilhelm K. Eucker as William C. Emker, OSS in North Africa, and cites the memoir",C,None),
        ("eucker-seifert","https://www.kfsr.info/2018/07/blut-bis-an-die-ellenbogen-gandesa-a-ebro-1938-aus-mediziner-rassenschaender-interbrigadist-hans-serelman-der-deutsche-arzt-des-maquis-von-konstantin-seifert/",
         "Blut bis an die Ellenbogen – Gandesa a. Ebro 1938","Konstantin Seifert","Spanienkämpfer.de","2018-07",
         "Paragraphs on the Thälmann Battalion medical orderly; cites Eucker’s memoir, printed p. 103",C,None),
        ("eucker-book","https://auschwitz.be/en/library/online-library/12006-zwischen-den-welten-autobiografie-des-antifaschisten-willy-eucker",
         "Zwischen den Welten: Autobiografie des Antifaschisten Willy Eucker","Willy Eucker; edited by Helmut Ulshöfer",
         "Fondation Auschwitz library catalogue","1993","Catalogue entry; edition locator, not a direct review of the full memoir",B,
         "Fondation Auschwitz library 4605; ISBN 9783888640582"),
    ):
        d=source(P+k,url,title,author,repo,date,loc,q)
        if archive:
            d["archival_identifier"]=archive
        docs.append(d)
    orgs=[dict(key=P+"thaelmann",canonical_name="Thälmann Battalion, International Brigades",
               historical_name="Thälmann-Bataillon",organization_type="military battalion",
               sector="military",country="Spain",
               normalization_notes="Name the specific battalion cited for 1938 Spanish Civil War service; not a civilian employer.")]
    cases={}
    for r,(n,box,old,status,q,m,f,ctx) in HOLDS.items():
        identity="probable" if r==44 else ("ambiguous" if status==I else "unresolved")
        cases[r]=(n,box,old,1,identity,status,None,m,f"Box {box}: {f}",("army",*ctx),[])
    cases[9]=("William C Emker",219,W,1,"high_confidence",R,["Willy Eucker","Wilhelm K. Eucker","Willy Euker"],
        "Geppert and the Fondation Auschwitz review link the uncommon exact indexed name to Willy or Wilhelm Eucker, the same memoir and the North Africa-to-OSS sequence. Seifert cites the same memoir for the earlier role and prints Euker. These sources are not independent where they rely on the autobiography.",
        "Box 219: check the recruitment or intake date, the exact North African assignment or status and any earlier civilian employer. Consult the memoir directly and corroborate its military dates in brigade rosters.",
        ("army","eucker-book","eucker-geppert"),[
            result("thaelmann","Thälmann-Bataillon","Battalion medical orderly","military_assignment","medium",C,
                   "Reported during the 1938 Ebro campaign; appointment dates unknown","documented_prewar",
                   "Seifert, citing Eucker’s account, places him as a medical orderly with the Thälmann Battalion in Spain in 1938.",
                   "The institutional review corroborates broad International Brigades service but not the precise duties. The authors draw on the same memoir, and there were intervening circumstances before OSS. No paid job is inferred.",
                   ("eucker-seifert",),("eucker-review","eucker-geppert","eucker-book"),location=(None,None,"Spain")),
            result(None,None,"Subject to forced labor in North Africa","unknown","medium",C,
                   "After internment in France and before OSS recruitment; dates unknown","documented_prewar",
                   "A Fondation Auschwitz book review places Eucker in forced labor in North Africa before recruitment by OSS.",
                   "This was not voluntary civilian employment. The sources establish a sequence but not an employer, the site, the dates or a direct transfer from forced labor to OSS.",
                   ("eucker-review",),("eucker-geppert","eucker-book")),
        ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        q=HOLDS[r][4] if r in HOLDS else "William C. Emker/Willy and Wilhelm Eucker, Spanish service records, North Africa and OSS recruitment."
        a.update(query_text=f"p. {PAGE}/{r}: {q}",query_variant_type="archival_and_identity_followup",rejection_reasons=cases[r][7])
        if r in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[r].split())} saved newspaper page request(s) inaccessible; not counted as inspected."
    for d in bundle["sources"]:
        d["access_date"]=DATE
    if (len(bundle["research_attempts"]),len(bundle["claims"]))!=(21,2):
        raise ValueError("Recheck the number of first inspections and documented roles.")
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
