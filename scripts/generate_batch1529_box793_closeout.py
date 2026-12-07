"""Audit Box 793: matched wartime testimony, earlier institutional work and unresolved namesakes."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 793, 477, "230/86/42/04", "2026-12-07", "b1529-box793-"
OUT = ROOT / f"research/evidence-box793-closeout_batch-1529_{DATE}.json"
OLD = ("evidence-page477-robert-tyson-to-doris-ulmer-review_batch-973_2026-10-30.json",
       "evidence-page477-joe-ulmer-to-morris-unterberger-review_batch-974_2026-10-30.json")
V, PREWAR = "verified_employer_found", "documented_prewar_employer_found"
UBERTI = (
    "The wartime Board interview agrees with the significant digits of the protected field and the exact name. It places "
    "civilian medical practice before Army entry in March 1941, an Army medical commission, and OSS assignment on "
    "10 September 1943. No named civilian practice or intervening employer is given."
)
UDVARI = (
    "The Board interview and zero-padded Army comparison agree on the protected field and unusual initialized name. "
    "The interview dates regular Army entry to August 1939 and OSS assignment to August 1943. The first Army date "
    "does not date a civilian job; the report does not identify a particular immediately preceding Army unit."
)
ULICH = (
    "Harvard's catalog and contemporary Crimson record identify Ulich's Harvard teaching and earlier Dresden professorship. "
    "A contemporary diary published by TU Dresden names his Saxon ministry role. The archive's earlier chronology and the "
    "1935 report's continued use of his Dresden title do not establish exact departure dates. Harvard's 1943 defense records "
    "do not identify an exact OSS appointment or establish that he left Harvard for it."
)
PAUL = (
    "The New School's papers distinguish the younger Paul from his artist father and document American Field Service volunteering "
    "and wartime OSS work. A commemorative biography reports earlier illustration and stockbroking. Its account of recruitment "
    "does not securely date the relation among stockbroking, the volunteer role and a first OSS appointment; no brokerage is named."
)
ALFRED = (
    "Princeton's class memorial names Naval Intelligence followed by OSS and identifies the same uncommon named graduate. "
    "The encyclopedia identifies Benton & Bowles public-relations work and earlier Jacksonville Journal reporting. Neither "
    "source supplies exact payroll dates or the effective day of an OSS transfer."
)

ROWS = {
    4:row("Bruno Uberti",UBERTI,"Locate the signed civilian practice and confirm the original commission documents.",prior=H,old=OCC,identity=F,status=DONE),
    5:coded("John N Uccellini","The concordant November 1942 intake records a machinist category, without a named shop or work dates.","Find the signed prior-work and wartime assignment records."),
    6:row("Edward J Uchno","The exact Army match does not provide a usable pre-OSS civilian occupation or workplace. Later same-name results do not establish earlier work.","Find an original occupational statement and first service assignment.",prior=H),
    7:row("Louis D Udvari",UDVARI,"Locate a signed pre-service workplace or first Army unit distinct from the later OSS group.",identity=F,status=DONE),
    8:row("Charles Uehara","Same-name civil and wartime references did not independently identify this unnumbered filing or an earlier role.","Check the signed full name, wartime organization and civilian appointment."),
    9:row("Philip P Ugiss","The padded comparison missed. One Army literal with this spelling is not a protected identity match or a dated prior job.","Verify the field type and original military/civilian work statement.",status=ID),
    10:row("Joseph E Uher","The single literal Army result lacks a clear bridge to this unnumbered OSS filing or to a named earlier employer.","Require corroborating dates and signed service details.",status=ID),
    11:row("Katherine L Uhler","The initialized, unnumbered name is insufficient for assigning a dated civilian role; the old newspaper society namesake does not resolve it.","Find signed identity and an original record of recruitment or employer."),
    12:row("Lottie Uhlfelder","An Army literal under this name does not link to the unnumbered filing. Similar spellings in émigré and city records remain leads.","Find a signed name match and a dated prior occupation.",status=ID),
    13:coded("John D Ukrop","The concordant November 1942 reserve record reports student status; it does not identify a school or attendance dates.","Find signed enrollment and activation or posting records."),
    14:row("Robert Ulich",ULICH,"Check an individual OSS appointment and any civilian or military duties overlapping the Harvard appointment.",prior=H,old=V),
    15:row("John Ulivelli","The exact Army comparison missed; similarly spelled restaurant and local-directory records do not establish an earlier job for this filing.","Check the field type, signature and workplace independently.",status=ID),
    16:coded("Edward L Ullman","The scholarly OSS history and oral account support Chicago doctoral study around 1942. Neither dates departure from Chicago or proves an intervening employer; later Harvard employment is not projected backward.","Confirm the dated Chicago status and first government appointment."),
    17:row("Maurice S Ullman","A single literal Army result and related Ullman surnames do not independently establish earlier work for this filing.","Find signed identity and prior workplace, distinct from the other Ullmans.",status=ID),
    18:coded("Paul Ullman",PAUL,"Find dated records of civilian work, volunteer assignment and first OSS appointment; do not borrow his father's artistic career."),
    19:row("Robert Ullman","The OSS recollection and secondary trade lead do not independently date earlier employment or secure the candidate's identity. The named-employer lead is withheld.","Find a signed wartime identity, dates and a contemporaneous employment source.",prior=Q,status=ID),
    20:row("Elinor Ulman","No independently matched earlier work comes from the unnumbered filing or plausible spelling variants.","Verify the signed first name and surname without doubling the printed l."),
    21:row("Louis M Ulmann","The initialized name is not enough to link an earlier role. Similar Ullman names and variant endings are search leads only.","Find two identity corroborators and a dated earlier appointment."),
    22:row("Alfred C Ulmer",ALFRED,"Find signed Naval Intelligence and OSS orders and a dated advertising staff record.",prior=H,old=PREWAR),
    23:row("Doris B Ulmer","Same-name directory and later career results do not independently identify the unnumbered entry or earlier employment.","Find the signed original name and earlier job."),
    24:row("Joe W Ulmer","The padded comparison missed. Do not expand Joe to Joseph or attach the Alfred Ulmer record without a separate bridge.","Verify signed full name, field type and job chronology.",status=ID),
    25:coded("Kent D Ulrich","The matched August 1942 reserve observation identifies a mechanics or repairmen category, not a named employer or date of work.","Find signed civilian work and activation records."),
    26:row("Nels Ulvesaker","The one Army literal is not an independent match to the unnumbered filing or to a named employer.","Check the signed name and earlier work independently.",status=ID),
    27:row("Robert A Ulving","A single literal Army lead and same-surname civic records do not securely join the filing to earlier work.","Recover signed identity and employment evidence.",status=ID),
}
PINS={(PAGE,r):(a,d,c,layout) for r,a,d,c,layout in (
    (5,"name_agrees","1942-11-25","475",ENTRY),(6,"name_agrees","1943-04-16","999",ENTRY),
    (7,"name_agrees","1939-08-09","556",ENTRY),(13,"name_agrees","1942-11-02","992",RES),
    (25,"name_agrees","1942-08-19","583",RES),
)}
LITERALS={(PAGE,r):1 for r in (4,5,6,7,9,10,12,13,17,25,26,27)}
PAD={(PAGE,9),(PAGE,24)}
MISS={(PAGE,15)}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=477",archival_identifier="RG 226, Entry A1-224, Box 793",
             locator="Printed p. 477 rows 4–27; all Ullman, Ulman, Ulmann and Ulmer rows separate."),
        dict(army,key=P+"army",locator="Scoped exact, padded and literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army and reserve observation date semantics."),
        dict(codes,key=P+"codes",locator="Army civilian-status categories, not employer or job dates."),
    ]
    for k,key in {
        "nps":"nps-bruno-uberti-b973","clemente":"clemente-bruno-uberti-b973",
        "hollis":"harvard-robert-ulich-papers-b973","defense":"harvard-defense-robert-ulich-b973",
        "barnes":"barnes-edward-ullman-b973","berkeley":"berkeley-edward-ullman-b973",
        "newschool":"newschool-paul-ullman-b973","memorial":"us-war-memorials-paul-ullman-b973",
        "cia-interview":"cia-pforzheimer-robert-ullman-b973","trade":"taylor-robert-ullman-b973",
        "princeton":"princeton-alfred-ulmer-b973","encyclopedia":"cia-encyclopedia-alfred-ulmer-b973",
    }.items():
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,publisher,date,loc,q in (
        ("uberti","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=9",
         "OSS Board interview: Bruno Uberti","Office of Strategic Services","Hoover Institution Library & Archives","1944",
         "PDF image 9, item XXV; earlier physician occupation, March 1941 Army entry and 10 September 1943 OSS assignment.",A),
        ("udvari","https://hvr-tms2em.stanford.edu/internal/media/dispatcher/331532/full#page=12",
         "OSS Board interview: Louis D. Udvari","Office of Strategic Services","Hoover Institution Library & Archives",None,
         "PDF image 12; August 1939 Army entry and August 1943 OSS assignment; protected match checked.",A),
        ("crimson","https://www.thecrimson.com/article/1935/9/23/18-eminent-scholars-will-come-to/",
         "18 Eminent Scholars Will Come to Harvard",None,"The Harvard Crimson","1935-09-23",
         "Ulich Remains subsection; states two years of Harvard visiting lectures and identifies his Dresden professorial title.",C),
        ("tu","https://tu-dresden.de/gsw/ew/ressourcen/dateien/diefakultaet/geschichte/informationstafeln/210430_Hiess_WebRelaunch_FakultaetEW_Fakultaet_Geschichte_Klemperer.pdf?lang=en#page=1",
         "Victor Klemperer in Dresden: documentary panel","Technische Universität Dresden","TU Dresden",None,
         "PDF image 1; diary entry of 22 November 1920 identifies Ulich's education ministry function.",B),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    ids={"armymed":"684d8dc3-57fe-51f0-88a2-084514015c8f","army-org":"28a26f92-78af-5a1a-9c09-a843eb5975b4",
         "harvard":"6835d848-b0b6-517e-b63b-6b7c24f3e659","chicago":"f2c878b0-ee44-573d-ab30-7e4282bc85e5",
         "afs":"393fb75c-520a-5a51-91d6-0df0f0983f58","pathe":"71a48b44-d302-5532-a1c6-3324452e26a0",
         "navy":"f45dd890-7883-5272-9f32-4eb34218760f","benton":"fd1f6ea8-99fa-58a9-b81f-b9f9f2f47a08",
         "journal":"018ca21e-d906-5f9f-afed-99b5bacd9af4"}
    orgs=[existing_org(db,P+k,v) for k,v in ids.items()]+[
        dict(key=P+"dresden",canonical_name="Technische Hochschule Dresden",historical_name="Technische Hochschule Dresden",
             organization_type="technical higher education institution",sector="academia_and_research",city="Dresden",
             state_or_region="Saxony",country="Germany",normalization_notes="Historic institutional name; do not substitute the modern TU name in the employment claim."),
        dict(key=P+"saxony",canonical_name="Saxon Ministry of Education",historical_name="Saxon Ministry of Education",
             organization_type="state ministry",sector="state_or_local_government",state_or_region="Saxony",country="Germany",
             normalization_notes="Historic government employer in the Harvard archival description; exact German administrative title not inferred."),
    ]
    refs={4:("uberti","clemente","nps"),7:("udvari",),14:("hollis","defense","crimson","tu"),
          16:("barnes","berkeley"),18:("newschool","memorial"),19:("cia-interview","trade"),22:("princeton","encyclopedia")}
    additions={
        4:[result(None,None,"Practicing physician","employment","high",A,"Before Army entry in March 1941; dates and practice name not stated.",EARLY,
            "The wartime Board interview records that Uberti had been a practicing physician before Army entry.",
            "The interview does not name a hospital, medical practice, or payroll arrangement.",("uberti",),("clemente",),field="unnamed")],
        7:[result("army-org","Regular Army","Regular Army soldier","military_assignment","high",A,
            "Army entry in August 1939; Board interview reports assignment to OSS in August 1943.", "explicit_immediate",
            "The Board records earlier regular Army service and the August 1943 OSS assignment.",
            "The interview does not name the immediately preceding Army unit or a civilian employer.",("udvari",),("army",),start="1939-08",immediate=True)],
        14:[
            result("dresden","Technische Hochschule, Dresden","Professor of philosophy","employment","high",B,
                   "Earlier Dresden appointment; exact departure date is not assigned from the later use of an academic title.",EARLY,
                   "The Harvard finding aid and contemporary Crimson identify Ulich's Dresden professorship.",
                   "The Crimson describes the professorial title in 1935; it does not prove ongoing payroll after Ulich left Germany.",
                   ("hollis","crimson"),location=("Dresden","Saxony","Germany"),field="named"),
            result("saxony","Ministry of Education of Saxony","Education ministry official","government_assignment","high",B,
                   "A diary entry documents the adult-education ministry role in 1920; later appointment boundaries unknown.",EARLY,
                   "Klemperer's diary, reproduced by TU Dresden, identifies Ulich as head of a ministry adult-education office.",
                   "The institutional finding aid corroborates the earlier Saxon ministry service. It does not date an OSS transition.",
                   ("tu","hollis"),location=(None,"Saxony","Germany")),
        ],
    }
    scoped=set(PINS)|set(LITERALS)|PAD|MISS
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],f"Box 793: {v[6]}",
              (("army","tech","codes") if (PAGE,r) in scoped else ())+refs.get(r,()),additions.get(r,[]))
           for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 793 military testimony, academic roles and employer uncertainty")

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for r,b in ((5,973),(13,973),(25,974)):
        slug=ROWS[r][0].lower().replace(" ","-")
        timing="Army or reserve intake records a category, not the dates of a job or enrollment."
        amend("affiliations",f"{slug}-occupation-b{b}",relationship_type="unknown",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=ROWS[r][5])
        cite(f"occupation-{slug}-b{b}",ROWS[r][5],timing,("army","codes"),("tech",),claim_type="occupation")

    amend("affiliations","bruno-uberti-army-medical-corps-b973",organization_key=P+"armymed",
          start_date="1941-03",end_date=None,date_precision="Army entry and commission in March 1941; OSS assignment on 10 September 1943. Medical Corps release date not stated.",
          identity_confidence=F,research_notes=UBERTI)
    cite("identity-bruno-uberti-b973",UBERTI,"The physician career predates Army entry; the OSS date is explicitly stated.",("index","uberti"),("nps","clemente"),
         claim_confidence="confirmed",publication_status="published",source_quality=A)
    cite("immediate-bruno-uberti-army-medical-corps-b973","Uberti’s Army commission preceded his documented OSS assignment on 10 September 1943.",
         "The assignment date is not an asserted Army separation date.",("uberti","clemente"),("nps",))
    amend("affiliations","robert-ulich-harvard-gse-b973",organization_key=P+"harvard",role_title="Education lecturer and professor",
          start_date=None,end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Teaching is documented in 1935 and the college press reports earlier visiting lectures. Date of first OSS appointment or Harvard leave not established.",
          research_notes=ULICH)
    for k in ("immediate-robert-ulich-harvard-b973","last-civilian-robert-ulich-harvard-b973"):
        cite(k,"Harvard is Ulich’s last documented civilian employer before the wartime work recorded in its defense archives.",
             "The records do not establish an exact assignment date, termination or institutional transfer.",
             ("hollis","crimson"),("defense","tu"))
    cite("identity-robert-ulich-b973",ULICH,"Teaching and defense-related records are distinct; no exact handoff is asserted.",
         ("index","hollis","defense"),("crimson","tu"))
    amend("affiliations","edward-l-ullman-university-chicago-student-b973",organization_key=P+"chicago",end_date=None,
          date_precision="Doctoral study recorded around 1942; no exact end or employment dates.",research_notes=ROWS[16][5])
    cite("immediate-edward-l-ullman-chicago-b973","An oral account records Ullman working on his Chicago doctorate around 1942.",
         "Wartime service is independently documented, but not the exact sequence between enrollment and assignment.",("berkeley",),("barnes",))
    amend("affiliations","paul-ullman-stockbroker-b973",end_date=None,pre_oss_temporal_basis="probable_immediate",research_notes=PAUL,
          date_precision="Recalled as stockbroker at recruitment, with no dated appointment or named brokerage.")
    amend("affiliations","paul-ullman-american-field-service-b973",organization_key=P+"afs",end_date=None,
          date_precision="Volunteer service named in the finding aid; order relative to recruitment not established.",research_notes=PAUL)
    amend("affiliations","paul-ullman-painter-illustrator-b973",end_date=None,date_precision="Earlier civilian occupation, with no named studio, patron or work dates.")
    cite("immediate-paul-ullman-stockbroker-b973",PAUL,"The recollection is not a dated appointment, resignation or proof of a named employer.",("memorial",),("newschool",))
    amend("affiliations","robert-ullman-pathe-b973",organization_key=P+"pathe",claim_confidence="low",
          publication_status="withheld_low_confidence",research_notes=ROWS[19][5])
    cite("other-robert-ullman-pathe-b973","A secondary account proposes Pathé News for a candidate named Robert Ullman.",
         "The recollection does not securely establish a prior employer or its dates.",("trade",),("cia-interview",),
         claim_confidence="low",publication_status="withheld_low_confidence")
    amend("affiliations","alfred-c-ulmer-naval-intelligence-b973",organization_key=P+"navy",end_date=None,
          pre_oss_temporal_basis="probable_immediate",date_precision="Naval Intelligence overseas preceded reported OSS service in Vienna. The exact transfer is not dated.",
          research_notes=ALFRED)
    amend("affiliations","alfred-c-ulmer-benton-bowles-b973",organization_key=P+"benton",end_date=None,
          date_precision="The encyclopedia places agency work after Princeton and before wartime service; exact employment dates are unstated.",research_notes=ALFRED)
    amend("affiliations","alfred-c-ulmer-jacksonville-journal-b973",organization_key=P+"journal",
          date_precision="Earlier reporting described in the encyclopedia; no precise payroll dates asserted.",start_date=None,end_date=None)
    cite("immediate-alfred-ulmer-naval-intelligence-b973",ALFRED,
         "The memorial documents a sequence, not an exact effective transfer date.",("princeton",),("encyclopedia",))

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        oldprio,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {4,7,9,14,16,18,19,22,24} else oldprio
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box793_documentary_review",
                 query_text=f'"{name}": Box 793 p. {PAGE}/{r}; earlier role, dated chronology, variants and scoped record comparison.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or r in {6,8,14,16,18,22}))
        if r==7:
            batch["claims"].append(dict(key=P+"identity-udvari",person_id=u["person_id"],claim_type="identity",
                claim_text=UDVARI,evidence_paraphrase=UDVARI,identity_match_assessment=UDVARI,match_notes=UDVARI,
                temporal_assessment="August 1939 Army entry and August 1943 OSS assignment are distinct observations.",
                source_quality=A,claim_confidence="confirmed",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","army","udvari")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={(PAGE,r):PrintedRow(v[0],v[1]) for r,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_matches=frozenset({(PAGE,7)}),
                  padded_misses=frozenset(PAD),exact_misses=frozenset(MISS))
    return batch


if __name__=="__main__":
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
