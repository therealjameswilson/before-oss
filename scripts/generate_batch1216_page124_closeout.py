"""Close the page 124 inspection cohort without merging original filings."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1216-p124-closeout-"
OUT = ROOT / "research/evidence-page124-closeout_batch-1216_2026-12-01.json"
DATE = "2026-12-01"
I,R = "needs_identity_review","requires_archival_review"
PRESS = {4,7,16,20,31,32}

# Counts are for the pinned Army enlistment population, not the population of all services.
# The last two values distinguish matching and omitted middle information.
CENSUS = {
    4:(90,1,4),7:(19,0,0),11:(0,0,0),12:(9,0,1),13:(0,0,0),14:(1,0,0),15:(0,0,0),16:(195,19,6),17:(0,0,0),
    19:(1,0,0),20:(3,1,0),22:(0,0,0),26:(0,0,0),27:(0,0,0),28:(14,2,3),30:(12,0,0),31:(110,7,5),32:(110,2,5),
    34:(0,0,0),35:(0,0,0),36:(0,0,0),37:(3,1,0),39:(0,0,0),40:(0,0,0),41:(0,0,0),42:(0,0,0),44:(0,0,0),
    45:(0,0,0),46:(0,0,0),
}

# Preserve negative findings and the next discriminating evidence needed.
HOLDS = {
    4:("William W Downey",I,"literal Army names, printed lieutenant grade, and 1941 and 1945 press leads",
       "One of 90 literal Army William Downey records gives W.; four omit middle information. The grade and saved April 1941 and April 1945 press leads do not independently establish a dated workplace or which candidate belongs to the filing. William D. Downey is separately indexed.",
       "Compare the full signed W., commissioned branch and dated locality before attributing any Army or newspaper result."),
    7:("Donald Downs",I,"literal Army names, the saved 1938 press lead, and surname variants",
       "Nineteen literal Army Donald Downs names lack a link to this blank-middle filing. A book review uses Downs while discussing the separately indexed Donald C. Downes; it is not evidence that the two original names are one person.",
       "Verify the signed name, first posting and an independent earlier location or employer. Keep the Downs and Downes originals separate."),
    11:("Emily L Doyle",R,"literal Army names and initialized wartime work and institutional discovery",
        "No literal Army name. Civilian discovery did not establish a match combining L., separately corroborated locality, and early occupation.",
        "Find signed full L., first appointment and a separate prewar employer or student register in a matched locality."),
    12:("Leonard B Doyle",I,"literal Army names and nonshared exact-field comparison",
        "None of nine literal Army records gives B.; one omits the middle information. The protected field yielded no exact hit. An early namesake is not connected independently to this later filing.",
        "Verify full signed B., field type and a separately corroborated first posting or earlier workplace."),
    13:("Marjorie S Doyle",I,"literal Army, initialized civilian occupational discovery and earlier census lead",
        "No literal Army name. A discovery index to an earlier census gives the printed name but does not link that person, locality or work to the OSS original; its genealogy index is not employment evidence.",
        "Check signed S. and a dated assignment, then compare the actual census image or directory only after a locality and independent identity match."),
    14:("Merrill D Doyle",I,"literal Army names and separate civilian and wartime role discovery",
        "The sole literal Army name has other middle information; it does not establish D. No independent employer or posting was found for this original.",
        "Find signed full D. and corroborate a dated locality or posting before attaching a civilian history."),
    15:("Suzanne Doyle",R,"literal Army and historical name discovery separated from modern namesakes",
        "No literal Army name. Later academic accounts for Suzanne Doyle concern a modern scholar, not an earlier job for this filing.",
        "Identify the signed full name and first wartime assignment; check a contemporary institutional register in a separately corroborated locality."),
    16:("William H Doyle",I,"Army census, printed lieutenant grade and 1907–1956 candidate press span",
        "Nineteen of 195 literal Army names give H., and six give no middle marker. Mixed-date press candidates and the rank alone do not meet the two-identifier requirement or establish the last civilian job.",
        "Find full H., branch and first commission or local appointment, then check two details independent of name in the underlying period records."),
    17:("Rose V Doyna",R,"literal Army and exact and variant spelling discovery",
        "No literal Army name. The printed Doyna and V. were not corroborated by a separately dated posting or earlier job. Similar spellings remain search leads only.",
        "Verify the signed surname and full V., then test an independently documented locality or workplace."),
    20:("Curtis M Dozier",I,"Army census, padded comparison, commissioned grade, and March 1945 press lead",
        "One of three literal Army entries gives M.; the comparison-only padded field yields no hit. The saved March 1945 press lead does not independently verify an earlier unit or occupation.",
        "Verify signed M., field type, first commission and a separately dated pre-OSS work or military source."),
    22:("Nikola J Dragash",I,"literal Army, Dragash/Dragaš variants, and regional naval history",
        "No literal Army name. A regional naval-history entry for Nikola Dragaš omits the printed J. and has no verified connection to this OSS file; neither ethnicity nor branch is inferred.",
        "Obtain the signed spelling, full middle marker, country and separate prewar unit or workplace evidence."),
    26:("Hayword A Drain",R,"rendered original and Hayword/Hayward as distinct discovery spellings",
        "The original plainly prints Hayword and A. No literal Army name and no independent signed variant, dated employer, or military posting was established.",
        "Use the signed filing to verify given-name spelling and full A. before comparing any earlier work or military record."),
    27:("Barrine Drake",I,"literal Army and contemporary Washington press and photographic finding aid",
        "No literal Army name. A contemporary Washington press item names Barrine Drake but is a social item, not evidence of an employer or OSS appointment. An archival caption supplies a possible middle name without linking it to the OSS filing.",
        "Identify the signed full name and first OSS posting; independently verify any named prewar work or sustained organizational role."),
    28:("Fred B Drake",I,"Army names and earlier first-lieutenant and locality discovery",
        "Two of 14 literal Army records give B.; three omit middle information. The index grade does not independently identify the first commission, a locality, or earlier work.",
        "Find full signed B., branch and commission date, and separately corroborated locality or employer."),
    30:("Lawrence Drake",I,"literal Army names and initial-less wartime work discovery",
        "Twelve Army records give the literal first and family names. No printed middle marker or independent first duty distinguishes the indexed person from earlier namesakes.",
        "Check signed full name, first dated assignment and a workplace in an independently corroborated locality."),
    31:("Robert G Drake",I,"Army census and saved January 1940 press candidate",
        "Seven of 110 literal Robert Drake records give G.; five omit middle information. The saved page also appears against Robert T. Drake, so discovery alone does not establish which original, if either, it describes.",
        "Compare signed full G. and separately dated locality and service or employer, independently of the Robert T. file."),
    32:("Robert T Drake",I,"Army census, padded comparison and shared newspaper discovery",
        "Two of 110 literal Army names give T.; five omit middle information. The optional padding yields no field match. The 1940 press locator was also retrieved for G., not proof that the two originals are related.",
        "Check signed T., actual field type, commissioned branch and independent dated locality plus unit or employer."),
    34:("Sam J Drakulich",I,"literal Army, commissioned grade and initialized wartime leads",
        "No literal Army name. A memorial transcription gives the same initialized name but does not independently corroborate the indexed first-lieutenant grade and an earlier assignment or employer.",
        "Verify signed full J., branch, first commission and an independently dated work or unit record."),
    36:("Barbara N Draper",R,"literal Army and initialized wartime work and civilian institutional discovery",
        "No literal Army name. Earlier surname leads lack separately verified N., appointment, or locality needed to attribute a role.",
        "Find signed full N., first dated assignment and a workplace or school verified independently."),
    37:("Floyd E Draper",I,"Army literal names, padded comparison and civilian discovery",
        "One of three literal Army names gives E.; the optional padded field yields no hit. Later census discovery does not independently identify a wartime unit or establish earlier employment.",
        "Verify signed E., field type and separate locality and posting, then inspect a dated earlier workplace record."),
    39:("Dean E Draves",I,"literal Army and nonshared exact-field comparison",
        "The Army name census and the exact-field comparison returned no match. The grade and an earlier initialed directory lead do not identify a signed unit or employer.",
        "Confirm full signed E., field type, earliest duty and a separate locality before adopting a directory job or other candidate."),
    40:("Caroline T Drayton",R,"literal Army and initialized wartime civilian and directory discovery",
        "No literal Army name. The neighboring Drayton filings and surname-only civilian results do not establish Caroline T.'s relationship to them or a prior role.",
        "Confirm signed full T. and a dated first appointment, and separately corroborate any earlier locality or workplace."),
    41:("Elizabeth D Drayton",R,"literal Army and initialized civilian and wartime name discovery",
        "No literal Army name. Differently initialized Drayton results and proximity to the Caroline and Janet rows do not identify D., a locality, or earlier employment.",
        "Find signed full D. and a separately dated locality and prior work or first posting; keep each original separate."),
    42:("Janet T Drayton",R,"literal Army and initialized wartime civilian and institutional discovery",
        "No literal Army name. The shared T. with Caroline and similar surname hits are not evidence of identity, relationship, or any earlier institution.",
        "Verify signed full T., first dated appointment, and an independent prewar occupation or school record."),
    44:("Lawrence S Dreiman",I,"literal Army, nonshared exact comparison, period bibliography and postwar official documentation",
        "No literal Army name and no exact protected-field hit. A 1938 bibliography credits a Lawrence S. Dreiman, and a 1951 federal memorandum names an initialized namesake; neither links a dated role to the filed OSS person beyond name.",
        "Check signed S. and first OSS assignment; independently connect the original to the 1938 journal author before attributing earlier work."),
    45:("Muriel Dreisch",R,"literal Army and original spelling versus closely spelled civilian leads",
        "No literal Army name. Local archival and genealogy discovery does not substantiate a separately matched wartime identity, alias or earlier job.",
        "Verify signed original name and first appointment; seek an independently dated employer or an institutional enrollment record."),
}


def build(db,comparison,census,started,completed):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,124) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 124 inputs and ordered timestamps.")
    pending=select_gaps(db,page=124,limit=50)
    if pending["people_matching"]!=len(CENSUS) or {r["row_in_page"] for r in pending["people"]}!=CENSUS.keys():
        raise ValueError("Recheck what remains of the page 124 cohort.")
    if HOLDS.keys() | {19,35,46} != CENSUS.keys():
        raise ValueError("Each remaining original requires individual review.")
    short="seven_digit_zero_padded_lead"
    exact="exact_eight_digit"
    compared={r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
              if r["page"]==124 and r["row"] in CENSUS}
    if compared!={12:(exact,0),20:(short,0),32:(short,0),37:(short,0),39:(exact,0),44:(exact,0)}:
        raise ValueError("Recheck all applicable negative field comparisons.")
    for r,count in CENSUS.items():
        d=census["counts_by_printed_row"][str(r)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count:
            raise ValueError(f"Recheck literal census at 124/{r}.")
        prior=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
          JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
          WHERE s.source_page=124 AND s.source_row_number=?""",(r,)).fetchall()
        if prior!=[("loc","candidate_found" if r in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck prior discovery at 124/{r}.")
    if db.execute("SELECT rank_raw FROM source_records WHERE source_page=124 AND source_row_number=35").fetchone()!=("S/Lt",):
        raise ValueError("Recheck the printed René Drap grade.")

    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=124",
             archival_identifier="RG 226, Entry A1-224, Boxes 197–199",locator="Printed p. 124; names compared to the original; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal Army name population and applicable negative field comparisons"),
        source(P+"jhd","https://distantreader.org/stacks/carrels-old/college-and-research-libraries/cache/crl-11058.pdf#page=10",
               "ACRL News and Comment: Russell S. Dozer","Jesse H. Shera","College & Research Libraries","1957-01",
               "Printed p. 45, PDF image 10; a firsthand colleague dates earlier Library of Congress work and the 1941 COI appointment",B),
        source(P+"obit","https://distantreader.org/stacks/journals/crl/crl-11473.pdf#page=14",
               "College & Research Libraries: Necrology, Russell S. Dozer",None,"College & Research Libraries","1962-01",
               "PDF image 14; identifies Library of Congress work in 1939–42 and wartime Navy service; its 1942 range is not a signed transfer date",B),
        dict(source(P+"oss","https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/NARA-Nov-2017/104-10172-10189.pdf#page=127",
               "Interoffice memorandum from Russell S. Dozer, Division of Special Information","Russell S. Dozer",
               "Office of Strategic Services; NARA-released scan mirrored by The Black Vault",None,
               "OSS memorandum in the released file, PDF image 127; name, agency and division corroborate the wartime identity",A),
             archival_identifier="NARA JFK release 104-10172-10189, PDF image 127"),
        source(P+"thesis","https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1728488732342968&disposition=inline#page=1",
               "The Presidential Election of 1916 in Ohio","Russell Shinnick Dozer","The Ohio State University / OhioLINK","1931",
               "Title page identifies Russell Shinnick Dozer and the master's thesis submitted in 1931",B),
        source(P+"herault","https://www.france-libre.net/site/wp-content/uploads/2017/12/livret_cnrd_2018_web_0.pdf#page=16",
               "Livret CNRD: Les actions secrètes conduites par des « héros anonymes » — René Drap",None,
               "Archives départementales de l'Hérault; hosted by Fondation de la France Libre",None,
               "2017–2018 booklet, PDF image 16, documents 13–14: 1941 enlistment, corporal in Algiers and signals service before joint assignment",B),
        dict(source(P+"shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=233",
               "Inventaire des dossiers individuels des agents des réseaux: René Drap","Service historique de la Défense",
               "Service historique de la Défense",None,"Carton GR 28 P 4 168, item 8; cross-reference to personnel file GR 16 P 191925; inventory only",A),
             archival_identifier="GR 28 P 4 168/8; GR 16 P 191925"),
        source(P+"municipal","https://www.ville-petit-couronne.fr/download/file/3563?key=rt%2BiRSyQaBdbjlAfIvSHYQ%3D%3D#page=2",
               "Hommage à René Drap",None,"Ville de Petit-Couronne",None,
               "PDF image 2, names sous-lieutenant René Drap and attributes the recognition to OSS; identity support only",B),
        source(P+"drendel","https://www.legacy.com/us/obituaries/dailyherald/name/madeline-drendel-obituary?id=30119587",
               "Madeline A. Drendel obituary",None,"Daily Herald, hosted by Legacy.com","2004",
               "Biographical paragraph states 1936 Naperville High School graduation and OSS secretarial work; the separately listed bank job is undated",C),
        source(P+"barrine","https://tile.loc.gov/storage-services/service/ndnp/dlc/batch_dlc_iooss_ver01/data/sn82016181/00529045955/1928021801/0992.pdf#page=1",
               "Washington Daily News: Miss Barrine Drake photograph",None,"Washington Daily News / Library of Congress","1928-02-18",
               "February 18 society photograph caption; identification lead, no earlier occupation",C),
        source(P+"biblio","https://bc.umcs.pl/Content/50954/czas2090_10_1938_4.pdf#page=199",
               "Bibliographic entry: The Winnipeg Municipal Electric Utility",None,"Digitized period bibliography, UMCS Digital Library","1938",
               "PDF image 199, credits Lawrence S. Dreiman with the November 1938 article; unmatched context only",C),
        source(P+"frus","https://history.state.gov/historicaldocuments/frus1951v01/d726",
               "Foreign Relations of the United States, 1951, volume I, document 726",None,"U.S. Department of State, Office of the Historian",
               "1951","Participant list names Lawrence S. Dreiman with the Economic Cooperation Administration; postwar context only",A),
    ]
    orgs=[
        dict(supplied_organization(db,"loc","11a2ad2b-e917-5a2a-abe3-9c391b43a51a","Library of Congress"),key=P+"loc"),
        dict(supplied_organization(db,"coi","0b83aa42-d805-5c8a-bf39-fdf29c36b719","Office of the Coordinator of Information"),key=P+"coi"),
        dict(supplied_organization(db,"fff","e69cd54a-0807-54a9-b819-01cae8268999","Free French Forces"),key=P+"fff"),
        dict(key=P+"ohio",canonical_name="The Ohio State University",historical_name="Ohio State University",
             organization_type="university",sector="academia_and_research",city="Columbus",state_or_region="Ohio",country="United States",
             normalization_notes="Use the university's name, not a later stand-alone library employer, for the documented graduate study."),
        dict(key=P+"naperville",canonical_name="Naperville High School",historical_name="Naperville High School",
             organization_type="secondary school",sector="academia_and_research",city="Naperville",state_or_region="Illinois",
             country="United States",normalization_notes="Name as reported in the obituary; no modern school, employment or campus succession inferred."),
    ]
    cases={}
    for row,(name,status,query,reason,action) in HOLDS.items():
        box=197 if row<=11 else 198 if row<=34 else 199
        ctx=("army",)+({27:("barrine",),44:("biblio","frus")}).get(row,())
        cases[row]=(name,box,"candidate_found" if row in PRESS else "in_progress",1,
                    "ambiguous" if status==I else "unresolved",status,None,reason,f"Box {box}: {action}",ctx,[])
    cases[19]=("Russell Dozer",198,"in_progress",1,"high_confidence","verified_employer_found",["Russell S. Dozer","Russell Shinnick Dozer"],
        "An original OSS memorandum in Dozer's name confirms his Division of Special Information post, matching Shera's firsthand identification. The college appointment account and library obituary agree on the uncommon name and earlier employer; the Ohio State thesis gives the full name. The separately indexed Donald M. Dozer is not the subject of these claims.",
        "Box 198: verify signed transfer dates between Library of Congress and COI, first OSS duty, and Naval commission. Reconcile the later obituary's Library of Congress date range with the firsthand 1941 appointment.",
        ("army","oss"),[
         result("loc","Legislative Reference Service, Library of Congress","Staff member, Legislative Reference Service","employment","high",B,
                "Already on staff before the documented 1941 COI appointment; exact end date not established","documented_prewar",
                "A former COI colleague identifies Russell Dozer as a member of the Library of Congress Legislative Reference Service staff before his 1941 appointment to COI.",
                "The later professional obituary gives 1939–1942 for Library of Congress service. The 1941 appointment is separately supported, but exact separation, detail or overlap is unresolved; neither a confirmed final civilian employer nor immediate OSS predecessor is asserted.",
                ("jhd","obit"),("index","oss"),location=("Washington","District of Columbia","United States"),field="named"),
         result("coi","Office of the Coordinator of Information, Division of Special Information","Administrative assistant to the division chief","government_assignment","high",B,
                "Appointment reported in 1941; no exact date of first OSS service","documented_prewar",
                "Shera identifies Dozer's 1941 appointment as administrative assistant to the chief of the Division of Special Information under the Coordinator of Information.",
                "The 1941 COI appointment precedes establishment of OSS. A surviving OSS memorandum documents later work in the same division but does not establish uninterrupted service, the date of transfer or the precise first OSS appointment.",
                ("jhd",),("index","oss"),start="1941",location=("Washington","District of Columbia","United States")),
         result("ohio","The Ohio State University","Master's student in history","student","high",B,
                "Thesis submitted in 1931; exact enrollment dates unknown","documented_prewar",
                "The OhioLINK scan identifies Russell Shinnick Dozer as author of a 1931 Ohio State master's thesis on the 1916 election in Ohio.",
                "The 1931 academic record precedes his 1941 COI assignment. This is not employment by the university; Dozer's later library role there is excluded.",
                ("thesis","jhd"),("index","oss"),end="1931",location=("Columbus","Ohio","United States")),
        ])
    cases[35]=("Rene Drap",199,"in_progress",1,"high_confidence","occupation_only_found",["René Drap"],
        "The distinctive name and the sous-lieutenant grade match the U.S. index and French records. The official French inventory gives an identified personnel-file cross-reference, and the departmental archive and municipal account independently describe his French role and connection with OSS through a joint assignment. The printed unaccented spelling is preserved.",
        "Box 199 and SHD GR 28 P 4 168/8: verify signed 1941 engagement and battalion designation. The later mission dates differ in the departmental and municipal accounts; resolve those before asserting a first joint assignment or a separate U.S. employment contract.",
        ("army","shd","municipal"),[
         result("fff","France libre","Volunteer enlistment; later corporal in signals","military_assignment","high",B,
                "Enlisted in 1941; later French signals service preceded joint training; unit number and exact dates unknown","documented_prewar",
                "The Hérault archives' account places René Drap's enlistment in Free France in 1941 and describes his service as a corporal in a signals battalion before his later joint assignment.",
                "Enlistment in 1941 precedes OSS formation. The source distinguishes earlier French service from subsequent training and joint duty; it does not establish a civilian employer or a direct employment transfer to OSS.",
                ("herault",),("index","shd","municipal"),start="1941"),
        ])
    cases[46]=("Madeline A Drendel",199,"in_progress",1,"high_confidence","occupation_only_found",["Madeline A. Burke"],
        "The obituary gives the uncommon initialized name exactly and explicitly identifies her as an OSS secretary in Naperville, strongly connecting it to the index. It names a Chicago bank without dating or sequencing that job. The bank is a follow-up lead, not an earlier employer finding.",
        "Box 199: verify the first signed OSS appointment and dates at Continental Bank & Trust Company; consult contemporary school or bank records under the documented Burke name.",
        ("army",),[
         result("naperville","Naperville High School","Pupil; graduation reported in 1936","student","high",C,
                "Obituary reports the 1936 class year; exact attendance dates unknown","documented_prewar",
                "The Daily Herald obituary identifies OSS secretary Madeline A. Drendel as a 1936 Naperville High School graduate.",
                "The reported graduation is earlier than OSS. The obituary does not establish that school or the undated bank job was her final prior affiliation.",
                ("drendel",),("index",),end="1936",location=("Naperville","Illinois","United States")),
        ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=124,
                    reviewer="Before OSS: page 124 originals, pinned Army comparisons, and dated institutional sources")
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row=int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            name,status,query,reason,_=HOLDS[row]
            attempt.update(query_text=f"p. 124/{row}, {name}: {query}",query_variant_type="archival_and_identity_followup",
                           rejection_reasons=reason)
            update["archival_review_priority"]="high" if status==I else "medium"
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
