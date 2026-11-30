"""Record the page 253 documentary findings and separate civilian, military and student roles."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1163-p253-doc-"
OUT = ROOT / "research/evidence-page253-documentary_batch-1163_2026-11-30.json"
REVIEWER = "Before OSS evidence review: film work, aircraft industry, art training, and earlier military records"
BOOK = ("https://dokumen.pub/die-psychokrieger-aus-camp-sharpe-sterreicher-als-kampfpropagandisten-der-us-armee"
        "-im-zweiten-weltkrieg-1nbsped-9783205210214-9783205210191.html")
NIXON = "https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_20/WHSF20-09.pdf#page=33"
POST = "https://www.washingtonpost.com/archive/local/1990/08/05/boris-h-klosson-dies-at-71/23727ec2-cfde-46b2-882a-bc04dbf75db6/"
ROSTER = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=54"
KLUB = "https://www.dignitymemorial.com/obituaries/williamsburg-va/walter-klubowicz-6212257"
KLUCK = "https://www.genealogybuff.com/il/northeast/webbbs_config.pl/noframes/read/1478"
SKI = "https://skimuseum.ca/wp-content/uploads/2022/01/Albizzi-Nov-Dec-2016.pdf#page=4"
OCS = ("https://artilleryocshistory.org/uploads/1/4/5/9/145902858/"
       "ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=62")
JED = "https://eucmh.com/2020/03/10/jedburgh-12-ag-support-1944/3/"
CAREERS = {
    7: ("Walter Klinger","6e84b55c-18e9-5a7b-bc3e-1dfb231d16dc","occupation_only_found",1),
    14: ("Boris H Klosson","9f02c16f-583a-55d4-b245-c75d245a6c33","occupation_only_found",1),
    15: ("Trafford Klots","a3875d85-da82-5c9e-9ab2-2b119ffc9682","not_started",0),
    18: ("Walter Klubowicz","c9ba7228-a2a0-5150-ab11-8839d206dd24","needs_identity_review",1),
    19: ("Francis R Kluckhohn","020fe3ec-8678-50fe-9dd6-fe21f9f42a52","not_started",0),
    26: ("Kortryc M Knapp","462fc4e3-947a-5c99-888f-0302adf3bbdc","not_started",0),
    37: ("Stephen J Knerly","a2f953ce-a97b-5c04-90f4-33521d7b0ac9","not_started",0),
}


def result(org, as_found, role, kind, grade, quality, precision, basis, statement, timing, support,
           context=(), start=None, end=None, location=None, immediate=False, last=False, field=None):
    return dict(org=org,as_found=as_found,role=role,kind=kind,grade=grade,quality=quality,precision=precision,
                basis=basis,statement=statement,timing=timing,support=support,context=context,start=start,end=end,
                location=location or (None,None,None),immediate=immediate,last=last,field=field)


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=253",
             archival_identifier="RG 226, Entry A1-224, Boxes 411–412",locator="Printed p. 253; protected fields withheld"),
        dict(army,key=P+"army",locator="Exact protected field cross-check for Klinger and Klosson; not the employment source"),
        dict(source(P+"traussnig",BOOK,"Die Psychokrieger aus Camp Sharpe","Florian Traussnig","Böhlau Verlag","2020",
                    "Printed pp. 354–359 and notes 279–307; civilian chronology and report of October 1943 correspondence and transfer",C),
             archival_identifier="ISBN 978-3-205-21019-1; cited OSS personnel file, RG 226, E 224, Box 411"),
        source(P+"film","https://www.medienberatungev.org/?cat=8154","Walter Klinger: film-industry historical notes",None,
               "Medienberatung und Vermittlung e.V.",None,"Chronological biography under Walter Klinger; earlier Warner and MGM work",B),
        dict(source(P+"nixon",NIXON,"State Department biographical entry for Boris H. Klosson",
                    "Department of State","Richard Nixon Presidential Library and Museum",None,
                    "White House Special Files, Box 20, Folder 9, PDF image 33; educational and civilian work chronology",A),
             archival_identifier="White House Special Files, Box 20, Folder 9"),
        source(P+"post",POST,"Boris H. Klosson Dies at 71",None,"The Washington Post","1990-08-05",
               "Career paragraphs: full name, named schools, Army and wartime OSS",C),
        dict(source(P+"klots-oss",ROSTER,"Office of Strategic Services: Battle Participation Awards",
                    "Office of Strategic Services","National Archives and Records Administration",None,
                    "PDF image 54, roster entry for Major Traffod P. Klots (typewritten spelling)",A),
             archival_identifier="104-10165-10120"),
        source(P+"jhu","https://medicalarchives.jhmi.edu/artist/trafford-p-klots/","Trafford Partridge Klots",
               "Alan Mason Chesney Medical Archives","Johns Hopkins University",None,"Artist’s biography; schools and prewar development of the artists’ colony",B),
        dict(source(P+"mdh","https://mdhistory.libraryhost.com/repositories/2/resources/467","Klots family papers",None,
                    "Maryland Center for History and Culture",None,"MS 2404, biographical note and description; full name, development as an artist, military research lead",B),
             archival_identifier="MS 2404"),
        source(P+"klub",KLUB,"Walter Klubowicz obituary",None,"Nelsen Funeral Home / Dignity Memorial","2014",
               "Opening biographical paragraph; reported Army air service from 1939; OSS/SSU terminology unresolved",C),
        source(P+"kluck",KLUCK,"Francis R. Kluckhohn obituary, modern transcription",None,"Northeastern Illinois Obituary Collection",
               None,"Francis R. Kluckhohn entry: WWII OSS and 164th Engineer Combat Battalion reported, order unstated",C),
        source(P+"ski",SKI,"The Marquis de Albizzi: ski history profile",None,"Canadian Ski Hall of Fame and Museum / Skiing History",
               "2016","PDF image 4: Kortryc Collier’s inn employment before May 1936 and later surname",C),
        source(P+"ocs",OCS,"1940s Field Artillery Officer Candidate School class rosters",None,"Field Artillery OCS Alumni Chapter",
               "2025","PDF image 62, class 43-42, 24 September–17 December 1942, Stephen J. Knerly",B),
        source(P+"jed",JED,"Jedburgh: 12th Army Group Support 1944 (OSS–SOE)",None,"European Center of Military History",
               "2020-03-10","Team Gerald entry identifies U.S. Captain Stephen J. Knerly in the wartime roster",C),
    ]
    supplied={
        "warner":("d1418ab0-46cc-5833-a40b-caa710f05f98","Warner Bros."),
        "mgm":("f40d460a-3c35-5d71-91f1-b2b1c5ea53bd","Metro-Goldwyn-Mayer"),
        "army":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "air":("27378252-f855-504f-b916-d3fb6fb40fd0","United States Army Air Corps"),
        "fletcher":("9e530bde-2638-5755-affc-91b5349ed405","Fletcher School of Law and Diplomacy"),
        "artillery":("04d90237-ae57-55c9-91fc-00744f8d6170","United States Army Field Artillery"),
    }
    organizations=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in supplied.items()]
    for k,name,kind,sector,city,region,country,note in (
        ("hamilton","Hamilton College","college","academia_and_research","Clinton","New York","United States","Federal entry specifies the 1940 degree."),
        ("geneva","Institut universitaire de hautes études internationales","graduate institute","academia_and_research","Geneva",None,"Switzerland","Historical institution name, not its modern successor."),
        ("rome","British Academy in Rome","art school","academia_and_research","Rome",None,"Italy","Name as given by Johns Hopkins; separate from any modern academy pending corroboration."),
        ("shaw","Shaw School","art school","academia_and_research","London",None,"United Kingdom","The source uses Shaw School; no school succession or modern institutional identity inferred."),
        ("artcolony","Rochefort-en-Terre artists’ colony","artists’ colony","arts_and_culture","Rochefort-en-Terre","Brittany","France","Historical cooperative art community, not the modern residency or an employing corporation."),
        ("engineer","164th Engineer Combat Battalion","military unit","military",None,None,"United States","The consulted obituary calls it 164th Engr Combat Bn; location and date of the individual posting not established."),
    ):
        organizations.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                                  city=city,state_or_region=region,country=country,normalization_notes=note))
    affiliations,claims,updates,attempts=[],[],[],[]
    for r,(name,pid,previous,prior) in CAREERS.items():
        row=db.execute("""
            SELECT p.display_name,p.person_id,p.research_status,p.research_attempt_number,s.box_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=253 AND s.source_row_number=?
        """,(r,)).fetchone()
        box=411 if r<=20 else 412
        if row!=(name,pid,previous,prior,box):
            raise ValueError(f"Unexpected starting record for {r}.")
        status="requires_archival_review"
        variants=None
        identity_confidence="high_confidence"
        if r==7:
            status="verified_employer_found"
            variants=["Walter A. Klinger"]
            identity=("The exact name and protected Army field agree; Traussnig cites the Box 411 personnel file and matches "
                      "the 9 October 1943 Army entry, birth cohort and wartime employer chronology.")
            action="Retrieve the original Warner employment history and Fort MacArthur transfer order; verify terms of the OWI work separately."
            query="Archive-based study, Army comparison, film histories, original correspondence locators, Warner and MGM chronology"
            records=[
                result("warner","Warner Bros.","Publicist and foreign relations assistant","employment","high",C,
                    "Documented by 1941; earlier and final appointment dates not fixed","documented_prewar",
                    "Klinger worked in publicity and foreign relations at Warner Bros. in Burbank after arriving in California in 1941.",
                    "Traussnig cites the personnel file and 1943 correspondence. The latest documented civilian employer is Warner; military induction precedes transfer to OSS. Preparing material for another agency does not establish a second payroll employer.",
                    ("traussnig",),("army","film"),start="1941",location=("Burbank","California","United States"),last=True,field="named"),
                result("army","U.S. Army, Fort MacArthur induction center","Army inductee awaiting assignment","military_assignment","high",C,
                    "Entered 9 October 1943; exact first OSS effective date not fixed","strongly_date_bounded",
                    "Klinger was inducted into the U.S. Army in October 1943 and transferred from Fort MacArthur to OSS.",
                    "The Army entry date matches the archival study. The author describes transfer from the induction center, not a prior Camp Ritchie posting.",
                    ("traussnig","army"),start="1943-10-09",location=(None,"California","United States"),immediate=True),
                result("warner","Warner Bros","Film-industry work","employment","medium",C,
                    "Vienna work after his return from Germany and before flight in 1938; exact start unverified","documented_prewar",
                    "Traussnig describes Klinger working for Warner Bros. in Vienna before leaving Austria in 1938.",
                    "An earlier posting at the same company is separate from the 1941 Burbank position; precise dates and local business entity are unverified.",
                    ("traussnig",),("film",),location=("Vienna",None,"Austria")),
                result("mgm","Metro Goldwyn Mayer","Film distribution and publicity work","employment","medium",C,
                    "Early 1930s; dates and employer-specific title not fixed","documented_prewar",
                    "Traussnig includes Metro Goldwyn Mayer among Klinger’s film employers before his return to Austria.",
                    "The study identifies the employer but does not specify which of the range of film-industry titles he held there or exact dates.",
                    ("traussnig",),("film",),location=("Berlin",None,"Germany")),
                result(None,None,"Operated an import business and film advertising agency","self_employment","medium",C,
                    "During stop in Trinidad between flight in 1938 and arrival in the U.S. in 1941","documented_prewar",
                    "Traussnig says Klinger ran an import business and his own film advertising agency in Trinidad.",
                    "The source supplies neither trade names nor exact operating dates. This is earlier self-employment, not his final civilian job.",
                    ("traussnig",),location=(None,None,"Trinidad and Tobago")),
            ]
        elif r==14:
            variants=["Boris Hansen Klosson"]
            identity=("The literal Boris H. name and exact protected Army field lead to the 1943 card. The federal résumé and independently "
                      "published obituary agree on education, Army service and identity; the obituary identifies OSS.")
            action="Check the signed personnel file and original application for the aircraft firm’s name, analyst duties and earliest OSS date."
            query="Federal career résumé, matched Army card, official roles, higher education and tests for a named aircraft firm"
            records=[
                result(None,None,"Analyst at an aircraft company","employment","high",A,
                    "Listed 1942–1943; exact dates, company and plant unrecorded","documented_prewar",
                    "The federal biographical résumé lists Klosson as an analyst for an aircraft company in 1942–43.",
                    "The federal chronology places this employment alongside the end of training and the beginning of Army service. The firm and exact order of 1943 events remain unknown. The Army student category does not erase the documented employment.",
                    ("nixon",),("post","army"),start="1942",end="1943",field="unnamed"),
                result("hamilton","Hamilton Coll.","Undergraduate","student","high",A,"Bachelor’s degree, 1940","documented_prewar",
                    "The federal résumé lists Klosson’s Hamilton College degree in 1940.","Degree evidence, not named employment.",("nixon","post"),end="1940"),
                result("fletcher","Fletcher Sch. of Law and Diplo.","Graduate student","student","high",A,"Master’s degree, 1941","documented_prewar",
                    "The federal résumé lists his master’s degree from the Fletcher School in 1941.","Graduate study is separate from later employment.",("nixon","post"),end="1941"),
                result("geneva","Institut Universitaire des Hautes Etudes Internationales","Student","student","high",A,"Listed 1938–1939","documented_prewar",
                    "The federal biography lists study at the graduate institute in Geneva in 1938–39.","The typed entry continues the date onto the following line. No degree or employment is asserted.",("nixon",),
                    start="1938",end="1939",location=("Geneva",None,"Switzerland")),
            ]
        elif r==15:
            variants=["Trafford Partridge Klots","Traffod P. Klots"]
            identity=("A wartime OSS award roster names Major Traffod P. Klots. The unusual name, middle initial and contemporaneous "
                      "context agree with the Trafford Partridge Klots artist papers and exclude François Klotz and Alfred Klots.")
            action="Compare the personnel file with the Maryland military-career sketch for a dated first assignment and pre-service occupation contract."
            query="Declassified campaign roster, two institutional art biographies, historical schools and prewar work leads"
            records=[
                result("rome","British Academy in Rome","Painting student","student","high",B,"Enrollment reported in 1932","documented_prewar",
                    "Johns Hopkins records Klots studying painting at the British Academy in Rome in 1932.",
                    "The academy name is preserved as reported. No employment, degree or instructional position is documented.",("jhu",),("mdh","klots-oss"),start="1932"),
                result("shaw","Shaw School","Painting student","student","high",B,"Study reported in 1933–1935","documented_prewar",
                    "The artist biography records Klots studying at London’s Shaw School between 1933 and 1935.",
                    "This is institutional education, not proof that he worked for the school.",("jhu",),("mdh","klots-oss"),start="1933",end="1935"),
                result("artcolony","Rochefort-en-Terre artists’ colony","Artist and organizer","professional_affiliation","medium",B,
                    "Reported after his father’s death in the late 1930s; subsequent wartime activity not fixed","documented_prewar",
                    "The artist biography describes Klots helping to develop the artists’ colony at Rochefort-en-Terre.",
                    "The institutions differ on the year of his father’s death, and the colony is an artistic affiliation, not a named employer or proven final pre-OSS activity.",
                    ("jhu",),("mdh","klots-oss"),location=("Rochefort-en-Terre","Brittany","France")),
            ]
        elif r==18:
            identity_confidence="probable"
            identity=("The unusual full indexed name matches the funeral notice with wartime Army aviation service and an OSS/SSU reference. "
                      "The padded field points to a different name and is not used. A service file is needed to confirm the institutional sequence.")
            action="Confirm the original Army enlistment and distinguish OSS from the subsequent Strategic Services Unit; compare first posting dates."
            query="Exact uncommon name, bounded Army field rejection, funeral notice and wartime Army aviation context"
            records=[
                result("air","Army Air Core","Army air service","military_assignment","medium",C,
                    "Family notice dates Army air service from 1939; first assignment and transfer not documented","documented_prewar",
                    "The funeral notice reports Walter Klubowicz entered wartime Army air service in 1939.",
                    "The 1939 start precedes OSS formation. The service label is as reported and the notice does not resolve when he joined OSS or SSU, or fix the first date of his gunnery role.",
                    ("klub",),start="1939"),
            ]
        elif r==19:
            identity_confidence="probable"
            identity=("The obituary transcription gives the exact indexed name and specifically reports OSS and conventional engineer service. "
                      "No independently matching field or dated item corroborates the sequence; the similarly named journalists are not attributed.")
            action="Find the signed personnel file and dated unit muster; verify the original obituary and compare the local 1940 records for his signed work history."
            query="Exact and variant names; local obituary reprint, Army comparison, regional wartime and civilian occupation discovery"
            records=[
                result("engineer","164th Engr Combat Bn","Army engineer unit service","military_assignment","medium",C,"Wartime; dates and sequence not established",
                    "temporal_relation_uncertain","A transcribed obituary reports Kluckhohn served with the 164th Engineer Combat Battalion and OSS.",
                    "The obituary does not say whether the engineer assignment preceded, followed or overlapped OSS. No civilian employer is attributed.",
                    ("kluck",)),
            ]
        elif r==26:
            identity_confidence="probable"
            status="needs_identity_review"
            identity=("Ski history identifies the distinctive Kortryc Collier and documents the surname change to Knapp in 1940. "
                      "The index supplies no corroborative service marker; this is a probable identity, not a verified assignment.")
            action="Check the Box 412 signed name, the expanded M. and initial assignment; seek a hotel register or employment record for the St. Sauveur inn."
            query="Kortryc Collier, Kortryc Knapp and spelling variants; ski museum, earlier inn work and wartime archive discovery"
            records=[
                result(None,None,"Inn worker","employment","medium",C,"Reported before May 1936; exact start and job duties unknown","documented_prewar",
                    "A ski history reports that Kortryc Collier worked for Albizzi at his inn in St. Sauveur.",
                    "The work precedes the date supplied for May 1936. No trading name or exact role is supplied; the link to the indexed person remains probable.",
                    ("ski",),location=("Saint-Sauveur","Quebec","Canada"),field="unnamed"),
            ]
        else:
            identity=("The rare exact initialized name in the dated Army officer-candidate roster agrees with the Captain named in the "
                      "1944 OSS-linked team list. Later same-name lawyers and their firms are not part of the prehistory.")
            action="Compare the original commission and first OSS orders to establish when he left the artillery; check for an earlier civilian employer."
            query="Exact initialized name, field artillery class register, 1944 team roster, later namesake distinction and earlier work"
            records=[
                result("artillery","Field Artillery Officer Candidate School","Officer candidate","military_assignment","high",B,
                    "Class 43-42, September–December 1942","documented_prewar",
                    "The Field Artillery OCS register names Stephen J. Knerly in class 43-42, which graduated in December 1942.",
                    "The documented training predates the 1944 OSS team roster. The earliest OSS effective date and any intervening duty are unverified.",
                    ("ocs",),("jed",),start="1942-09",end="1942-12"),
            ]
        keys={"index"}
        for j,d in enumerate(records,1):
            k=P+f"{r}-{j}"
            keys.update((*d["support"],*d["context"]))
            pub="published" if d["grade"]=="high" else "publish_qualified"
            city,region,country=d["location"]
            affiliations.append(dict(key=k,person_id=pid,organization_key=P+d["org"] if d["org"] else None,
                organization_name_as_found=d["as_found"],employer_name_status=d["field"],role_title=d["role"],
                relationship_type=d["kind"],start_date=d["start"],end_date=d["end"],date_precision=d["precision"],
                city=city,state_or_region=region,country=country,immediate_pre_oss=d["immediate"],last_civilian_pre_service=d["last"],
                pre_oss_temporal_basis=d["basis"],identity_confidence=identity_confidence,
                claim_confidence=d["grade"],source_quality=d["quality"],publication_status=pub,research_notes=d["timing"]))
            kind=("immediate_pre_oss_affiliation" if d["immediate"] else "last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation")
            claims.append(dict(key=k+"-claim",person_id=pid,affiliation_key=k,claim_type=kind,
                claim_text=d["statement"],evidence_paraphrase=d["statement"],identity_match_assessment=identity,match_notes=identity,
                temporal_assessment=d["timing"],source_quality=d["quality"],claim_confidence=d["grade"],publication_status=pub,
                sources=[dict(source_key=P+x) for x in d["support"]]+[dict(source_key=P+x,support_type="context_only") for x in d["context"]]))
        follow=f"Box {box}: {action}"
        updates.append(dict(person_id=pid,identity_status=identity_confidence,identity_evidence=identity,name_variants=variants,
            research_status=status,manual_review_required=True,archival_review_priority="high" if r in (18,26) else "medium",next_action=follow))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior+1,started_at=started,completed_at=completed,
            query_text=f"{name}: {query}.",query_variant_type="documentary_and_temporal_review",outcome="source_reviewed",
            sources_reviewed=len(keys),research_notes=identity,rejection_reasons="Exact dates and no unsupported employer or namesake are inferred.",
            next_action=follow,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=organizations,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
