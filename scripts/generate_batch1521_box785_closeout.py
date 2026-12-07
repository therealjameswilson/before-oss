"""Audit all Box 785 filings and keep civilian and military sequences distinct."""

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

BOX, LOCATION, DATE, P = 785, "230/86/42/03", "2026-12-07", "b1521-box785-"
OUT = ROOT / f"research/evidence-box785-closeout_batch-1521_{DATE}.json"
OLD = ("evidence-page472-harry-trainosky-to-william-treat-review_batch-963_2026-10-29.json",
       "evidence-page472-oliver-trechter-to-walter-treumann-review_batch-964_2026-10-29.json",
       "evidence-page473-edward-trevaskis-to-barry-trivers-review_batch-965_2026-10-29.json")
F, Q, V, CON = "confirmed", "probable", "verified_employer_found", "conflicting_sources"
PRE, DIRECT = "documented_prewar_employer_found", "explicit_immediate"
TRESSLER = ("Polar Record explicitly identifies the scientist by the indexed initialized name and describes leave "
            "from his University of Maryland teaching post to serve in OSS. It also reports teaching at the University "
            "of Buffalo from 1930 to 1940. A contemporary professional directory corroborates Buffalo and the Maryland "
            "laboratory roster lists his zoology appointment. The USGS byline does not establish federal employment.")
TREZISE = ("Trezise's Truman Library interview identifies the Navy as his immediate OSS predecessor. The U.S. Civil "
           "Service Commission profile names his 1942 analyst appointment at the Office of Defense Transportation, "
           "corroborated by the Washington Post. A Shanghai teaching offer was not accepted. An exact Navy reporting "
           "date is not established; later State Department employment is not pre-OSS.")
TREVOR = ("The released Board record corroborates Arthur G. Trevor-Wilson's British Army identity and Allied liaison. "
          "Shah's thesis reports interwar work for an unnamed French perfume house; it does not document the job title "
          "or departure date. The British wartime posting is not proof that he transferred to the OSS.")
TREWARTHA = ("Wisconsin's departmental tribute and the AAG biography document Glenn Thomas Trewartha's earlier "
             "Madison faculty work. They do not independently identify his specific OSS appointment. A wartime alumni "
             "notice relates to a Guggenheim award; it does not establish an agency transfer. The candidate stays qualified.")
TRAINTOS = ("The protected field agrees but the Army card spells the surname Triantos, while the visually verified row "
            "prints Traintos. The distinctive given name and initial make the card a plausible lead, not proof of an "
            "accepted variant. The card's student category names no school.")
TREUL = ("The protected field and initialized name agree with the October 1942 Army intake. The released wartime "
         "order independently uses the Jr. suffix; a 1949 diplomatic posting is after OSS. The Army civilian code "
         "lists bookkeepers or cashiers other than bank cashiers, not a named business or employment dates.")
TRIESNER = ("The protected intake comparison agrees with John E Triesner and records electrical engineers. A "
            "1935 trade bulletin prints an exact-name contribution, and a 1940 directory lists an exact-name radio "
            "licensee; neither names an employer. Radio activity is not proof of paid engineering work for the publisher.")
TRIFLETTI = ("The 1945 promotion report corroborates the exact wartime name. A padded earlier field missed in the "
             "Army bulk comparison; a January 1941 literal card is a lead, not linked pre-OSS service. The nearby "
             "Samuel L Trifiletti filing has separate evidence and is not a spelling correction.")


def pending(name,note,follow,*,identity=U,prior=U,status=ARCHIVE,old=ARCHIVE):
    return name,prior,old,identity,status,note,follow


def coded(name,note,follow,*,identity=H,prior=H,status=OCC):
    return pending(name,note,follow,identity=identity,prior=prior,status=status,old=OCC)


def disputed(name,note,follow):
    return pending(name,note,follow,identity="conflicting",prior="conflicting",status=CON,old=CON)


ROWS = {
    (472,3):pending("Harry Trainosky","The padded comparison missed and a separate similar surname does not establish a match.","Check the signed spelling and field type.",status=ID),
    (472,4):coded("Athenesios P Traintos",TRAINTOS,"Compare signed name, language spelling, original field and dated school records.",identity=Q,status=ID),
    (472,38):pending("Walter N Trenerry","The padded comparison missed. The same-name lawyer's Minnesota Mining and Manufacturing work is documented in 1956, not before OSS.",
                     "Check original military records and then contemporaneous academic or employment papers.",status=ID),
    (472,39):pending("Louis P Trent","The unnumbered initialized name does not independently link to an earlier employer.","Seek full signature plus branch, work or appointment dates."),
    (472,40):pending("Clarence J Trentman","A padded comparison missed and a literal April 1942 card lacks independent linkage.","Check field type, signature and an earlier work statement.",status=ID),
    (472,41):pending("Peter Trerotole","No proof links this spelling to a named earlier job or any variant spelling.","Recover signed spelling and first appointment."),
    (472,42):pending("Rudolph Tressel","The name is not interchangeable with neighboring Tressler. No dated earlier role could be identified.","Seek a separate signed appointment or previous-work statement."),
    (472,43):coded("Willis L Tressler",TRESSLER,"Find exact Maryland leave and OSS report dates; check the laboratory appointment separately.",prior=Q,status=V),
    (472,44):coded("Burton S Tretheway","The concordant March 1943 Army card records student status, no school, enrollment dates or employer.","Find a contemporaneous school record and early assignment."),
    (472,45):coded("Vincent R Treul",TREUL,"Locate the signed prior work statement and Army-to-OSS orders. Do not date the postwar State role backwards."),
    (472,46):pending("Walter Treumann","One literal June 1943 Army card lacks corroboration. No branch, signed spelling or employer can be assigned.","Compare the filed signature and a second independent identifier.",status=ID),
    (473,1):disputed("Edward M Trevaskis","The protected field selects a November 1940 card with incompatible, damaged name data; it cannot support a civilian occupation for the indexed name.",
                     "Check the original signature, the field provenance and contemporaneous Army papers."),
    (473,2):coded("Curtis D Trevathan","The concordant January 1943 Army card records a residual apprenticeship category, not a trade, employer or work dates.","Find the signed employer and apprenticeship term."),
    (473,3):coded("Richard S Trevett","The matching November 1942 Reserve card records general office clerks. His obituary corroborates Army and OSS service and 1940 high-school graduation; it does not name the office.",
                   "Check civilian employer and activation order separately from the graduation record.",identity=F,prior=F),
    (473,4):coded("Arthur G Trevor Wilson",TREVOR,"Trace the scholarly footnotes to personnel and business records; do not create a named perfume employer.",identity=F,prior=F),
    (473,5):pending("Glenn T Trewartha",TREWARTHA,"Seek a signed OSS appointment or a dated faculty leave record; verify precedency.",identity=Q,prior=Q,status=PRE,old=PRE),
    (473,6):coded("Leonard G Trexler","The concordant January 1943 intake records unskilled clay-products production, not a factory or work dates.","Find the actual shop and date of first posting."),
    (473,7):pending("Philip Trezise",TREZISE,"Locate the actual Navy activation and OSS reporting dates and the civilian agency appointment.",identity=F,prior=F,status=V),
    (473,8):pending("Andre Tricard","Accent and transposition variants do not establish linkage to a French wartime posting or a civilian role.","Check signed name, nationality and institutional affiliation."),
    (473,9):pending("Arthur Triebwasser","The padded comparison missed. No independent match establishes first duty or prior work.","Check signature and field type.",status=ID),
    (473,10):coded("John E Triesner",TRIESNER,"Check any named engineering employer in the signed work or military application."),
    (473,11):disputed("Samuel L Trifiletti","The protected field selects a November 1942 card that prints Samuel F, whereas the index prints Samuel L. Do not adopt that card's occupation.",
                      "Check the original signature and field type; do not merge with Vincent J Trifletti."),
    (473,12):pending("Vincent J Trifletti",TRIFLETTI,"Find signed accession and civilian work documents, or corroborated initial posting.",identity=F,prior=F),
    (473,13):coded("Norman M Trigalet","The concordant February 1941 intake records bartenders; the card does not name a workplace.","Check the full work statement for the employer and dates."),
}

PIN = {
    (472,4):("name_conflict","1943-01-27","992",ENTRY),
    (472,44):("name_agrees","1943-03-17","992",ENTRY),
    (472,45):("name_agrees","1942-10-24","101",ENTRY),
    (473,1):("name_conflict","1940-11-10","200",ENTRY),
    (473,2):("name_agrees","1943-01-07","799",ENTRY),
    (473,3):("name_agrees","1942-11-09","105",RES),
    (473,6):("name_agrees","1943-01-07","866",ENTRY),
    (473,10):("name_agrees","1944-01-04","017",ENTRY),
    (473,11):("middle_disagreement","1942-11-28","060",ENTRY),
    (473,13):("name_agrees","1941-02-04","221",ENTRY),
}
PAD = {(472,3),(472,38),(472,40),(473,9),(473,12)}
HITS = {pos:1 for pos in ((472,40),(472,44),(472,46),(473,2),(473,3),(473,6),(473,10),(473,12),(473,13))}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index472",stable_url=idx["stable_url"]+"#page=472",archival_identifier="RG 226, Entry A1-224, Box 785",
             locator="Printed p. 472, rows 3–4 and 38–46."),
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=473",archival_identifier="RG 226, Entry A1-224, Box 785",
             locator="Printed p. 473, rows 1–13; separate Trifiletti and Trifletti filings."),
        dict(army,key=P+"army",locator="Scoped protected-field and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; data layouts including reserve accession."),
        dict(codes,key=P+"codes",locator="Historical occupational classification; no named employers or work dates."),
    ]
    for key,original,suffix,locator in (
        ("usgs","usgs-willis-tressler-1941-b964","","Title page and printed pp. 95–106; research authorship, not USGS employment."),
        ("trevett","times-union-trevett-b965","","Graduation, wartime Army and OSS service; no civilian employer."),
        ("trevor","nara-trevor-wilson-b965","#page=182","PDF image 182; Arthur G. Trevor-Wilson, British Army, Allied liaison."),
        ("shah","warwick-trevor-wilson-b965","#page=186","Printed p. 184 and footnote 30; unnamed interwar employer."),
        ("wisconsin","wisconsin-trewartha-b965","#page=4","Printed p. 3; Wisconsin Geography faculty chronology."),
        ("interview","truman-trezise-b965","","Transcript pp. 2–3; Navy-to-OSS transfer and rejected Shanghai teaching offer."),
        ("promotion","nara-detachment-101-trifletti-b965",None,"May 1945 promotions report; exact wartime spelling."),
    ):
        d=dict(prior_item(old,"sources",original),key=P+key,locator=locator)
        if suffix is not None:
            d["stable_url"]+=suffix
        docs.append(d)
    for fields in (
        ("polar","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/02ABC602D5A512302D7DB4A6DF880EDD/S003224740003179Xa.pdf/div-class-title-obituaries-div.pdf#page=2",
         "Obituaries: Willis L. Tressler",None,"Polar Record","1974","Printed p. 196; Buffalo and Maryland teaching and leave for OSS.",C),
        ("zoology","https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ar.1090640215#page=44",
         "American Society of Zoölogists membership directory","American Society of Zoölogists","The Anatomical Record","1936",
         "PDF image 44; Willis Lattanner Tressler, University of Buffalo instructor in biology.",C),
        ("maryland","https://www.luciopesce.net/pdf87/paracalanus.pdf#page=3",
         "On Four Species of Copepoda New to Chesapeake Bay","Charles C. Davis","Maryland Department of Research and Education",
         "1944-01","Publication 61, staff roster: Tressler listed as planktologist and Maryland assistant professor; names distinct roles.",A),
        ("maryland1941","https://marinescience.ucdavis.edu/sites/g/files/dgvnsk9221/files/inline-files/CHL_Main_Catalog.pdf#page=776",
         "Cadet Hand Collection catalogue",None,"University of California, Davis, Bodega Marine Laboratory",None,
         "Catalogue 5880; Tressler credited on Chesapeake Biological Laboratory publication 43 (1941), not a staffing record.",B),
        ("trezise-csc","https://upload.wikimedia.org/wikipedia/commons/e/ec/Civil_Service_Journal_July-September_1965-_Vol_6_Iss_1_%28IA_sim_civil-service-journal_july-september-1965_6_1%29.pdf#page=29",
         "Civil Service Journal: Philip H. Trezise","United States Civil Service Commission","United States Civil Service Commission",
         "1965-07","Volume 6, no. 1, PDF image 29, 1942 appointment and subsequent Navy/OSS service.",A),
        ("trezise-post","https://www.washingtonpost.com/archive/local/2001/08/29/philip-h-trezise-89-economist-diplomat-in-nixon-years-dies/9e828bd3-589f-4f5b-ac4d-e76c6141a4c1/",
         "Philip H. Trezise, 89, Economist, Diplomat In Nixon Years, Dies",None,"The Washington Post","2001-08-29",
         "Education and early career paragraph; independently names the 1942 Office of Defense Transportation employment.",C),
        ("aag","https://www.aag.org/presidents-of-the-aag/","Presidents of the AAG",None,"American Association of Geographers",None,
         "Glenn Thomas Trewartha, 1952–53; faculty career, not an individual OSS appointment.",B),
        ("fellowship","https://asset.library.wisc.edu/1711.dl/ZBNMES4ZGWLNE8U/E/file-1e39b.pdf?dl=#page=50",
         "The Wisconsin Alumnus, volume 44",None,"Wisconsin Alumni Association","1943",
         "PDF image 50; contemporaneous mention of Trewartha's second Guggenheim award.",B),
        ("ald","https://warwick.ac.uk/fac/soc/pais/people/aldrich/publications/mas.sis.pdf#page=36",
         "Britain's Secret Intelligence Service in Asia During the Second World War","Richard J. Aldrich","Modern Asian Studies",
         "1998","Printed p. 213; prior British wartime position in Algiers, no named civilian employer.",C),
        ("trenerry","https://storage.googleapis.com/mnhs-org-support/mn_history_articles/35/v35i01p001-010.pdf#page=1",
         "The Minnesota Rebellion Act of 1862","Walter N. Trenerry","Minnesota History","1956-03",
         "Printed p. 1 author note. Later legal role, not a verified pre-OSS employer.",B),
        ("treul-order","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10121.pdf#page=8",
         "Wartime personnel assignment orders","United States Army","National Archives and Records Administration","1945",
         "Document 104-10165-10121, image 8; wartime use of the Jr. suffix; protected fields withheld.",A),
        ("treul-post","https://afsa.org/sites/default/files/fsj-1949-06-june_0.pdf#page=56",
         "The Foreign Service Journal, June 1949",None,"American Foreign Service Association","1949-06",
         "Printed p. 54, personnel transfer table; later State Department context only.",B),
        ("triesner-radio","https://www.worldradiohistory.com/Archive-Company-Publications/International-Resistence-Company/IRC-Servicer-1935-03-04.pdf#page=7",
         "IRC Servicer, March–April 1935",None,"International Resistance Company","1935-03",
         "PDF image 7, technical contributor credit; not a payroll or personnel record.",C),
        ("triesner-license","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=34",
         "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Call Book","1940",
         "PDF image 34; same-name license listing used only as contextual evidence.",C),
    ):
        docs.append(source(P+fields[0],*fields[1:]))
    orgs=[
        existing_org(db,P+"umd","57b220a8-e7c0-53d8-8565-a287d3bc6bd7"),
        existing_org(db,P+"buffalo","aad9fad6-1e64-5b0a-8340-412e515d3a03"),
        dict(key=P+"odt",canonical_name="Office of Defense Transportation",historical_name="Office of Defense Transportation",
             organization_type="United States wartime federal agency",sector="federal_government",city="Washington",
             state_or_region="District of Columbia",country="United States",
             normalization_notes="Historical wartime agency; not the later Department of Transportation."),
    ]
    extra={
        (472,43):[
            result("umd","University of Maryland","Assistant professor of zoology","employment","high",C,
                   "Appointment from 1940; wartime leave for OSS, exact leave date unknown.",DIRECT,
                   "Polar Record explicitly reports that Tressler took leave from his Maryland teaching post for OSS service.",
                   "The 1944 state roster supplies the faculty title, not the date of leave or proof of continuous teaching on leave.",
                   ("polar",),("maryland","maryland1941"),start="1940",immediate=True,last=True,field="named"),
            result("buffalo","University of Buffalo","Instructor in biology","employment","high",C,
                   "Buffalo teaching reported for 1930–40; title documented in the professional directory.",EARLY,
                   "The professional directory names Tressler as a University of Buffalo biology instructor.",
                   "The obituary dates the earlier Buffalo appointment; it was not his final pre-OSS teaching job.",
                   ("zoology","polar"),("usgs",),start="1930",end="1940",location=("Buffalo","New York","United States"),field="named"),
        ],
        (473,7):[
            result("odt","Office of Defense Transportation","Analyst","employment","high",A,
                   "Appointment documented in 1942; exact departure and Navy accession dates unknown.",
                   "strongly_date_bounded","The 1965 Civil Service Commission profile names Trezise as a 1942 Office of Defense Transportation analyst.",
                   "The federal profile and independent obituary establish this before his documented Navy service; the Navy was the immediate OSS predecessor.",
                   ("trezise-csc","trezise-post"),("interview",),start="1942",last=True,
                   location=("Washington","District of Columbia","United States"),field="named"),
        ],
    }
    refs={(472,38):("trenerry",),(472,43):("polar","zoology","maryland","maryland1941","usgs"),
          (472,45):("treul-order","treul-post"),(473,3):("trevett",),(473,4):("trevor","shah","ald"),
          (473,5):("wisconsin","aag","fellowship"),(473,7):("interview","trezise-post","trezise-csc"),
          (473,10):("triesner-radio","triesner-license"),(473,12):("promotion",)}
    variants={(472,4):[],(472,43):["Willis Lattanner Tressler"],(473,4):["Arthur G. Trevor-Wilson"],(473,7):["Philip H. Trezise"]}
    batch=None
    for page in (472,473):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get((page,r)),v[5],f"Box 785: {v[6]}",
                  ("army","tech","codes")+refs.get((page,r),())+(("index472",) if page==472 else ()),extra.get((page,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 785 staff leave, federal appointment and Army identity corrections")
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

    for pos,(_,_,_,kind) in PIN.items():
        name,_,_,identity,status,note,_=ROWS[pos]
        a,b=pos
        slug=name.casefold().replace(" ","-")
        num=965 if a==473 else 963 if b==4 else 964
        index="index" if a==473 else "index472"
        if status==CON:
            conflict_slug={(473,1):"edward-trevaskis",(473,11):"samuel-trifiletti"}[pos]
            cite(f"conflict-{conflict_slug}-army-b{num}",note,"The conflicting record cannot establish earlier employment.",
                 (index,"army"),("tech",))
            continue
        precision=("Civilian occupation category at Reserve accession; work and activation dates unknown."
                   if kind==RES else "Civilian category at Army intake; employment or enrollment dates unknown.")
        amend("affiliations",f"{slug}-occupation-b{num}",start_date=None,end_date=None,identity_confidence=identity,
              relationship_type="student" if pos in {(472,4),(472,44)} else "unknown",
              pre_oss_temporal_basis=OPEN,employer_name_status=None,date_precision=precision,research_notes=note)
        basis=("army","codes")
        cite(f"occupation-{slug}-army-b{num}",note,precision,basis,("tech",)+refs.get(pos,()))
        cite(f"identity-{slug}-army-b{num}",note,precision,(index,"army"),("tech",)+refs.get(pos,()),
             **(dict(claim_confidence="medium",publication_status="publish_qualified") if pos==(472,4) else {}))

    cite("identity-willis-l-tressler-b964",TRESSLER,"Academic appointments precede the explicit university leave for OSS.",
         ("index472","polar","zoology","maryland"),("usgs",),claim_confidence="high",publication_status="published")
    amend("affiliations","willis-l-tressler-scientific-research-b964",identity_confidence=H,
          start_date=None,end_date=None,date_precision="Publication dated 1941; duration of individual research unknown.",
          research_notes="The author credit documents earlier research, not an appointment to the publisher.")
    cite("prewar-willis-l-tressler-research-b964",
         "Tressler authored the 1941 ostracod study in the U.S. Geological Survey series.",
         "A date of publication is not a federal appointment or the end of a research role.",("usgs",),("polar","maryland1941"))
    # Both flags are meaningful for this job; keep a citation for each assertion on the same affiliation.
    leave=next(c for c in batch["claims"] if c["key"]==P+"43-1-claim")
    batch["claims"].append(dict(leave,key=P+"43-1-last",claim_type="last_civilian_pre_service",
         claim_text="Maryland is Tressler's last documented civilian employer before OSS leave.",
         evidence_paraphrase="The career chronology places Buffalo first and Maryland immediately before leave for wartime service."))
    cite("identity-philip-trezise-b965",TREZISE,"A 1942 civilian appointment was followed by Navy and OSS service.",
         ("index","interview","trezise-csc"),("trezise-post",))
    navy_org,=db.execute("""SELECT a.organization_id FROM affiliations a JOIN claims c USING(affiliation_id)
                            WHERE c.claim_text=? AND c.claim_type='immediate_pre_oss_affiliation'""",
                         (prior_item(old,"claims","immediate-philip-trezise-navy-b965")["claim_text"],)).fetchone()
    batch["organizations"].append(existing_org(db,P+"navy",navy_org))
    amend("affiliations","philip-trezise-navy-b965",organization_key=P+"navy",end_date=None,
          date_precision="Navy service immediately before OSS; exact transfer date and component not stated.",research_notes=TREZISE)
    cite("immediate-philip-trezise-navy-b965","Trezise directly recalled being transferred from the Navy to OSS.",
         "He supplies the sequence but not a specific transfer or separation date.",("interview",),("trezise-csc",))
    cite("identity-arthur-trevor-wilson-b965",TREVOR,"Wartime cooperation does not establish U.S. payroll or transfer.",
         ("index","trevor"),("shah","ald"))
    amend("affiliations","arthur-trevor-wilson-perfume-b965",end_date=None,
          date_precision="Interwar employment reported; the firm and exact term are not given.",research_notes=TREVOR)
    cite("prewar-arthur-trevor-wilson-perfume-b965",TREVOR,"Interwar employment, not shown to be the immediate predecessor.",
         ("shah",),("trevor","ald"))
    wis_org,=db.execute("""SELECT a.organization_id FROM affiliations a JOIN claims c USING(affiliation_id)
                           WHERE c.claim_text=? AND c.claim_type='other_pre_oss_affiliation'""",
                        (prior_item(old,"claims","prewar-glenn-trewartha-wisconsin-b965")["claim_text"],)).fetchone()
    batch["organizations"].append(existing_org(db,P+"wisconsin-org",wis_org))
    amend("affiliations","glenn-trewartha-wisconsin-b965",organization_key=P+"wisconsin-org",end_date=None,
          date_precision="Wisconsin instructor from 1922; year of OSS service or leave not established.",research_notes=TREWARTHA)
    cite("identity-glenn-trewartha-b965",TREWARTHA,"The institutional sources do not prove the wartime link.",
         ("index","wisconsin","aag"),("fellowship",))
    cite("prewar-glenn-trewartha-wisconsin-b965",TREWARTHA,"Wisconsin teaching is documented; identity and OSS sequence remain qualified.",
         ("wisconsin","aag"),("fellowship",))
    cite("identity-vincent-trifletti-b965",TRIFLETTI,"The May 1945 promotion record establishes wartime identity only.",
         ("index","promotion"),("army","tech"))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,_,note,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in PAD|{(472,4),(473,1),(473,5),(473,11)} else priority
        if pos in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box785_documentary_review",
                 query_text=f'"{name}": Box 785 p. {pos[0]}/{pos[1]}; earlier work, prior findings and scoped Army comparisons.',
                 rejection_reasons=note,candidate_sources_rejected=int(pos in PAD|{(472,4),(472,46),(473,1),(473,5),(473,7),(473,10),(473,11)}))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PIN,literal=HITS,padded_misses=frozenset(PAD))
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
