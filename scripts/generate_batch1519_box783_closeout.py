"""Review Box 783 without assigning unresolved repeated rows to the same person."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 783, "230/86/42/02", "2026-12-07", "b1519-box783-"
OUT = ROOT / f"research/evidence-box783-closeout_batch-1519_{DATE}.json"
OLD = ("evidence-pages471-472-james-townsend-to-charles-traina-review_batch-962_2026-10-29.json",)
F, FULL, V, CONFLICT = "confirmed", "completed", "verified_employer_found", "conflicting_sources"
PIN = {(471,37):("name_conflict","1943-02-13","608",ENTRY),
       (471,43):("name_agrees","1942-11-20","138",RES)}
HITS = {(471,r):1 for r in (32,36,38,39,42,45,46)} | {(471,43):7,(471,44):2}
TOYOTA = ("Shindo cites Reisuke Toyota's Box 783 file and identifies him in earlier records under Japanese "
          "name variants. The study documents earlier teacher training and editorial work in San Francisco. "
          "The MIS roster separately calls Toyota civilian faculty; neither source dates that appointment "
          "against 1944 OSS recruitment. A newspaper editorship does not establish pay or a last employer.")
TOZZER = ("Harvard's finding aids name Alfred Marston Tozzer and record both his academic work and his Honolulu "
          "OSS appointment. Phillips dates the wartime appointment to January 1943 and distinguishes earlier "
          "Peabody, Mexico, Radcliffe and Army service. Lothrop describes an interruption in Harvard work during "
          "the war. Do not infer uninterrupted classroom work, a resignation date, or direct recruitment from the university.")
BARNEY = ("The May 1944 OSS interview names Barney Traban and explicitly says he came from an Army replacement "
          "center in Italy. It reports Army entry in February 1942. A February 1943 Army literal card names "
          "Barney, but it is selected by the protected field printed with James, not Barney. The two dates and "
          "the two filings remain separate pending signed evidence.")
JAMES = ("The Army comparison selected by the field printed for James Traban names Barney Traban and dates "
         "accession to February 1943. The same-name Barney interview reports February 1942. An exact protected "
         "field is not enough to overwrite the given name or merge the two printed filings.")
TRACY = ("The concordant protected field and name support Thomas J Tracy's November 20, 1942 reserve accession. "
         "The reported civilian category is stock clerks; the card does not name a business, establish active duty, "
         "or date civilian work. Six other literal candidates do not supply evidence for this filing.")
TRAFICANTE = ("The National Archives wartime history and official printed record corroborate Lieutenant Paul J. "
              "Traficante. The padded comparison missed; two literal Army records have different accession dates "
              "and are not linked to the filing. Do not derive an earlier employer or unit from those candidates.")
TRAGO = ("The two printed Robert A Trago filings are distinct. Their shared literal lead dates to September "
         "1946, after OSS dissolution. A trade-press Robert Trago worked in broadcasting, but no signed evidence "
         "connects that candidate to one filing or both. Do not assign his employer to either as an established fact.")
TRAHAN = ("The wartime order supplies the full initialized name and corroborates the OSS identity. The LSU "
          "department's newsletter independently verifies a 1934 degree in chemical engineering. This is education, "
          "not a payroll employer, and the retrospective's unspecified Mobile work does not establish an earlier job.")

ROWS = {
    (471,23):("Elsie S Townlsey","ambiguous",ARCHIVE,"ambiguous",ID,
              "The rendered row prints Townlsey and the clipped note ‘? Move t’. A plausible Townsley spelling and postwar namesakes do not establish identity, a new box, or an earlier employer.",
              "Inspect the original signed name and the complete move notation; preserve the printed filing."),
    (471,31):("David Toy",U,ARCHIVE,U,ARCHIVE,"No signed corroboration connects the initialized index context to any same-name candidate. Wartime Army service by a namesake is not enough.",
              "Check the full filed name and an independently dated pre-OSS posting or employer."),
    (471,32):("William K Toy",U,ARCHIVE,U,ID,"The seven-digit padded comparison missed. A September 1940 literal card is not independently connected and cannot supply a prior employer.",
              "Check the original field type, signature, branch and earlier work."),
    (471,33):("Reisuke Toyota",H,ARCHIVE,H,FULL,TOYOTA,"Find the MIS staff appointment and separation record, and the dated individual OSS hiring document."),
    (471,34):("Alfred M Tozzer",H,V,H,V,TOZZER,"Check the Harvard leave record and OSS appointment to confirm whether there was an intervening role."),
    (471,35):("John J Tozzi",U,ARCHIVE,U,ARCHIVE,"No earlier role independently tied to the common initialized name.",
              "Check the signed fuller name and two corroborating identifiers before attributing employment."),
    (471,36):("Barney Traban",H,FULL,H,FULL,BARNEY,"Find signed Army accession and OSS transfer orders; do not substitute the year from James's field."),
    (471,37):("James Traban","conflicting",CONFLICT,"conflicting",CONFLICT,JAMES,
              "Request both signed files and independently resolve the incorrect or cross-referenced protected field."),
    (471,38):("Warren E Trabant",U,ARCHIVE,U,ID,"A literal May 1943 card lacks a direct link. The cited 1949 bulletin places the editor at Heute after the war; its nearby 1942 Office of War Information appointment refers to a different person.",
              "Find wartime commission or recruiting papers for the editor and dated earlier journalism contracts."),
    (471,39):("Carl H Tracey",U,ARCHIVE,U,ID,"One May 1941 literal card is unlinked. A Tracey or Tracy spelling by itself is not an independent identifier.",
              "Compare the fuller name, first unit and work statement; preserve Tracey."),
    (471,40):("Mabel J Tracy",U,ARCHIVE,U,ARCHIVE,"The initialized name does not establish a verified wartime workplace or first posting.",
              "Seek wartime signed full name and occupational or recruiting records."),
    (471,41):("Ollie L Tracy",U,ARCHIVE,U,ARCHIVE,"No dated prior work is tied independently to the printed name.",
              "Request the signed name and independent employment or service corroboration."),
    (471,42):("Robert N Tracy",U,ARCHIVE,U,ID,"A February 1943 literal card does not establish the connection to this filing or identify an employer.",
              "Check signed branch and occupation against at least two identifiers beyond the name."),
    (471,43):("Thomas J Tracy",H,OCC,H,OCC,TRACY,"Find the named stockroom employer and activation date, if documented."),
    (471,44):("Paul J Traficante",F,ARCHIVE,F,ARCHIVE,TRAFICANTE,"Request signed civilian work and Army commissioning or first assignment documentation."),
    (471,45):("Robert A Trago","ambiguous",ARCHIVE,"ambiguous",ID,TRAGO,"Compare both signed folders and the CBS personnel record; do not pick one by name alone."),
    (471,46):("Robert A Trago","ambiguous",ARCHIVE,"ambiguous",ID,TRAGO,"Verify the type and provenance of the printed field and compare both signed folders before accepting a match."),
    (472,1):("Lufra J Trahan",F,ARCHIVE,F,FULL,TRAHAN,"Seek a signed employer and dated work history between graduation and wartime service."),
    (472,2):("Charles J Traina",U,ARCHIVE,U,ID,"No exact comparison or independently linked literal card supports an Army posting or employer.",
              "Check field type, signed original, and earlier occupation."),
    (472,5):("Fannie M Tramantano",U,ARCHIVE,U,ARCHIVE,"Tramantano, Tramontano, and nearby surnames are not interchangeable. No employer or military branch was independently linked.",
              "Check signed spelling and a contemporary occupational or recruiting source."),
    (472,6):("Albert Tramonti",U,ARCHIVE,U,ARCHIVE,"A modern namesake and later association listings are insufficient for identifying the wartime file.",
              "Seek signed full name and corroborated wartime context before assigning a workplace."),
    (472,7):("Kurt E Trampel",U,ARCHIVE,U,ID,"The eligible exact Army comparison missed. A cemetery transcription or present-day namesake does not link a first posting or civilian role.",
              "Check the original field type, signed identity, and an earlier work record."),
}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=471",
             archival_identifier="RG 226, Entry A1-224, Box 783",locator="Printed p. 471 rows 23 and 31–46. Townlsey's note stays on row 23."),
        dict(idx,key=P+"index472",stable_url=idx["stable_url"]+"#page=472",
             archival_identifier="RG 226, Entry A1-224, Box 783",locator="Printed p. 472 rows 1–2 and 5–7. Rows 3 and 4 are Box 785."),
        dict(army,key=P+"army",locator="Scoped exact, padded and bounded literal candidate comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; identifier and accession conventions including reserve layout."),
        dict(codes,key=P+"codes",locator="Army civilian occupation categories; code 138 is stock clerks."),
    ]
    for k,orig in (
        ("barney","hoover-barney-traban-b962"),("tokyo","tokyo-roles-reisuke-toyota-b962"),
        ("mis","java-mis-reisuke-toyota-b962"),("pea56","harvard-alfred-tozzer-b962"),
        ("traficante-nara","nara-paul-traficante-b962"),("traficante-loc","loc-paul-traficante-b962"),
        ("trahan-order","java-lufra-trahan-order-b962"),("trahan-lsu","lsu-lufra-trahan-b962"),
    ):
        d=dict(prior_item(old,"sources",orig),key=P+k)
        if k=="tokyo":
            d.update(stable_url="https://roles.rcast.u-tokyo.ac.jp/uploads/publication/file_japanese/186/publication.pdf#page=9",
                     locator="ROLES Report No. 41, printed pp. 4–5 and footnote 25; earlier training, editorship, and dated personnel-file citation.")
        elif k=="mis":
            d.update(stable_url="https://java-us.org/wp-content/uploads/2023/09/8.pdf#page=181",
                     locator="Registry row 9191, Toyota Reisuke, civilian faculty; exact appointment date and campus not supplied.")
        elif k=="barney":
            d.update(stable_url="https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=25",
                     locator="PDF image 25, item CIX, Army-to-OSS sequence and February 1942 chronology; protected field withheld.")
        docs.append(d)
    for v in (
        ("pea15","https://hollisarchives.lib.harvard.edu/catalog/pea00015","Alfred Marston Tozzer papers, 1900–1980",None,
         "Harvard University, Peabody Museum Archives",None,"Biographical chronology; Harvard, Peabody and 1913–14 directorship.",B),
        ("phillips","https://doi.org/10.1017/S0002731600020035","Alfred Marsten Tozzer, 1877–1954","Philip Phillips",
         "American Antiquity","1955","Printed pp. 74–76; Peabody and Mexico appointments, Radcliffe, prior Army service and January 1943 OSS start.",C),
        ("lothrop","https://instituteofandeanresearch.org/wp-content/uploads/2017/06/Alfred-Tozzer-obituary.pdf#page=4",
         "Alfred Marston Tozzer 1876–1954","Samuel K. Lothrop","American Anthropologist","1955",
         "PDF image 4; wartime interruption of academic duties and 1945 return. The birth year printed in the heading is not adopted.",C),
        ("trago1934","https://www.worldradiohistory.com/Archive-All-BC-Engineering/RCA-Broadcast-News/RCA-12.pdf#page=15",
         "RCA Broadcast News, August 1934",None,"RCA Broadcast News","1934-08",
         "Printed p. 13; names Robert Trago of CBS. Does not identify either OSS index filing.",C),
        ("trago1946","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1946/1946-01-14-BC.pdf#page=71",
         "Broadcasting Telecasting, January 14, 1946",None,"Broadcasting Telecasting","1946-01-14",
         "News note reports Robert Trago rejoining CBS technical operations after Army release; no direct Box 783 identifier.",C),
        ("trabant","https://asset.library.wisc.edu/1711.dl/JAF5YYXJDVR4Y8H/E/file-16324.pdf?dl=#page=58",
         "Information Bulletin, December 1949",None,"Office of the U.S. High Commissioner for Germany",
         "1949-12","Printed p. 54; Heute editor notice. The adjacent reference to joining OWI in 1942 is about James A. Clark, not Warren Trabant.",A),
        ("trahan-new","https://lsuonline.lsu.edu/eng/che/files/alumni/newsletters/vol-29-fall-2014.pdf#page=19",
         "Chemical Engineering Alumni Newsletter, Fall 2014",None,"Louisiana State University","2014",
         "PDF image 19; lists Lufra J. Trahan, BS 1934.",B),
        ("trahan-obit","https://www.legacy.com/us/obituaries/theadvocate/name/lufra-trahan-obituary?id=20339491",
         "Lufra Joseph Trahan obituary",None,"The Advocate","2013-08",
         "Opening career paragraph; degree and work in Mobile without a named prewar employer.",C),
    ):
        docs.append(source(P+v[0],*v[1:]))
    ids={
        "misls":"505260bf-425e-56b6-add8-af85df816a81","harvard":"45ddf347-21c6-59f5-a8ae-517418adf941",
        "peabody":"ebff7828-ab8d-5b88-9f82-bb4f0e410a96","radcliffe":"8b718239-988a-55f0-a231-decd01eb0642",
        "army":"24cec6d5-c3cc-5dc4-b8c9-10ef805535e9","replace":"c6e60490-1528-58fc-8528-be50c9b03c66",
        "lsu":"a9337ffb-4551-532c-94a5-43c18ca5078e",
    }
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    for k,n,type_,sector,city,country,notes in (
        ("rodo","Rōdō Shinbun (San Francisco)","Japanese-language labor newspaper","journalism_and_media","San Francisco","United States",
         "Historical publication named 労働新聞 in Shindo's study. Do not merge with same-title later Japanese publications or infer salary."),
        ("takada","Takada Normal School","teacher training school","academia_and_research",None,"Japan",
         "Historical 高田師範学校, not an inferred later successor institution."),
        ("tokyo-normal","Tokyo Higher Normal School","teacher training school","academia_and_research","Tokyo","Japan",
         "Historical 東京高等師範学校; qualify study rather than employment or a degree."),
        ("mexico","International School of American Archaeology and Ethnology","archaeological research school",
         "academia_and_research","Mexico City","Mexico","Historical rotating directorship on Harvard leave; separate contract or salary unknown."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=type_,sector=sector,city=city,
                         country=country,normalization_notes=notes))
    extra={
        (471,33):[
            result("rodo","労働新聞","Editor; compensation unknown","professional_affiliation","high",C,
                   "Early 1930s; exact editorial appointment and departure not given",EARLY,
                   "Shindo identifies Toyota as an editor of Rōdō Shinbun in San Francisco in the early 1930s.",
                   "The work predates the 1944 OSS employment. The article does not establish wages, an exact term or a last civilian employer.",
                   ("tokyo",),location=("San Francisco","California","United States")),
            result("takada","高田師範学校","Teacher training; primary-school credential reported","student","medium",C,
                   "Attendance reported for 1915–16; earliest teaching job not given",EARLY,
                   "The archival study reports Toyota's attendance at Takada Normal School from 1915 to 1916.",
                   "The credential does not prove teaching employment.",("tokyo",),start="1915",end="1916"),
            result("tokyo-normal","東京高等師範学校","Teacher training; qualification examination","student","medium",C,
                   "Study in 1918–19; separate qualification exam in 1918",EARLY,
                   "Shindo reports study at Tokyo Higher Normal School in 1918–19.",
                   "The study reports a qualification examination, not a paid appointment.",("tokyo",),start="1918",end="1919"),
        ],
        (471,34):[
            result("peabody","Peabody Museum","Curator of Middle American Archaeology and Ethnology","professional_affiliation","high",C,
                   "Curatorship from 1913; exact term and distinct payroll not established",EARLY,
                   "Phillips documents Tozzer's 1913 Peabody Museum curatorship alongside his Harvard academic appointment.",
                   "A separately named museum duty, not proof of a separate payroll institution.",("phillips","pea15"),("pea56",),start="1913"),
            result("mexico","International School of Archaeology and Ethnology in Mexico","Rotating director","professional_affiliation","high",C,
                   "Academic year 1913–14 on leave from Harvard",EARLY,
                   "Phillips and Harvard's archive date the rotating school directorship to 1913–14.",
                   "Leave from Harvard establishes a distinct role; no contract or pay arrangements are stated.",("phillips","pea15"),start="1913",end="1914"),
            result("radcliffe","Radcliffe College","Academic board member; later secretary","professional_affiliation","high",C,
                   "Board appointment in 1922; secretary from 1932, end not stated",EARLY,
                   "Phillips records Tozzer's appointment to the Radcliffe academic board and later role as secretary.",
                   "Board and council service is not separately designated as salaried employment.",("phillips",),("lothrop",),start="1922"),
            result("army","United States Army Air Service","Captain; World War I active service","military_assignment","high",C,
                   "October 1917–December 1918; later reserve commissions separate",EARLY,
                   "Phillips dates Tozzer's earlier Army Air Service term to October 1917–December 1918.",
                   "This World War I posting is not the immediate OSS predecessor.",("phillips","pea56"),start="1917-10",end="1918-12"),
        ],
    }
    refs={
        (471,33):("tokyo","mis"),(471,34):("pea15","pea56","phillips","lothrop"),
        (471,36):("barney",),(471,37):("barney",),(471,38):("trabant",),
        (471,44):("traficante-nara","traficante-loc"),(471,45):("trago1934","trago1946"),
        (471,46):("trago1934","trago1946"),(472,1):("trahan-order","trahan-lsu","trahan-new","trahan-obit"),
    }
    variants={(471,23):[],(471,33):["Reisuke Toyota","豊田令助","Tsutomu Yano","矢野勉"],(471,34):["Alfred Marston Tozzer"]}
    batch=None
    for page in (471,472):
        cases={}
        for pos,(name,_,prior,identity,status,note,action) in ROWS.items():
            if pos[0]==page:
                cases[pos[1]]=(name,BOX,prior,1,identity,status,variants.get(pos),note,f"Box 783: {action}",
                               ("army","tech")+refs.get(pos,())+(("index472",) if page==472 else ()),extra.get(pos,[]))
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 783 documented work, professional roles and contested filings")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    cite("identity-reisuke-toyota-b962",TOYOTA,"The dated OSS citation is not the effective MIS appointment date.",
         ("index","tokyo","mis"))
    amend("affiliations","reisuke-toyota-misls-faculty-b962",organization_key=P+"misls",research_notes=TOYOTA,
          city=None,state_or_region=None,date_precision="Undated civilian-faculty entry; campus and chronology not established.")
    cite("affiliation-reisuke-toyota-misls-b962","The merged MIS registry lists Reisuke Toyota as civilian faculty.",
         "The registry does not establish the campus or whether this appointment preceded or overlapped later service.",
         ("mis",),("tokyo",))
    cite("identity-alfred-tozzer-b962",TOZZER,"The documents substantiate identity and an interruption, not a specific faculty resignation date.",
         ("index","pea56","phillips"),("pea15","lothrop"))
    amend("affiliations","alfred-tozzer-harvard-b962",organization_key=P+"harvard",end_date=None,role_title="Professor of Anthropology",
          date_precision="Professor from 1921; wartime leave and later return are distinct from final retirement.",research_notes=TOZZER)
    cite("last-civilian-alfred-tozzer-harvard-b962",
         "Harvard is Tozzer's last documented civilian employer before the wartime interruption described by Lothrop and Phillips.",
         "Harvard's finding aid dates the professorship; Phillips dates OSS service from January 1943. This is not a resignation or direct transfer record.",
         ("pea56","phillips","lothrop"),("pea15",))
    cite("identity-barney-traban-b962",BARNEY,"February 1942 in the interview and February 1943 on the Army card are not reconciled.",
         ("index","barney","army"),("tech",))
    amend("affiliations","barney-traban-army-replacement-b962",organization_key=P+"replace",start_date=None,end_date=None,
          role_title="Army replacement center assignment",date_precision="Assignment explicitly before OSS; exact date unknown.",research_notes=BARNEY)
    cite("immediate-barney-traban-b962","The wartime interview explicitly places Barney Traban in an Army replacement center before OSS.",
         "The immediate assignment is direct testimony. Neither February year establishes the exact date of the OSS transfer.",
         ("barney",),("army","index"))
    cite("conflict-james-traban-b962",JAMES,"The exact match field alone does not identify James or his sequence.",
         ("index","army","barney"),("tech",))
    cite("identity-thomas-tracy-army-b962",TRACY,"A reserve accession by itself is not active service.",
         ("index","army"),("tech","codes"))
    amend("affiliations","thomas-tracy-stock-clerk-b962",relationship_type="unknown",role_title="Stock clerks",
          start_date=None,end_date=None,employer_name_status=None,pre_oss_temporal_basis=OPEN,
          date_precision="Civilian category recorded at reserve accession; work dates and employer unknown.",research_notes=TRACY)
    cite("occupation-thomas-tracy-b962",TRACY,"Neither earlier work dates nor a named employer follows from the occupational category.",
         ("army","codes"),("tech",))
    cite("identity-paul-traficante-b962",TRAFICANTE,"The records corroborate wartime status, not an earlier posting or employer.",
         ("index","traficante-nara","traficante-loc"),("army","tech"))
    amend("affiliations","lufra-trahan-lsu-b962",organization_key=P+"lsu",role_title="Chemical engineering student; bachelor's degree",
          date_precision="Degree reported in 1934; start not independently dated.",research_notes=TRAHAN)
    cite("prewar-lufra-trahan-lsu-b962","Louisiana State University records a 1934 chemical engineering degree for Lufra J. Trahan.",
         TRAHAN,("trahan-new","trahan-lsu"),("trahan-order","trahan-obit"))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,_,note,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(471,23),(471,33),(471,36),(471,37),(471,38),(471,44),(471,45),(471,46)} else priority
        if pos in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box783_documentary_review",
                 query_text=f'"{name}": Box 783 p. {pos[0]}/{pos[1]}; prior evidence, scoped Army comparison, and applicable institutional or contemporary sources.',
                 rejection_reasons=note,candidate_sources_rejected=int(pos in {(471,23),(471,31),(471,32),(471,36),(471,37),
                     (471,38),(471,39),(471,42),(471,43),(471,44),(471,45),(471,46),(472,2),(472,5),(472,6),(472,7)}))
        if pos in {(471,45),(471,46),(471,38)}:
            trago=pos[1] in (45,46)
            batch["claims"].append(dict(key=P+f"{pos[1]}-unassigned-candidate",person_id=u["person_id"],claim_type="identity",
                claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="Sources describe the candidate, not dated pre-OSS work for this filing.",
                source_quality=C if trago else A,claim_confidence="low",publication_status="withheld_low_confidence",
                sources=[dict(source_key=P+k) for k in (("index","trago1934","trago1946","army") if trago else ("index","trabant","army"))]))

    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1],notes="? Move t" if pos==(471,23) else "") for pos,v in ROWS.items()},
        pinned=PIN,literal=HITS,padded_misses=frozenset({(471,32),(471,44)}),exact_misses=frozenset({(472,2),(472,7)}),
        spelling_checks={(471,37):("TRABAN","BARNEY")})
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
