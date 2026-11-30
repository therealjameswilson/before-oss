"""Record page 252's period school evidence and date-bounded civilian leads."""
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

P = "b1162-p252-doc-"
OUT = ROOT / "research/evidence-page252-documentary_batch-1162_2026-11-30.json"
REVIEWER = "Before OSS evidence review: period music yearbooks, tax and shipping, and zoology"
LINK = "https://www.digifind-it.com/princetonday/data/Publications/The%20Link/"
OSS = "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=71"
JHU = "https://aspace.library.jhu.edu/repositories/4/resources/1373"
IGUCHI = "https://dept.sophia.ac.jp/is/amecana/en/wp-content/uploads/2018/09/16-2_Haruo_Iguchi.pdf"
SOLEY = "https://device.report/m/e9158badfd31ef45c1f1ef2e1c1562f9d4b35b7710bdd77b93b5c3583dccb029"
ACADEMY = "https://researcharchive.calacademy.org/research/library/special/shapoval.htm"
GSA = "https://rock.geosociety.org/net/documents/gsa/memorials/v18/Kleinpell-RM.pdf#page=2"
WYOMING = "https://www.uwyo.edu/ahc/_files/pdffa/09383.pdf#page=3"

PEOPLE = {
    23: ("Frances A Kleeman", "8415291e-4275-5682-a35d-c04409c985b8"),
    26: ("Max Kleiman", None),
    35: ("Dariel S Kleinpell", "8af197e0-5ebd-5e5c-bb2e-aec1b63fa9cc"),
}


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=252",
             archival_identifier="RG 226, Entry A1-224, Box 410",locator="Printed p. 252, rows 23, 26 and 35"),
        source(P+"link41",LINK+"1941-Jun.pdf#page=56","The Link, June 1941", "Students of Miss Fine’s School",
               "Miss Fine’s School / Princeton Day School archives", "1941-06",
               "Printed p. 54 (PDF image 56), Glee Club Notes: Frances Kleeman led the group", C),
        source(P+"link45",LINK+"1945-Jun.pdf#page=37","The Link, June 1945", "Students of Miss Fine’s School",
               "Miss Fine’s School / Princeton Day School archives", "1945-06",
               "Printed p. 35 (PDF image 37), School Notes: replacement conductor and O.W.I. overseas reference", C),
        source(P+"link49",LINK+"1949-Jun.pdf#page=34","The Link, June 1949", "Students of Miss Fine’s School",
               "Miss Fine’s School / Princeton Day School archives", "1949-06",
               "PDF image 34: named Frances A. Kleeman as postwar glee-club director", C),
        source(P+"society",OSS,"The OSS Society Journal, summer/fall 2010", None,
               "The OSS Society", "2010", "Printed p. 69 (PDF image 71), Frances A. Kleeman obituary", B),
        dict(source(P+"hopkins",JHU,"Frances Alice Kleeman papers", "Peabody Archives",
               "Arthur Friedheim Library, Johns Hopkins University", None,
               "PIMS.0102, collection biographical note and scope; music teaching and wartime translating", B),
             archival_identifier="PIMS.0102"),
        source(P+"successor","https://www.pds.org/who-we-are/roots-of-excellence","Roots of Excellence",None,
               "Princeton Day School",None,"School history: Miss Fine’s School merged with Princeton Country Day School in 1965",B),
        source(P+"iguchi",IGUCHI+"#page=4","An Unfinished Dream: Yoshisuke Ayukawa’s Economic Diplomacy Toward the U.S., 1937–1940",
               "Haruo Iguchi","The Journal of American and Canadian Studies, Sophia University",None,
               "Vol. 16, printed pp. 24–25, PDF images 4–5; N.Y.K. consultancy and work at Kamerman & Witkin",C),
        source(P+"soley",SOLEY,"Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley",
               "Praeger", "1989", "Notes to OSS in Asia, n. 13, citing Elizabeth McDonald’s Undercover Girl, pp. 12–13: Captain Max Kleiman",C),
        source(P+"ndl","https://ndlsearch.ndl.go.jp/file/rnavi/kensei/aikawayoshisuke/index_aikawayoshisuke.pdf#page=3",
               "Yoshisuke Ayukawa Papers: detailed table of contents",None,"National Diet Library, Japan",None,
               "PDF image 3: overseas correspondence group 517; Iguchi identifies files in subgroup 517.2",A),
        source(P+"academy",ACADEMY,"Shapovalov Collection",None,"California Academy of Sciences",None,
               "Embryology Class, Hopkins Marine Station, Summer 1930; names Dariel Shively in the photo identification",B),
        source(P+"gsa",GSA,"Memorial to Robert Minssen Kleinpell",None,"Geological Society of America",None,
               "PDF image 2: identifies Dariel Shively as Stanford zoology student and links the Kleinpell surname",B),
        source(P+"wyoming",WYOMING,"Robert M. Kleinpell Collection",None,"American Heritage Center, University of Wyoming",None,
               "Collection 9383, PDF image 3: Dariel Shively’s name and wartime family chronology, no personal employer",B),
    ]
    orgs = [
        dict(key=P+"fine",canonical_name="Miss Fine’s School",historical_name="Miss Fine’s School",
             aliases=["Miss Fine's School","Miss Fine's"],organization_type="independent school",sector="academia_and_research",
             city="Princeton",state_or_region="New Jersey",country="United States",active_dates="1899–1965",
             normalization_notes="Historically separate school; merged with Princeton Country Day School to form Princeton Day School in 1965."),
        dict(supplied_organization(db,"barnard","2fccdad1-6dea-523a-9ba5-4a9c954dda43","Barnard College"),key=P+"barnard"),
        dict(supplied_organization(db,"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5","Columbia University"),key=P+"columbia"),
        dict(supplied_organization(db,"owi","b685a211-98e3-5936-bd79-4f9b9438bff0","Office of War Information"),key=P+"owi"),
        dict(supplied_organization(db,"stanford","63b7b9f4-ee2a-51b3-b83a-d483901bdc38","Stanford University"),key=P+"stanford"),
        dict(key=P+"nyk",canonical_name="Nippon Yūsen Kaisha",historical_name="Nippon Yūsen Kaisha", aliases=["N.Y.K.","NYK"],
             organization_type="shipping company", sector="business_and_industry", country="Japan",
             normalization_notes="Iguchi uses N.Y.K. for the 1933 shipping consultancy. Consulting does not establish payroll employment."),
        dict(key=P+"tax",canonical_name="Kamerman & Witkin",historical_name="Kamerman & Witkin",
             organization_type="tax consulting firm",sector="finance_and_banking",city="New York",
             state_or_region="New York",country="United States",
             normalization_notes="Iguchi’s historical firm name; title and terms of the person’s association are unspecified."),
    ]
    claims, affiliations, updates, attempts = [], [], [], []
    for row, (name, wanted_id) in PEOPLE.items():
        pid, display, status, number, box = db.execute("""
            SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.box_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=252 AND s.source_row_number=?
        """,(row,)).fetchone()
        if (display,status,number,box)!=(name,"not_started",0,410) or (wanted_id and wanted_id!=pid):
            raise ValueError(f"Unexpected starting entry on page 252, row {row}.")
        if row==23:
            # The agency conflict does not dispute the independent period
            # school evidence. Keep it on its own claim, not the profile status.
            certainty, outcome, variants = "high_confidence", "documented_prewar_employer_found", ["Frances Alice Kleeman"]
            identity = ("The exact indexed name Frances A. Kleeman matches the OSS Society’s specific wartime obituary and "
                        "the school’s full-initial postwar account. Peabody identifies the same music educator and wartime translator.")
            action = ("Box 410: obtain the first appointment and overseas orders; compare Office of War Information staff or travel records "
                      "against OSS service. Ask the school for the initial appointment and the last pre-service term.")
            note = ("The 1941 school yearbook establishes earlier music work. The 1945 yearbook and the OSS Society obituary name "
                    "different wartime agencies; their accounts may describe distinct appointments, but neither fixes an intervening OWI role.")
            query = "1941, 1945 and 1949 Miss Fine’s yearbooks; OSS Society; Peabody; academy history; exact wartime and employment searches."
            records = [
                ("fine","Miss Fine’s School","Music teacher and glee-club director","employment","high","published",C,None,None,
                 "Documented in the 1940–41 school year; first and final appointment dates unknown","documented_prewar",
                 "The June 1941 school yearbook names Frances Kleeman as director of its glee club.",
                 "Peabody confirms teaching at Miss Fine’s. The contemporary school yearbook establishes the role by June 1941, before reported 1944 OSS work; continuous service or the exact final job is not proven.",
                 ("link41","hopkins"),("link49","society","successor")),
                ("barnard","Barnard College","Music undergraduate","student","high","published",B,None,"1938",
                 "Degree year","documented_prewar","The OSS Society obituary dates Kleeman’s music bachelor’s degree at Barnard to 1938.",
                 "The 1938 degree is earlier than reported OSS service and is not employment.",("society",),("hopkins",)),
                ("columbia","Columbia University","Graduate music student","student","high","published",B,None,"1940",
                 "Degree year","documented_prewar","The OSS Society obituary dates Kleeman’s Columbia music master’s degree to 1940.",
                 "This is degree evidence before reported OSS service; it does not establish a university job.",("society",),("hopkins",)),
                ("owi","O.W.I.","Reported overseas affiliation","government_assignment","conflicting","conflicting",C,None,None,
                 "Reported June 1945; service dates and sequence unconfirmed","temporal_relation_uncertain",
                 "Miss Fine’s June 1945 yearbook says that its former conductor Miss Kleeman went overseas with O.W.I.",
                 "The OSS Society independently places her with OSS in 1944–45. The sources may refer to different records or assignments; the order, nature of any OWI role, and precise OSS start are unverified.",
                 ("link45",),("hopkins",)),
            ]
        elif row==26:
            certainty, outcome, variants = "probable","needs_identity_review",[]
            identity = ("Soley cites wartime colleague Elizabeth McDonald for an OSS Captain Max Kleiman; scholarship also describes "
                        "OSS work under the longer Maxwell Kleiman name. The unnumbered index entry has no independent ID or grade; the link is probable, not established.")
            action = ("Box 410: compare the signed Max/Maxwell name, civilian employment statement and recruitment date. "
                      "Check National Diet Library Ayukawa Papers subgroup 517.2 against the signed name and any agency correspondence.")
            note = ("Iguchi places Maxwell Kleiman with a tax consultancy and records 1933 consulting for N.Y.K. "
                    "No employment by the firms he contacted on behalf of other parties is inferred.")
            query = "Max and Maxwell Kleiman; wartime exact-name publication, Japanese archival study and NDL catalogue, earlier firms and consultancy."
            records = [
                ("nyk","N.Y.K.","Consultant","professional_affiliation","medium","publish_qualified",C,None,None,
                 "Consulting documented for 1933; duration unknown","documented_prewar",
                 "Iguchi dates Maxwell Kleiman’s consulting work for the shipping company N.Y.K. to 1933.",
                 "1933 precedes OSS formation. The relationship appears as consulting; no employment contract or tenure is established.",
                 ("iguchi",),("soley","ndl")),
                ("tax","Kamerman & Witkin","Tax-consulting firm association","professional_affiliation","medium","publish_qualified",C,None,None,
                 "Earlier career before end of 1930s; dates and title unknown","documented_prewar",
                 "Iguchi describes Maxwell Kleiman working under David Kamerman at the New York tax firm Kamerman & Witkin.",
                 "This is an earlier career association; title, remuneration, exact tenure and final pre-OSS employer are not established. Other firms in the negotiations are not attributed as employers.",
                 ("iguchi",),("soley","ndl")),
            ]
        else:
            certainty,outcome,variants = "probable","needs_identity_review",[]
            identity = ("The indexed married name and S. agree with the documented Dariel Shively Kleinpell, whose maiden name is "
                        "supported by two institutions. The unusual match is plausible but no first OSS posting or signed file ties the civilian record to this filing.")
            action = ("Box 410: confirm Dariel Shively as the signed name and first OSS engagement date; compare the Stanford "
                      "student files and any marine station personnel records for duties beyond the class enrollment.")
            note = ("The contemporary class photograph and GSA account establish student status for the candidate. "
                    "Her husband’s geological employment is not her employment; no marine-station payroll evidence was verified.")
            query = "Dariel S. Kleinpell, Dariel Shively and Jerry Shively; contemporary photo finding aid, GSA memorial, Wyoming archives and work discovery."
            records = [
                ("stanford","Stanford University, Hopkins Marine Station","Zoology student; embryology class","student","medium","publish_qualified",B,None,None,
                 "Photographed in summer 1930; exact enrollment dates unknown","documented_prewar",
                 "A California Academy of Sciences finding aid identifies Dariel Shively in Hopkins Marine Station’s 1930 embryology class.",
                 "The class establishes a prewar institutional affiliation for the likely match. It does not establish a degree, paid work, or wartime assignment.",
                 ("academy","gsa"),("wyoming",)),
            ]
        doc_keys = {"index"}
        for org, as_found, role, relationship, grade, pub, quality, start, end, precision, basis, statement, timing, supports, context in records:
            key = P+f"{row}-"+org
            doc_keys.update((*supports,*context))
            affiliations.append(dict(key=key, person_id=pid, organization_key=P+org, organization_name_as_found=as_found,
                role_title=role, relationship_type=relationship,start_date=start,end_date=end,date_precision=precision,
                city="Princeton" if org=="fine" else None,
                state_or_region="New Jersey" if org=="fine" else None,
                country="United States" if org=="fine" else None,
                pre_oss_temporal_basis=basis,identity_confidence=certainty,claim_confidence=grade,
                source_quality=quality,publication_status=pub,research_notes=timing))
            cites = [dict(source_key=P+x) for x in supports] + [dict(source_key=P+x,support_type="context_only") for x in context]
            if org=="owi":
                cites.append(dict(source_key=P+"society",support_type="contradicts"))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,
                temporal_assessment=timing,source_quality=quality,claim_confidence=grade,publication_status=pub,sources=cites))
        updates.append(dict(person_id=pid,identity_status=certainty,identity_evidence=identity,name_variants=variants or None,
            research_status=outcome,manual_review_required=True,archival_review_priority="high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"{name}; {query}",
            query_variant_type="historical_work_and_identity_review",outcome="source_reviewed",sources_reviewed=len(doc_keys),
            research_notes=note,rejection_reasons="No unqualified immediate affiliation is supportable.",next_action=action,
            research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(doc,access_date=DATE) for doc in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
