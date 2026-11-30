"""Save documentary pre-OSS careers for Kimm, Kiley and Kilby."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1159-p249-doc-"
OUT = ROOT / "research/evidence-page249-documentary_batch-1159_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1159_page249_documentary.csv"
REVIEWER = "Before OSS evidence review: page 249 documentary careers"
TSHA = "https://www.tshaonline.org/handbook/entries/kilby-jack-st-clair"
TCLF = "https://www.tclf.org/daniel-urban-kiley-biography"
ENGLAND = "https://historicengland.org.uk/listing/the-list/list-entry/1467759"
NPS = "https://irma.nps.gov/DataStore/DownloadFile/581641#page=41"
COURT = "https://law.justia.com/cases/federal/appellate-courts/F2/263/773/315555/"
USC = "https://oac.cdlib.org/findaid/ark:/13030/c8mk6md2"
KILBY_ORAL_POINTER = "https://conservancy.umn.edu/handle/11299/107410"
KILEY_PAPERS_POINTER = "https://hollisarchives.lib.harvard.edu/catalog/des00008"
CASES = {
    2: ("fe885aa8-c803-5a41-9284-ade850c9b0f5", "Jack S Kilby", 403, "requires_archival_review",
        "The initialized name and full, nonshared field agree with the Army Reserve card; only one of the four Army given/surname entries is initialized S. The Handbook of Texas independently identifies Jack St. Clair Kilby and connects his Army Signal Corps training to recruitment into OSS.",
        "Check the exact period and orders in Box 403 and the Charles Babbage Institute interview. Keep December 1942 Reserve registration distinct from the published June 1943 active-duty narrative.",
        "Jack S. Kilby / Jack St. Clair Kilby; Army Reserve, prior attendance, institutional biography and oral-history catalog"),
    5: ("b784e1ea-e8f5-5356-a937-f4fdb9a9e89c", "Daniel U Kiley", 403, "documented_prewar_employer_found",
        "The Cultural Landscape Foundation's biography expands the distinctive name to Daniel Urban Kiley, ties him to the wartime OSS design staff, and independently matches the institutional chronology. Historic England also identifies the architect and OSS service. The short index field did not give a separate Army confirmation.",
        "Consult Box 403 and the Harvard Kiley papers for the first Army and OSS dates, contemporary office records and dates of the National Park Service and Housing Authority positions.",
        "Daniel U. Kiley / Daniel Urban Kiley; preservation reports, professional chronology, employment and Harvard papers catalog"),
    33: ("0b341019-b397-51ab-913b-f2a5df84fc03", "Diamond Kimm", 404, "verified_employer_found",
        "A published federal opinion identifies the distinctive Diamond Kimm and summarizes signed employment records and testimony explicitly dating OSS service. The USC Korean Heritage Library collection independently identifies Diamond Kimm and wartime OSS service; this does not rely on a similar Kim spelling.",
        "Use Box 404 or hearing Exhibit 10 to confirm the exact day he entered OSS and reconcile the discrepant months at Berg Metals. Do not treat his Lockheed application as employment.",
        "Diamond Kimm; federal reporter, signed work chronology summarized in court and University of Southern California archive"),
}


def build(db, comparison, census, started, completed):
    fingerprint = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != fingerprint or (
        census["payload_sha256"],census["army_records_audited"]) != fingerprint or census["source_page"] != 249:
        raise ValueError("Use the pinned page 249 comparisons and census.")
    compared = {r["row"]:r for r in comparison["rows"] if r["page"]==249}
    counts = census["counts_by_printed_row"]
    if counts["2"] != {"middle_agrees":1,"middle_absent":3} or counts["5"] != {"middle_differs":3,"middle_agrees":1}:
        raise ValueError("Index-name corroboration changed.")
    hit, = compared[2]["matches"]
    if (compared[2]["comparison_basis"], compared[2]["shared_identifier"], hit["name_alignment"],
        hit["army_entry_date_code"],hit["civilian_occupation_code"],hit["private_card_context"]["layout"]) != (
        "exact_eight_digit",False,"name_agrees","121242","992","enlisted_reserve_corps"
    ) or compared[5]["comparison_basis"]!="seven_digit_zero_padded_lead" or compared[5]["matches"]:
        raise ValueError("Army comparison or Reserve layout changed.")
    index,army,tech,codebook = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=249",locator="Printed p. 249, Boxes 403–404"),
        dict(army,key=P+"armybulk",locator="12 Dec 1942 Enlisted Reserve Corps card, protected field withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, ordinary and Reserve card date/occupation layouts"),
        dict(codebook,key=P+"codes",locator="PDF image 304, student category 9-92"),
        source(P+"tsha",TSHA,"Jack St. Clair Kilby: Pioneer of the Integrated Circuit","Russell Stites","Texas State Historical Association",None,
               "Early life, University of Illinois, Army Signal Corps and OSS recruitment",B),
        source(P+"tclf",TCLF,"Daniel Urban Kiley Biography",None,"The Cultural Landscape Foundation","2024-03-05",
               "Early career: caddying, apprenticeship, Harvard, federal agencies, private office, Army and OSS",B),
        source(P+"historic",ENGLAND,"Landscape at Cummins Engine Factory, Darlington, Morton Palms",None,"Historic England",None,
               "Listing 1467759, History, Kiley’s prewar workplaces and OSS service",A),
        source(P+"burlington",NPS,"Modern Architecture Survey",None,"National Park Service, document repository","2011",
               "PDF image 41, Daniel Urban Kiley; named federal job and differing service-date summary",B),
        source(P+"court",COURT,"Kimm v. Hoy, 263 F.2d 773","U.S. Court of Appeals for the Ninth Circuit","Federal Reporter, Second Series (Justia transcript)","1959",
               "Employment chronology, 1950–51 hearing Exhibit 10; signed 7 Feb 1944 application and work sequence",A),
        source(P+"usc",USC,"Kimm (Diamond) collection on, 1933–early 1960s",None,"University of Southern California Korean Heritage Library",None,
               "Scope and content / Biographical and historical; USC and wartime OSS identity",B),
    ]
    org_specs = [
        ("golf","Charles River Country Club","country club","arts_and_culture",None,"Massachusetts"),
        ("manning","Warren Manning’s landscape practice","landscape architecture practice","business_and_industry","Cambridge","Massachusetts"),
        ("harvard","Harvard Graduate School of Design","university school","academia_and_research","Cambridge","Massachusetts"),
        ("usha","United States Housing Authority","federal housing agency","federal_government","Washington","District of Columbia"),
        ("ck","C. & K. Company","produce supplier","business_and_industry","Whittier","California"),
        ("berg","Berg Metals Company","metals company","business_and_industry","Los Angeles","California"),
        ("triplett","Triplett & Barton","business","business_and_industry",None,None),
        ("mines","Colorado School of Mines","university","academia_and_research","Golden","Colorado"),
    ]
    orgs = [dict(key=P+t,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,
                 city=city,state_or_region=region,country="United States") for t,n,kind,sector,city,region in org_specs]
    for word, note in (("manning","The biographies identify the practitioner and his office, not a separately incorporated firm."),
                       ("berg","The court’s exhibit summary also uses ‘Berg Metals Corp.’ for the earlier work."),
                       ("usha","United States Public Housing Authority is the wording used in the TCLF biography.")):
        next(r for r in orgs if r["key"]==P+word)["normalization_notes"]=note
    # Carry forward existing historical names and metadata without overwriting them.
    fields=("organization_id","canonical_name","historical_name","aliases_json","organization_type",
            "sector","city","state_or_region","country","active_dates","normalization_notes")
    for tag,oid in (("illinois","190e4f75-64f8-5ea9-aac2-b620b3a8f195"),
                    ("signal","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91"),
                    ("parks","46c9e5c6-dd04-5ab8-ba4d-b4c9f4aa6165"),
                    ("uscorg","3a1936cb-bf94-5240-a045-2377eae7ed4d")):
        existing, = db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(oid,)).fetchall()
        org = dict(zip(fields,existing))
        org["aliases"]=json.loads(org.pop("aliases_json"))
        orgs.append(dict(key=P+tag,**org))
    records,attempts,affiliations,claims = {},[],[],[]
    for row,(pid,name,box,status,identity,action,query) in CASES.items():
        actual, = db.execute("""
            SELECT p.person_id,p.display_name,r.box_number,p.research_status,r.source_record_id
            FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE r.source_page=249 AND r.source_row_number=?
        """,(row,)).fetchall()
        if actual[:4]!=(pid,name,box,"not_started"):
            raise ValueError(f"Check indexed row {row}.")
        records[row] = actual[4]
        pointer = (" Oral-history transcript download unavailable; catalog inspected." if row==2 else
                   " Harvard finding-aid pointer retained; original papers not inspected." if row==5 else
                   " The Lockheed form is an application, not employment; Kaiser and printing work reported after OSS are excluded.")
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"Printed p. 249/{row}, Box {box}: {query}.",
            query_variant_type="documentary_chronology",outcome="source_reviewed",
            sources_reviewed={2:6,5:4,33:3}[row],research_notes=identity+pointer,rejection_reasons=pointer.strip(),
            next_action=action,research_agent_version=P+"v1"))
    if (compared[2]["source_record_id"],compared[5]["source_record_id"]) != (records[2],records[5]):
        raise ValueError("The compared index records changed.")
    candidate, = db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
          AND json_extract(evidence_json,'$.source_record_id')=?
          AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(CASES[2][0],records[2],hit["record_ordinal"])).fetchone()
    decisions=[(candidate,"accepted",CASES[2][4])]

    def add(row, tag, title, relation, org, as_found, start, end, precision, text, timing, sources, *,
            tier=B, confidence="high", basis="documented_prewar", immediate=False, civilian=False, extra_context=()):
        person,_,box,_,identity,_,_ = CASES[row]
        key=P+f"{row}-{tag}"
        publish="published" if confidence=="high" else "publish_qualified"
        affiliations.append(dict(key=key,person_id=person,organization_key=P+org if org else None,
            organization_name_as_found=as_found,role_title=title,occupation=title,relationship_type=relation,
            start_date=start,end_date=end,date_precision=precision,immediate_pre_oss=immediate,last_civilian_pre_service=civilian,
            pre_oss_temporal_basis=basis,identity_confidence="high_confidence",claim_confidence=confidence,
            source_quality=tier,publication_status=publish,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=person,affiliation_key=key,
            claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
            claim_text=text,evidence_paraphrase=text,identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=timing,claim_confidence=confidence,source_quality=tier,publication_status=publish,sources=[
                dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 249, row {row}, Box {box}"),
                *[dict(source_key=P+s) for s in sources],
                *[dict(source_key=P+s,support_type="context_only") for s in extra_context]]))

    add(2,"college","Engineering student","student","illinois","University of Illinois","1941","1943","Attendance through sophomore year; completed degree after the war",
        "Kilby studied at the University of Illinois before wartime active duty.",
        "The institutional biography places him in college from after high school in 1941 through the end of his sophomore year, and the 12 December 1942 Reserve card records student status. Neither is employment.",
        ("tsha","armybulk","codes"),extra_context=("tech",))
    add(2,"signal","Army Signal Corps trainee","military_assignment","signal","U. S. Army Signal Corps","1943-06",None,"Joined on active duty in June 1943 per biography; transfer date unknown",
        "The Handbook of Texas describes recruitment into OSS during Kilby’s Army Signal Corps training.",
        "The source describes the pre-OSS assignment explicitly. December 1942 Reserve registration is separate from the reported June 1943 active-duty chronology; the exact OSS transfer date is unknown.",
        ("tsha",),basis="explicit_immediate",immediate=True,extra_context=("armybulk","tech"))
    add(5,"golf","Golf caddie","employment","golf","Charles River Country Club",None,None,"Early job; exact year not specified",
        "Kiley recalled working as a caddie at the Charles River Country Club.",
        "TCLF names the club in its account of his early work; Historic England corroborates school-age caddying without naming a club. It was earlier work, not his final civilian job.",
        ("tclf",),confidence="medium",extra_context=("historic",))
    add(5,"manning","Landscape apprenticeship","professional_affiliation","manning","Warren Manning","1932","1936","Start year and four-year duration reported",
        "Kiley began a four-year apprenticeship in Warren Manning’s landscape office in 1932.",
        "Biographies establish the apprenticeship and its early chronology, not payroll details or his last employer.",
        ("tclf","burlington","historic"))
    add(5,"harvard","Landscape architecture student","student","harvard","Harvard University","1936","1938","Attendance years; no degree entered",
        "Kiley studied landscape architecture at Harvard from 1936 to 1938.",
        "TCLF says he left without graduating; the Burlington report calls his departure a graduation. The shared fact is attendance, so no graduation is claimed.",
        ("tclf","historic","burlington"))
    add(5,"parks","Landscape planning work","employment","parks","National Park Service",None,None,"Brief, after leaving Harvard; exact dates unknown",
        "Kiley worked briefly for the National Park Service in Concord, New Hampshire.",
        "The institutional biographies place the Park Service job after Harvard and before the federal housing work, with no precise appointment or departure date.",
        ("tclf","historic"))
    add(5,"housing","Associate Town Planning Architect","employment","usha","United States Housing Authority",None,None,"After Harvard and the Park Service; exact dates unknown",
        "Kiley worked for the United States Housing Authority before Army and OSS service.",
        "The employment and earlier sequence agree across the biographies; the Burlington survey gives the planning title. Publication does not treat it as the last role because of the separately documented own practice.",
        ("tclf","historic","burlington"))
    add(5,"practice","Landscape design practice","self_employment",None,None,"1942",None,"Office opened in 1942; duration and start-to-service interval unknown",
        "TCLF records that Kiley opened his own landscape practice in Franconia in 1942.",
        "TCLF places Army service from 1943, while the Burlington report describes a 1942–1945 military span. Evidence does not isolate his final pre-service job or exact opening-to-OSS sequence.",
        ("tclf",),confidence="medium",basis="temporal_relation_uncertain",extra_context=("burlington",))
    add(33,"last","Chemist","employment","triplett","Triplett & Barton","1944-02-15","1944-12-30","Exact employment dates; first OSS month January 1945",
        "Kimm worked as a chemist at Triplett & Barton from 15 February to 30 December 1944; the federal record next lists OSS from January 1945.",
        "The published opinion summarizes the hearing record and gives the adjacent dates. This is both the immediate, date-bounded pre-OSS affiliation and the last documented civilian employer; the exact OSS day is not given.",
        ("court",),extra_context=("usc",),tier=A,basis="strongly_date_bounded",immediate=True,civilian=True)
    add(33,"berg","Analytic chemist","employment","berg","Berg Metals Company","1941","1944","Years only; source accounts differ on months",
        "Kimm worked as a chemist at Berg Metals Company before the documented Triplett & Barton employment.",
        "The court summarizes August or September 1941 to January or February 1944; it separately reports Kimm’s signed application as July 1941–January 1944. The employer and years agree, not the exact months.",
        ("court",),extra_context=("usc",),tier=A)
    add(33,"produce","Produce company manager","employment","ck","C. & K. Company","1938-09","1941-07","Years and months from hearing record",
        "Kimm managed the produce supplier C. & K. Company from September 1938 to July 1941.",
        "The opinion’s employment chronology and its discussion of the signed application agree on the employer, role and months. Whittier is identified for this workplace, not a later employer.",
        ("court",),extra_context=("usc",),tier=A)
    for tag, org, name, job, start, end in (
        ("usc-before","uscorg","University of Southern California","Student","1928-09","1935-06"),
        ("mines","mines","Colorado School of Mines","Student","1935-09","1936-08"),
        ("usc-grad","uscorg","University of Southern California","Graduate student","1936-09","1938-08"),
    ):
        add(33,tag,job,"student",org,name,start,end,"Years and months in the signed application as summarized by the court",
            f"Kimm reported {job.lower()} status at {name} from {start} through {end}.",
            "The federal opinion reproduces the period of study from Kimm’s signed 1944 application. Learning or graduation was not reported as employment.",
            ("court",),extra_context=("usc",),tier=A)
    updates=[dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,research_status=status,
                  manual_review_required=True,archival_review_priority="medium",next_action=action)
             for pid,_,_,status,identity,action,_ in CASES.values()]
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,value,note,REVIEWER,bundle["bundle_version"]) for cid,value,note in decisions)
