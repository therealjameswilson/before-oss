"""Publish sourced early civilian and service history without inferring employers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result

P = "b1166-p256-doc-"
OUT = ROOT / "research/evidence-page256-documentary_batch-1166_2026-11-30.json"
REVIEWER = "Before OSS: factory work, earlier migration and employment, college, and Army training"
CIA = "https://www.cia.gov/resources/csi/static/OSS-and-London-Germans.pdf#page=23"
ANDREWS = "https://cyc-net.org/cyc-online/cycol-0904-konopka.html"
IOWA = "https://dailyiowan.lib.uiowa.edu/DI/1944/di1944-12-19.pdf#page=3"
KOOK = "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/the22621.pdf#page=2"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=256",
             archival_identifier="RG 226, Entry A1-224, Boxes 416–417",locator="Printed p. 256"),
        dict(army,key=P+"army-record",locator="Konopka’s September 1942 Army record and Korab’s November 1942 reserve record; protected fields withheld"),
        source(P+"gould",CIA,"The OSS and the London ‘Free Germans’","Jonathan Gould","CIA Center for the Study of Intelligence",
               "2002","PDF image 23; biography of Emil Konhäuser, early construction work and refugee committee in Prague",C),
        source(P+"moos","https://community-languages.org.uk/wp-content/uploads/2021/05/Exiles-text.pdf#page=187",
               "Anti-Nazi Exiles","Merilyn Moos","Community Languages","2021",
               "PDF image 187; early building trade, municipal union involvement, and Prague committee work",C),
        source(P+"kono-pc","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.092_%2322_Jun_05_1981.pdf#page=5",
               "Pacific Citizen: wartime Des Plaines recollection",None,"Pacific Citizen","1981-06-05",
               "Page 5, section ‘The Tide Begins to Change’; engineering occupation in Chicago, employer unnamed",C),
        source(P+"kono-1943","https://www.pacificcitizen.org/1943/04/general-dewitts-anti-japanese-remark-and-its-fallout/",
               "Eugene Kono Speaks to Des Plaines Post of Veterans’ Group","Joe Oyama","Pacific Citizen","1943",
               "Issue contents, p. 6; contextual confirmation of Kono in Des Plaines in 1943",C),
        source(P+"kono-obit","https://www.legacy.com/us/obituaries/mercurynews/name/eugene-kono-obituary?id=24374171",
               "Eugene Yeije Kono obituary",None,"San Jose Mercury News","2007",
               "Opening paragraph; complete name and WWII Army Military Intelligence Service, first OSS date unstated",C),
        source(P+"kono-mis","https://ddr.densho.org/ddr-densho-1007-1108/",
               "Eugene Y. Kono notes on MIS and Repatriation","Eugene Y. Kono","Densho Digital Repository",None,
               "Loni Ding Oral History and Film Research Collection, personal notes; context on his military affiliation",B),
        source(P+"andrews",ANDREWS,"Gisela Konopka and Youthwork","Janice Andrews","Child & Youth Care Online","2004-09",
               "Early American years, paragraphs describing Erhardt Paul’s Pittsburgh factory work and Army draft, based on interviews and papers",C),
        source(P+"gdw","https://www.gdw-berlin.de/IWK/1980er/1982_03.pdf#page=52",
               "Internationale wissenschaftliche Korrespondenz zur Geschichte der deutschen Arbeiterbewegung",
               None,"Gedenkstätte Deutscher Widerstand (digital copy)","1982",
               "PDF images 52–53; wartime departure for the United States, useful as identity context only",C),
        dict(source(P+"kook",KOOK,"Edward Kook papers: guide",None,"New York Public Library, Billy Rose Theatre Division",None,
                    "PDF image 2, biographical note: Display Lighting Company and the founding of Century Lighting in 1929",B),
             archival_identifier="NYPL the22621"),
        source(P+"yale","https://ead-pdfs.library.yale.edu/434.pdf#page=5",
               "Guide to the Stage Lighting Catalogs",None,"Yale University Library",None,
               "PDF image 5; Box 1, Folder 8, early Century Lighting Equipment Incorporated records",B),
        source(P+"usitt","https://usitt-155c42.webflow.io/about-usitt/fellows",
               "Fellows",None,"United States Institute for Theatre Technology",None,
               "Institutional biography entries associate Edward F. Kook with Century Lighting, but do not establish OSS service",B),
        source(P+"korab",IOWA,"Edward Korab Describes — Strategic Service Operations",None,
               "The Daily Iowan / University of Iowa Libraries","1944-12-19",
               "Printed p. 3; participant interview, college, November 1942 Army entry and Camp Crowder before OSS",C),
        source(P+"korab-school","https://dailyiowan.lib.uiowa.edu/DI/1942/di1942-02-18.pdf#page=3",
               "100 University of Iowa Students to Participate in Speech Contest on Pan-American Relations",None,
               "The Daily Iowan / University of Iowa Libraries","1942-02-18",
               "Printed p. 3, Edward Korab among listed university students",C),
    ]
    existing = {
        "army":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "uiowa":("a62d5f71-ab4d-52cb-a043-d9788e29fbd8","University of Iowa"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    for k,n,typ,sector,city,region,country,note in (
        ("refugees","Political Refugees Committee (Prague)","refugee aid committee","labor_nonprofit_and_religion",
          "Prague",None,"Czechoslovakia","Historical name and location in Gould’s account; no salary or later employer inferred."),
        ("union","Municipal Workers union","trade union","labor_nonprofit_and_religion",None,None,"Germany",
          "The English source does not give the German registered name. Keep the qualified descriptive name, not a guessed successor."),
        ("display","Display Lighting Company","theatrical lighting company","business_and_industry",None,None,"United States",
          "Historical firm named in the Kook Papers finding aid; independent from Century Lighting."),
        ("century","Century Lighting Company","theatrical lighting manufacturer","business_and_industry",None,None,"United States",
          "Early Yale catalogues use Century Lighting Equipment Incorporated; do not substitute the later acquiring corporation."),
        ("camp","Camp Crowder radio communications and repair school","Army training school","military",
          None,"Missouri","United States","The article names the camp and its school function but not a formal unit designation."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    cases = {
        3: ("Emil Konhauser",416,"not_started",0,"high_confidence","occupation_only_found",["Emil Konhäuser"],
            "Gould’s account names the unusual full name and describes the application, his Czech exile and later recruitment. Moos provides corroborating background. The index’s spelling without the umlaut is preserved.",
            "Box 416: request signed work history for England after 1938 and the original application. No specific employer or last role before OSS is asserted.",
            (),[
            result("refugees","Political Refugees Committee","Refugee-assistance worker","professional_affiliation","high",C,
                "In Prague from about 1935 until 1938","documented_prewar",
                "The two accounts describe Konhäuser’s work with the Political Refugees Committee in Prague until 1938.",
                "Gould cites his OSS application. The sources do not establish an employment contract, title, or salary; call this an affiliation.",
                ("gould","moos"),end="1938",location=("Prague",None,"Czechoslovakia")),
            result(None,None,"Road construction worker","employment","high",C,
                "Briefly before leaving Germany in 1935","documented_prewar",
                "Gould records that Konhäuser briefly worked on Autobahn construction before leaving Germany.",
                "This is a road-building job with no named contractor. The project is not an employer.",
                ("gould",),("moos",),field="unnamed",end="1935"),
            result("union","Municipal Workers union","Trade union participant","professional_affiliation","medium",C,
                "Earlier German trade-union work before exile; exact dates unknown","documented_prewar",
                "Moos describes Konhäuser as an active participant in the Municipal Workers union.",
                "No paid union position or registered German name is given, and the source does not identify a municipal employer.",
                ("moos",),("gould",)),
        ]),
        10: ("Yeije Kono",416,"not_started",0,"probable","needs_identity_review",["Eugene Yeije Kono"],
            "The unusual printed given name appears in the complete obituary name Eugene Yeije Kono, independently identified as Army MIS. The local contemporary notice and 1981 recollection independently place Eugene Kono in Des Plaines. None explicitly documents his OSS appointment or the index grade.",
            "Box 416: verify full name, first lieutenant appointment, the date and nature of OSS association and the exact Chicago employer. Avoid projecting November 1945 training backward.",
            ("kono-mis",),[
            result(None,None,"Engineer in Chicago","employment","medium",C,
                "Wartime relocation period; Des Plaines link documented in 1943","temporal_relation_uncertain",
                "A recollection in Pacific Citizen identifies Eugene Kono as an engineer working in Chicago during the wartime relocation period.",
                "A contemporary brief identifies him in Des Plaines. There is no named employer or secure relation to the initial OSS appointment.",
                ("kono-pc",),("kono-1943","kono-obit"),field="unnamed",location=("Chicago","Illinois","United States")),
        ]),
        12: ("Erhardt P Konopka",416,"occupation_only_found",1,"high_confidence","occupation_only_found",["Erhardt Paul Konopka","Paul Konopka"],
            "The exact-field Army record dates the initial Army entry, and Andrews’ interview-based account identifies Paul Konopka’s personal Pittsburgh factory work and later OSS duties. The exiles study documents the other spelling context without supplying an employer.",
            "Box 416: identify the unnamed Pittsburgh factory and first posting. The Army occupation code is separate from the reported factory job and does not prove the exact factory duties.",
            ("gdw","army-record"),[
            result(None,None,"Factory worker","employment","medium",C,
                "Reported in Pittsburgh from 1941, before the September 1942 Army entry","documented_prewar",
                "Andrews places Konopka in factory work in Pittsburgh before his Army draft.",
                "The Army card dates entry and records an occupational category. Neither source names the factory or proves that the specific factory duties were welding.",
                ("andrews",),("army-record",),field="unnamed",last=True,location=("Pittsburgh","Pennsylvania","United States")),
            result("army","American Army","Drafted soldier","military_assignment","high",C,
                "September 1942 Army entry; separate OSS assignment later","documented_prewar",
                "Konopka entered the U.S. Army in September 1942, before the London OSS work reported by Andrews.",
                "The draft and broad branch are supported, but first assignment orders and any intervening duty have not been located.",
                ("army-record","andrews"),start="1942-09"),
        ]),
        19: ("Edward F Kook",416,"not_started",0,"probable","needs_identity_review",None,
            "NYPL describes theatrical lighting co-founder Edward Kook, and the trade association agrees on Edward F. and the company. No independent service marker links the career to the unnumbered OSS filing.",
            "Box 416: find the signed career statement to verify the candidate and wartime duty. Do not assume the documented 1929 enterprise was held immediately before OSS.",
            ("usitt",),[
            result("display","Display Lighting Company","Bookkeeper","employment","medium",B,
                "Prior to the founding of Century Lighting in 1929","documented_prewar",
                "The NYPL biography reports that Edward Kook began as a bookkeeper at Display Lighting Company.",
                "This is a candidate’s documented early work, not an independently confirmed OSS index match.",
                ("kook",),("usitt",),field="named"),
            result("century","Century Lighting Company","Co-founder and lighting specialist","self_employment","medium",B,
                "Founded in 1929; early years documented separately","documented_prewar",
                "The NYPL guide identifies Edward Kook as a co-founder of Century Lighting Company in 1929.",
                "Yale holds early catalogues of the company. That corroborates corporate history, not the index identity or last civilian date.",
                ("kook",),("yale","usitt"),start="1929"),
        ]),
        37: ("Edward Korab",417,"occupation_only_found",1,"high_confidence","completed",None,
            "The Army Reserve entry agrees on the literal name and protected field and dates to November 1942. The soldier’s 1944 Daily Iowan interview agrees on the name and month of entry and describes his college, training and OSS service. A 1942 issue independently lists him as a university student.",
            "Box 417: verify the exact transfer order and any civilian job before Army service. Examine university enrolment records for the final semester; do not conflate dated student evidence with employment.",
            ("army-record",),[
            result("camp","Camp Crowder, Mo.","Radio communications and repair trainee","military_assignment","high",C,
                "July 1943–July 1944; order effective day not stated","strongly_date_bounded",
                "Korab’s 1944 interview describes his radio communications and repair training at Camp Crowder before volunteering for the posting that took him into OSS.",
                "This military school precedes his documented OSS duty. The contemporary report gives an approximate sequence, not an official effective date.",
                ("korab",),("army-record",),start="1943-07",end="1944-07",immediate=True,location=(None,"Missouri","United States")),
            result("uiowa","University of Iowa","University student","student","high",C,
                "Attended in 1940–41; also listed in a February 1942 student contest","documented_prewar",
                "The Daily Iowan identifies Korab as a former University of Iowa student and independently lists him as a student in a 1942 university event.",
                "The 1944 article retrospectively reports 1940–41. The 1942 article extends the evidence for student activity without proving a degree, continuous attendance, or civilian employment.",
                ("korab","korab-school"),start="1940",location=("Iowa City","Iowa","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases)


def assemble(db,started,completed,docs,orgs,cases,*,prefix=P,reviewer=REVIEWER,page=256,access_date=DATE):
    affiliations,claims,updates,attempts = [],[],[],[]
    for r,(name,box,old,n,identity,status,variants,match,follow,context,records) in cases.items():
        pid,actual,actual_box,prior,attempts_before = db.execute("""
            SELECT p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.source_row_number=?
        """,(page,r)).fetchone()
        if (actual,actual_box,prior,attempts_before)!=(name,box,old,n):
            raise ValueError(f"Recheck original row {page}/{r}.")
        keys = set(context)|{"index"}
        for j,d in enumerate(records,1):
            key=prefix+f"{r}-{j}"
            keys.update((*d["support"],*d["context"]))
            city,region,country=d["location"]
            visibility="published" if d["grade"] in {"confirmed","high"} else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=prefix+d["org"] if d["org"] else None,
                organization_name_as_found=d["as_found"],employer_name_status=d["field"],role_title=d["role"],
                relationship_type=d["kind"],start_date=d["start"],end_date=d["end"],date_precision=d["precision"],
                city=city,state_or_region=region,country=country,immediate_pre_oss=d["immediate"],last_civilian_pre_service=d["last"],
                pre_oss_temporal_basis=d["basis"],identity_confidence=identity,claim_confidence=d["grade"],
                source_quality=d["quality"],publication_status=visibility,research_notes=d["timing"]))
            kind="immediate_pre_oss_affiliation" if d["immediate"] else "last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation"
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type=kind,claim_text=d["statement"],
                evidence_paraphrase=d["statement"],identity_match_assessment=match,match_notes=match,temporal_assessment=d["timing"],
                source_quality=d["quality"],claim_confidence=d["grade"],publication_status=visibility,
                sources=[dict(source_key=prefix+k) for k in d["support"]]+[dict(source_key=prefix+k,support_type="context_only") for k in d["context"]]))
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=match,name_variants=variants,research_status=status,
            manual_review_required=True,archival_review_priority="high" if identity=="probable" else "medium",next_action=follow))
        attempts.append(dict(key=prefix+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=n+1,started_at=started,completed_at=completed,query_text=f"{name}: exact and variant names; earlier work, chronology and institution-specific searches.",
            query_variant_type="institutional_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=match,rejection_reasons="No namesake's employer, work dates, or employment contract inferred from chronology alone.",
            next_action=follow,research_agent_version=prefix+"v1"))
    return dict(bundle_version=prefix+"v1",reviewer=reviewer,sources=[dict(d,access_date=access_date) for d in docs],organizations=orgs,
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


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
