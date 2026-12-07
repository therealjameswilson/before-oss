"""Review 29 Box 763 filings, distinguishing source observations from job dates."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 763, 459, "2026-12-07", "b1499-box763-"
OUT = ROOT / f"research/evidence-box763-closeout_batch-1499_{DATE}.json"
OLD = (
    "evidence-page459-dezso-szenes-to-kengo-tajima-review_batch-937_2026-10-28.json",
    "evidence-page459-john-t-takach-to-max-v-talbot-review_batch-938_2026-10-28.json",
)
AMB, PROB, DOC, DONE, VER, TEMP = ("ambiguous","probable","documented_prewar_employer_found","completed",
    "verified_employer_found","needs_temporal_review")
TACHINO = ("A September 1942 weekly Poston report lists Tadami Tachino doing translation for the adult "
           "education staff. The March 1944 resettlement bulletin independently names him as a former "
           "Poston resident. Neither source proves an OSS appointment or dates the whole term, paid status, "
           "or last role before that appointment.")
TAGGART = ("The dated December 1943 Justice Department correspondence and the independently cited "
           "Box 763 personnel file link Spencer Laird Taggart to his later OSS position. The December letter "
           "is not a resignation or a transfer order. Lukeš's study documents a 1931–34 mission and subsequent "
           "graduate study at Berkeley, neither a demonstrated civilian employer.")
TAIJI = ("The military language school registry lists Masami Taiji in the December 1944 class and "
         "Headquarters Company. The separate January 1946 Army card is after OSS dissolution and does not "
         "date initial wartime service, training, or OSS transfer.")
TAKAO = ("The November 1942 camp newspaper names Sakichi Takao as a judo instructor. The 1944 directory lists "
         "the same unusual name in the office of Amache Consumer Enterprises. These roles are distinct, "
         "and neither dates a transfer into OSS or independently confirms the unnumbered filing.")
TADAO = ("The primary order identifies a civilian OSS employee in 1945. A family narrative places earlier "
         "University Hospital butcher work and a second job at Weber's Tavern together in Ann Arbor. "
         "A visit to a recruiting office does not prove military entry or which civilian job ended last. "
         "The earlier Hotel Utah job and Topaz role are separate; their dates are not precisely stated.")
TOKU = ("The Berkeley Historical Society and Museum names Tokutaro as a co-operator of Taka Nursery. "
        "The family narrative corroborates the activity before forced removal, but neither establishes an "
        "independent OSS appointment, precise nursery tenure, or last job. The son's jobs are not assigned to him.")
TAFLAMBAS = ("The military and historical accounts corroborate identity and report waiter work before the 1942 "
             "draft and earlier grocery delivery. No named store or restaurant or exact work date is documented.")

# Name, prior identity/status, adjudicated identity/status, finding, next document.
ROWS = {
 6:("Harold J Tabb",U,ARCHIVE,U,ARCHIVE,"No corroborated early work, affiliation or independent identity marker.","Compare signed name, first appointment and prior-work statement."),
 7:("Margaret R Taber",U,ARCHIVE,U,ID,"One literal Army lead is not independently linked to this unnumbered filing.","Compare signed name and dated identity markers; do not conflate with Wilma Taber."),
 8:("Wilma I Taber",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier employer; Margaret's filing is independent.","Check signed civilian appointment, workplace and dates."),
 9:("Tadami Tachino",PROB,DOC,PROB,ID,TACHINO,"Find the original appointment and any translation payroll or post-Poston work statement."),
10:("Nick J Tacko",U,ARCHIVE,U,ID,"One literal candidate does not corroborate the shorter index name or establish a workplace.","Confirm signed full name, branch and dates."),
11:("Spiros T Taflambas",H,OCC,H,OCC,TAFLAMBAS,"Find contemporary records that name the restaurant and grocery employer."),
12:("Barbara B Taft",U,ARCHIVE,U,ARCHIVE,"No corroborated prior work or dated role for this unnumbered filing.","Check original signature and work declaration before using any biography."),
13:("Harold J Tager",U,ARCHIVE,U,ARCHIVE,"No corroborated workplace or status.","Compare signed name and dated employer; M F Tager remains separate."),
14:("M F Tager",AMB,ARCHIVE,AMB,ID,"Initials alone do not identify a person or a matched employer.","Find the signed expanded name and dated appointment."),
15:("Spencer L Taggart",H,DONE,H,DONE,TAGGART,"Seek the initial OSS transfer and any Justice Department end date; verify academic enrollment dates."),
16:("Daniel T Taglia",H,OCC,H,OCC,"The exact card dates Army entry February 10, 1942, not October 10. Stock clerks is a category, not an establishment.","Find the named workplace and evidence of the actual work interval."),
17:("Frances J Tagliavia",U,ARCHIVE,U,ID,"A literal Army lead lacks corroborating identifiers.","Locate a dated signed name and prior work; do not infer personnel category."),
18:("John J Taheny",U,ARCHIVE,U,ARCHIVE,"No corroborated exact identity or earlier role.","Confirm full name and prior employment in the file."),
19:("Masami Taiji","confirmed",DONE,"confirmed",DONE,TAIJI,"Seek original early wartime orders and the dated OSS appointment; keep 1946 evidence as later context."),
20:("Ernest Taikerdanos",U,ARCHIVE,U,ARCHIVE,"The legible original name is not corrected to a namesake.","Check alternative signed forms and earlier affiliations in the original records."),
21:("John S Tainter",H,OCC,H,OCC,"The exact Army accession is August 6, 1941, not June 8. The machine-shop category does not identify a machine shop or employer.","Obtain prior work and first wartime posting separately."),
22:("Patricia R Tait",U,ARCHIVE,U,ARCHIVE,"No corroborated pre-OSS work or status.","Check original work declaration and exact name."),
23:("Kengo Tajima",AMB,ARCHIVE,AMB,ID,"No cited biography is independently tied to the unnumbered original filing.","Compare Japanese spelling, original wartime status and signed prior work."),
24:("John T Takach",U,ARCHIVE,U,ID,"The exact protected-field comparison misses; no accepted Army or workplace link.","Compare original field type and independently dated affiliation."),
25:("Alfred J Takacs",U,ARCHIVE,U,ID,"Two literal leads do not establish an independent identity match.","Check original full name, branch and dated employer."),
26:("Kuniyasu Takahashi",U,ARCHIVE,U,ARCHIVE,"No corroborated match for this name in the reviewed work sources.","Verify original characters, transliteration and dated personnel action."),
27:("Minekichi Takahashi",U,ARCHIVE,U,ARCHIVE,"No independent work or identity bridge; adjacent Takahashi records are not evidence.","Check signed original spelling and prior-role record."),
28:("Shigeharu Takahashi",AMB,ARCHIVE,AMB,ID,"The literal name lead is not sufficient to date or identify a workplace.","Compare original name characters and two independent identifying details."),
29:("Robert S Takakuwa",U,ARCHIVE,U,ARCHIVE,"No corroborated employer or military affiliation for this filing.","Obtain signed name and dated work records."),
30:("William A Takala",U,ARCHIVE,U,ID,"The padded lead misses. Do not reuse the other William A Takala's protected-field match.","Read both original filings independently; preserve both rows."),
31:("William A Takala",H,OCC,H,OCC,"The exact nonshared Army record dates December 31, 1942 and records correspondence clerks; no employer or end-of-work date.","Find the employer and posting; the other Takala remains unlinked."),
32:("Sakichi Takao",PROB,TEMP,PROB,TEMP,TAKAO,"Verify pay status and exact office dates, and compare the original OSS appointment with both sources."),
33:("Tadao T Takayanagi",H,VER,H,DOC,TADAO,"Obtain payroll or appointment dates and test whether either Ann Arbor job persisted until OSS employment."),
34:("Tokutaro Takayanagi",PROB,DOC,PROB,DOC,TOKU,"Find the original appointment, Berkeley business record and any intervening wartime job."),
}
PIN = {
 16:("name_agrees","1942-02-10","138",ENTRY),
 19:("name_agrees","1946-01-09","352",ENTRY),
 21:("name_agrees","1941-08-06","678",ENTRY),
 31:("name_agrees","1942-12-31","116",ENTRY),
}
MISS, PAD = {24,30}, {30}
HITS={7:1,10:1,15:1,16:1,17:1,19:1,21:1,25:2,28:1,30:1,31:1,33:1}
OCCS={16:("daniel-t-taglia-row16",937),21:("john-s-tainter-row21",937),31:("william-takala-row31",938)}


def verify(db,archive):
    rows=db.execute("""
      SELECT s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),s.archive_location,
             p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
             coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? AND s.source_page=? ORDER BY 1
    """,(BOX,PAGE)).fetchall()
    if len({x[7] for x in rows})!=29 or [x[:6] for x in rows]!=[
        (r,v[0],"","","230/86/41/06",v[1]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 763 original index or prior identity map changed.")
    pos={x[6:8]:x[0] for x in rows}
    plans,info=plan(db,PAGE,PAGE,True)
    scoped={pos[k]:v for k,v in info.items() if k in pos}
    if set(scoped)!=set(PIN)|MISS or any(v["shared_identifier"] or
           (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(r in PAD) for r,v in scoped.items()):
        raise ValueError("Box 763 protected comparison plan changed.")
    selected={k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in plans.items()}
    cards=_verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    actual=Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                    c.occupation_code,c.card_layout) for c in cards)
    if actual!=Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 763 pinned Army results changed.")
    literal={}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[0]:NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows[off:off+24]}))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads}!=HITS:
        raise ValueError("Box 763 literal comparison counts changed.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=459",
             archival_identifier="RG 226, Entry A1-224, Box 763",locator="Printed p. 459, rows 6–34; visually checked."),
        dict(army,key=P+"army",locator="Box 763 exact protected-field and bounded literal comparisons."),
        dict(tech,key=P+"tech",locator="PDF images 44–46, month-day-year order and the meaning of the accession and occupation fields."),
        dict(codes,key=P+"codes",locator="Civilian occupation codes 116, 138, 678; not employer or date fields."),
    ]
    prior = {
        "poston":"poston-tachino-b937","taflambas":"taflambas-history-b937","congress":"taflambas-congress-b937",
        "taggart-doj":"taggart-memorandum-b937","taggart-file":"taggart-archive-b937","taiji-school":"misls-taiji-b937",
        "amache":"amache-directory-b938","toddy":"toddy-story-b938","order":"oss-travel-orders-b938",
        "nursery":"bhsm-taka-nursery-b938",
    }
    for k,original in prior.items():
        docs.append(dict(prior_item(old,"sources",original),key=P+k))
    docs.extend([
        source(P+"bulletin","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01311/pdfa/01311-00024.pdf#page=45",
               "Resettlement bulletin, February 1943–April 1944",None,"Minnesota Historical Society","1943–1944",
               "PDF image 45; notice listing Tadami Tachino as coming from Poston.",A),
        source(P+"lukes","https://www.wilsoncenter.org/sites/default/files/media/documents/publication/WP50IL.pdf#page=42",
               "Rudolf Slansky: His Trials and Trial","Igor Lukeš",
               "Woodrow Wilson International Center for Scholars","2006-05",
               "Cold War International History Project Working Paper 50; PDF image 42, mission dates and graduate study.",C),
        source(P+"pioneer","https://libraryweb.coloradocollege.edu/Library/specialcollections/Manuscript/Amache/Amache%200221%201-3%20Granada%20Pioneer.pdf#page=5",
               "Pioneer, November 14, 1942",None,"Colorado College Special Collections","1942-11-14",
               "PDF image 5, printed p. 6; community judo report names Sakichi Takao.",C),
    ])
    orgs=[prior_item(old,"organizations",k) for k in (
        "poston-adult-education-b937","doj-existing-b937","misls-existing-b937","army-existing-b938",
        "amache-consumer-b938","ucb-existing-b938","wra-existing-b938","university-hospital-ann-arbor-b938",
        "hotel-utah-b938","webers-tavern-b938","taka-nursery-b938")]
    orgs.extend([dict(orgs[3],key=P+"army-org"),dict(orgs[5],key=P+"ucb")])
    mission_org = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",
                            ("The Church of Jesus Christ of Latter-day Saints",)).fetchall()
    if mission_org:
        from scripts.generate_batch1276_box527_recheck import existing_org
        orgs.append(existing_org(db,P+"mission",mission_org[0][0]))
    else:
        orgs.append(dict(key=P+"mission",canonical_name="The Church of Jesus Christ of Latter-day Saints",
                         historical_name="The Church of Jesus Christ of Latter-day Saints",organization_type="religious institution",
                         sector="labor_nonprofit_and_religion",
                         normalization_notes="Mission affiliation; not treated as a demonstrated employer."))
    refs={9:("poston","bulletin"),11:("taflambas","congress"),15:("taggart-doj","taggart-file","lukes"),
          19:("taiji-school","tech"),30:("tech",),32:("amache","pioneer"),33:("toddy","order"),
          34:("nursery","toddy")}
    cases={}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles=[]
        if r in OCCS:
            day=PIN[r][1]
            early=day<"1942-06-13"
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown",
                "military_assignment","high" if early else "medium",A,
                "Army entry date; not a date of civilian departure or OSS transfer",EARLY if early else OPEN,
                f"The exact Army record dates accession to {day}.",note,("army","tech"),start=day))
        if r==15:
            roles.extend([
                result("mission","Mormon missionary","Missionary in Czechoslovakia","professional_affiliation",
                       "high",C,"November 1931–November 1934, reported in the scholarly study",EARLY,
                       "Lukeš dates Taggart's mission affiliation in Czechoslovakia from November 1931 to November 1934.",
                       "Religious affiliation; remuneration and employment contract are not established.",
                       ("lukes",),("taggart-file",),start="1931-11",end="1934-11",location=(None,None,"Czechoslovakia")),
                result("ucb","University of California at Berkeley","Graduate student in history","student",
                       "high",C,"Reported after the 1931–34 mission and before wartime government work",EARLY,
                       "Lukeš reports that Taggart pursued doctoral study in history at Berkeley under Robert Joseph Kerner.",
                       "Attendance is not evidence of a conferred doctorate or a university job.",
                       ("lukes",),("taggart-file",),location=("Berkeley","California","United States")),
            ])
        if r==32:
            roles.append(result(None,None,"Judo instructor listed (candidate)","professional_affiliation",
                "medium",C,"November 1942 report; duration and OSS timing not known",OPEN,
                "The November 14, 1942 Pioneer names Sakichi Takao as a community judo instructor.",
                "Do not infer paid employment or that this was his last work or status before OSS.",
                ("pioneer",),("amache",)))
        cases[r]=(name,BOX,before,1,identity,status,None,note,"Box 763: "+follow,
                  ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
               reviewer="Before OSS: Box 763 original records, date order and wartime employment review")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for r,(stem,batch) in OCCS.items():
        name,note=ROWS[r][0],ROWS[r][5]
        day=PIN[r][1]
        timing=f"{day} dates Army accession; it does not date the civilian role."
        aff=prior_item(old,"affiliations",f"{stem}-occupation-b{batch}")
        amend("affiliations",aff["key"],relationship_type="unknown",employer_name_status=None,
              end_date=None,date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=timing)
        amend("claims",f"occupation-{stem}-b{batch}",
              claim_text=f"The Army record for {name} reports the civilian category {aff['occupation']}; it names no employer.",
              evidence_excerpt=None,evidence_paraphrase=note,temporal_assessment=timing,match_notes=note,
              identity_match_assessment=note,sources=cite("army","codes",context=("tech",)))
        if r in {16,21}:
            amend("claims",f"identity-{stem}-b{batch}",
                  claim_text=f"The exact protected field and name support an Army accession date of {day} for {name}.",
                  evidence_excerpt=None,evidence_paraphrase=note,temporal_assessment="Month-day-year entry convention.",
                  identity_match_assessment=note,match_notes=note,sources=cite("index","army","tech"))
    amend("affiliations","tadami-tachino-poston-b937",relationship_type="government_assignment",employer_name_status=None,
          start_date=None,end_date=None,date_precision="Activity reported August 31–September 5, 1942; precise tenure and pay unknown.",
          research_notes=TACHINO)
    amend("claims","prewar-tadami-tachino-poston-b937",evidence_excerpt=None,evidence_paraphrase=TACHINO,
          identity_match_assessment=TACHINO,match_notes=TACHINO,
          temporal_assessment="The report dates the observation, not recruitment, separation or the OSS start.",
          sources=cite("poston",context=("bulletin",)))
    amend("claims","identity-tadami-tachino-b937",evidence_excerpt=None,evidence_paraphrase=TACHINO,
          identity_match_assessment=TACHINO,match_notes=TACHINO,
          temporal_assessment="Poston in 1942, resettlement account in 1944; exact first OSS date unestablished.",
          sources=cite("index","poston","bulletin"))
    for short,claim_key in (("waiter","last-civilian-spiros-taflambas-b937"),
                            ("delivery","prewar-spiros-taflambas-delivery-b937")):
        amend("affiliations",f"spiros-taflambas-{short}-b937",end_date=None,
              date_precision="Reported chronology before the 1942 draft; tenure and employer unknown.",research_notes=TAFLAMBAS)
        amend("claims",claim_key,evidence_excerpt=None,
              identity_match_assessment=TAFLAMBAS,match_notes=TAFLAMBAS,
              sources=cite("taflambas",context=("congress",)))
    amend("affiliations","spencer-taggart-doj-b937",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Justice Department letter dated December 16, 1943; date of departure or transfer not established.",
          research_notes=TAGGART)
    amend("claims","immediate-spencer-taggart-doj-b937",evidence_excerpt=None,evidence_paraphrase=TAGGART,
          identity_match_assessment=TAGGART,match_notes=TAGGART,
          temporal_assessment="Dated Justice Department service followed by documented OSS service; immediate transition probable, not explicitly dated.",
          sources=cite("taggart-doj","taggart-file",context=("lukes",)))
    amend("affiliations","masami-taiji-misls-b937",end_date=None,role_title="Student soldier; Headquarters Company listed",
          date_precision="December 1944 class designation; exact graduation, activation and OSS start unknown.",
          research_notes=TAIJI)
    amend("claims","prewar-masami-taiji-misls-b937",evidence_excerpt=None,evidence_paraphrase=TAIJI,
          identity_match_assessment=TAIJI,match_notes=TAIJI,temporal_assessment=TAIJI,
          sources=cite("taiji-school",context=("army",)))
    amend("affiliations","sakichi-takao-amache-b938",start_date=None,end_date=None,
          date_precision="Office listing in 1944; tenure not established.",research_notes=TAKAO)
    amend("claims","prewar-sakichi-takao-amache-b938",evidence_excerpt=None,evidence_paraphrase=TAKAO,
          identity_match_assessment=TAKAO,match_notes=TAKAO,temporal_assessment="Directory observation, not precise job or OSS dates.",
          sources=cite("amache",context=("pioneer",)))
    for key,claim in (("ucb","prewar-tadao-ucb"),("topaz","prewar-tadao-topaz"),("hotel-utah","prewar-tadao-hotel-utah"),
                      ("university-hospital","immediate-tadao-university-hospital"),("webers","prewar-tadao-webers")):
        dates={} if key=="ucb" else {"start_date":None,"end_date":None}
        timing={
            "ucb":"Family account reports leaving Berkeley in 1942; attendance is not work.",
            "topaz":"Family account places the ambulance role after arrival at Topaz; start, end and pay status unknown.",
            "hotel-utah":"Reported after Topaz and before Ann Arbor; precise dates not stated.",
            "university-hospital":"Reported concurrent with Weber's Tavern; exact dates and which job was last are unknown.",
            "webers":"Reported as a second Ann Arbor job before OSS; no job title, start or end date stated.",
        }[key]
        amend("affiliations",f"tadao-takayanagi-{key}-b938",immediate_pre_oss=False,last_civilian_pre_service=False,
              pre_oss_temporal_basis=EARLY if key!="topaz" else OPEN,date_precision=timing,research_notes=timing,**dates)
        fix={"claim_type":"other_pre_oss_affiliation",
             "claim_text":"The family account reports that Tadao Takayanagi was a butcher at University Hospital in Ann Arbor and had a second job at Weber's Tavern."} if key=="university-hospital" else {}
        amend("claims",claim+"-b938",evidence_excerpt=None,match_notes=TADAO,identity_match_assessment=TADAO,
              temporal_assessment=timing,sources=cite("toddy",context=("order",)),**fix)
    amend("affiliations","tokutaro-takayanagi-taka-nursery-b938",end_date=None,last_civilian_pre_service=False,
          date_precision="Documented family business before forced removal in 1942; no firm closure or last work date.",
          research_notes=TOKU)
    amend("claims","prewar-tokutaro-taka-nursery-b938",claim_type="other_pre_oss_affiliation",
          evidence_excerpt=None,evidence_paraphrase=TOKU,identity_match_assessment=TOKU,match_notes=TOKU,
          temporal_assessment="Earlier business ownership; final civilian work and first OSS date not established.",
          sources=cite("nursery","toddy"))

    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {9,15,19,30,32,33,34} else priority
        a.update(query_text=f'"{name}": Box 763 p. 459/{r}; official index, Army comparisons and cited work records.',
                 query_variant_type="box763_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status==ID))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
