"""Box 645: documented newspaper work, qualified French assignments, and distinct Army filings."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, PAGE = "2026-12-05", 645, 392
P = "b1381-box645-"
OUT = ROOT / f"research/evidence-box645-closeout_batch-1381_{DATE}.json"
REVIEWER = "Before OSS: Box 645 documentary review"
H, U, PROBABLE = "high_confidence", "unresolved", "probable"
EMP = "verified_employer_found"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
REG, RES = "enlistment", "enlisted_reserve_corps"
RIESS, IVAN, RIGOT = 21, 24, 32
NO_HIT = {22, 27}
NOTES = {25:"photogra",28:"Honorab",29:"French",30:"Record",32:"French",
         36:"photogra",42:"also AS",45:"photogra"}
RIESS_ID = ("Lazareff’s first-person recollection, the biographical register and the CIA retrospective "
            "agree on the distinctive name and journalism career. The filing is consistent with the reported "
            "1944 OSS application, which the CIA study says was declined. Listing and application do not "
            "establish appointment, and later references to OSS work do not establish the effective date or terms.")
RIGOT_ID = ("The rare indexed name and French notation agree with the French military archive inventory, "
            "which points to two historical folders, and with the U.S. Army’s independent identification of "
            "Rigot in the joint Allied program. The earlier French postings come from a local account and "
            "remain qualified until the actual French orders are examined.")

ROWS = {
    21:("Curt Riess","",H,EMP,("lazareff","heuss","munzinger","ava","cia","esquire"),
        RIESS_ID,"Request the application and any later official appointment. Confirm newspaper tenure and leave both immediate and last-civilian flags unset."),
    22:("George J Riester","2nd Lt",U,ARCHIVE,(),
        "Zero-padding the shortened protected field did not yield a matching Army card; the rank does not establish a preceding assignment.",
        "Read original identifier, earliest orders and dated pre-service history."),
    23:("Edward L Rigby","Caf-3",U,ARCHIVE,(),
        "The indexed civilian grade and adjacent surname are not evidence of a previous employer or relationship to the technician.",
        "Find the signed appointment and a dated earlier employment record."),
    24:("Ivan B Rigby","T-4",H,TEMPORAL,("folk-art","smithsonian"),
        "The exact Army field, full indexed name and birth cohort support identity and April 1942 intake. "
        "The museum finding aid names Pratt design teaching, but neither it nor the oral-history guide dates that appointment before intake.",
        "Check Pratt’s pre-1942 faculty registers or contracts, then the first OSS assignment."),
    25:("Horace A Rigg","",U,ARCHIVE,(),
        "The clipped photogra note could refer to file contents. It does not establish a photography job or identify a company.",
        "Inspect original photo notation and dated employment statement."),
    26:("Elizabeth S Riggin","Caf-4",U,ARCHIVE,(),
        "No dated institutional appointment has been tied to this civilian filing. Distinct Riggin entries remain separate.",
        "Find signed career history and a second identity marker."),
    27:("George B Riggin","Maj",U,ARCHIVE,("riggin1949",),
        "The shortened-field Army comparison was negative. A same-name 1949 document uses the major grade but does not establish the pre-OSS assignment or direct file linkage.",
        "Check original protected field, first military appointment and earlier work."),
    28:("Jewell W Riggin","Caf-3",U,ARCHIVE,(),
        "The literal Honorab fragment is not expanded into an award, discharge or title.",
        "Inspect the complete notation and chronology in the jacket."),
    29:("Elizabeth P Riggs","Caf-4",U,ARCHIVE,(),
        "French is preserved as a printed note, not treated as citizenship, a language post or a prior employer.",
        "Verify signed biographical and employment forms and the meaning of the note."),
    30:("Lawrence S Riggs","1st Lt",U,ARCHIVE,(),
        "The Record note and grade are file clues, not a verified earlier unit or named employer.",
        "Read the Record item and identify dated assignments."),
    31:("Walter M Riggs Jr.","Pfc",H,TEMPORAL,(),
        "Army intake is linked by exact protected field and matching name. The student category gives no school and is inconsistent with attribution of the much earlier adult namesake’s career.",
        "Verify school, earlier employment and initial OSS date."),
    32:("Andre Rigot","S/Lt",H,TEMPORAL,("shd","tharva","army-sussex"),
        RIGOT_ID,"Request SHD GR 28 P 4 169/26 and GR 16 P 511563 for the transfer order; French assignment and OSS collaboration may have overlapped."),
    33:("Catherine Rigsbee","Caf-8",PROBABLE,ARCHIVE,("rigsbee1946",),
        "A 1946 voucher identifies F. Catherine Rigsbee as an administrative assistant. It does not establish earlier work or independently link the personnel jacket to a civilian namesake.",
        "Check signed full name and work history; do not project the voucher backward."),
    34:("Edward F Rijos","T-3",H,TEMPORAL,(),
        "The exact Army card supports the full indexed name, April 1942 entry and post office clerks category, but no branch office, employing authority or first OSS assignment.",
        "Locate a dated postal register or civilian work statement and first orders."),
    35:("Alvin F Riley","T/Sgt",U,ARCHIVE,(),
        "The common surname and grade do not supply a corroborated military unit or a civilian employer.",
        "Verify exact identity, earlier unit and dated employment."),
    36:("Anne J Riley","Caf-4",U,ARCHIVE,(),
        "The printed photogra fragment does not substantiate a photography occupation or paid role.",
        "Find the complete photo notation, signed appointment and earlier work."),
    37:("Elizabeth A Riley","Caf-5",U,ARCHIVE,(),
        "No distinct workplace is established by the indexed civilian grade or other common-name listings.",
        "Find full name, locality match and dated employment or appointment."),
    38:("Henry D Riley","1st Lt",U,ARCHIVE,(),
        "The indexed rank and a common name do not establish an earlier unit or occupation.",
        "Locate commission and previous assignment, with independent corroboration."),
    39:("Horace B Riley","",U,ARCHIVE,(),
        "This unranked filing is not identified with similarly named military or civilian candidates.",
        "Check original identifiers and earliest dated affiliation."),
    40:("James A Riley","Pvt",H,TEMPORAL,(),
        "The exact Army card supports July 1944 intake and the student category, which does not identify a school or relationship to the separate James L. Riley filing.",
        "Find an enrollment register or civilian application and initial orders."),
    41:("James L Riley","M/Sgt",H,ARCHIVE,(),
        "The exact-name Army entry is from January 1946 after OSS dissolution; it is identity context and not evidence of an earlier assignment or employer.",
        "Find initial wartime orders or an earlier dated record; do not transfer the 1946 occupation."),
    42:("John E Riley","T-5",H,TEMPORAL,(),
        "This exact card dates March 1945 Army intake and a drivers category. The distinct protected field differentiates this filing from the next John E. Riley.",
        "Read the complete also AS notation and find date of first OSS association and earlier employer."),
    43:("John E Riley","Pfc",H,TEMPORAL,(),
        "The separate exact card records December 1942 Reserve enrollment and a student category; no activation date, school or employer is established.",
        "Verify activation and first assignment. Keep this distinct from the adjacent technician’s file."),
    44:("Leonard C Riley","T-4",U,ARCHIVE,(),
        "No earlier employer or unit is verified by the rank or other Riley entries.",
        "Verify the original appointment and work statement against an independent record."),
    45:("Lois A Riley","Caf-4",U,ARCHIVE,(),
        "The clipped photogra note could describe file material. It does not establish a paid photography position.",
        "Examine original note and any signed earlier job statement."),
    46:("Margaret R Riley","Caf-5",U,ARCHIVE,(),
        "Civilian grade and name alone do not identify her prior institution.",
        "Verify signed identity and dated appointment or employment evidence."),
}
ARMY = {
    24:("010442","032","Teachers and instructors, not elsewhere classified",171,REG),
    31:("060343","992","Students",304,REG),
    34:("040942","127","Post office clerks",171,REG),
    40:("180744","992","Students",304,REG),
    42:("050345","736","Chauffeurs and drivers, bus, taxi, truck or tractor",174,REG),
    43:("151242","992","Students",304,RES),
}
LATE = {41:("230146","350",REG)}


def verify(db, file):
    actual = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert actual == [(PAGE,r,*v[:2],NOTES.get(r,""),"230/86/39/03" if r==RIESS else "230/86/39/04")
                      for r,v in ROWS.items()]
    assert db.execute("""SELECT count(distinct person_id) FROM source_records JOIN person_source_links USING(source_record_id)
                         WHERE box_number=?""",(BOX,)).fetchone() == (26,)
    assert db.execute("""SELECT count(distinct nullif(trim(serial_number_normalized),'')),count(*)
                         FROM source_records WHERE source_page=? AND source_row_number IN (42,43)""",
                      (PAGE,)).fetchone()==(2,2)
    cards = {r["row"]:r for r in compare(db,file,PAGE,PAGE,True,True)["rows"] if r["row"] in ROWS}
    expected = dict(LATE)
    expected.update({r:(d,c,l) for r,(d,c,_,_,l) in ARMY.items()})
    assert set(cards)==set(expected)|NO_HIT
    for r,card in cards.items():
        hits = [(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],
                 x["private_card_context"]["layout"]) for x in card["matches"]]
        assert (card["comparison_basis"],card["shared_identifier"],hits)==(
            "seven_digit_zero_padded_lead" if r in NO_HIT else "exact_eight_digit",False,
            [("name_agrees",*expected[r])] if r in expected else []),r


def roles(r):
    if r==RIESS:
        return [
            result("paris","Paris-soir","Correspondent in Berlin, later in New York","employment","high",B,
                   "Berlin before exile; U.S. correspondence documented by the 1936–37 visit",EARLY,
                   "Editor Pierre Lazareff identified Riess as the Paris-soir sports correspondent in Berlin and subsequently as its correspondent in New York.",
                   "The contemporary editor’s account confirms the outlet and cities but not a continuous term, a bureau-chief appointment, or his last job before the OSS application.",
                   ("lazareff","heuss"),("munzinger",),field="named"),
            result("mittag","12-Uhr-Blatt","Sports journalist and editor","employment","high",B,
                   "Berlin career before leaving Germany in 1933; precise dates unverified",EARLY,
                   "Riess’s literary agency identifies him with the Berlin newspaper 12-Uhr-Blatt, whose sports section he edited. The biographical register corroborates the newspaper work.",
                   "This is a named earlier newspaper, not the French correspondent post or proof of the final civilian employer.",
                   ("ava","munzinger"),field="named",location=("Berlin",None,"Germany")),
            result("esquire","Esquire","Bylined contributor","professional_affiliation","high",C,
                   "May 1940 issue only",EARLY,
                   "The May 1940 issue lists a contribution under Riess’s name.",
                   "A byline documents the contribution, not a staff contract, pay status, or a continuous appointment.",
                   ("esquire",),("lazareff",)),
            result("self","free-lance writer","Freelance writer","self_employment","high",A,
                   "Reported in the history of his 1944 application; actual term unverified",OPEN,
                   "The CIA retrospective describes Riess as a freelance writer in the United States and says his 1944 OSS application was declined.",
                   "This is documented work, not a date of departure from freelancing or an immediate-pre-OSS sequence. A later appointment has not been verified.",
                   ("cia",),("lazareff",),location=(None,None,"United States")),
        ]
    if r==RIGOT:
        return [
            result("zouaves","Régiment des Zouaves de Constantine","Adjudant-chef (reported)","military_assignment","medium",C,
                   "Reported before the December 1943 transfer",EARLY,
                   "The local account identifies Rigot as an adjudant-chef in the Constantine Zouave regiment before his reported transfer in December 1943.",
                   "The French inventory confirms the personal file locator, not the content of the transfer order. No implied civilian employer, regiment number, or immediate OSS transfer.",
                   ("tharva",),("shd","army-sussex")),
            result("bcra","BCRA","French intelligence assignment (reported)","military_assignment","medium",C,
                   "December 1943 transfer reported; overlap with the 1944 joint program possible",OPEN,
                   "The local history reports a December 1943 transfer to the French intelligence organization it identifies separately as the BCRA.",
                   "The narrative transposes the initials in the transfer sentence. The source's own organization note supplies BCRA; the precise organization and order need archival verification.",
                   ("tharva",),("shd","army-sussex")),
        ]
    if r not in ARMY:
        return []
    raw,code,label,pg,layout = ARMY[r]
    date = historical_entry_date(raw)
    reserve, early = layout==RES, r==IVAN
    role = "Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)"
    return [
        result("army","U.S. Army",role,"military_assignment","high" if reserve or early else "medium",
               A,"Exact recorded date",EARLY if early else OPEN,
               f"The exact-field, same-name Army record dates {'Reserve enrollment' if reserve else 'intake'} to {date}.",
               "The enrollment record does not establish activation or an initial OSS posting." if reserve else
               "Intake does not identify a unit assignment or first OSS date.",
               ("army","tech"),start=date),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               "Historical occupation category on the intake or enrollment record",EARLY if early else OPEN,
               f"The Army card records civilian category {code}: {label}.",
               "This is a coded category, not a named workplace, school, specific service posting, or duration of employment.",
               ("army",f"code-{pg}")),
    ]


def documents():
    idx,army,tech,codebook = official()
    revised = [dict(index_doc(idx,P,PAGE,21,BOX),locator="Printed p. 392, rows 21–46; Box 645; first filing has a different location"),
               dict(army,key=P+"army",locator="Box 645 filing comparison; protected fields withheld"),
               dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake and Reserve layouts")]
    for pg in sorted({v[3] for v in ARMY.values()}):
        revised.append(dict(codebook,key=P+f"code-{pg}",stable_url=codebook["stable_url"]+f"#page={pg}",
                            locator=f"Physical image {pg}; historical and amended civilian-category tables"))
    specs = (
        ("lazareff","https://www.classiques.uqam.ca/contemporains/Lazareff_Pierre/Derniere_edition/Derniere_edition_IMAGE.pdf#page=189",
         "Dernière édition","Pierre Lazareff","Les Classiques des sciences sociales (UQAC digital edition)",None,
         "Printed p. 358 n. 1 (PDF image 189); editor identifies Riess as a correspondent in Berlin and New York",B),
        ("heuss","https://www.theodor-heuss-haus.de/fileadmin/thh-webportal/004_forschung-bildung/stuttgarter-ausgabe/Theodor-Heuss-Stuttgarter-Ausgabe-Briefe_1959-63_Fotosunkenntlich.pdf#page=580",
         "Theodor Heuss: Briefe 1959–1963, biographical register",None,"Stiftung Bundespräsident-Theodor-Heuss-Haus",None,
         "PDF image 580, Curt Riess entry; describes Paris-soir U.S. correspondence",B),
        ("munzinger","https://www.munzinger.de/register/portrait/biographien/wd/00/00000008286",
         "Curt Riess: Biographien",None,"Munzinger Archiv",None,"Opening career chronology; Berlin newspaper work and emigration",B),
        ("ava","https://ava-international.de/en/author/curt-riess","Curt Riess: author biography",None,
         "AVA international",None,"Career paragraphs covering Berlin sports editing and Paris-soir post",B),
        ("cia","https://www.cia.gov/readingroom/docs/PAPER%20MILLS%20AND%20FABRICATION_0001.pdf#page=54",
         "Paper Mills and Fabrication",None,"CIA Freedom of Information Act Electronic Reading Room",None,
         "Attached staff study, printed p. 48 para. 8 (PDF image 54); freelance status and declined application only",A),
        ("esquire","https://classic.esquire.com/issue/19400501","Esquire, May 1940 issue",None,"Esquire (publisher archive)","1940-05",
         "Issue contents, pp. 42–43; bylined contribution, not employment",C),
        ("folk-art","https://folkartmuseum.libraryhost.com/resources/the_francis_y_duval_and_ivan_b_rigby_early_america",
         "The Francis Y. Duval and Ivan B. Rigby Early American Folk Art Collection",None,"American Folk Art Museum Archives",None,
         "Biographical note; Pratt faculty affiliation but no first appointment date",B),
        ("smithsonian","https://sirismm.si.edu/EADpdfs/AAA.erleba91.pdf#page=4",
         "Oral history interview with Walter Erlebacher: finding aid",None,"Archives of American Art, Smithsonian Institution",None,
         "PDF image 4; scope note names Rigby at Pratt, without establishing an appointment before the Army intake",B),
        ("shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=233",
         "Sous-série 28 P 4: Dossiers des agents des réseaux",None,"Service historique de la Défense",None,
         "PDF image 233, André Rigot; GR 28 P 4 169/26 and GR 16 P 511563; collection range is not a service term",A),
        ("tharva","https://www.tharva.fr/les-fusill%C3%A9s-de-nioche/notes-sources-et-bibliographie",
         "Les fusillés de Nioche: Notes, sources et bibliographie",None,"TharvA",None,
         "Notes 1 and 3; names earlier Constantine posting and reported December 1943 transfer",C),
        ("army-sussex","https://arsof-history.org/articles/v3n2_brucker_pt4_page_1.html",
         "U.S. Army Special Operations history: Brucker, part IV",None,"U.S. Army Special Operations Command History Office",None,
         "Sussex personnel context; does not document the earlier French assignment",A),
        ("riggin1949","https://www.archives.gov/files/research/jfk/releases/2022/docid-34432691.pdf#page=2",
         "Declassified 1949 military document",None,"National Archives and Records Administration","1949",
         "Image 2: same-name major in a later document, not proof of the original identity or earlier assignment",A),
        ("rigsbee1946","https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10132.pdf#page=184",
         "1946 administrative voucher",None,"National Archives and Records Administration","1946",
         "Image 184: F. Catherine Rigsbee, administrative assistant; postwar context only",A),
    )
    return revised+[source(P+k,*fields) for k,*fields in specs]


def organizations(db):
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("self","2d0f4eae-d528-5d59-8b11-6660b1e4fa4a"),
        ("bcra","3056684e-4315-514a-b18b-27462862a489"))]
    for k,name,kind,sector,city,country,note in (
        ("paris","Paris-soir","newspaper","journalism_and_media","Paris","France",
         "Historical Paris newspaper; do not substitute France-Soir or make the New York correspondence a separate corporation."),
        ("mittag","12-Uhr-Blatt","newspaper","journalism_and_media","Berlin","Germany",
         "Historical Berlin newspaper; not conflated with other afternoon titles."),
        ("esquire","Esquire","magazine","journalism_and_media",None,"United States",
         "Historical magazine masthead. The link is a contribution, not employment."),
        ("zouaves","Régiment des Zouaves de Constantine","military unit","military",None,None,
         "Descriptive historical unit name from the local source; no formal regiment number, successor or posting location inferred."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,country=country,normalization_notes=note))
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    cases = {}
    for r,(name,_,ident,status,refs,notes,action) in ROWS.items():
        checked = (*refs,"army") if r in ARMY or r in LATE or r in NO_HIT else refs
        cases[r]=(name,BOX,EMP if r==RIESS else ARCHIVE,6 if r==35 else 5,ident,status,None,
                  notes,"Box 645: "+action,checked,roles(r))
    bundle = assemble(db,started,completed,documents(),organizations(db),cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,_,notes,_=ROWS[r]
        a.update(query_text=f'Box 645 documentary review: "{name}"; '+("; ".join(cases[r][8]) if cases[r][8] else
                 "printed index and prior candidate assessment"),query_variant_type="box645_documentary_review",
                 rejection_reasons=notes,candidate_sources_rejected=int(r in {24,27,31,33,41,42,43}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    old,=[a for a in bundle["affiliations"] if a["key"]==P+"21-4"]
    claim,=[c for c in bundle["claims"] if c["affiliation_key"]==old["key"]]
    old.update(key="curt-riess-freelance-b804",occupation="journalist and writer")
    claim.update(key="curt-riess-freelance-occupation-b804",affiliation_key=old["key"],claim_type="occupation")
    for d in bundle["sources"]:
        d["access_date"]=DATE
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
