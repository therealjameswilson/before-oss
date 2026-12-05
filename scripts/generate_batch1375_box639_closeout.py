"""Review Box 639 without treating Army occupation codes as employers."""
import argparse
from contextlib import closing
from datetime import date, datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

P, DATE, PAGE, BOX = "b1375-box639-", "2026-12-05", 388, 639
OUT = ROOT / f"research/evidence-box639-closeout_batch-1375_{DATE}.json"
REVIEWER = "Before OSS: Box 639 documentary review"
HIGH, UNRESOLVED, CONFLICTING = "high_confidence", "unresolved", "conflicting"
VERIFIED, EARLIER, CONFLICT = "verified_employer_found", "documented_prewar_employer_found", "conflicting_sources"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
MATCH, DISAGREE = "name_agrees", "name_conflict"
ENTRY, RESERVE = "enlistment", "enlisted_reserve_corps"
REISS, REITER, REMARQUE, REMENIH, REMER, REMLEY, RENE = 11, 15, 23, 24, 25, 28, 33
NOTES = {2:"Record",8:"photogra",9:"Record",11:"French c",12:"Certificat",13:"Record",
         16:"no folder",19:"Record",21:"enlistme",24:"photogra",25:"Record",33:"Record"}

# Row, exact normalized display and printed rank, outcome, inspection, and next check.
D = {
    2:("Harry J Reinhardt","Lt USNR",UNRESOLVED,ARCHIVE,(),"The indexed reserve rank and Record note do not date a commission, next assignment or civilian job.","Retrieve the Navy appointment and previous work statement."),
    3:("Olav S Reinholdtsen","Cpl",HIGH,TEMPORAL,(),"The exact Army match records construction or maintenance painting as a category, not a contractor or worksite.","Find named employer and initial unit and OSS dates."),
    4:("Chris Reinisch","T-4",HIGH,TEMPORAL,(),"The April 1941 Army intake precedes COI and OSS. The general farm-hand category does not identify a farm or the subsequent assignment.","Find the named farm and personnel transfer."),
    5:("Richard P Reinsch","2nd Lt",UNRESOLVED,ARCHIVE,(),"The indexed commission grade alone does not identify a civilian employer or earlier assignment.","Retrieve the original commission and earlier career statement."),
    6:("Harry Reis","T-5",HIGH,TEMPORAL,(),"The exact Army match records textile fabrication work, not a named textile firm. September 1941 precedes formal OSS, not COI.","Locate the named shop and dated assignment orders."),
    7:("Roy R Reis","T-3",HIGH,TEMPORAL,(),"The Army record gives a dairy-processing category, not a named dairy or farm.","Locate the named plant and earlier assignments."),
    8:("Leonard F Reisig","Pfc",HIGH,TEMPORAL,(),"The September 1940 Army intake precedes COI and OSS. The civilian code is for general clerks; photogra does not establish work as a photographer.","Find the named clerkship and read the complete folder annotation."),
    9:("Morris Reisman","Sgt",CONFLICTING,CONFLICT,("army",),"The exact protected field leads to a materially different name. No civilian category, military date or unit from that card is assigned.","Compare the signed file and identifier against the Army original."),
    10:("Dorothy G Reisner","Caf-4",UNRESOLVED,ARCHIVE,(),"The civilian grade does not identify a prior employer or supply a second identifier for namesakes.","Find the dated first civilian appointment and previous work statement."),
    REISS:("Edmund Reiss","",HIGH,ARCHIVE,("orders","diem"),"OSS Personnel Assignment Order 21 names Edmund Reiss as a civilian in a reassignment effective April 30, 1945. Diem's archival study independently links the same unusual name and colleague Howard Becker. This is OSS-era identity context, not prior employment or proof of the clipped French notation.","Locate the first signed appointment and earlier civilian occupation; do not count the intra-OSS reassignment."),
    12:("Milton Reissman","T-4",HIGH,TEMPORAL,(),"The January 1941 exact Army match precedes COI and OSS; the stenography and typing code does not name an employer or give the meaning of Certificat.","Request first unit, prior work and certificate."),
    13:("Calvin W Reister","T-4",HIGH,ARCHIVE,("army",),"This Army bulk comparison found no exact card. The earlier state-roster identity context is preserved but does not furnish a civilian job.","Request the original Record annotation and signed chronology."),
    14:("Rene C Reitenbach","",UNRESOLVED,ARCHIVE,(),"The unranked name and middle initial have no independently tied earlier occupation or organization.","Verify spelling and occupational history in the indexed file."),
    REITER:("Gilbert J Reiter","Pvt",HIGH,EARLIER,(),"The exact February 1942 Army intake is compatible with the reported cafe chronology. The cooks category supports occupation, not attribution to Krause's Cafe independently of the local account.","Seek a 1941–1942 directory, payroll or contemporary article to confirm the still-qualified cafe employment."),
    16:("Carl C Reith","T-5",HIGH,TEMPORAL,(),"The Army match gives a general-clerk category. The printed no folder note describes the index, not the availability of every collateral record.","Check accession cross-references and seek a named clerkship."),
    17:("Gertrude M Reith","P-5",UNRESOLVED,ARCHIVE,(),"The technical or professional grade does not establish a specific occupation or hiring institution.","Request the previous-employment statement or signed agency appointment."),
    18:("John W Reith","S/Sgt",HIGH,TEMPORAL,(),"The April 1942 Army intake precedes formal OSS but not COI. The residual professional category does not identify a profession or employer.","Seek an exact profession, employer and first unit."),
    19:("Robert Reitzer","S/Lt",HIGH,ARCHIVE,(),"The earlier citation context does not date a preceding appointment or establish a dated employer, and the Record annotation is not expanded.","Find the original commission and pre-OSS assignment."),
    20:("John W Rejda","Pvt",UNRESOLVED,ARCHIVE,("army",),"The exact-field comparison returned no Army card. Same-name civilians remain unassigned.","Check original protected field and branch and find earlier work."),
    21:("Steve Rejko","Pvt",HIGH,TEMPORAL,(),"The Army card records the carpenters category without a named contractor. The enlistme annotation is retained as printed.","Find the complete enlistment annotation and named civilian workplace."),
    REMARQUE:("Erich M Remarque","",HIGH,VERIFIED,("peace","osna"),"The established author identity is corroborated by the Peace Center and the City of Osnabrück. The Center dates his three substitute teaching appointments and identifies later employment at a named tombstone firm.","Locate the original school staffing and company payroll records for full employer names and dates."),
    REMENIH:("Anton H Remenih","T/Sgt",HIGH,TEMPORAL,("oita","peru"),"The exact Army card identifies November 1942 Reserve enrollment, not activation. The unusually named February 1943 federal informant was studying at the American Television Institute as a Signal Corps reservist. A 1944 hometown newspaper index corroborates wartime Army service.","Find active-duty reporting and first OSS orders; identify any civilian employer before the reserve. The later newspaper career is not backdated."),
    REMER:("Charles F Remer","P-8","confirmed",VERIFIED,("readings","taiping","michigan"),"The economist and author identifies his earlier named professorship at St. John's University in Shanghai on his 1922 title page. A contemporary press notice repeats the name, subject and university. The Michigan appointment and COI assignment remain separate.","Find the original Shanghai appointments and date the later Harvard and Williams jobs against institutional records."),
    26:("George Remetta Jr.","Sgt",HIGH,TEMPORAL,(),"The exact Army match gives a warehousing and handling category, not a warehouse operator or shift.","Find the named employer and original deployment orders."),
    27:("Char-Anne Remington","Caf-3",UNRESOLVED,ARCHIVE,(),"The spelling and civilian grade alone do not document an earlier job or independently identify another biographical candidate.","Find the original signed appointment and previous work."),
    REMLEY:("Hilton Remley","Pfc",HIGH,EARLIER,("wgnfamily",),"The WGN staff chart independently identifies Hilton L. Remley in engineering in 1946. The 1950 seniority-list text extraction interleaves names and dates; the exact individual date of hire could not be checked in the scan. No precise WGN date or early title is adopted.","Obtain a legible row image or original WGN hire and separation records and exact wartime chronology."),
    29:("Tommie I Remmage","Sgt",CONFLICTING,CONFLICT,("army",),"The protected field is shared by different index profiles and has no Army bulk hit. It cannot identify the person independently or resolve the existing conflict.","Compare original jackets and field transcriptions before joining names or careers."),
    30:("Jane Renard","",UNRESOLVED,ARCHIVE,(),"The unranked exact name cannot be matched to a particular earlier employer with the independent identifiers available.","Find signed identifying details or a documented alternate name."),
    31:("Rosendo F Rendon","Pvt",HIGH,TEMPORAL,(),"The exact Army match records a combined fishing and oyster work category; neither actual specialty nor employer is established.","Find vessel, hiring business, dates and first unit."),
    32:("Stephen G Rendulic","S/Sgt",HIGH,TEMPORAL,(),"The March 1942 Army intake precedes formal OSS but not COI. The bartender category does not identify a bar or hotel.","Find the named civilian worksite and first Army and OSS orders."),
    RENE:("Raymond A Rene","Cpl",HIGH,ARCHIVE,("army","timeline"),"The agreeing Army bulk card gives October 25, 1945, after OSS dissolution. Its civilian code and date do not establish an earlier career or rule out an earlier separate enlistment.","Retrieve the wartime jacket and earlier orders; keep the later Army observation out of the pre-OSS timeline."),
    34:("Peter Renehan","",UNRESOLVED,ARCHIVE,(),"The unranked filing cannot inherit the next indexed Renehan's career or service without direct evidence.","Find an independent date, middle name or occupation in the original file."),
}

# Only genuinely reviewed protected-field matches; codes are historical Army categories.
ARMY = {
    3:("070842","727","Construction and maintenance painters",174),
    4:("010441","316","Farm hands, general farms",172),
    6:("240941","627","Textile-products fabrication, not elsewhere classified",173),
    7:("120143","606","Semiskilled dairy-products processing",173),
    8:("200940","104","General clerks",171),
    12:("290141","137","Stenographers and typists",171),
    15:("170242","226","Cooks, except private family",172),
    16:("220443","104","General clerks",171),
    18:("280442","039","Professional occupations, not elsewhere classified",171),
    21:("050443","525","Carpenters",174),
    REMENIH:("091142","006","Authors, editors, and reporters",170),
    26:("060243","788","Warehousing, storekeeping, handling, loading and unloading",175),
    31:("130744","387","Fishermen and oystermen",172),
    32:("250342","221","Bartenders",172),
}
NO_CARD = {13,20,28,29}
OLD = {9:CONFLICT,REITER:EARLIER,REMARQUE:VERIFIED,REMER:VERIFIED,REMLEY:EARLIER,29:CONFLICT}


def verify(db, file):
    raw = db.execute("""SELECT source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,''),
                      source_page,archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if raw != [(row,n,rank,NOTES.get(row,""),PAGE,"230/86/39/03") for row,(n,rank,*_) in D.items()]:
        raise ValueError("Recheck the printed scope and Box 657 interruption.")
    reviews = {r["row"]:r for r in compare(db,file,PAGE,PAGE,True,True)["rows"] if r["row"] in D}
    candidates = {r:(MATCH,date,code,RESERVE if r==REMENIH else ENTRY) for r,(date,code,_,_) in ARMY.items()}
    candidates.update({9:(DISAGREE,"150742","827",ENTRY),RENE:(MATCH,"251045","010",ENTRY)})
    if set(reviews) != set(candidates)|NO_CARD:
        raise ValueError("Recheck eligible comparison fields.")
    for r,x in reviews.items():
        matches = [(y["name_alignment"],y["army_entry_date_code"],y["civilian_occupation_code"],
                    y["private_card_context"]["layout"]) for y in x["matches"]]
        if (x["comparison_basis"],x["shared_identifier"],matches)!=("exact_eight_digit",r==29,
               [candidates[r]] if r in candidates else []):
            raise ValueError(f"Recheck Army row {PAGE}/{r}.")


def roles(row):
    records = []
    if row==REMARQUE:
        for where,start,end in (("Lohne near Lingen","1919-08-01","1920-03-31"),
                                ("Klein-Berßen","1920-05-04","1920-07-31"),
                                ("Nahne near Osnabrück","1920-08-20","1920-11-20")):
            records.append(result(None,None,f"Substitute teacher in {where}","employment","high",B,
                "Dated appointment in the Peace Center chronology",EARLY,
                f"The Peace Center dates Remarque's substitute teaching post in {where} from {start} through {end}.",
                "The source identifies the locality, not a full institutional employer name. This was earlier work, not the immediate pre-OSS role.",
                ("peace",),("osna",),field="unnamed",start=start,end=end,location=(where,None,"Germany")))
        records.append(result("vogt","Heinrich Vogt und Söhne","Employee, tombstone firm","employment","high",B,
            "From winter 1920; end date unknown",EARLY,
            "The Peace Center chronology identifies Heinrich Vogt und Söhne in Osnabrück as an employer following Remarque's departure from teaching.",
            "The source does not give the job title or a precise hiring or departure day.",("peace",),
            start="1920",field="named",location=("Osnabrück",None,"Germany")))
    if row==REMER:
        records.append(result("shanghai","St. John's University, Shanghai","Professor of economics","employment","high",C,
            "Documented in 1922; continuous appointment dates unknown",EARLY,
            "Remer's 1922 title page credits him as professor of economics at St. John's University in Shanghai. A contemporary book notice repeats the affiliation.",
            "The author's own byline and a dated press notice document the historical faculty role, not an appointment at a modern namesake institution.",
            ("readings","taiping"),("michigan",),field="named",location=("Shanghai",None,"China")))
    if row not in ARMY:
        return records
    raw,code,label,pg=ARMY[row]
    # The verified WWII record has DDMMYY and always means the 1900s.
    # strptime's default cutoff would silently move the 1940s into the 2040s.
    when=date(1900+int(raw[4:]),int(raw[2:4]),int(raw[:2])).isoformat()
    early=when<"1942-06-13"
    reserve=row==REMENIH
    context=("timeline",) if early else ()
    notes=("Reserve enrollment is distinct from active-duty reporting and an OSS appointment." if reserve else
           "This date precedes both COI and formal OSS, not necessarily the initial assignment." if when<"1941-07-11" else
           "This date precedes formal OSS, not COI. It does not establish a direct OSS transfer." if early else
           "The Army card does not establish first OSS service or show a direct transfer.")
    records.extend([
        result("army","U.S. Army","Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)",
            "military_assignment","high" if early or reserve else "medium",A,
            "Exact recorded date",EARLY if early else OPEN,
            f"The exact-name Army match records {'reserve enrollment' if reserve else 'intake'} on {when}.",
            notes,("army","tech"),context,start=when),
        result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
            "Civilian category recorded on the Army card; job dates unknown",EARLY if early else OPEN,
            f"The Army card records civilian category {code}: {label}.",
            "The broad classification does not identify an employer, precise job title, pay or an establishment.",("army",f"code-{pg}")),
    ])
    if reserve:
        records.append(result("ati","American Television Institute","Student while in the Army Signal Corps Reserve",
            "student","medium",A,"Reported in early 1943; coursework completion unconfirmed",OPEN,
            "A February 1943 federal report identifies Anton Remenih Jr. as studying at the American Television Institute as a Signal Corps enlisted reservist.",
            "The report names a training institution, not a civilian employer, reserve activation date or the immediately preceding OSS assignment.",
            ("oita",),("army","peru"),location=("Chicago","Illinois","United States")))
    return records


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,file)
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,2,BOX),locator="Printed p. 388, rows 2–21 and 23–34; unrelated Box 657 row 22 excluded"),
          dict(army,key=P+"army",locator="Box 639 exact-field comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Images 44–46; layout-aware intake, Reserve and occupation fields")]
    docs.extend(dict(codes,key=P+f"code-{pg}",stable_url=codes["stable_url"]+f"#page={pg}",
                     locator=f"Physical Army civilian-codebook image {pg}") for pg in sorted({v[3] for v in ARMY.values()}))
    for spec in (
        ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"1941 COI, 1942 OSS, 1945 dissolution",A),
        ("orders","https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=64",
         "OSS Personnel Assignment Order Number 21","Office of Strategic Services","NARA personnel file, digital copy at The Black Vault","1945-05",
         "Physical image 64, paragraph 5; Edmund Reiss named as a civilian in an OSS-era reassignment, effective April 30, 1945",A),
        ("diem","https://edoc.ub.uni-muenchen.de/25439/2/Diem_Veronika.pdf#page=144","Die Freiheitsaktion Bayern","Veronika Diem",
         "Ludwig-Maximilians-Universität München",None,"Physical image 144; wartime Edmund Reiss and Howard Becker, identity context",C),
        ("peace","https://www.remarque.de/de/der-mensch-remarque/biografie/kindheit-und-jugend-in-osnabrueck-1898-1921/",
         "Kindheit und Jugend in Osnabrück (1898–1921)",None,"Erich Maria Remarque-Friedenszentrum",None,
         "1919–1921 chronology, three teaching appointments and 1920 employment with Heinrich Vogt und Söhne",B),
        ("osna","https://erleben.osnabrueck.de/de/stadt-erleben/sehenswertes/p_100027987/","Erich Maria Remarque-Friedenszentrum",None,
         "City of Osnabrück",None,"Author identity and teacher chronology, August 1919–November 1920",B),
        ("oita","https://upload.wikimedia.org/wikipedia/commons/d/da/NDL4010295_Report_on_city_of_Oita%2C_2_February_1943._Report_No._19-b%289%29%2C_USSBS_Index_Section_6.pdf#page=8",
         "Report on the City of Oita, Japan","Leo H. Kuhn","U.S. Department of Justice, Economic Warfare Section; National Diet Library scan","1943-02-02",
         "National Diet Library item 4010295, printed p. 6 (PDF image 8), section XVI.A: school and reserve status only",A),
        ("peru","https://perulibrary.org/wp-content/uploads/2019/02/Daily-Post-Tribune-1944-Stars-and-Stripes.pdf#page=91",
         "Daily Post-Tribune Stars and Stripes edition: name index",None,"Peru Public Library","1944-03-25",
         "Index PDF p. 91, referring to Tri-City section p. 1 col. 2; wartime Army identification only",B),
        ("readings","https://upload.wikimedia.org/wikipedia/commons/2/21/Readings_in_economics_for_China%2C_selected_materials_with_explanatory_introductions_%28IA_readingsineconom00remeiala%29.pdf#page=5",
         "Readings in Economics for China","C. F. Remer","Commercial Press, Limited","1922","Title page, image 5; author identifies Shanghai faculty title",C),
        ("taiping","https://upload.wikimedia.org/wikipedia/commons/5/5b/NLC404-01J000041-9123_%E5%A4%AA%E5%B9%B3%E6%B4%8B_1922%E5%B9%B43%E5%8D%B78%E6%9C%9F.pdf#page=42",
         "Readings in Economics for China: publication announcement",None,"Taipingyang, National Library of China scan","1922",
         "Volume 3, No. 8, image 42; Chinese notice repeats name, title and university",C),
        ("michigan","https://digital.bentley.umich.edu/midaily/mdp.39015071756105/363","University Faculty Provides Experts to Work in National Defense Fields",None,
         "Michigan Daily; Bentley Historical Library","1941-11-14","Faculty and federal assignment context for Charles F. Remer",C),
        ("wgnfamily","https://www.worldradiohistory.com/Archive-Station-Albums/WGN/PDF-Album/WGN%20Family%20Letter%20October%204%201946.pdf#page=8",
         "WGN Family Letter",None,"WGN; World Radio History scan","1946-10-04","Image 8, Engineering Department Organization; identity context, not prewar job title",C),
    ):
        key,*data=spec
        docs.append(source(P+key,*data))
    orgs=[existing_org(db,P+"army",ARMY_ID),
          existing_org(db,P+"shanghai","e200062c-721c-5e8f-9e98-88e4b9d66a09"),
          dict(key=P+"ati",canonical_name="American Television Institute",historical_name="American Television Institute",
               organization_type="technical school",sector="academia_and_research",city="Chicago",state_or_region="Illinois",country="United States"),
          dict(key=P+"vogt",canonical_name="Heinrich Vogt und Söhne",historical_name="Heinrich Vogt und Söhne",
               organization_type="tombstone firm",sector="business_and_industry",city="Osnabrück",country="Germany")]
    cases={r:(n,BOX,OLD.get(r,ARCHIVE),1 if r>=24 and r!=25 else 2 if r==25 else 3,
              ident,status,None,note,f"Box 639: {follow}",refs,roles(r))
           for r,(n,_,ident,status,refs,note,follow) in D.items()}
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for s in bundle["sources"]:
        s["access_date"]=DATE
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        n,_,_,_,refs,note,_=D[r]
        checked=tuple(dict.fromkeys((*refs,*(("army",) if r in ARMY else ()))))
        a.update(query_text=f'Box 639 documentary review: "{n}"; '+("; ".join(checked) if checked else
                  "printed index and prior candidate assessment"),query_variant_type="box639_documentary_review",
                 rejection_reasons=note,candidate_sources_rejected=int(r in (9,29,RENE)))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    return dict(bundle,bundle_version=P+"v1")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
