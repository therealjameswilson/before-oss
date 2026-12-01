"""Prepare dated civilian, school and community evidence for printed p. 259."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1169-p259-doc-"
OUT = ROOT / "research/evidence-page259-documentary_batch-1169_2026-11-30.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=259",archival_identifier="RG 226, Entry A1-224, Boxes 420–422",locator="Printed p. 259"),
        dict(army,key=P+"army",locator="Pinned name census and bounded protected-field comparisons"),
        source(P+"apa","https://psychiatryonline.org/cms/asset/d2422738-80b0-4068-9de1-26faaf37b145/psychnews_17_24_issue.pdf#page=17",
               "APA Election ’83: statement by Jack B. Kremens","Jack B. Kremens","Psychiatric News","1982-12",
               "PDF image 17, biographical statement following the Jack B. Kremens heading: colleges and wartime draft",C),
        source(P+"krider-chart","https://www.ossreborn.com/files/Donovan%20and%20the%20CIA.pdf#page=239",
               "OSS organization chart, 20 November 1944, reproduced in Donovan and the CIA","Office of Strategic Services",
               "OSS order-of-battle chart reproduced in Thomas F. Troy’s institutional history","1944-11-20",
               "PDF image 239, Civilian Personnel branch; no earlier employer in the chart",B),
        source(P+"troop128","https://www.troop128mclean.org/history","Our History",None,"Boy Scout Troop 128, McLean",None,
               "Founding era; dates for first scoutmaster and named 1974 recollection",B),
        source(P+"troop149","https://www.washingtonpost.com/archive/local/1992/09/24/troop-149-celebrates-75-years-of-scouting/78e40b78-4453-46b7-b16f-3525da6d9931/",
               "Troop 149 Celebrates 75 Years of Scouting",None,"The Washington Post","1992-09-24",
               "Anniversary retrospective; Arlington-area troop and earlier scouting periods, not wages",C),
        source(P+"krieger-fcc","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-02-10-BC.pdf#page=14",
               "Monopoly Action in March Likely",None,"Broadcasting via World Radio History","1941-02-10",
               "PDF image 14, FCC Law Department report and former Antitrust Division affiliation",C),
        source(P+"krieger-state","https://apps.mht.maryland.gov/medusa/PDF/NR_PDFs/NR-1467.pdf#page=17",
               "National Register of Historic Places nomination: Seymour Krieger House",None,"Maryland Historical Trust",None,
               "PDF image 17; biographical paragraph connects FCC legal work with wartime Army and later prosecution work, not with the OSS appointment",B),
        source(P+"krieger-tribunal","https://avalon.law.yale.edu/imt/nca_vol1_preface.asp",
               "Nazi Conspiracy and Aggression, vol. I: Preface","Office of United States Chief of Counsel for Prosecution of Axis Criminality",
               "United States Government Printing Office via Yale Law School","1946","Section VI; Seymour Krieger listed among the staff",A),
        source(P+"krimsky-bio","https://www.americanjewisharchives.org/wp-content/uploads/concise-dictionary-of-american-jewish-biography-complete.pdf#page=345",
               "Concise Dictionary of American Jewish Biography: John Krimsky","Jacob Rader Marcus","American Jewish Archives","1994",
               "PDF image 345, John Krimsky entry: film, fair directorship and wartime OSS service",B),
        source(P+"billboard","https://www.worldradiohistory.com/Archive-All-Music/Billboard/30s/1937/Billboard-1937-06-12.pdf#page=48",
               "Billboard, June 12, 1937",None,"The Billboard via World Radio History","1937-06-12",
               "PDF image 48, New York World’s Fair column: officials and Krimsky’s responsibility for special events and entertainment",C),
        dict(source(P+"nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/nywf39fa.pdf#page=173",
                    "Guide to the New York World’s Fair 1939 and 1940 Incorporated records",None,"New York Public Library",None,
                    "PDF image 173; Box 508, folder 14, correspondence concerning John Krimsky (1939)",B),
             archival_identifier="NYPL Manuscripts and Archives Division, New York World’s Fair 1939 and 1940 Incorporated records"),
        source(P+"film-1933","https://www.marxists.org/history/usa/pubs/new-leader/1933/v16n13-sep-23-1933-NL.pdf#page=10",
               "The New Leader, September 23, 1933",None,"The New Leader, digital copy","1933-09-23",
               "PDF image 10; contemporary film review credits Krimsky and Gifford Cochran",C),
        source(P+"moma","https://www.moma.org/artists/77643-john-krimsky-and-gifford-cochran-inc",
               "John Krimsky and Gifford Cochran, Inc.",None,"Museum of Modern Art",None,
               "Collection authority entry for the historic film company",B),
        source(P+"offutt","https://www.legacy.com/us/obituaries/washingtonpost/name/evelyn-offutt-obituary?id=6100506",
               "Evelyn Offutt obituary",None,"The Washington Post via Legacy.com","2012-09",
               "Biographical paragraphs on education, Hartford work, War Department and OSS; earlier surname Kritini",C),
        dict(source(P+"wrb","https://www.fdrlibrary.org/documents/356632/390886/findingaid_warrefugeeboard.pdf/1262ee25-a36c-4bd9-a6ed-093b2dc82157#page=40",
                    "War Refugee Board records: finding aid",None,"Franklin D. Roosevelt Presidential Library and Museum",None,
                    "PDF image 40, printed p. 32, Box 62, Administrative Matters: Personnel Applications; Evelyn Charlotte Kritini",B),
             archival_identifier="War Refugee Board records, Box 62, Personnel – General"),
        source(P+"wells","https://wellscollege.wordpress.com/in-memoriam/","In Memoriam: Evelyn Somers Offutt",None,
               "Wells College Alumnae and Alumni Office","2012","Memorial entry under the college’s 1940 class; this does not assert a degree",B),
        source(P+"ram","https://digital.library.fordham.edu/digital/api/collection/RAM/id/4099/download#page=3",
               "The Fordham Ram, December 1, 1939",None,"Fordham University Libraries","1939-12-01",
               "Printed p. 3, pre-NYU rally article; Joseph F. Kroppy identified with the class of 1940",C),
        source(P+"kroppy-obit","https://www.legacy.com/us/obituaries/poconorecord/name/joseph-kroppy-obituary?id=27931380",
               "Joseph F. Kroppy obituary",None,"Pocono Record via Legacy.com","2003-07",
               "Education and career paragraphs; 1936 Regis High School graduating class, Fordham study and incompletely dated employers",C),
        dict(source(P+"kroppy-cia","https://www.archives.gov/files/research/jfk/releases/2018/104-10123-10324.pdf#page=2",
                    "CIA security clearance memorandum",None,"Central Intelligence Agency via National Archives","1952",
                    "PDF image 2; exact name in postwar clearance context only",A),archival_identifier="JFK records 104-10123-10324"),
        source(P+"kruesi-obit","https://www.legacy.com/us/obituaries/idahostatesman/name/frank-kruesi-obituary?id=15347755",
               "Frank Eugene Kruesi, Jr. obituary",None,"Idaho Statesman via Legacy.com","2016-02",
               "Career paragraph; Union College physics degree in 1944 and wartime Army Signal Corps service",C),
    ]
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("penn","bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c","University of Pennsylvania"),
        ("uchicago","5c46a62c-625d-5463-b0be-1d5e06f962e0","University of Chicago"),
        ("war","68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961","United States War Department"),
        ("wells","1b69207d-49be-5c1b-be71-9f777cd86772","Wells College"),
        ("fordham","ede404e6-ee75-5850-b5c9-d958c1dc39d4","Fordham University"),
        ("paris","5f156d9e-beb7-5f46-bc00-b9e0c8fc531a","University of Paris"),
        ("fcc","8c75b082-4118-5740-8eaf-02769a5a1b16","Federal Communications Commission"),
    )]
    for k,n,typ,sec,city,region,country,note in (
        ("fair","New York World’s Fair 1939 and 1940 Incorporated","exposition corporation","arts_and_culture","New York","New York","United States","Use the named fair corporation, not the City of New York or a later world’s fair."),
        ("film","John Krimsky and Gifford Cochran, Inc.","film production company","arts_and_culture",None,None,"United States","The museum catalogs this named entity; film production credit does not by itself establish a payroll appointment."),
        ("troop128","Boy Scout Troop 128 (McLean)","local scout troop","labor_nonprofit_and_religion","McLean","Virginia","United States","Use the local historical troop, not the modern national organization."),
        ("colin","École Paul Colin","art school","arts_and_culture","Paris",None,"France","Name stated in biography; do not conflate with University of Paris."),
        ("regis","Regis High School (New York)","secondary school","academia_and_research","New York","New York","United States","Do not combine with otherwise similarly named schools."),
        ("union","Union College (Schenectady)","college","academia_and_research","Schenectady","New York","United States","Distinct from similarly named colleges in other places."),
        ("antitrust","Antitrust Division, United States Department of Justice","federal division","federal_government","Washington","District of Columbia","United States","Keep the component distinct from the unrelated FCC broadcast law assignment."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sec,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    cases = {
        3: ("Jack B Kremens",420,"not_started",0,"probable","needs_identity_review",[],
            "The author names himself Jack B. Kremens and reports his studies and wartime Army draft. One literal Army entry also agrees on B., but zero-padding the short protected field did not provide a bridge to the OSS file.",
            "Box 420: verify complete names, prior localities and service before confirming the university affiliations; establish dates and any prior civilian work.",("army",),[
            result("penn","University of Pennsylvania","Undergraduate student; later graduate study in anthropology","student","medium",C,
                   "Undergraduate and subsequent graduate work before the wartime draft; terms unknown","temporal_relation_uncertain",
                   "In his first-person account Kremens places undergraduate study and some graduate anthropology work at the University of Pennsylvania before entering the Army.",
                   "Exact terms and degrees are unstated. This is a qualified identity match, not a university job.",("apa",)),
            result("uchicago","University of Chicago","Graduate student in anthropology","student","medium",C,
                   "Graduate study before the wartime draft; terms unknown","temporal_relation_uncertain",
                   "Kremens also reports graduate study in anthropology at the University of Chicago before his military service.",
                   "The account does not establish when he served in OSS or any work for the University of Chicago.",("apa",)),
        ]),
        15: ("Harrison S Krider",420,"not_started",0,"high_confidence","completed",[],
             "The 1944 organizational chart names Harrison S. Krider in a Washington OSS office. The McLean troop history identifies the same uncommon initialized name as an early Virginia scoutmaster; a separate Arlington retrospective corroborates the area and scouting activity. The later standards publication is not earlier employment evidence.",
             "Box 420: recover the dated civilian employment and entry forms. Distinguish the McLean and Arlington troops and any subsequent Army or federal appointment.",("krider-chart",),[
            result("troop128","Troop 128","First scoutmaster","volunteer","high",B,
                   "1924–1928 according to the troop’s retrospective","documented_prewar",
                   "Troop 128’s institutional history names Harrison S. Krider as its first scoutmaster and dates his tenure from 1924 to 1928.",
                   "Community leadership is not counted as paid work. The separate Troop 149 source describes scouting with different periods; it does not extend the Troop 128 tenure.",
                   ("troop128",),("krider-chart","troop149"),start="1924",end="1928",location=("McLean","Virginia","United States")),
        ]),
        18: ("Seymour Krieger",421,"not_started",0,"probable","needs_identity_review",[],
             "The Maryland historical nomination links the distinctive exact name to both FCC legal work and wartime military legal service. The wartime prosecution roster corroborates the latter, but does not establish that this was the uninitialized OSS filing. Three literal Army candidates are not independently distinguishable here.",
             "Box 421: confirm Army branch, first OSS assignment and personnel identifiers. Seek original FCC and Justice appointment dates before assigning the immediate or last role.",("army","krieger-tribunal"),[
            result("fcc","FCC","Broadcast Section attorney","employment","medium",C,
                   "Named as a Broadcast Section attorney in February 1941","documented_prewar",
                   "A contemporary trade journal names Seymour Krieger as a broadcast attorney working on the FCC network report.",
                   "The candidate’s 1941 work is dated, but the prosecution and architectural sources do not fix his first OSS date or establish complete career continuity.",
                   ("krieger-fcc",),("krieger-state",),location=("Washington","District of Columbia","United States"),field="named"),
            result("antitrust","Anti-Trust Division","Attorney in the Antitrust Division","employment","medium",C,
                   "Reported as a former division attorney in February 1941","documented_prewar",
                   "The February 1941 report indicates that Seymour Krieger had previously worked in the Antitrust Division.",
                   "The passage identifies his earlier division in the context of Justice Department attorneys. No exact end date or first OSS date is given; retain the qualified identity match.",
                   ("krieger-fcc",),("krieger-state",),field="named"),
        ]),
        20: ("John Krimsky",421,"not_started",0,"high_confidence","documented_prewar_employer_found",[],
             "The American Jewish Archives biography independently ties the exact distinctive name to WWII OSS service, film production and the World's Fair. A contemporary trade journal gives his fair responsibilities, and the corporation's archived records preserve dated material in his name.",
             "Box 421: obtain first OSS appointment and any film, fair, or later civilian payroll. Do not equate another wartime Krimsky’s initial with John or assume the fair was immediately prior.",("army",),[
            result("fair","New York World’s Fair in 1939","Special events and entertainment official","employment","high",C,
                   "Role identified in June 1937; fair’s archives hold a 1939 file; end date unknown","documented_prewar",
                   "A contemporary trade journal identifies John Krimsky as responsible for special events and entertainment for the New York World’s Fair.",
                   "The report names the fair’s executive responsibilities and the archival file corroborates its connection in 1939. Do not infer the last day, salary terms or immediate pre-OSS role.",
                   ("billboard",),("nypl","krimsky-bio"),location=("New York","New York","United States"),field="named"),
            result("film","John Krimsky and Gifford Cochran, Inc.","Film producer","professional_affiliation","high",C,
                   "Producer credit in 1933; duration unspecified","documented_prewar",
                   "A contemporary review credits John Krimsky and Gifford Cochran as producers of The Emperor Jones, and MoMA has an authority record for their named film company.",
                   "The film credit establishes production involvement, not a salary, partnership share, term of office or immediate predecessor.",
                   ("film-1933","moma"),("krimsky-bio",),location=(None,None,"United States")),
        ]),
        29: ("Evelyn C Kritini",421,"not_started",0,"high_confidence","verified_employer_found",["Evelyn Charlotte Kritini","Evelyn Somers Offutt"],
             "The biography explicitly links the surname Kritini and Evelyn's own Washington wartime OSS work. The FDR Library contemporaneous-period finding aid records Evelyn Charlotte Kritini in personnel applications, consistent with the index initial but not a War Refugee Board appointment. Wells College corroborates the later surname and student connection.",
             "Box 421: verify the federal appointments, Hartford employer and transition date, and compare the archived War Refugee Board application. Do not infer an agency job from the appearance of an application.",("wrb",),[
            result("war","War Department","Research analyst","employment","high",C,
                   "In the Washington wartime period, after the reported 1942 relocation and before OSS; transfer date unknown","explicit_immediate",
                   "The biography identifies Evelyn Kritini as a War Department research analyst before she worked for the Office of Strategic Services.",
                   "The account explicitly gives the order of the appointments. It does not name a component, military rank or precise beginning or end date.",
                   ("offutt",),("wrb",),location=("Washington","District of Columbia","United States"),immediate=True,field="named"),
            result(None,None,"Civilian work in Hartford; role not identified","employment","high",C,
                   "After return from continental Europe in 1940 and before the reported 1942 move to Washington","documented_prewar",
                   "The biography reports that she found work in Hartford, Connecticut, after returning to the United States, before the move to Washington.",
                   "The account gives neither the organization nor the job title. No official date or exhaustive career chronology is available.",
                   ("offutt",),field="unnamed",location=("Hartford","Connecticut","United States")),
            result("wells","Wells College","College student","student","high",C,
                   "One year before moving abroad; shown with class of 1940, not a graduation date","documented_prewar",
                   "The biography reports a year at Wells College, and the alumnae office lists her with the class of 1940.",
                   "The listing corroborates the affiliation, not a degree or employment.",("offutt","wells"),location=("Aurora","New York","United States")),
            result("colin","Ecole Paul Colin","Art student","student","high",C,
                   "Paris before wartime departure in 1940; exact dates unknown","documented_prewar",
                   "The biography reports that she studied art at the École Paul Colin before leaving France in 1940.",
                   "The account describes study, not an appointment or degree.",("offutt",),location=("Paris",None,"France")),
            result("paris","Sorbonne","Student taking classes","student","high",C,
                   "Paris before wartime departure in 1940; exact dates unknown","documented_prewar",
                   "The biography says she took classes at the Sorbonne during her prewar stay in Paris.",
                   "University of Paris is a historical normalization of the period institution referred to as the Sorbonne. No degree, faculty or employment is claimed.",
                   ("offutt",),location=("Paris",None,"France")),
        ]),
        39: ("Joseph F Kroppy",422,"not_started",0,"probable","needs_identity_review",[],
             "The distinctive exact name appears in 1939 Fordham press, a compatible retrospective education account, and a postwar CIA release. The 1952 record cannot alone establish that the student was the person who joined OSS or supply a first OSS appointment date.",
             "Box 422: verify the applicant’s education history and signed first appointment. Obtain dated records for Lily-Tulip and Seagrams rather than assigning the later employers to the pre-OSS period.",("kroppy-cia",),[
            result("regis","Regis High School of New York City","Secondary school student","student","medium",C,
                   "Class of 1936 according to the obituary","documented_prewar",
                   "The obituary records Joseph F. Kroppy as a 1936 graduate of Regis High School in New York.",
                   "The relation is education, not employment. The index bridge remains probable.",("kroppy-obit",),end="1936",location=("New York","New York","United States")),
            result("fordham","Fordham","Student","student","medium",C,
                   "Contemporary campus newspaper lists class of 1940 on 1 December 1939","documented_prewar",
                   "The Fordham Ram places Joseph F. Kroppy in Fordham’s class of 1940 and names him in a student event.",
                   "The 1939 article is evidence of then-current school affiliation, not proof of degree or of a paid newspaper or university job.",
                   ("ram",),("kroppy-obit","kroppy-cia"),location=("New York","New York","United States")),
        ]),
        45: ("Frank E Kruesi Jr.",422,"not_started",0,"probable","needs_identity_review",["Frank Eugene Kruesi Jr."],
             "The obituary matches both initialized name and suffix and documents wartime Army Signal Corps service. A same-initial Army record exists but the shorter printed field produced no padded match. Neither source securely connects the OSS dossier to the school or defines the university’s relation to the first OSS duty.",
             "Box 422: check full birth year and orders for the Signal Corps unit, then confirm school enrollment and the exact appointment dates. Keep the later civil servant with the same initialized name separate.",("army",),[
            result("union","Union College in Schenectady","Physics student","student","medium",C,
                   "Physics degree reported in 1944; first OSS date unknown","temporal_relation_uncertain",
                   "The obituary reports that Frank Eugene Kruesi Jr. earned his physics degree at Union College in 1944.",
                   "This establishes a schooling lead and degree for the candidate. It does not date the index person’s OSS service or establish an employer.",
                   ("kruesi-obit",),end="1944",location=("Schenectady","New York","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=259,
                    reviewer="Before OSS: documented expo and War Department employment; schooling separated from paid work")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
