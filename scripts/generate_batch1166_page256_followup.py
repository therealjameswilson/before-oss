"""Save separately sourced pre-service history for Koenig and Kopacz, and Konikow's byline."""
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

P = "b1166-p256-follow-"
OUT = ROOT / "research/evidence-page256-followup_batch-1166_2026-11-30.json"
CIA = ("https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL."
       "%20CHAP.%2011-21%2C%20DRAFT%20WORKING%20PAPER_0001.pdf#page=6")


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=256",
             archival_identifier="RG 226, Entry A1-224, Box 416",locator="Printed p. 256"),
        dict(army,key=P+"army-record",locator="Pinned civilian-occupation and service field comparison; protected fields withheld"),
        source(P+"koenig",CIA,"American Intelligence and the Jewish Brichah (draft working paper)",None,
               "CIA Reading Room",None,"Chapter 11, printed p. 6, footnote 12; explicit spelling link, earlier work and branch; references original OSS index card",C),
        source(P+"builder","https://www.usmodernist.org/AB/AB-1942-02.pdf#page=56",
               "Shops on Wheels Speed Tobin’s Defense Homes","Robert B. Konikow","American Builder","1942-02",
               "PDF image 56, illustrated article and byline",C),
        source(P+"presentation","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100430006-1.pdf#page=154",
               "Letter to the Chinese Supply Commission","Charles S. Cheston","OSS; CIA Reading Room","1944-09-14",
               "PDF image 154, joins the full initialized name to Presentation Branch",B),
        source(P+"aia","https://www.usmodernist.org/aiaca/aiaca-2005-1.pdf#page=34",
               "Architecture California: OSS Presentation Branch history",None,
               "American Institute of Architects California Council","2005",
               "PDF image 34, discusses Konikow's earlier background and his entry into OSS",C),
        source(P+"kopacz","https://obituaries.commercial-news.com/obituary/walter-kopacz-718144131",
               "Walter S. Kopacz obituary",None,"Commercial-News","2015-10-07",
               "Opening paragraph, 1942 Westville High School graduation; March 1943 Army entry and OSS service",C),
    ]
    specs = [
        ("signal","United States Army Signal Corps","military branch","military","United States",
         "The Signal Corps is the Army branch named by the CIA draft; no exact unit is asserted."),
        ("barmy","Belgian Army","military branch","military","Belgium","The wartime Belgian Army, not the subsequent British or U.S. formations."),
        ("brc","Belgian Red Cross","relief organization","labor_nonprofit_and_religion","Belgium",
         "Use historical English organization name, without assuming a modern linguistic subdivision."),
        ("builder","American Builder","trade periodical","journalism_and_media","United States",
         "The periodical named in a byline. The publisher and an employment contract are not inferred."),
        ("whs","Westville High School","secondary school","academia_and_research","United States",
         "Westville, Illinois; graduation is student affiliation, not employment."),
    ]
    orgs = []
    for key,name,typ,sector,country,note in specs:
        prior = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchall()
        if len(prior)>1:
            raise ValueError(f"Resolve duplicate organization records before applying {key}.")
        org = dict(key=P+key,canonical_name=name,historical_name=name,organization_type=typ,
                   sector=sector,country=country,normalization_notes=note)
        if prior:
            org = dict(supplied_organization(db,key,prior[0][0],name),key=P+key)
        orgs.append(org)
    cases = {
        5: ("Jules Konig",416,"not_started",0,"high_confidence","documented_prewar_employer_found",["Jules Koenig"],
            "A declassified CIA draft explicitly equates Jules Koenig and Jules Konig and cites his OSS index card. The shorter printed field did not match the padded Army enlistment series; the documentary link does not depend on it.",
            "Box 416: verify the diamond firm or shop, the Signal Corps commission and date of transfer, and Red Cross post dates in the original signed history.",
            ("army-record",),[
            result("signal","Signal Corps","Commissioned officer","military_assignment","high",C,
                "Commissioned before joining OSS in 1943; exact dates not given","strongly_date_bounded",
                "The CIA draft puts Koenig's Signal Corps commission and his subsequent OSS entry in 1943.",
                "This is a military assignment, not a civilian employer. The source gives the same year and sequence, but does not reproduce a formal transfer order.",
                ("koenig",),immediate=True,start="1943"),
            result(None,None,"Diamond cutter","employment","high",C,
                "Working as a diamond cutter at U.S. Army induction in 1943","explicit_immediate",
                "Koenig was working as a diamond cutter in New York when inducted into the U.S. Army.",
                "This is the last civilian occupation the source actually places at induction. No firm or self-employed status is stated.",
                ("koenig",),field="unnamed",last=True,end="1943",location=("New York","New York","United States")),
            result("brc","Belgian Red Cross","Work for the Belgian Red Cross; title not stated","employment","high",C,
                "After evacuation and before moving to the United States in 1942","documented_prewar",
                "The CIA draft says he worked for the Belgian Red Cross before his 1942 move to the United States.",
                "This is earlier named work. The draft does not give a job title or say it was the final job before moving.",
                ("koenig",)),
            result("barmy","Belgian army","Military service","military_assignment","high",C,
                "At the outbreak of the war, before evacuation to Britain in 1940","documented_prewar",
                "Koenig served in the Belgian Army at the beginning of the war, before evacuation to Britain.",
                "This is separate from his later American commission. No discharge date is given.",("koenig",)),
        ]),
        8: ("Robert B Konikow",416,"occupation_only_found",1,"high_confidence","occupation_only_found",[],
            "The exact protected Army comparison, the initialized February 1942 byline and September 1944 OSS letter agree. The institute's history links the same person to OSS and distinguishes pre-service background from his later exhibit design career.",
            "Box 416: confirm the employment contract or employment questionnaire and any exact collateral editorial duties. Keep the byline separate from a salaried post.",
            ("army-record",),[
            result("builder","American Builder","Contributing writer","professional_affiliation","high",C,
                "Byline was printed in February 1942; Army entry follows","documented_prewar",
                "Konikow's byline appears on a February 1942 American Builder article about a housing project.",
                "The byline corroborates a publishing activity, not that the magazine or the builder hired him. His documentary OSS posting is identity context only.",
                ("builder",),("presentation","aia","army-record"),start="1942-02",end="1942-02"),
        ]),
        23: ("Walter S Kopacz",416,"not_started",0,"high_confidence","completed",[],
            "A published obituary corroborates the exact initialized name and specifically reports World War II OSS service. The pinned database returned no exact protected-field hit; its literal namesake candidates are not used for the schooling claim.",
            "Box 416: check the signed file for employment or further schooling between graduation in 1942 and Army entry in March 1943, and confirm the original Army orders.",
            ("army-record",),[
            result("whs","Westville High School","High school student","student","high",C,
                "Graduated in 1942 before March 1943 Army entry","documented_prewar",
                "The obituary reports Westville High School graduation in 1942 and Army service beginning in March 1943.",
                "Schooling is not a job. Later university and laboratory work are outside this period.",
                ("kopacz",),end="1942",location=("Westville","Illinois","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,
                    reviewer="Before OSS: Signal Corps, Belgian Red Cross, contemporary byline and high school record")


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
