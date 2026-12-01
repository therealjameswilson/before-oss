"""Checkpoint named editorial work and a separate museum collecting expedition."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1181-p271-doc-"
OUT = ROOT / "research/evidence-page271-documentary_batch-1181_2026-11-30.json"
GRAZ = "https://agso.uni-graz.at/archive/webarchiv/agsoe02/bestand/09_agsoe/09bib.htm"
COFC = "https://speccoll.cofc.edu/wp-content/uploads/2019/04/LegendreFA03-21-17.pdf"
VIENNA = "https://presse.wien.gv.at/2009/10/15/ehrenmedaille-in-gold-der-stadt-wien-fuer-henry-und-franz-leichter"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=271",
             archival_identifier="RG 226, Entry A1-224, Boxes 443–444",locator="Printed p. 271, rows 32 and 45"),
        dict(source(P+"legendre-album",COFC+"#page=34","Gertrude Sanford Legendre Papers: Indochina expedition albums",
                   None,"College of Charleston Libraries, Special Collections",None,
                   "PDF image 34, Box 276, Legendre Indochina Expedition, October–March, 1931–1932",B),
             archival_identifier="Gertrude Sanford Legendre papers, Box 276"),
        source(P+"legendre-identity","https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/",
               "The Glorious Amateurs of OSS: Gertrude Sanford Legendre",None,"Central Intelligence Agency",None,
               "Legendre section identifies specimen collecting for AMNH and later OSS service, not a museum appointment",B),
        dict(source(P+"leichter-oss","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=22",
                    "Records of the Office of Strategic Services: Entry 210 finding aid",None,
                    "National Archives and Records Administration",None,
                    "PDF image 22, memorandum dated May 2, 1944 naming Leichter, König and Austrian labor",A),
             archival_identifier="RG 226, Entry 210, WN#02191"),
        source(P+"leichter-bib",GRAZ,"Bibliografie Otto Leichter",None,
               "University of Graz, Archiv für die Geschichte der Soziologie in Österreich",None,
               "Editorial entries for Arbeiter-Zeitung, Österreichischer Nachrichtendienst and Die Gewerkschaft; later New York journal span",B),
        source(P+"leichter-vienna",VIENNA,"Ehrenmedaille in Gold der Stadt Wien: biographical background",
               None,"City of Vienna press service","2009-10-15","Otto Leichter biographical paragraph; named newspaper editorship beginning in 1925",B),
        source(P+"leichter-wien","https://dasrotewien.at/seite/leichter-otto","Leichter, Otto",None,
               "Das Rote Wien historical lexicon",None,
               "Chronology of Arbeiter-Zeitung, Der Kampf, Free Trade Unions and Die Gewerkschaft",B),
    ]
    orgs=[dict(supplied_organization(db,"amnh","b02f0e0a-7eb6-5fc7-8529-5920c38f0808",
                                     "American Museum of Natural History"),key=P+"amnh")]
    for key,name,history,kind,sector,city,note in (
        ("az","Arbeiter-Zeitung (Vienna)","Arbeiter-Zeitung","newspaper","journalism_and_media","Vienna",
         "Vienna newspaper identified by University of Graz as the organ of Austrian social democracy; distinguish other titles and exile newsletters."),
        ("oend","Österreichischer Nachrichtendienst","Österreichischer Nachrichtendienst","news bulletin","journalism_and_media",None,
         "Prewar publication founded and edited by Leichter; not a modern intelligence service or the separately listed party news service."),
        ("gewerkschaft","Die Gewerkschaft (Freie Gewerkschaften)","Die Gewerkschaft","trade union periodical","journalism_and_media",None,
         "The organ of the Free Trade Unions in the bibliography; separate from Gewerkschaftliche Informationen and from any parent employer."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=history,organization_type=kind,sector=sector,
                         city=city,normalization_notes=note))
    cases = {
        32: ("Gertrude Legendre",443,"requires_archival_review",2,"high_confidence","requires_archival_review",None,
             "The College of Charleston archive identifies the same Gertrude Sanford Legendre and separately describes her participation on the 1931–32 museum expedition. CIA independently confirms the same collector's OSS service. Keep the earlier Abyssinia expedition already in this dossier distinct.",
             "Box 443: obtain original hiring and previous-work forms. Inspect the excursion correspondence for museum terms and the first appointment date; no salary or later civilian employer is established.",
             ("legendre-identity",),[
                 result("amnh","American Museum of Natural History","Expedition collector","professional_affiliation","high",B,
                        "October–March 1931–32 album, Box 276","documented_prewar",
                        "The papers document Gertrude Legendre's participation in a 1931–32 collecting expedition for the American Museum of Natural History.",
                        "A distinct expedition from the earlier Abyssinia work. Collecting specimens for the museum is not proof of paid staff employment or immediate pre-OSS work.",
                        ("legendre-album",),("legendre-identity",),start="1931-10",end="1932-03"),
             ]),
        45: ("Otto Leichter",444,"in_progress",1,"high_confidence","documented_prewar_employer_found",None,
             "The exact distinctive name appears in a 1944 OSS finding aid with the same Austrian labor context documented by the University of Graz and City of Vienna. The finding aid does not establish payroll or the date of a formal OSS appointment.",
             "Box 444: distinguish salaried service, collaboration and first appointment from the 1944 memorandum. Date the earliest New York editorial appointment; the 1942–46 bulletin span alone cannot establish his last role before OSS.",
             ("leichter-oss",),[
                 result("az","Arbeiter-Zeitung","Editor for economic and trade-union affairs","employment","high",B,
                        "1925–1934","documented_prewar",
                        "The University of Graz bibliography and Vienna biographical account identify Leichter as an editor of the Arbeiter-Zeitung beginning in 1925.",
                        "The bibliography specifies the editorial remit and dates. This is earlier employment, not the last civilian or immediate pre-OSS role.",
                        ("leichter-bib","leichter-vienna"),("leichter-oss",),start="1925",end="1934",field="named",
                        location=("Vienna",None,"Austria")),
                 result("oend","Österreichischer Nachrichtendienst","Founder and editor","professional_affiliation","high",B,
                        "Editorial run dated March 15, 1934–March 7, 1938","documented_prewar",
                        "The Graz bibliography identifies Leichter as founder and editor of Österreichischer Nachrichtendienst.",
                        "The title is a publication. Publication dates are not proof of an employment contract, an exact place of work, or a final civilian job.",
                        ("leichter-bib",),("leichter-oss",),start="1934-03-15",end="1938-03-07"),
                 result("gewerkschaft","Die Gewerkschaft","Editor and co-editor","professional_affiliation","high",B,
                        "September 1935–February 1938 across the bibliography's two period entries","documented_prewar",
                        "Graz lists Leichter as a co-editor and then editor of the Free Trade Unions periodical Die Gewerkschaft.",
                        "The editorial responsibility does not give a separate paymaster; do not conflate it with other union periodicals or state office.",
                        ("leichter-bib","leichter-wien"),("leichter-oss",),start="1935-09",end="1938-02"),
             ]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=271,
               reviewer="Before OSS: separately documented museum expedition and Austrian editorial chronology")
    for a in b["research_attempts"]:
        if a["key"].endswith("-32"):
            a.update(query_text="Gertrude Sanford Legendre: CIA identity context, College of Charleston archives and separately dated museum work.",
                     research_notes=a["research_notes"]+f" Reviewed Box 276 guide: {COFC}#page=34.")
        else:
            a.update(query_text="Otto Leichter: exact 1944 OSS archival memorandum, Vienna archives, and prewar publication and labor history.",
                     research_notes=a["research_notes"]+f" Reviewed editorial bibliography: {GRAZ}; city record: {VIENNA}.",
                     rejection_reasons="Do not treat mention in an OSS memorandum as proof of payroll. The New York editorial period may overlap OSS and is not assigned as immediate or last.")
    return b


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
