"""Review page 132's exact Army records and separate verified from unresolved pathways."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1233-p132-open-"
DATE = "2026-12-01"
PAGE = 132
OUT = ROOT / "research/evidence-page132-opening_batch-1233_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1233_page132_opening.csv"
REVIEWER = "Before OSS: Cavalry transition, language school and research leads, and page 132 Army comparisons"
I, W = "needs_identity_review", "in_progress"
CASES = {
 2: Case("Woodrow H Edling",212,"220643","118",occupation="General industry clerk",image=171,
         extra="The card names no industry office, company or duties."),
 5: Case("Eugene W Edmondson",212,"160443","170",occupation="Sales clerk",image=171,
         extra="The card does not name a store or merchandise. A separately found later religious title does not supply a 1943 employer."),
 8: Case("Eugene D Edmunds",213,"070542","226",alignment="name_conflict",
         extra="The same conflict applies to the separately printed Box 212 row linked to this profile; neither original is deleted."),
 10: Case("Robert B Edris",213,"171242","097",
          extra="Boxes 212 and 213 have separate original rows for this same linked identity. The residual category is not a specific position. A later same-name grave listing differs from the Army card's age marker and does not independently identify his employment."),
 15: Case("Glenn D Edwards",212,"141244","266"),
 16: Case("Graf M Edwards",212,"300943","148",occupation="Agent or appraiser, not elsewhere classified",image=171,
          extra="This generic civilian classification does not imply intelligence work, or name a business or actual duties."),
 23: Case("William Edwards Jr.",213,"030740","602"),
 27: Case("George N Efstathiou",213,"170342","480",occupation="Tinsmith, coppersmith or sheet-metal worker",image=174,
          extra="The Greek-American OSS memorial independently names the person, not the employing shop, specific craft or immediate Army unit."),
 29: Case("John J Egan",213,"211142","157",layout=RESERVE),
 31: Case("Raymond E Eggers",213,"240343","992",occupation="Student",image=304,
          extra="The March 1943 code names no school, enrollment dates or first OSS assignment."),
 35: Case("John Egner",213,"130542","475",occupation="Machinist",image=173,
          extra="The May 1942 record identifies a trade, not a factory, or a former job that demonstrably ended before OSS."),
 40: Case("Karl Ehrenberger",214,"070242","170",alignment="name_conflict",
          extra="The conflicting record is not evidence for the indexed person's grade, name variant or occupation."),
 45: Case("Murray Ehrlich",214,"220743","061",occupation="Radio operator",image=171,
          extra="The Army code identifies a recorded civilian category, not a radio station, shop, or amateur club as an employer."),
}
CENSUS = {2:(1,1,0),5:(4,1,0),8:(2,1,0),9:(2,1,0),10:(2,2,0),11:(2,2,0),15:(24,1,3),16:(1,1,0),
          23:(599,0,0),24:(0,0,0),27:(1,1,0),29:(149,40,3),31:(9,3,0),35:(3,0,0),37:(0,0,0),40:(0,0,0),
          43:(0,0,0),45:(1,0,0)}
HOLDS = {
 15: ("One nonshared field hit agrees, but the 24 literal names include several without middle information. The one initialized agreement does not add a second independent identifier, and the August 1944 newspaper image is unread.",
      "Check the signed field, full D., branch, first posting and locality; obtain the 1944 newspaper image before using the civic-employment category.",1),
 23: ("The exact field and base name agree. There are 599 literal Army names, and the hit does not independently establish Jr., age, dated locality or first duty for this filing.",
      "Check a signed suffix and independently dated locality or unit before attaching a bakery-work category to this William Edwards.",0),
 29: ("A reserve record agrees on the protected field. Forty of 149 literal names agree on J. and three lack the middle marker. None of five saved newspaper images could be opened.",
      "Verify signed full J., date and first posting before adopting the reserve record or its civilian insurance-sales category.",5),
}
TWINS = {8:9, 10:11}
EAST_MIA = "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=1"
GUARD = "https://museum.dmna.ny.gov/application/files/3115/8022/4756/AG_Report_1927.pdf#page=60"

def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=PAGE,limit=46)
    expected = CASES.keys() | {24,37,43}
    if pending["people_matching"]!=44 or not expected <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 132 profile population.")
    for row,count in CENSUS.items():
        d=census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count:
            raise ValueError(f"Recheck the literal Army census at {PAGE}/{row}.")
    rows = {v["row"]:v for v in comparison["rows"] if v["page"]==PAGE}
    for canonical,also in TWINS.items():
        x,y=rows[canonical],rows[also]
        links=db.execute("""SELECT person_id,source_record_id,box_number FROM source_records
            JOIN person_source_links USING(source_record_id) WHERE source_page=? AND source_row_number IN (?,?)
            ORDER BY source_row_number""",(PAGE,canonical,also)).fetchall()
        if (x["person_id"]!=y["person_id"] or x["source_record_id"]==y["source_record_id"] or x["matches"]!=y["matches"]
                or links!=[(x["person_id"],x["source_record_id"],213),(y["person_id"],y["source_record_id"],212)]):
            raise ValueError("Recheck the separately preserved originals and their existing links.")
    effective=dict(comparison, rows=[v for v in comparison["rows"] if not (v["page"]==PAGE and v["row"] in TWINS.values())])
    bundle,decisions=build_exact_page(db,comparison=effective,census=census,page=PAGE,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    if rows[45]["matches"][0]["private_card_context"]["birth_year_code"]!="24":
        raise ValueError("Recheck the Ehrlich age marker against the independent account.")
    def candidate(item):
        oid,=db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"],item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        return oid
    for canonical,also in TWINS.items():
        selected=candidate(rows[canonical])
        _,state,message=next(d for d in decisions if d[0]==selected)
        decisions.append((candidate(rows[also]),state,message))
        (a,)= (a for a in bundle["research_attempts"] if a["person_id"]==rows[canonical]["person_id"])
        a["query_text"] += f" Separately inspect paired original {PAGE}/{also}, Box 212; preserve both original files."
    for row,(reason,follow,npress) in HOLDS.items():
        item=rows[row]
        pid,target=item["person_id"],candidate(item)
        action=f"Box {CASES[row].box}: {follow}"
        (u,)=(x for x in bundle["person_updates"] if x["person_id"]==pid)
        (a,)=(x for x in bundle["research_attempts"] if x["person_id"]==pid)
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,
                 next_action=action,archival_review_priority="high")
        a.update(research_notes=reason,rejection_reasons="No civilian work is transferred from the held comparison.",next_action=action)
        if npress:
            a["last_error_redacted"]=f"{npress} saved public newspaper page request(s) inaccessible; not counted as reviewed."
        decisions=[(k,"plausible",reason) if k==target else (k,d,n) for k,d,n in decisions]

    docs=[]
    for k,url,title,author,repo,when,loc,quality,arch in (
      ("ef-memorial",EAST_MIA,"Greek-American Operational Group memorial",None,"U.S. War Memorials Overseas",None,
       "Names George N. Efstathiou among OSS group personnel; contextual identity corroboration, not prewar employment",C,None),
      ("edris-grave","https://www.pagenweb.org/~berks/oldberkssite/cemetery/AltalahaCemeteryNewer.html",
       "Altalaha Cemetery transcription",None,"Berks County USGenWeb",None,
       "Robert B. Edris, WWII veteran, but listed birth year differs from the matched card; no earlier occupation",C,None),
      ("mal-obit","https://www.rill.com/obituaries/Murray-Ehrlich-255351",
       "Murray Ehrlich obituary",None,"Rill Chapel Life Tribute Center","2012",
       "Wartime paragraph, Army and volunteering for OSS; named industry employment is explicitly after wartime",C,None),
      ("ehr-army","https://arsof-history.org/articles/pdf/v14n2_oss_to_sf.pdf#page=7",
       "OSS Veterans of Early Special Forces","Troy J. Sacquety","U.S. Army Special Operations History, Veritas","2018",
       "Printed p. 28, profile of Winston W. Ehrgott, Guard, Byrd expedition, March 1942 active-duty Cavalry and subsequent SO Branch",A,None),
      ("ehr-guard",GUARD,"Annual Report of the Adjutant-General, New York, 1927","New York Adjutant-General",
       "New York State Military Museum","1927","PDF image 60, officer table lists Winston W. Ehrgott and the 71st Infantry",A,None),
      ("ehr-press","https://oregonnews.uoregon.edu/lccn/sn90066132/1927-04-20/ed-1/seq-1/",
       "Capital Journal, April 20, 1927",None,"University of Oregon Historic Oregon Newspapers","1927-04-20",
       "Printed p. 1, flight plan identified the expedition commander and distinguished him from its pilots",C,None),
      ("ehr-local","https://stcroixhistorical.com/the-mystery-of-the-white-bird/",
       "The Mystery of the White Bird",None,"St. Croix Historical Society",None,
       "Refers to Ehrgott as an air-mail pilot, in tension with contemporary coverage. No company or hiring record.",C,None),
      ("bob-java","https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=20",
       "Military Intelligence Service Registry Merged",None,"Japanese American Veterans Association",None,
       "PDF image 20; Bob H. Eejima, civilian faculty, category H. Image 1 defines H as Navy instructors at Boulder.",B,None),
      ("bob-citizen","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.134_%2309_May_17_2002.pdf#page=5",
       "Pacific Citizen, May 17–June 6, 2002",None,"Pacific Citizen","2002-05-17",
       "PDF image 5, roster of Navy Japanese/Oriental Language School instructors includes Bob H. Eejima",C,None),
      ("bob-wra","https://digicoll.lib.berkeley.edu/record/176576/files/cubanc_35_1_01277509ta_part_1.pdf#page=99",
       "Individual Resettler — Chicago","War Relocation Authority","The Bancroft Library, University of California, Berkeley","1944-01-10",
       "PDF image 99 records Bob Hiroo Eejima; alternate identity and dated context only, no personal information reproduced",A,None),
      ("bob-cu","https://libguides.colorado.edu/japaneseAmericanArchive/collections",
       "Japanese American History in Colorado: Collections",None,"University of Colorado Boulder Libraries",None,
       "Japanese Language School Collection establishes institution, site and 1942–1946 bounds, not individual dates of service",B,None),
      ("pavel-bae","https://upload.wikimedia.org/wikipedia/commons/4/46/The_B.A.E._news_%28IA_baenews4014unit%29.pdf#page=39",
       "The B.A.E. News, Vol. 40, No. 4","U.S. Department of Agriculture, Bureau of Agricultural Economics","United States Department of Agriculture (digitized copy)","1939-02-15",
       "Research visitors item identifies Pavel Egoroff with the Sofia institute and a Rockefeller fellowship, not federal employment",A,None),
      ("pavel-nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=39",
       "Emergency Committee in Aid of Displaced Foreign Scholars records: finding aid",None,"New York Public Library",None,
       "PDF image 39, box 53, folder 32, Pavel Petroff Egoroff, circa 1942; no confirmed link to printed Egohoff",B,"NYPL mss922, box 53, folder 32"),
    ):
        d=source(P+k,url,title,author,repo,when,loc,quality)
        if arch:
            d["archival_identifier"]=arch
        docs.append(d)
    orgs=[dict(supplied_organization(db,k,id,n),key=P+k) for k,id,n in (
        ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("nyguard","3cc32a4b-bb5c-5047-a2d9-fa3b46632938","New York National Guard"),
    )]
    for k,n,typ,sector,city,region,country,note in (
        ("cavalry","United States Army Cavalry","military branch","military",None,None,"United States",
         "The Army history names the branch only; do not assign a specific wartime regiment."),
        ("navy-jls","U.S. Navy Japanese and Oriental Language School","military training school","military","Boulder","Colorado","United States",
         "Navy language school at the Boulder campus, distinct from the Army Military Intelligence Service Language School."),
        ("sofia","Statistical Institute for Economic Research (University of Sofia)","university research institute","academia_and_research",
         "Sofia",None,"Bulgaria","The 1939 source identifies the institution for a surname-variant candidate, not a documented salary or direct OSS relation."),
        ("byrd","Byrd Arctic Expedition (1926)","research expedition","academia_and_research",None,None,None,
         "Expedition participation is documented separately from any contract, employer, aviation license, or expedition in 1927."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,city=city,
            state_or_region=region,country=country,normalization_notes=note))

    documentary={
      24: ("Bob H EeJima",213,W,1,"high_confidence","needs_temporal_review",["Bob H. Eejima","Bob Hiroo Eejima"],
            "The full distinctive name and initial agree across the Naval faculty roster and the War Relocation Authority's longer form. The consolidated registry key H identifies Navy instructors at Boulder, not Army language school personnel. No reviewed first OSS date establishes that the Navy role preceded it.",
            "Box 213: request first OSS appointment and confirm dates and paying office with the Boulder Navy faculty records.",
            ("army","bob-wra","bob-cu"),[
        result("navy-jls","U.S. Navy Japanese/Oriental Language School","Civilian language instructor","government_assignment","medium",B,
            "School interval 1942–1946; individual appointment and OSS chronology not verified","temporal_relation_uncertain",
            "The veteran association registry identifies the exact initialized name as civilian faculty in the Boulder Navy school, independently named in the Pacific Citizen roster.",
            "The list names an institutional affiliation, not the start date, payroll agency, or whether the appointment was before, concurrent with or after OSS.",
            ("bob-java","bob-citizen"),("bob-cu","bob-wra"),location=("Boulder","Colorado","United States")),
      ]),
      37: ("Pavel P Egohoff",214,W,1,"probable",I,None,
            "The 1939 federal research newsletter identifies a Pavel Egoroff at the Sofia institute. NYPL lists Pavel Petroff Egoroff circa 1942. The uncommon given name and middle expansion are a search lead, but the surname differs from the original and neither record places him in OSS.",
            "Box 214: recover signed Latin and original-script names and match dates and institutions. Compare NYPL box 53, folder 32, and fellowship records.",
            ("army","pavel-nypl"),[
        result("sofia","Statistical Institute for Economic Research, University of Sofia","Agricultural economics research — candidate only",
            "professional_affiliation","medium",A,"Documented February 1939 for the alternate surname","documented_prewar",
            "The 1939 B.A.E. News identifies Pavel Egoroff with the University of Sofia institute while undertaking a Rockefeller fellowship.",
            "This is evidence for the alternate name, not a secure identity match to Pavel P. Egohoff, a salaried job at the bureau or a final pre-OSS role.",
            ("pavel-bae",),("pavel-nypl",),location=("Sofia",None,"Bulgaria")),
      ]),
      43: ("Winston W Ehrgott",214,W,1,"confirmed","occupation_only_found",None,
           "The official U.S. Army history identifies the complete distinctive initialized name as an OSS officer, describes his earlier service and supplies a specific dated transition. The 1927 state officer table independently names the same person in the National Guard. The short protected index field has not been used as an Army match.",
           "Box 214: obtain the active duty and OSS transfer orders, regiment and date of first assignment. Resolve contradictory flight accounts using contemporary payroll or aviation records before naming a civilian job.",
           ("army","ehr-press","ehr-local"),[
        result("cavalry","Cavalry","Active-duty Cavalry officer before OSS Special Operations","military_assignment","high",A,
            "Called to active duty March 1942; Cavalry service before the SO Branch, transfer date and unit unknown","explicit_immediate",
            "The U.S. Army's history dates Ehrgott's active-duty call-up to March 1942 and places him in the Cavalry before he joined the OSS Special Operations Branch.",
            "The immediate predecessor is documented at branch level. No original transfer order, regiment or precise effective date was reviewed.",
            ("ehr-army",),immediate=True),
        result("nyguard","New York National Guard","National Guard officer","military_assignment","high",A,
            "Army history gives a 1920 start; an official 1927 roster lists him in the 71st Infantry","documented_prewar",
            "The U.S. Army history dates the start of Ehrgott's military career to 1920 in the New York National Guard. The 1927 state report independently names him with the 71st Infantry.",
            "A 1927 affiliation does not prove continuous membership of the same regiment up to his active-duty Army call-up.",
            ("ehr-army","ehr-guard")),
        result("byrd","Lieutenant Commander Richard E. Byrd’s 1926 Arctic Expedition","Expedition participant",
            "professional_affiliation","high",A,"1926 reported expedition; appointment and capacity not specified","documented_prewar",
            "The Army history places Ehrgott on Byrd's 1926 Arctic expedition.",
            "Participation does not establish paid employment, flying duties or his role in a separate 1927 project. Later and contemporary aviation accounts disagree about his pilot status.",
            ("ehr-army",),("ehr-press","ehr-local")),
      ]),
      45: ("Murray Ehrlich",214,W,1,"confirmed","occupation_only_found",None,
           "The indexed sergeant and independent Army card agree on the nonshared protected field and exact distinctive name. The obituary separately names his Army and OSS service and corroborates the card’s age marker. Its reported enlistment age does not agree with the later 1943 Army record date.",
           "Box 214: obtain induction and OSS assignment orders to reconcile the dates; find period work records before attributing any named radio or engineering employer.",
           ("tech","codes"),[
        result("army-org","United States Army","Army service before volunteering for OSS","military_assignment","high",C,
            "Cited account places joining the Army before volunteering for OSS; a matched card is dated July 22, 1943","documented_prewar",
            "Ehrlich's obituary places Army enlistment ahead of volunteering for OSS service. The dated Army card independently documents Army entry.",
            "The obituary's reported age at enlistment implies an earlier start than the Army card date. No initial unit, direct transfer order or earlier paid engineering role has been verified.",
            ("mal-obit","army"),("tech",)),
      ]),
    }
    doc=assemble(db,started,completed,docs,orgs,documentary,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in doc["sources"]:
        d["access_date"]=DATE
    for item in (*doc["claims"],*doc["affiliations"]):
        if item["key"].startswith((P+"24-",P+"37-")):
            item["publication_status"]="needs_review"
    pid=rows[45]["person_id"]
    for key in ("person_updates","research_attempts"):
        bundle[key]=[a for a in bundle[key] if a["person_id"]!=pid]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(doc[key])
    for row,source_key in ((10,"edris-grave"),(27,"ef-memorial")):
        person=rows[row]["person_id"]
        (a,)=(a for a in bundle["research_attempts"] if a["person_id"]==person)
        a["sources_reviewed"]+=1
        a["query_text"]+=f" Inspect the independent {('grave transcription' if row==10 else 'OSS memorial')} for context."
        if row==27:
            (c,)=(c for c in bundle["claims"] if c["person_id"]==person)
            c["sources"].append(dict(source_key=P+source_key,support_type="context_only"))
    if len(bundle["research_attempts"])!=16 or len(bundle["claims"])!=13 or len(decisions)!=15:
        raise ValueError("Recheck first inspections, findings, and separately audited Army candidates.")
    return bundle, decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
