"""Save three page 257 documentary reviews and cross-reference the Coster filing."""
from argparse import ArgumentParser
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1167-p257-open-"
OUT = ROOT / "research/evidence-page257-opening_batch-1167_2026-11-30.json"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=257",
             archival_identifier="RG 226, Entry A1-224, Boxes 417–418",locator="Printed p. 257"),
        source(P+"obit","https://www.legacy.com/us/obituaries/nytimes/name/frances-kornbluth-obituary?id=52145038",
               "Frances Kornbluth Obituary",None,"The New York Times","2014",
               "Opening paragraphs, initialized and expanded name, 1940 music degree and wartime OSS employment",C),
        source(P+"brooklyn","https://www.brooklyn.edu/wp-content/uploads/MAG-4.1.pdf#page=22",
               "Brooklyn College Magazine",None,"Brooklyn College",None,
               "PDF image 22, In Memoriam; Frances Schachter Kornbluth, class of 1940",B),
        source(P+"houey","https://senate.universityofcalifornia.edu/_files/inmemoriam/html/HueyLouisKostanick.htm",
               "Huey Louis Kostanick","William A. V. Clark and Tom L. McKnight","University of California Academic Senate",None,
               "Educational and war service paragraphs; two named degrees; first civilian OSS period before Army service",B),
        source(P+"yearbook","https://upload.wikimedia.org/wikipedia/commons/3/39/Southern_campus_%28IA_southerncampus1947univ%29.pdf#page=55",
               "Southern Campus, volume 28",None,"University of California, Los Angeles (digitized copy)","1947",
               "PDF image 55, faculty profile confirms earlier OSS assignment, not the original appointment date",C),
        dict(idx,key=P+"coster-index",stable_url=idx["stable_url"]+"#page=94",
             archival_identifier="RG 226, Entry A1-224, Box 147",locator="Printed p. 94, separate row 23 for Melvin Coster"),
        source(P+"museumsport","https://muzejsporta.si/2025/10/01/milos-kosec/","Miloš Kosec",None,
               "Muzej športa (Slovenian Sports Museum)","2025-10-01",
               "Opening career paragraphs, explicitly prewar education in Belgrade and later wartime allied training",B),
        source(P+"ljubljana","https://www.fakultetazasport.si/o-fakulteti/fakulteta/zgodovina-fs/",
               "Zgodovina FŠ",None,"University of Ljubljana, Faculty of Sport",None,
               "Historical opening; confirms the school in Belgrade, not an enrollment record for Kosec",B),
        source(P+"torkar","https://zdjp.si/wp-content/uploads/2015/09/torkar1.pdf#page=5",
               "Prispevek k razumevanju medvojnega delovanja ameriškega častnika [research on John Blatnik]","Blaž Torkar",
               "Acta Histriae","2010","Volume 18, no. 3, PDF image 5; Kosec joined the 1st Overseas Brigade before OSS training",C),
        source(P+"torkar-alias","https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=113",
               "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji (1943–1945)","Blaž Torkar",
               "University of Primorska (public copy)","2010","PDF image 113, explicit Melvin Coster / Miloš Kosec correspondence",C),
    ]
    orgs = [dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("brooklyn","8f419f2a-9478-5d6d-944c-1949855cf8c5","Brooklyn College"),
        ("pitt","5122f792-21b7-5a1f-9aee-db92c58f1dc7","University of Pittsburgh"),
        ("clark","340698d7-b22b-5bc1-9bb7-c76f949fa36e","Clark University"),
    )]
    orgs.extend([
        dict(key=P+"belgrade",canonical_name="School of Physical Education (Belgrade)",historical_name="Škola za telesno vaspitanje",
             aliases=["Višja šola za telesno vzgojo v Beogradu"],organization_type="school",sector="academia_and_research",
             city="Belgrade",country="Kingdom of Yugoslavia",normalization_notes="Record the period school rather than the later university faculty."),
        dict(key=P+"brigade",canonical_name="1st Overseas Brigade (Yugoslav Partisans)",
             historical_name="1. prekomorska brigada",organization_type="military unit",sector="military",
             country="Yugoslavia",normalization_notes="The historical Yugoslav unit, not an OSS organization; his initial service in it was in Italy."),
    ])
    cases = {
        3: ("Frances S Kornbluth",417,"not_started",0,"high_confidence","completed",["Frances Schachter Kornbluth"],
            "The obituary explicitly names the wartime Office of Strategic Services and expands the indexed S. Brooklyn College independently records the same name and class of 1940.",
            "Box 417: seek a dated work history between the 1940 degree and first OSS appointment. Later teaching and art are outside the pre-OSS period.",
            (),[
            result("brooklyn","Brooklyn College","Music student","student","high",B,
                "Graduated in 1940, before wartime OSS employment","documented_prewar",
                "Kornbluth received a music degree from Brooklyn College in 1940 before her wartime OSS employment.",
                "Education verified by the college’s alumni record and the obituary; it does not establish paid work or what she did in the intervening years.",
                ("obit","brooklyn"),end="1940",location=("Brooklyn","New York","United States")),
        ]),
        11: ("Milos Kosec",417,"not_started",0,"high_confidence","completed",["Miloš Kosec","Melvin Coster"],
            "Torkar explicitly identifies the OSS member Melvin Coster as Miloš Kosec and describes his wartime sequence. The sports museum independently links the same name to prewar studies and wartime allied training in Italy. Two NARA rows are kept separate for signed folder comparison.",
            "Compare Box 417 Kosec and Box 147 Coster against the original biography and military orders. Keep one set of claims until both folders have been reviewed.",
            ("coster-index",),[
            result("belgrade","Višja šola za telesno vzgojo v Beogradu","Physical education student","student","high",B,
                "The sports museum explicitly places the schooling before World War II","documented_prewar",
                "Kosec studied at the School of Physical Education in Belgrade before World War II.",
                "This is education only. The source does not establish a paid post or exact enrollment dates.",
                ("museumsport",),("ljubljana","torkar-alias"),location=("Belgrade",None,"Kingdom of Yugoslavia")),
            result("brigade","1. prekomorski brigadi","Military service; rank not established","military_assignment","high",C,
                "Joined the brigade in southern Italy after November 1943 arrival, before OSS training","strongly_date_bounded",
                "Kosec joined the 1st Overseas Brigade before he was sent to OSS training.",
                "Torkar describes the sequence of postings, but no effective appointment date or formal transfer order. The unit is not a civilian employer.",
                ("torkar",),("museumsport","torkar-alias"),immediate=True,location=(None,None,"Italy")),
        ]),
        16: ("Huey L Kostanick",418,"not_started",0,"high_confidence","completed",["Huey Louis Kostanick"],
            "The UC Academic Senate full-name memorial gives both degrees, a civilian OSS appointment and later military return. UCLA’s 1947 yearbook independently links the initialized name to wartime OSS service.",
            "Box 418: check the months of degree completion and first civilian appointment, and the dates of any paid student work. Later Army service preceded a return to OSS, not the first appointment.",
            (),[
            result("pitt","University of Pittsburgh","Political science student","student","high",B,
                "Bachelor's degree awarded in 1940","documented_prewar",
                "Kostanick earned his political science degree from the University of Pittsburgh in 1940.",
                "The degree dates to 1940 and the described civilian OSS employment dates to 1942–43; this is a student affiliation only.",
                ("houey",),("yearbook",),end="1940",location=("Pittsburgh","Pennsylvania","United States")),
            result("clark","Clark University","Graduate student in geography","student","medium",B,
                "Master's degree and first reported civilian OSS work both date to 1942","temporal_relation_uncertain",
                "The UC memorial reports a geography master's degree from Clark University in 1942.",
                "The memorial orders the degree before reporting OSS employment, but gives no months. This is a qualified chronology, not employment or a proven direct transition.",
                ("houey",),("yearbook",),end="1942",location=("Worcester","Massachusetts","United States")),
        ]),
    }
    data = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=257,
                    reviewer="Before OSS: documented education, wartime chronology and alternate filing")
    coster, = db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,p.possible_duplicate_group
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=94 AND r.source_row_number=23 AND r.box_number=147
    """).fetchall()
    if coster[1:]!=("Melvin Coster","requires_archival_review",3,None):
        raise ValueError("Recheck original p. 94/23 before adding an alternate-name pointer.")
    group = "p094-p257-coster-kosec-b1167"
    data["person_updates"][1]["possible_duplicate_group"] = group
    note = ("Blaž Torkar’s dissertation explicitly identifies Melvin Coster as Miloš Kosec. "
            "The printed Coster and Kosec rows remain separate. Earlier verified affiliation details are recorded on the Kosec profile only.")
    action = "Compare Coster Box 147 and Kosec Box 417 using the signed wartime forms before resolving or merging this cross-reference."
    data["person_updates"].append(dict(person_id=coster[0],identity_status="probable",identity_evidence=note,
        name_variants=["Miloš Kosec","Milos Kosec"],research_status="needs_identity_review",
        manual_review_required=True,possible_duplicate_group=group,archival_review_priority="high",next_action=action))
    data["research_attempts"].append(dict(key=P+"coster-crosscheck",person_id=coster[0],source_adapter="manual_primary_source_review",
        attempt_number=4,started_at=started,completed_at=completed,
        query_text="Melvin Coster and Miloš Kosec; compare both printed filings and the original wartime name used in the institutional dissertation.",
        query_variant_type="disambiguation",outcome="source_reviewed",sources_reviewed=3,research_notes=note,
        rejection_reasons="Separate printed folders have not been viewed; no occupation is duplicated.",next_action=action,
        research_agent_version=P+"v1"))
    return data


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
