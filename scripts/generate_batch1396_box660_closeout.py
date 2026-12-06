"""Review every Box 660 filing, using inspected manuscripts and private Army comparisons."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-05", 660, 400, "b1396-box660-"
OUT = ROOT / f"research/evidence-box660-closeout_batch-1396_{DATE}.json"
REVIEWER = "Before OSS: Box 660 documentary review"
SORAVIA = "https://intellettualinfuga.com/api/files/29%20ago%202024%2C%2015-rls1sadzlj-ARTN_ENG_ROSENTHALFranz_agg.pdf"
U, F, H, ID, DONE, FOUND = ("unresolved","confirmed","high_confidence","needs_identity_review",
                           "completed","verified_employer_found")
SAM, ARTHUR, ELIOTT, SVEN, JULIUS, JOHN, ALFRED, MARTIN, FRANZ, LESLIE, FRANCIS = (8,10,11,14,15,18,19,21,24,27,28)
ENTRY_CARDS = {
    ARTHUR:("100842","072","ROSENBLATT ARTHUR J",171,"Retail manager category"),
    ELIOTT:("200642","157","ROSENBLATT ELIOT H",171,"Insurance sales category"),
    SVEN:("190743","771","ROSENDAHL SVEN H",175,"Machinery oiler category"),
    LESLIE:("220942","992","ROSENZWEIG LESLIE",304,"Student category; institution unknown"),
}
MISSING = {13,15,19,28,29}
LEADS = {
    SAM:"Same name and compatible civilian service are leads only. The Fuller library catalog mentions the photographer’s OSS work but neither ties him to the CAF-6 jacket nor names a pre-OSS employer.",
    JULIUS:"The exact field is absent from the Army data. A single exact-name card differs in one digit. This could be a transcription error or a different filing; no independent corroboration identifies the card holder.",
    MARTIN:"The exact field returns a record with an unreadable name and invalid entry date. The municipally indexed Martin P. Rosenmeyer has no inspected Army-to-OSS bridge; neither source provides an attributable role.",
    FRANCIS:"A wartime OSS roster confirms the officer. A separate enlisted intake name match lacks an identifier bridging that enlistment to the commission; its civil occupation code is not assigned to the officer.",
}
FRANZ_MATCH = ("An exact, nonshared Army field and name link the index to the May 1943 card. Yale, Iranica "
               "and Soravia's archival study link the same Semitic-language scholar to OSS; the latter "
               "distinguishes Florence, Berlin, Oxford, Cincinnati, basic training and subsequent Army specialist training.")
JOHN_MATCH = ("The protected field and base name link the index to a reserve-card candidate, but the card’s encoded "
              "birth year differs from the Smithsonian’s 1924 cohort. The Harvard and Smithsonian biographies "
              "support the university-to-Army sequence, not the card’s exact date or a last posting before OSS.")
ROWS = {
    SAM:("Sam Rosenberg","CAF-6",ARCHIVE,3,U,ID,LEADS[SAM],"Inspect the signed civilian appointment and ask the Fuller archive for dated early photographic work.",("fuller","army")),
    9:("Shirley Rosenberg","CAF-5",ARCHIVE,3,U,ID,"Two Army name leads lack a comparable field or independent link to this civilian index row.","Identify the signed middle name, appointment papers and employment statement.",("army",)),
    ARTHUR:("Arthur J Rosenblatt","T-3",ARCHIVE,4,F,TEMPORAL,"The initialized name and exact field agree; the August 1942 card gives a general retail-manager category, not a store.","Find the retail employer and the dated transfer into OSS.",("army","code171")),
    ELIOTT:("Eliott H Rosenblatt","PVT",ARCHIVE,4,F,TEMPORAL,"The exact nonshared field and given-name variant Eliot with the same surname and middle initial preserve the earlier identity decision. The June 1942 card lists insurance sales, not a named firm.","Verify the signed variant, the insurer and the immediate Army assignment.",("army","code171")),
    12:("Shirley S Rosenblatt","CAF-4",ARCHIVE,3,U,ARCHIVE,"No exact initialized-name Army entry was found and the distinct Shirley Rosenberg filing does not supply this filer’s identity or work history.","Request the CAF-4 appointment and signed prior employment statement.",("army",)),
    13:("William A Rosenborough","LT COL",ARCHIVE,3,U,ARCHIVE,"The Army enlisted name comparison and separate padded field lead miss. They cannot exclude a commissioned Army record.","Search officer registers and commissioning orders under the signed surname.",("army",)),
    SVEN:("Sven H Rosendahl","SGT",ARCHIVE,3,F,TEMPORAL,"An exact name and unshared field match a July 1943 Army card. Its occupational group concerns machinery oilers; the workplace and interval to OSS are not identified.","Check earlier payroll or seagoing records without assuming he worked aboard a ship.",("army","code175")),
    JULIUS:("Julius A Rosenfeld","CPL",ARCHIVE,3,U,ID,LEADS[JULIUS],"Compare the signed personnel jacket to the original Army card before applying its occupation.",("army",)),
    16:("Meriam H Rosenfeld","CAF-4",ARCHIVE,3,U,ARCHIVE,"No literal-name match or dated contemporaneous civilian work linked this filed spelling to another record.","Request signed name, CAF appointment and employment history; preserve Meriam.",("army",)),
    17:("Miria S Rosenfeld","CAF-4",ARCHIVE,3,U,ARCHIVE,"No literal-name match or reliable appointment record connects this filing to another Miria or Miriam. The two CAF-4 Rosenfeld records remain distinct.","Check the signed full name and appointment record before treating spellings as variants.",("army",)),
    JOHN:("John M Rosenfield III","T-5",DONE,3,H,TEMPORAL,JOHN_MATCH,"Find the original reserve image and dated Army unit transfers. Do not assign the inconsistent card date to the profile.",("harvard","smithsonian","army")),
    ALFRED:("Alfred Rosenhal","SGT",DONE,5,H,DONE,"The peer-reviewed Dania study corroborates the wartime Alfred Rosenthal spelling and rank, not the number of his prior Army unit. The printed field has no exact hit and twelve surname-variant Army leads are not substitutes for a signed cross-reference.","Retrieve the personnel jacket and reconnaissance-battalion transfer order; retain the printed spelling.",("dania","army")),
    20:("Elizabeth J Rosenheim","P-1",ARCHIVE,3,U,ARCHIVE,"No exact-name Army card or accessible evidence links the P-1 appointment to a dated civilian role.","Use the signed appointment papers to verify the complete name and earlier work.",("army",)),
    MARTIN:("Martin P Rosenmeyer Jr.","PFC",ARCHIVE,3,U,ID,LEADS[MARTIN],"Check the original protected field, suffix, and service dates against the jacket and original card image.",("army","hannibal")),
    22:("Frank L Rosenstock","WAE",ARCHIVE,3,U,ARCHIVE,"No exact initialized Army name hit and no contemporary signed evidence established an earlier employer; WAE is not a job title.","Request the intermittent appointment instrument and evidence of earlier employment.",("army",)),
    23:("Alvin Rosenthal","",ARCHIVE,3,U,ID,"The Army surname/given-name search returns four candidates with different initials and dates. The ungraded filing does not select among them.","Establish full signed name and branch; require more than name agreement.",("army",)),
    FRANZ:("Franz W Rosenthal","T SGT",DONE,3,F,FOUND,FRANZ_MATCH,"Request the exact ASTP institution and transfer order and the original 1941 Hebrew Union College employment certification.",("army","yale","iranica","soravia","zfl")),
    25:("Hilda G Rosenthal","",ARCHIVE,3,U,ARCHIVE,"The initialized name yields no Army entry or securely linked dated civilian appointment.","Use the signed name, any documented alias, and prior work statement.",("army",)),
    26:("Laura L Rosenthal","CAF-5",ARCHIVE,3,U,ARCHIVE,"No exact initialized Army entry or reviewed source dated a matching civilian job before the CAF-5 filing.","Use the original appointment, not a present-day namesake, for the earlier employer.",("army",)),
    LESLIE:("Leslie Rosenzweig","T-5",ARCHIVE,3,F,TEMPORAL,"The exact nonshared field and name give a September 1942 Army entry and student category; the institution and transition to OSS are not identified.","Find enrollment or earlier payroll records and the transfer order.",("army","code304")),
    FRANCIS:("Francis C Rosett","1ST LT",ARCHIVE,3,F,TEMPORAL,LEADS[FRANCIS],"Check a commissioning record explicitly bridging the enlisted and officer files.",("army","oss-roster")),
    29:("Stephen O Rosetti","MAJ",ARCHIVE,3,U,ARCHIVE,"The literal name and separately evaluated padded field do not yield an Army enlisted card. No independent major’s posting was verified.","Check signed name variants and the appropriate officer rolls and assignment orders.",("army",)),
}


def verify(db,archive):
    assert db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
            coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()==[
        (r,*case[:2],"","230/86/39/06") for r,case in ROWS.items()]
    indexed, review = plan(db,PAGE,PAGE,True)
    cohort = {k:v for k,v in review.items() if v["row"] in ROWS}
    assert not any(v["shared_identifier"] for v in cohort.values())
    assert {v["row"] for v in cohort.values() if v["comparison_basis"]=="seven_digit_zero_padded_lead"}=={13,28,29}
    assert {v["row"] for v in cohort.values()}==MISSING | ENTRY_CARDS.keys() | {JOHN,FRANZ,MARTIN}
    observed = {}
    for c in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        v = cohort.get((c.source_record_id,c.person_id))
        if v:
            assert v["row"] not in observed
            observed[v["row"]] = (c.alignment,c.entry_date_code,c.occupation_code,c.army_name,c.card_layout,c.birth_year_code)
    expected = {
        r:("name_conflict" if r==ELIOTT else "name_agrees",*v[:3],ENTRY,
           {ARTHUR:"12",ELIOTT:"20",SVEN:"22",LESLIE:"21"}[r]) for r,v in ENTRY_CARDS.items()
    }
    assert observed==expected | {
        JOHN:("name_agrees","291042","992","ROSENFIELD JOHN M LRD",RES,"27"),
        FRANZ:("name_agrees","170543","031","ROSENTHAL FRANZ W",ENTRY,"14"),
        MARTIN:("name_conflict","575553","945","TUV Z DZ",ENTRY,"55"),
    }
    probes = {}
    for r,last,first,mi,suffix,protected in db.execute("""SELECT source_row_number,last_name,first_name,
        middle_name_or_initial,suffix,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,)):
        probes[str(r)] = NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),protected or "",bool(mi or suffix))
    probes["11-variant"] = NameProbe(("ROSENBLATT","ELIOT","H"))
    probes["19-variant"] = NameProbe(("ROSENTHAL","ALFRED"),require_all_tokens=False)
    hits = scan_name_leads(archive,probes)
    assert tuple(len(hits[str(r)]) for r in ROWS)==(17,2,1,0,0,0,1,1,0,0,0,0,0,0,0,4,1,0,0,1,1,0)
    assert [hits["15"][0].digit_differences,len(hits["11-variant"]),len(hits["19-variant"])]==[1,1,12]


def documents():
    idx,army,tech,code = official()
    docs = [dict(index_doc(idx,P,PAGE,8,BOX),locator="Printed p. 400, rows 8–29; Box 660"),
            dict(army,key=P+"army",locator="Exact and bounded name comparisons; protected fields withheld"),
            dict(tech,key=P+"tech",locator="Images 45–46, enlisted and Enlisted Reserve Corps layouts")]
    docs += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                 locator=f"Physical image {i}; civilian category groups") for i in (171,175,304)]
    for key,url,title,author,repo,date,locator,quality in (
      ("soravia",SORAVIA+"#page=6","Franz Rosenthal","Bruna Soravia","Firenze University Press; Intellectuals Displaced from Fascist Italy",
       "2024-08-27","Pp. 6–7, 9–10 and 15–16; Landschulheim, Lehranstalt, the Corpus project, Hebrew Union College and Army training. Underlying source AJA MS-30 Box 9 Folder 34 (1941 employer letter), cited by author.",B),
      ("yale","https://news.yale.edu/2003/04/15/memoriam-franz-rosenthal-87","In Memoriam: Franz Rosenthal, 87",None,"Yale News","2003-04-15","Biographical sequence: Florence, Berlin, Hebrew Union College, Army, and OSS",B),
      ("iranica","https://www.iranicaonline.org/articles/rosenthal-franz/","Rosenthal, Franz","Hans Hinrich Biesterfeldt","Encyclopaedia Iranica","2018-02-26","Early career paragraphs: Florence, Berlin and Cincinnati",C),
      ("zfl","https://www.zflprojekte.de/sprachforscher-im-exil/index.php/katalog-m-z/r/398-rosenthal-franz","Rosenthal, Franz",None,"Verfolgte deutschsprachige Sprachforscher",None,"Opening chronology: Florence, Berlin 1937–38, Oxford collaboration and Army cook",C),
      ("harvard","https://news.harvard.edu/gazette/story/2017/04/john-max-rosenfield-89/","John Max Rosenfield, 89","Harvard Faculty of Arts and Sciences","Harvard Gazette","2017-04-05","Memorial minute: Texas study and later Army service; does not give an exact enlistment date",B),
      ("smithsonian","https://archive.asia.si.edu/research/freer-medal/default.asp","John Rosenfield Receives The Freer Medal",None,"Smithsonian National Museum of Asian Art","2012","Medal biography: 1924 Dallas birth cohort, University of Texas and Army sequence",B),
      ("dania","https://shs.zgodovinsko-drustvo-kovacic.si/sites/default/files/shs2011-1.pdf#page=139","American Intelligence Team ‘Dania’ and its Activities among Slovenian Partisans during World War II","Blaž Torkar","Studia Historica Slovenica","2011","Printed p. 139, OSS Sergeant Alfred Rosenthal; no earlier battalion number",C),
      ("oss-roster","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=3","Battle Participation Awards: Northern France Campaign","Office of Strategic Services","National Archives and Records Administration","1945","104-10165-10120, image 3, 1st Lt. Francis C. Rosett; OSS service only",A),
      ("fuller","https://www.buckyverse.org/en/from_the_library_of_rbf/from_the_library_of_rbf.pdf#page=126","From the Library of R. Buckminster Fuller","Tony Gwilliam; Allegra Fuller Snyder","Tensegrity International",None,"Sam Rosenberg book entry; OSS photographer lead only, no demonstrated link to this index filing",C),
      ("hannibal","https://hannibal.lib.mo.us/heritage%20seekers/Cemetery%20PDFs2/St_Marys_Catholic_Cemetery.pdf#page=146","St. Mary’s Catholic Cemetery index",None,"Hannibal Free Public Library",None,"Martin P. Rosenmeyer entry; namesake lead only, no OSS link",C),
    ):
        docs.append(source(P+key,url,title,author,repo,date,locator,quality))
    return docs


def roles(row):
    if row==FRANZ:
        return [
            result("florence","Landschulheim Florenz","Teacher","employment","high",B,"Documented in 1936",EARLY,
                "Rosenthal taught in 1936 at the Landschulheim Florenz, the boarding school at Villa Pazzi in Fiesole.",
                "Soravia names the historical school. Yale and Iranica independently corroborate the Florence-area teaching; this is not his last civilian role.",
                ("soravia","yale","iranica"),start="1936",location=("Fiesole","Tuscany","Italy"),field="named"),
            result("berlin","Lehranstalt für die Wissenschaft des Judentums","Instructor in Semitic languages","employment","high",B,"1937–1938",EARLY,
                "Rosenthal taught Semitic languages at the Berlin Lehranstalt after returning from Italy.",
                "The institute had earlier used Hochschule; the title Lehranstalt is attested for Rosenthal’s tenure. The linguistic biography gives 1937–1938.",
                ("soravia","iranica","zfl"),start="1937",end="1938",location=("Berlin","Berlin","Germany"),field="named"),
            result("warburg","Warburg Institute","Corpus Platonicum research collaborator","professional_affiliation","high",B,"Before Cincinnati in February 1940; project and grant dates not fixed",EARLY,
                "Rosenthal collaborated on the Warburg-supported Corpus Platonicum in England, initially unpaid and subsequently grant-supported.",
                "The outside Society for the Protection of Science and Learning grant is not proof of a Warburg salary or an Oxford teaching appointment.",
                ("soravia","zfl"),end="1940",location=("Oxford",None,"United Kingdom")),
            result("army","U.S. Army","Army cook during basic training","military_assignment","high",B,"Army entry May 17, 1943; training dates not fixed","strongly_date_bounded",
                "Rosenthal entered the Army on May 17, 1943, and underwent basic training in New Jersey as an Army cook.",
                "The exact card dates Army entry. Soravia documents basic training before specialist training and OSS. It does not name the training post.",
                ("soravia","army","zfl"),start="1943-05-17",location=(None,"New Jersey","United States")),
        ]
    if row not in ENTRY_CARDS:
        return []
    raw,code,_,page,label = ENTRY_CARDS[row]
    date = historical_entry_date(raw)
    # An intake date is not the OSS transfer date. In June 1942 the
    # formal OSS already existed, so even Eliott's role stays qualified.
    return [result("army","U.S. Army","Army entry (unit unknown)","military_assignment","medium",A,"Army intake date",OPEN,
                f"The matching Army card dates entry to {date}.","The Army entry is not linked to a dated posting or OSS transfer.",
                ("army","tech"),start=date),
            result(None,None,label,"student" if row==LESLIE else "unknown","medium",A,"Civilian category at Army intake",OPEN,
                f"The Army intake record classifies the civilian role under code {code}: {label}.",
                "The recorded category does not establish a precise workplace, school, job dates, or immediacy.",
                ("army",f"code{page}"))]


def revise(db,b,key,org_key,match,statement,timing,refs,**changes):
    statement_db = db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),))
    current = dict(zip((c[0] for c in statement_db.description),statement_db.fetchone(),strict=True))
    current.update(changes)
    for name in ("affiliation_id","organization_id","created_at","updated_at"):
        current.pop(name)
    b["affiliations"].append(dict(current,key=key,organization_key=P+org_key,research_notes=timing))
    claim_type = ("immediate_pre_oss_affiliation" if current["immediate_pre_oss"] else
                  "last_civilian_pre_service" if current["last_civilian_pre_service"] else "other_pre_oss_affiliation")
    b["claims"].append(dict(key=key.replace("-b82","-claim-b82"),person_id=current["person_id"],
        affiliation_key=key,claim_type=claim_type,claim_text=statement,evidence_paraphrase=statement,
        identity_match_assessment=match,temporal_assessment=timing,match_notes=match,source_quality=current["source_quality"],
        claim_confidence=current["claim_confidence"],publication_status=current["publication_status"],
        sources=[dict(source_key=P+r) for r in refs]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs = [existing_org(db,P+"army",ARMY_ID),
            existing_org(db,P+"astp","fca60c0c-b288-54f2-b3a9-5ab0370f00eb")]
    for short,key in (("huc","franz-rosenthal-huc-b821"),("texas","john-rosenfield-texas-b820"),("mid","john-rosenfield-mid-b820")):
        org_id, = db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),)).fetchone()
        orgs.append(existing_org(db,P+short,org_id))
    for key,name,kind,city,state,country,note in (
        ("florence","Landschulheim Florenz","boarding school","Fiesole","Tuscany","Italy","Villa Pazzi school; not the similarly named school in Herrlingen."),
        ("berlin","Lehranstalt für die Wissenschaft des Judentums","rabbinical seminary","Berlin","Berlin","Germany","Historical name during tenure; earlier title Hochschule für die Wissenschaft des Judentums."),
        ("warburg","Warburg Institute","research institute",None,None,"United Kingdom","Supports the Corpus Platonicum collaboration; not a claim to a salaried position."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,
                         sector="academia_and_research",city=city,state_or_region=state,country=country,normalization_notes=note))
    cases = {r:(name,BOX,old,n,id,status,["Eliot H. Rosenblatt"] if r==ELIOTT else None,match,
                f"Box 660: {follow}",refs,roles(r))
             for r,(name,_,old,n,id,status,match,follow,refs) in ROWS.items()}
    b = assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids = {}
    for a in b["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[1])
        ids[r] = a["person_id"]
        a.update(query_variant_type="box660_documentary_review",candidate_sources_rejected=int(r in LEADS or r in (9,23)),
                 query_text=f"{cases[r][0]}: literal and variant spellings; wartime index, earlier work, Army and repository searches; "
                            + "; ".join(cases[r][9]),rejection_reasons=cases[r][7])
    revise(db,b,"franz-rosenthal-huc-b821","huc",FRANZ_MATCH,
           "Hebrew Union College in Cincinnati is Rosenthal’s last documented civilian employer before Army induction.",
           "The 1941 letter to the draft board certifies employment as reported by Soravia. Yale and Iranica identify the faculty affiliation from 1940. The later offer of a different chair was declined.",
           ("soravia","yale","iranica","army"),role_title="Research and teaching in Semitic studies")
    revise(db,b,"franz-rosenthal-army-b821","astp",FRANZ_MATCH,
           "The Army Specialized Training Program in New York is Rosenthal’s latest documented Army affiliation before OSS.",
           "Soravia places ASTP after New Jersey basic training and before OSS. No precise campus, dates or transfer order are established.",
           ("soravia","yale"),organization_name_as_found="Army Specialized Training Program",role_title="Army Specialized Training Program participant",
           start_date=None,end_date=None,date_precision="After 1943 induction; exact training and transfer dates unknown",
           pre_oss_temporal_basis="probable_immediate",state_or_region="New York",city=None)
    revise(db,b,"john-rosenfield-texas-b820","texas",JOHN_MATCH,
           "John Max Rosenfield studied art at the University of Texas at Austin before Army service.",
           "Harvard and Smithsonian establish the sequence, not the last enrollment day or year. The affiliation is attendance, not employment.",
           ("harvard","smithsonian"),end_date=None,identity_confidence=H,
           date_precision="Before wartime Army service; enrollment dates not established")
    revise(db,b,"john-rosenfield-mid-b820","mid",JOHN_MATCH,
           "Harvard’s memorial places Rosenfield in the Army’s Military Intelligence Division.",
           "The independent biographies do not date the specific assignment relative to OSS. The reserve card’s exact date is not attributed.",
           ("harvard","smithsonian"),start_date=None,identity_confidence=H,date_precision="Wartime, exact dates and sequence uncertain")
    b["claims"].append(dict(key="identity-john-rosenfield-b820",person_id=ids[JOHN],claim_type="identity",
        claim_text="The index, reserve candidate and institutional biographies support a high-confidence identification of John Max Rosenfield.",
        evidence_paraphrase="An exact nonshared field, distinctive name and compatible Army chronology support the identification. The reserve demographic field is not consistent enough to confirm the match.",
        identity_match_assessment=JOHN_MATCH,temporal_assessment="The institutional chronology places art studies before Army service.",
        match_notes="The birth-year discrepancy and unresolved reserve date are recorded separately.",
        source_quality=B,claim_confidence="high",publication_status="published",
        sources=[dict(source_key=P+s) for s in ("index","army","harvard","smithsonian")]))
    for r,observation in LEADS.items():
        b["claims"].append(dict(key=P+f"lead-{r}",person_id=ids[r],claim_type="identity",
            claim_text=observation,evidence_paraphrase=observation,identity_match_assessment=observation,
            temporal_assessment="A lead only; no dated earlier role is attributed.",match_notes=ROWS[r][7],
            source_quality=A if r!=SAM else C,claim_confidence="low",publication_status="withheld_low_confidence",
            sources=[dict(source_key=P+s) for s in ("index",*ROWS[r][8])]))
    b["claims"].append(dict(key=P+"john-reserve-conflict",person_id=ids[JOHN],claim_type="identity",claim_text=JOHN_MATCH,
        evidence_paraphrase=JOHN_MATCH,identity_match_assessment=JOHN_MATCH,
        temporal_assessment="The conflicting reserve date is excluded, not treated as the date of Army entry.",
        match_notes=ROWS[JOHN][7],source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+s) for s in ("index","army","tech","smithsonian")]))
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
