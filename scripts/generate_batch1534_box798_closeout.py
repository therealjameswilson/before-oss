"""Recheck Box 798 and separate dated civilian work from wartime entry."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 798, "230/86/42/04", "2026-12-07", "b1534-box798-"
OUT = ROOT / f"research/evidence-box798-closeout_batch-1534_{DATE}.json"
EMPLOYER = "verified_employer_found"
OLD = ("evidence-page479-william-van-cleef-to-samuel-van-hyning-review_batch-978_2026-10-30.json",
       "evidence-page480-elizabeth-van-kuyk-to-robert-vance-review_batch-979_2026-10-30.json",
       "evidence-page480-charles-vanda-to-martha-vandiver-review_batch-980_2026-10-30.json")

CLEVE = ("Bowdoin identifies Thomas Curtis Van Cleve as its history and political science professor and an intelligence "
         "officer in both world wars. Its military files include reinstatement correspondence and 1942–48 orders. "
         "The separate Richard L Van Cleve and William R Van Cleef filings are not evidence about Thomas. "
         "The finding aid does not establish a resignation in 1942, a first OSS posting or a direct transfer from Bowdoin.")
IDES = ("The longer spelling is independently corroborated by architectural credits and a wartime letter signed with "
        "the distinctive name. The 1940 Lincoln Hall byline and the Library of Congress Holland House photograph credit "
        "identify the Kilham practice. The April 1943 letter documents the 345th Bombardment Squadron, and a released "
        "record documents later OSS work in 1944. Neither specifies the first OSS appointment or proves a direct transfer.")
PAUL = ("The signed wartime OSS memorandum and the rare name and rank support this initialized filing. An Army "
        "historian places Capt. Paul van der Stricht in the England group by January 1943; a cited historical study "
        "identifies him as a former New York attorney. No reviewed record names his firm or establishes private "
        "practice or a direct move from law to OSS. The separately printed Paul VanDenstricht remains unmerged.")
VANDA = ("The 1939 and 1942 issues of Broadcasting identify Vanda's CBS roles and distinguish them from his "
         "Army Special Services Branch commission. UNLV corroborates the radio career and military service. "
         "A study citing the OSS Bari project independently corroborates the later Major's OSS work, not the precise date "
         "he joined or the last unit before OSS.")
AMRY = ("University of Kentucky records date Vandenbosch's leadership of its Political Science Department from "
        "1933. His dated July 1943 State Department memorandum independently documents those federal duties, but "
        "does not establish the order of the State and OSS roles or when his university duties paused. Kentucky is "
        "the last documented civilian academic employer; a direct transfer and exact departure date are not established.")

ROWS = {
    (479,22):row("Delbert E Van Camplear","Variant surname searches did not yield a dated job tied to this filing. The index's clipped move note cannot be expanded to a destination.","Recover the original movement annotation and signed earlier-work statement."),
    (479,23):row("William R Van Cleef","An adjacent Box 797 filing prints the same initialized name. Neither name repetition nor a same-name directory entry links the two jackets or assigns earlier work.","Request both jackets and compare signed name, work chronology and identifying documents.",prior=AMB,status=ID),
    (479,26):row("Thomas C Van Cleve",CLEVE,"Request Bowdoin series M230.1 and M230.2 (Box 1, folders 1 and 15–18) and the first OSS order for the transition.",prior=H,old=EMPLOYER),
    (479,28):coded("Albert Van Dam","The October 1942 protected Army match agrees with the printed name and records a jewelry or watchmaking trades category. The entry date is not a job date, and the card names no workshop.","Find the signed employment statement or a matched trade directory."),
    (479,29):row("Cecil Van Den Beldt","The protected field returns an entirely different name on a February 1946 Army card. It does not identify this filing or document wartime employment.","Compare the original jacket and field type; do not assign the February 1946 intake or its occupation to the OSS profile.",prior=AMB,status=ID),
    (479,30):row("Ides Van Der Grac",IDES,"Find commission, transfer and practice records to date the final civilian and military transitions precisely.",prior=H,old=EMPLOYER),
    (479,31):row("George T Van Der Hoef","Exact and spacing variants do not independently connect a dated workplace with this filing. The Dutch-form surname alone is not a nationality finding.","Check full signature, first appointment and dated earlier employment."),
    (479,32):row("Paul R Van DerStricht",PAUL,"Request both Box 798 jackets, then seek a dated New York legal directory or signed employer statement.",prior=F,old=OCC),
    (480,23):coded("Robert G Vance","The August 1943 protected Army entry matches the initialized name and records a photographers category. The additional exact-name entries are not interchangeable. The card gives no studio, employer or work dates.","Find a signed civilian-work statement and first Army or OSS assignment."),
    (480,24):row("Charles Vanda",VANDA,"Request the commission and first OSS orders to determine whether another Army posting intervened.",prior=H,old=EMPLOYER),
    (480,25):row("Clarence H Vandellen","Vandellen and Van Dellen leads do not independently tie a dated civilian employer to the initialized OSS filing.","Find the signed middle name and the dated prior-work statement."),
    (480,26):row("Hoyt S Vandenberg","The 1943 official Army register links the exact name and a protected officer identifier. The wartime Army Air Forces chronology and later central intelligence leadership do not by themselves explain this OSS filing or support an accession date.","Request the jacket and any originating assignment or administrative reference before reconstructing a pre-OSS transfer.",prior=F),
    (480,27):coded("John Vandenberg","The protected January 1942 Army card prints Vanden Berg, a spacing disagreement with the index, and records the actors and actresses category. It identifies no theater, studio or dates of paid work. Hoyt's officer career does not belong here.","Check the signed Army-to-OSS bridge, formatted name and named civilian job."),
    (480,28):row("Louis W Vandenboom","The eligible protected comparison missed. Public name and spacing variants do not establish a second identifying link to an earlier employer.","Check signed alias, original number field and occupation history."),
    (480,29):row("Amry Vandenbosch",AMRY,"Consult contemporary faculty leave minutes, State personnel records and the first OSS appointment to establish sequence.",prior=H,old=EMPLOYER),
    (480,30):row("Paul VanDenstricht","A similar Paul with the same printed grade is indexed on the preceding page. The signed evidence supporting the initialized filing does not independently link this unnumbered VanDenstricht filing or establish prior work.","Compare both jackets and look for a signed alias or explicit duplicate cross-reference.",prior=AMB,status=ID),
    (480,31):row("John L Vander","The short surname and warrant-style notation do not justify expanding the name or identifying the holder's earlier military assignment or employer.","Read the actual personnel jacket's full signature, grade and original field type."),
    (480,32):row("Charles S Vanderblue","The Army institutional history identifies Charles Vanderblue in Special Operations in 1943, and a released wartime history corroborates the initialized Charles S spelling. Both document OSS context only. Neither identifies a prior unit or civilian employer.","Request his pre-1943 orders and signed earlier-employment statement.",prior=H),
    (480,33):row("John Vanderleith","Exact and separated surname searches did not establish a contemporaneous wartime bridge and a dated prior role.","Find original signed spelling, first appointment and earlier work history."),
    (480,34):row("Elmer Vanderploeg","The joined and separated surname variants are shared by potential namesakes. No independently linked dated job is established.","Verify a second identifier, service chronology and signed earlier work."),
    (480,35):row("Vivian R Vanderpool","Possible same-name matches do not independently link a dated role to the initialized OSS filing. No branch or employment is inferred.","Verify the full middle name and wartime identity before assigning civilian work.",prior=AMB,status=ID),
    (480,36):row("John L Vandersys","The initialized name and spacing variants do not identify a dated workplace linked to this filing. John L Vander is a separate filing with no demonstrated connection.","Check signed spelling, earliest appointment and a corroborating work reference."),
    (480,37):row("Richard J Vandertie","The protected comparison missed. Genealogical name mentions do not connect a wartime record to this filing or identify earlier work.","Check the original protected field and signed civilian employment."),
    (480,38):row("Arnold Vandervalk","The comparison-only padded candidate missed. A postwar obituary for a younger namesake cannot identify this wartime second lieutenant or supply earlier work.","Verify the grade, protected field type and dated posting in the original jacket.",prior=H),
}
PINS = {(479,28):("name_agrees","1942-10-30","471",ENTRY),(479,29):("name_conflict","1946-02-02","446",ENTRY),
        (480,23):("name_agrees","1943-08-14","056",ENTRY),(480,27):("name_conflict","1942-01-30","002",ENTRY)}
LITERAL = {(479,28):1,(480,23):3,(480,27):2}
FIELDS = {(479,22):("","? Move t"),(479,30):("Maj",""),(479,32):("Lt Col",""),(480,24):("Maj",""),
          (480,27):("T/Sgt",""),(480,30):("Lt Col",""),(480,32):("Col",""),(480,38):("2nd Lt","")}
EXACT_MISSES = frozenset({(480,28),(480,37)})
PADDED_MISSES = frozenset({(480,38)})


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(n) for n in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=479",
             archival_identifier="RG 226, Entry A1-224, Box 798",
             locator="Printed pp. 479/22–23, 26, 28–32 and 480/23–38; Box 797 Van Cleef is separate."),
        dict(army,key=P+"army",locator="Box 798 exact/padded and bounded literal comparison; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army card layouts and recorded intake date."),
        dict(codes,key=P+"codes",locator="Army intake civilian classifications, not employer or dates of work."),
    ]
    inherited = {
        "bowdoin":"bowdoin-thomas-van-cleve-b978","delano":"historic-england-ides-van-der-gracht-b978",
        "aia":"aia-octagon-ides-van-der-gracht-b978","forum":"architectural-forum-ides-van-der-gracht-b978",
        "melanie":"cia-ides-van-der-gracht-operation-melanie-b978","paul-oss":"nara-paul-van-der-stricht-b978",
        "paul-army":"dvids-paul-van-der-stricht-b978","paul-toledo":"toledo-paul-van-der-stricht-b978",
        "unlv":"unlv-charles-vanda-b980","hoyt":"army-register-hoyt-vandenberg-b980",
        "kentucky":"uk-political-science-amry-vandenbosch-b980","patterson":"uk-patterson-amry-vandenbosch-b980",
        "frus":"state-frus-amry-vandenbosch-b980","arsof":"arsof-charles-vanderblue-b980",
    }
    fragments = {"aia":"#page=4","forum":"#page=97","unlv":"#page=3","hoyt":"#page=126"}
    for k,key in inherited.items():
        d = dict(prior_item(old,"sources",key),key=P+k)
        if k in fragments:
            d["stable_url"] = d["stable_url"].split("#")[0]+fragments[k]
        docs.append(d)
    for k,url,title,creator,publisher,date,loc,q in (
        ("orders","https://archivesspace.bowdoin.edu/repositories/2/resources/375/collection_organization",
         "Thomas Curtis Van Cleve papers: collection organization",None,"Bowdoin College Library",None,
         "Collection M230, Box 1, folders 1 and 15–18; 1942–48 orders and military papers.",B),
        ("loc","https://www.loc.gov/item/2018737318/","Holland House, 10 Rockefeller Plaza: banquet hall",
         "Gottscho-Schleisner, Inc.","Library of Congress","1940-03-19","Item 2018737318; architect attribution under Names.",A),
        ("radio39","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1939/1939-07-01-BC.pdf#page=30",
         "West Coast Setup Is Shifted by CBS",None,"Broadcasting","1939-07-01",
         "Printed p. 28; Western and Pacific Network program director appointments.",C),
        ("radio42","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-07-27-BC.pdf#page=55",
         "Vanda and Pearl Join Army Special Service",None,"Broadcasting","1942-07-27",
         "PDF image 55; commission as captain, Special Services Branch, and CBS production handoff.",C),
        ("bari","https://central.bac-lac.gc.ca/.item?app=Library&id=TC-OTU-33814&oclc_number=1033004703&op=pdf#page=44",
         "Communist Stardom in the Cold War: Josip Broz Tito in Western and Yugoslav Photography, 1943–1980",
         "Nikolina Kurtovic","University of Toronto / Library and Archives Canada","2010",
         "Printed pp. 33–34 and notes 84–85; cites RG 226, Box 81-A1, Folder 825, memorandum of 7 March 1944.",C),
        ("released","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100140007-2.pdf#page=124",
         "Declassified OSS history",None,"CIA Reading Room",None,
         "Release CIA-RDP13X00001R000100140007-2, PDF image 124; contemporary names and April 1944 branch order context.",A),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    orgs = [dict(key=P+"special",canonical_name="Special Services Branch, U.S. Army",
                 historical_name="Special Services Branch",aliases=["Army Special Service"],
                 organization_type="military branch",sector="military",country="United States",
                 normalization_notes="July 1942 trade notice wording. Not merged with the later Armed Forces Radio Service or OSS.")]
    for key in ("bowdoin-b978","aaf-345th-b978","ides-van-der-gracht-kilham-b978",
                "delano-aldrich-b978","cbs-radio-b980","university-of-kentucky-b980"):
        label = prior_item(old,"organizations",key)["canonical_name"]
        oid, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(label,)).fetchone()
        orgs.append(existing_org(db,key,oid))
    additions = {(480,24):[
        result("special","Special Services Branch","Army captain","military_assignment","high",C,
               "Commission reported 27 July 1942; effective date and later posting dates not stated.",EARLY,
               "The contemporary trade notice reports Vanda's commission in the Army's Special Services Branch as CBS reassigned his programs.",
               "A dated Army appointment distinct from CBS work and from the documented 1944 OSS activity; no direct transfer from this branch is established.",
               ("radio42",),("unlv","bari"),start="1942-07",location=(None,None,"United States")),
    ]}
    refs = {(479,26):("bowdoin","orders"),(479,30):("delano","aia","forum","loc","melanie"),
            (479,32):("paul-oss","paul-army","paul-toledo"),(480,24):("unlv","radio39","radio42","bari"),
            (480,26):("hoyt",),(480,29):("kentucky","patterson","frus"),(480,32):("arsof","released")}
    scope = set(PINS)|EXACT_MISSES|PADDED_MISSES
    batch = None
    for page in (479,480):
        cases = {
            r:(v[0],BOX,v[2],1,v[3],v[4],["Paul van der Stricht"] if (pg,r)==(479,32) else None,
               v[5],f"Box 798: {v[6]}",(("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),
               additions.get((pg,r),[])) for (pg,r),v in ROWS.items() if pg==page
        }
        part = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                        reviewer="Before OSS: Box 798 dated civilian roles, Army entry and distinct filings")
        if batch is None:
            batch = part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    # Reuse established evidence identifiers instead of adding second copies of the same finding.
    cite("identity-thomas-van-cleve-b978",CLEVE,CLEVE,"Bowdoin holds records for the wartime chronology but its finding aid does not give the OSS transfer date.",
         ("index","bowdoin","orders"))
    amend("affiliations","thomas-van-cleve-bowdoin-b978",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="On faculty from 1915; wartime leave is not proof of termination in 1942.",research_notes=CLEVE)
    cite("last-civilian-thomas-van-cleve-bowdoin-b978","Bowdoin records Van Cleve's professorship before his wartime intelligence duties.",
         CLEVE,"Exact leave dates and first OSS appointment are not established.",("bowdoin",),("orders",))

    cite("identity-ides-van-der-gracht-b978",IDES,IDES,"Architectural credits and wartime documents establish distinct observations, not a handoff date.",
         ("index","aia","melanie"),("forum","loc","delano"))
    amend("affiliations","ides-van-der-gracht-aaf-b978",immediate_pre_oss=False,start_date=None,end_date=None,
          pre_oss_temporal_basis=OPEN,date_precision="Observed in April 1943; assignment start/end unknown.",
          research_notes="The letter documents an Army Air Forces assignment before the documented 1944 OSS mission; first OSS service and intervening posts are not established.")
    cite("immediate-ides-van-der-gracht-aaf-b978","An April 1943 letter places Capt. Ides van der Gracht in intelligence with the 345th Bombardment Squadron.",
         IDES,"The 1943 letter predates the documented 1944 mission, but does not establish the immediate predecessor unit.",
         ("aia",),("melanie",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","ides-van-der-gracht-kilham-b978",start_date=None,end_date=None,
          pre_oss_temporal_basis=EARLY,date_precision="Practice documented by architectural credits in 1940; practice start/end unknown.",
          research_notes="Last documented civilian practice before military service, not a proven final payroll date.")
    cite("last-civilian-ides-van-der-gracht-kilham-b978",
         "The Architectural Forum credits Ides van der Gracht and Walter H. Kilham Jr. as architects for Lincoln Hall; a dated Library of Congress record credits their joint practice at Holland House.",
         IDES,"The sources document 1940 work without a practice departure date or a direct military transfer.",("forum","loc"),("aia",))
    cite("earlier-ides-van-der-gracht-delano-aldrich-b978",
         "Historic England credits van der Gracht of Delano and Aldrich with the Aller Park School design.",
         IDES,"1929–31 is the project interval, not a verified employment interval.",("delano",))
    amend("affiliations","ides-van-der-gracht-delano-aldrich-b978",start_date=None,end_date=None,
          date_precision="Aller Park School project dated 1929–31; employment endpoints not stated.",research_notes=IDES)

    cite("identity-paul-van-der-stricht-b978",PAUL,PAUL,"The record links the initialized filing and occupation, not an exact transition.",
         ("index","paul-oss"),("paul-army","paul-toledo"),claim_confidence="confirmed")
    amend("affiliations","paul-van-der-stricht-attorney-b978",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Earlier legal occupation reported retrospectively; service chronology is not a cessation date.",research_notes=PAUL)
    cite("occupation-paul-van-der-stricht-b978","A historical study describes Paul van der Stricht as a former New York attorney.",
         PAUL,"January 1943 documents wartime duty, not the exact last day of legal practice.",("paul-toledo",),("paul-oss","paul-army"))

    for pos,stem,batch_no in (((479,28),"albert-van-dam",978),((480,23),"robert-g-vance",979),((480,27),"john-vandenberg",980)):
        note = ROWS[pos][5]
        time = "Army card date refers to intake, not the start or end of a civilian job."
        suffix = f"b{batch_no}" + ("-row27" if pos==(480,27) else "")
        amend("affiliations",f"{stem}-occupation-b{batch_no}",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=time,research_notes=note)
        cite(f"occupation-{stem}-{suffix}",note,note,time,("army","codes"),("tech",),claim_type="occupation")
        cite(f"identity-{stem}-army-{suffix}",note,note,time,("index","army"),("tech",))

    cite("identity-charles-vanda-b980",VANDA,VANDA,"The July 1942 commission precedes the documented 1944 OSS assignment.",
         ("index","radio42","bari"),("unlv","radio39"))
    amend("affiliations","charles-vanda-cbs-b980",role_title="Western program director and network producer",
          start_date="1939-07",end_date="1942-07",pre_oss_temporal_basis="strongly_date_bounded",
          date_precision="Western title reported July 1939; Army commission and CBS program handoff reported July 1942.",
          research_notes=VANDA)
    cite("last-civilian-charles-vanda-cbs-b980",
         "Broadcasting identified Vanda as CBS Western program director in 1939 and documented the transfer of his CBS programs at his Army commission in July 1942.",
         VANDA,"UNLV gives an earlier 1935 CBS appointment; the 1939 title date is not the start of CBS employment.",
         ("radio39","radio42"),("unlv","bari"))
    amend("affiliations","amry-vandenbosch-university-kentucky-b980",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Department head from 1933; wartime leave dates not established.",research_notes=AMRY)
    cite("last-civilian-amry-vandenbosch-university-kentucky-b980",
         "The University of Kentucky documents Vandenbosch as its political science department head from 1933.",
         AMRY,"The July 1943 State memorandum does not date his university leave or establish the State–OSS sequence.",("kentucky",),("patterson","frus"))
    cite("identity-amry-vandenbosch-b980",AMRY,AMRY,"Date the State Department memorandum, not its relation to the OSS start.",
         ("index","kentucky","frus"),("patterson",))
    for pos,key,refs2 in (((480,26),"identity-hoyt-vandenberg-army-register-b980",("index","hoyt")),
                          ((480,32),"identity-charles-vanderblue-b980",("index","arsof","released"))):
        note=ROWS[pos][5]
        cite(key,note,note,"These records do not document a specific earlier employer or the start of OSS work.",refs2)

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[pos]
        if status in {ID,ARCHIVE} or pos==(479,32):
            u["archival_review_priority"] = "high"
        if pos==(479,32):
            u["replace_name_variants"] = True
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box798_documentary_review",
                 query_text=f'"{name}": Box 798 p. {pos[0]}/{pos[1]}; earlier work, wartime connection and spelling variants.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(480,28),(480,37),(480,38)}))

    def separate_pair(positions, boxes, names):
        pair = [db.execute("""SELECT s.box_number,s.display_name,l.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) WHERE source_page=? AND source_row_number=?""",pos).fetchone()
                for pos in positions]
        if [(r[0],r[1]) for r in pair] != list(zip(boxes,names,strict=True)) or pair[0][2]==pair[1][2]:
            raise ValueError("Separate Box 798 filings changed.")

    separate_pair(((479,23),(479,24)),(798,797),("William R Van Cleef","William R Van Cleef"))
    separate_pair(((479,32),(480,30)),(798,798),("Paul R Van DerStricht","Paul VanDenstricht"))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,exact_misses=EXACT_MISSES,padded_misses=PADDED_MISSES,
                  spelling_checks={(480,27):("VANDEN","BERG","JOHN")})
    EvidenceBundle.model_validate(batch)
    return batch


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
