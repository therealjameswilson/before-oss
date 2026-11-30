"""Five first-read career and training histories on printed page 242."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1152_page242_katz import REVIEWER

P = "b1152-p242-careers-"
OUT = ROOT / "research/evidence-page242-careers_batch-1152_2026-11-30.json"
KAST = "866205c3-2005-5908-9bc6-2081a24f1169"
KATES = "baa29a22-bc96-50a3-8a0a-8d12b013b6da"
KATNICH = "0e40eebd-6e5a-5c2f-ba60-c188be20d3cf"
KATSIRUBAS = "f3a03d54-2a06-55f2-ad80-444cb0bb918a"
KAUFFMAN = "7dde7f23-fba9-53f5-8427-22ab767754b8"
H = "high_confidence"
ROWS = {
    KAST: (5,393,"Edward R Kast Jr.","2nd Lt"),
    KATES: (10,393,"George N Kates",None),
    KATNICH: (12,393,"Walter J Katnich",None),
    KATSIRUBAS: (21,393,"William P Katsirubas",None),
    KAUFFMAN: (37,394,"Ray F Kauffman",None),
}
MATCH = {
    KAST: ("The indexed Junior suffix, middle initial and Army officer grade distinguish this filing from two adjacent Kast entries. "
           "The 1943 Dartmouth War Directory lists Edward R. Kast Jr. with the Army, and Dartmouth's class memorial names Edward Robert Kast "
           "and identifies its football captain as an Army officer with OSS in China. The Staunton yearbook agrees on the expanded name and nickname."),
    KATES: ("Atwell identifies George N. Kates as the China specialist who went to wartime Chungking with OSS and had previously worked for Paramount. "
            "The State Department memorandum independently identifies his prospective Chungking appointment; a 1944 report cited by Peiss "
            "documents his actual field role. A contemporary newspaper separately records Kates representing Paramount's foreign department."),
    KATNICH: ("The Lodi News-Sentinel memorial gives the same distinctive initialized name and explicitly reports service in OSS in the Burma theater. "
              "The Nebraska education directory independently corroborates the initialized name and the subsequent teaching trajectory, not a prewar job. "
              "An account using a different middle initial is not used to assign a unit or duties."),
    KATSIRUBAS: ("The exact distinctive initialized name agrees with a Navy-veteran obituary and an independently released veterans' association roster. "
                "The latter verifies the name but is postwar; neither source establishes a named OSS transfer. Navy chronology is qualified pending Box 393."),
    KAUFFMAN: ("The NPS study explicitly names Ray F. Kauffman as both the prewar author of Hurricane's Wake and a wartime OSS member. "
              "The Mystic Seaport finding aid independently identifies the circumnavigation and yacht and the contemporary book notice names the author. "
              "A similarly named wartime dentist is not the author in the NPS account."),
}
ACTION = {
    KAST:"Request Box 393 appointment and duty orders; establish the precise Army/OSS sequence and any civilian employment. Keep the other Kast rows separate.",
    KATES:"Request Box 393 hiring papers and IDC appointment and funding records; establish the first OSS date and the 1941–43 interval. Do not treat Paramount as the last employer.",
    KATNICH:"Check the Box 393 work statement, Army training and transfer orders, and Tilden records; distinguish any baseball employer from a reported opportunity.",
    KATSIRUBAS:"Check Box 393 against Navy muster rolls and orders. Confirm the first OSS date, predecessor assignment, and any work after school and before enlistment.",
    KAUFFMAN:"Request Box 394 recruitment statement and the 1941 biographical item in Mystic Seaport's collection 212, box 2, folder 7, for the work immediately before OSS.",
}


def validate_scope(db):
    rows = db.execute("""
        SELECT p.person_id,r.source_row_number,r.box_number,p.display_name,r.rank_raw,p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=242 AND r.source_row_number IN (5,10,12,21,37)
    """).fetchall()
    if set(rows) != {(pid,*r,"not_started") for pid,r in ROWS.items()}:
        raise ValueError("Check immutable row links and current research status")


def build():
    def src(key,*args,**kwargs):
        return dict(source(P+key,*args),**kwargs)

    index,_,_,_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=242",
             locator="Printed p. 242, rows 5, 10, 12, 21 and 37",archival_identifier="RG 226, Entry A1-224, boxes 393–394",
             rights_notes="Full protected fields not reproduced."),
        src("staunton","https://smahistory.com/wp-content/uploads/yearbooks/1939.pdf","The Shrapnel, 1939",
            "Staunton Military Academy","Staunton Military Academy Historical Organization","1939",
            "Printed p. 64, Edward Robert Kast, entered 1938",A),
        src("dartmouth43","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory","Dartmouth War Directory",
            "Dartmouth Alumni Magazine","Dartmouth College","1943-08",
            "Class of 1943 alphabetical listing: Edward R. Kast Jr., AUS",B),
        src("dartmouth-team","https://dartmouthsports.com/sports/2018/8/8/fb-season-by-season-1940-99","Football Season by Season Results: 1940–99",
            "Dartmouth Athletics","Dartmouth College",None,"1942 season, Edward Kast as team captain",B),
        src("dartmouth-mem","https://archive.dartmouthalumnimagazine.com/article/2007/9/1/deaths","Deaths: Edward Robert Kast '43",
            None,"Dartmouth Alumni Magazine","2007-09","Class of 1943 entry, student athletics and Army/OSS service in China",B),
        src("atwell","https://doi.org/10.1017/S002191180005422X","Obituary: George N. Kates (1895–1990)",
            "Pamela Atwell","The Journal of Asian Studies","1990-11",
            "Vol. 49, no. 4, pp. 1014–1015; Paramount, Peking studies and wartime service",C),
        src("amanha","https://hemeroteca-pdf.bn.gov.br/116408/per116408_1929_01072.pdf","A Manhã, June 2, 1929",
            None,"A Manhã; Hemeroteca Digital Brasileira, Biblioteca Nacional","1929-06-02",
            "Film column, Nancy Carroll item; George Kates represents Paramount's foreign department at the studio",C),
        src("frus","https://history.state.gov/historicaldocuments/frus1943China/d132","Memorandum by Mr. William E. DeCourcy, Executive Assistant to the Assistant Secretary of State (Shaw)",
            "William E. DeCourcy","U.S. Department of State, Office of the Historian","1943-11-24",
            "FRUS, 1943, China, document 132, pp. 166–167, IDC listing",
            A,archival_identifier="127.6/358a"),
        src("peiss","https://www.ideals.illinois.edu/items/3893/bitstreams/13767/data.pdf","Cultural Policy in a Time of War: The American Response to Endangered Books in World War II",
            "Kathy Peiss","Library Trends; University of Illinois","2007",
            "Vol. 55, no. 3, p. 379 and note 18; Kates's dated wartime reporting and IDC's OSS relationship",C),
        src("katnich-obit","https://www.legacy.com/us/obituaries/lodinews/name/walter-katnich-obituary?id=21577783","Walter J. Katnich obituary",
            None,"Lodi News-Sentinel","2010-07","Career portion, Tilden Tech, semipro baseball and Army-to-OSS chronology",C),
        src("nebraska","https://govdocs.nebraska.gov/epubs/E2200/D001-194950.pdf","Nebraska Educational Directory, 1949–1950",
            "Nebraska Department of Public Instruction","Nebraska Library Commission digital collection","1949",
            "Scottsbluff staff listing, Walter J. Katnich; postwar identity corroboration only",A),
        src("katsirubas-obit","https://www.legacy.com/us/obituaries/washingtontimes/name/william-katsirubas-obituary?id=24468415",
            "William P. Katsirubas obituary",None,"The Washington Times","2007-10-24",
            "Opening career paragraph, 1938 school graduation and wartime Navy enlistment",C),
        src("katsirubas-afo","https://www.cia.gov/readingroom/docs/CIA-RDP90-00806R000100140088-9.pdf",
            "Association of Former Intelligence Officers: Sixth Annual National Convention",
            "Association of Former Intelligence Officers","CIA FOIA Reading Room",None,
            "Alphabetical roster under Katsirubas; identity context, not an OSS duty roster",A,
            document_number="CIA-RDP90-00806R000100140088-9"),
        src("chambers","https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf","OSS Training in the National Parks and Service Abroad in World War II, chapter 9",
            "John Whiteclay Chambers II","National Park Service","2008",
            "Printed p. 406, note 106; Kauffman's voyage and book, recruitment, and 1944 interview citation",B),
        src("mystic","https://research.mysticseaport.org/coll/coll212/","Gerald W. Mefferd Papers",
            "Gerald W. Mefferd","G. W. Blunt White Library, Mystic Seaport Museum",None,
            "Coll. 212, overview and boxes 1–2; Box 2, folder 7 biographical material not digitized in finding aid",B,
            archival_identifier="Manuscripts Collection 212"),
        src("kirkus","https://www.kirkusreviews.com/book-reviews/a/ray-kauffman/hurricanes-wake-around-the-world-in-a-ketch/",
            "Hurricane's Wake: Around the World in a Ketch",None,"Kirkus Reviews","1940",
            "Contemporary review notice and September 1940 release listing",C),
        src("banker","https://fraser.stlouisfed.org/files/docs/publications/nfr/nwbanker/nwbanker_193809.pdf",
            "The Northwestern Banker, September 1938",None,"The Northwestern Banker; FRASER","1938-09",
            "Printed p. 29, news item identifying Ray Kauffman as a returning yachtsman, not a bank employee",C),
    ]

    def org(tag,name,historical,typ,sector,id=None,aliases=(),city=None,state=None,country="United States",notes=None):
        return dict(key=P+tag,organization_id=id,canonical_name=name,historical_name=historical,aliases=list(aliases),
                    organization_type=typ,sector=sector,city=city,state_or_region=state,country=country,normalization_notes=notes)

    orgs = [
        org("staunton","Staunton Military Academy","Staunton Military Academy","secondary school","academia_and_research",city="Staunton",state="Virginia"),
        org("dartmouth","Dartmouth College","Dartmouth College","university","academia_and_research",
            "1eeeba17-5aa9-51b5-bc38-bc3430cae0ef",("Dartmouth",),"Hanover","New Hampshire",notes="Student status is modeled separately from employment."),
        org("army","United States Army","U.S. Army","military service","military","d302194c-74c0-5a52-9835-94c9b414540c",
            notes="Existing service branch. No more specific unit is inferred."),
        org("paramount","Paramount Pictures","Paramount","motion picture studio","arts_and_culture","95fa3b54-ac96-548a-95a4-f85449c459f4",
            ("Paramount Studios",),notes="The historical studio name as found is preserved; no modern successor substitution is made."),
        org("peking","Peking University","Peking University","university","academia_and_research",city="Peking",country="China",
            notes="Attendance at classes is not employment or evidence of formal degree enrollment."),
        org("tilden","Tilden Technical High School","Tilden High","secondary_school","academia_and_research",
            "60631cd3-f02d-5701-b50e-326b381cb1d2",("Tilden Technical High School","Tilden High"),"Chicago","Illinois",
            notes="The historical school name is preserved. Victor Petchul's relationship is student status, not employment."),
        org("haverhill","Haverhill High School","Haverhill High School","secondary school","academia_and_research",city="Haverhill",state="Massachusetts"),
        org("navy","United States Navy","United States Navy","military service","military","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
    ]

    affiliations, claims = [], []

    def add(pid,tag,org_tag,as_found,rel,role,precision,statement,timing,refs,
            conf="high",quality=B,basis="documented_prewar",kind="other_pre_oss_affiliation",start=None,end=None):
        key=P+tag
        row,box,*_=ROWS[pid]
        ident="probable" if pid==KATSIRUBAS else H
        visibility="published" if conf=="high" else "publish_qualified"
        if rel:
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+org_tag if org_tag else None,
                                     organization_name_as_found=as_found,relationship_type=rel,role_title=role,
                                     occupation=role if kind=="occupation" else None,employer_name_status="named" if rel=="employment" else None,
                                     start_date=start,end_date=end,date_precision=precision,pre_oss_temporal_basis=basis,identity_confidence=ident,
                                     claim_confidence=conf,source_quality=quality,publication_status=visibility,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key if rel else None,claim_type=kind,claim_text=statement,
                           evidence_paraphrase=statement,identity_match_assessment=MATCH[pid],match_notes=MATCH[pid],temporal_assessment=timing,
                           claim_confidence=conf,source_quality=quality,publication_status=visibility,
                           sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 242, row {row}, box {box}"),
                                    *[dict(source_key=P+s,support_type=t) for s,t in refs]]))

    S, CT = "supports", "context_only"
    add(KAST,"staunton-student","staunton","Staunton Military Academy","student","Cadet and student","Entered in 1938; listed in 1939",
        "Edward Robert Kast attended Staunton Military Academy beginning in 1938.",
        "The academy's 1939 yearbook records his entry year. Cadet rank at the school is not U.S. military service.",
        (("staunton",S),("dartmouth-mem",CT)),quality=A,start="1938")
    add(KAST,"dartmouth-student","dartmouth","Dartmouth College","student","Undergraduate; football captain",
        "Undergraduate in the class of 1943; captain in the 1942 season",
        "Kast was a Dartmouth undergraduate and captained its football team in 1942.",
        "Dartmouth records his student period separately from the later China assignment. Exact military entry and first OSS dates are not established.",
        (("dartmouth-team",S),("dartmouth-mem",S),("dartmouth43",CT)),basis="temporal_relation_uncertain")
    add(KAST,"army-path","army","Army of the United States","military_assignment","Army officer; prior unit unknown",
        "Listed with the Army by August 1943; OSS transfer undated",
        "The August 1943 Dartmouth directory lists Kast with the Army; his class memorial identifies later wartime OSS duty in China.",
        "The directory does not specify a prior Army unit, the date of his commission, or whether the listed Army status preceded his first OSS duty.",
        (("dartmouth43",S),("dartmouth-mem",S)),conf="medium",basis="temporal_relation_uncertain")
    add(KATES,"paramount-job","paramount","Paramount","employment","Foreign-department studio representative",
        "Contemporary report in 1929; scholarly account places the role in the late 1920s",
        "Kates worked for Paramount's foreign department as a studio representative in the late 1920s.",
        "The 1929 item describes Kates representing the foreign department; Atwell separately records his Paramount work. No payroll terms, exact end date, or last employer status are established.",
        (("amanha",S),("atwell",S)),quality=C)
    add(KATES,"peking-classes","peking","Peking University","student","Chinese-language and cultural studies; attended classes",
        "During his residence in Peking from 1933 until 1941; class dates unknown",
        "While living in Peking before his wartime work, Kates studied Chinese and attended classes at Peking University.",
        "Atwell records class attendance and independent research, not a degree program, an employing institution, or a salary.",
        (("atwell",S),),conf="medium",quality=C)
    add(KATES,"idc-bridge",None,None,None,None,None,
        "Kates was named to succeed the Interdepartmental Committee representative in Chungking in late 1943 and is documented reporting from China in 1944.",
        "This corroborates wartime work associated with OSS. The memo reports a planned succession and does not establish a distinct pre-OSS employer, first appointment date, or paymaster.",
        (("frus",S),("peiss",S),("atwell",CT)),quality=A,kind="identity",basis="temporal_relation_uncertain")
    add(KATNICH,"tilden-student","tilden","Tilden Tech High School","student","High-school student",
        "Graduation reported in 1942",
        "Katnich's memorial reports that he graduated from Tilden Tech High School in Chicago in 1942, before Army enlistment.",
        "The retrospective source establishes an education lead and the sequence it reports; a school register has not been checked.",
        (("katnich-obit",S),("nebraska",CT)),conf="medium",quality=C,end="1942")
    add(KATNICH,"baseball",None,None,"unknown","Semiprofessional baseball player",
        "Reported 1939–1942; no employment dates",
        "Katnich's memorial reports that he played semiprofessional baseball before Army enlistment.",
        "The account names a prospective Class D opportunity, not a team that employed him. No salary, team, contract or occupation immediately before OSS is established.",
        (("katnich-obit",S),),conf="medium",quality=C,kind="occupation",start="1939",end="1942")
    add(KATNICH,"army-training","army","Army","military_assignment","Army enlistee; training before overseas service",
        "Enlistment reported after school; exact date, unit and first OSS orders not reviewed",
        "Katnich's memorial places Army enlistment and training before overseas service, where it reports OSS duty.",
        "The retrospective chronology does not establish his first OSS date or a single immediate predecessor unit. No precise camp or grade is asserted.",
        (("katnich-obit",S),),conf="medium",quality=C,basis="temporal_relation_uncertain")
    add(KATSIRUBAS,"haverhill-student","haverhill","Haverhill High School","student","High-school student","Graduation reported in 1938",
        "The same-name Navy veteran's obituary reports graduation from Haverhill High School in 1938.",
        "The school is not an employer. The obituary and later professional roster do not date the transition into OSS; the link remains qualified.",
        (("katsirubas-obit",S),("katsirubas-afo",CT)),conf="medium",quality=C,end="1938")
    add(KATSIRUBAS,"navy-path","navy","U.S. Navy","military_assignment","Wartime enlistee",
        "Wartime enlistment; exact date and OSS transition not verified",
        "The same-name veteran's obituary reports wartime Navy enlistment.",
        "The later Navy team named there is not treated as an immediate predecessor to OSS. Do not infer the sequence or a specific former unit without dated orders.",
        (("katsirubas-obit",S),("katsirubas-afo",CT)),conf="medium",quality=C,basis="temporal_relation_uncertain")
    add(KAUFFMAN,"author",None,None,"unknown","Author",
        "Hurricane's Wake published in 1940; no continuous job dates",
        "Ray F. Kauffman authored the account of his circumnavigation, Hurricane's Wake, published in 1940.",
        "The NPS chronology places publication before OSS service. Macmillan is the book's publisher; the sources do not establish employment, a contract type, or that authorship was his final civilian role.",
        (("chambers",S),("kirkus",S),("mystic",CT)),kind="occupation",start="1940")
    add(KAUFFMAN,"voyage",None,None,None,None,None,
        "Before OSS, Kauffman circumnavigated aboard his own ketch, Hurricane, in the 1930s.",
        "The voyage is independently documented by the Mefferd finding aid and contemporary trade reporting. Neither records a wage-paying employer for the voyage.",
        (("chambers",S),("mystic",S),("banker",S)),kind="identity")

    dispositions = {
        KAST:("requires_archival_review",H,5,"Dartmouth wartime class lists and athletics; Staunton yearbook; exact Junior spelling and OSS China branch",
              "Do not copy the neighboring unsuffixed entries or backdate postwar educator roles."),
        KATES:("documented_prewar_employer_found",H,5,"Paramount foreign department; Peking classes; State Department IDC memorandum and wartime publication acquisition",
               "Paramount only earlier; IDC is not a proven immediate predecessor; Brooklyn Museum appointment is postwar."),
        KATNICH:("occupation_only_found",H,3,"Initialized name, Lodi biography, Nebraska school directory and earlier Tilden, baseball and Army chronology",
                 "A differently initialed biography and reported baseball opportunity do not supply a wartime unit or employer."),
        KATSIRUBAS:("needs_identity_review","probable",3,"Exact initialized Haverhill and Navy veteran; CIA Reading Room roster; wartime versus later affiliations",
                   "The later named Navy team and postwar careers do not date a first OSS assignment or identify a pre-service employer."),
        KAUFFMAN:("occupation_only_found",H,5,"Full initialized name; NPS service chronology and contemporary authorship; Mystic Seaport voyage records and trade notice",
                  "Publisher and bank mentioned in biographical context are not shown to employ Ray. The similarly named Navy dentist is not this author."),
    }
    updates, attempts = [], []
    for pid,(status,identity,n,queries,rejected) in dispositions.items():
        row,box,name,_=ROWS[pid]
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=MATCH[pid],research_status=status,
                            archival_review_priority="high" if pid in {KAST,KATSIRUBAS} else "medium",
                            manual_review_required=True,next_action=ACTION[pid]))
        attempts.append(dict(key=P+f"review-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T11:57:30-05:00",completed_at=DATE+"T12:01:30-05:00",
                             query_text=f"Printed p. 242/{row}, Box {box}, {name}; {queries}.",
                             query_variant_type="exact_name_and_historical_career",outcome="source_reviewed",sources_reviewed=n,
                             research_notes=MATCH[pid],rejection_reasons=rejected,next_action=ACTION[pid],research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        validate_scope(db)
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
