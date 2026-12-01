"""Separate two documented institutional and service paths from a formal OSS appointment."""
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

P = "b1186-p276-opening-"
OUT = ROOT / "research/evidence-page276-opening_batch-1186_2026-12-01.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=276",
             archival_identifier="RG 226, Entry A1-224, Box 451", locator="Printed p. 276, rows 31 and 33"),
        dict(source(P+"yalepapers","https://ead-pdfs.library.yale.edu/11095.pdf#page=94",
                    "Guide to the Wilmarth Sheldon Lewis Papers",None,"Lewis Walpole Library, Yale University",None,
                    "Printed p. 94, Box 211, folders 7–8 and Box 333, folder 8; October 1941 appointment and November 1943 resignation",B),
             archival_identifier="LWL MSS 20"),
        source(P+"rg226","https://www.archives.gov/research/guide-fed-records/groups/226.html#226.6",
               "Records of the Office of Strategic Services",None,"National Archives and Records Administration",None,
               "RG 226 sections 226.1 and 226.6: June 1942 creation of OSS and July 1941 creation of R&A in the predecessor office",A),
        source(P+"yalehistory","https://walpole.library.yale.edu/about/history-library","History of the Library",None,
               "Lewis Walpole Library, Yale University",None,"Biographical paragraphs: Yale Class of 1918 and work at OSS during WWII",B),
        source(P+"aps","https://digirepo.nlm.nih.gov/ext/mm/2933155RX288/PDF/2933155RX288.pdf#page=41",
               "American Philosophical Society nomination: Wilmarth Sheldon Lewis",None,
               "American Philosophical Society (National Library of Medicine digital copy)","1955-12-21",
               "PDF image 41, institutional nomination; Yale degree and Library of Congress council term",B),
        source(P+"decree","https://museedelaresistanceenligne.org/media10194-Le-commandant-LHerminier-promu-commandeur-de-la-Lgion-dhonneur",
               "Le commandant L’Herminier promu commandeur de la Légion d’honneur",None,
               "Musée de la Résistance en ligne",None,
               "Analysis of 3 December 1943 decree in Alger Journal officiel, 11 December; naval ranks, postings and school",B),
        source(P+"senat","https://www.senat.fr/rap/l01-049/l01-049_mono.html",
               "Projet de loi relatif à la Corse","Paul Girod","Sénat (France)","2001-10-30",
               "Historical introduction; command of Casabianca in December 1942",B),
        source(P+"marine","https://memorial-national-des-marins.fr/marin/7374-l-herminier-jean.html",
               "L’Herminier Jean",None,"Mémorial national des marins morts pour la France",None,
               "Biographical paragraphs: 1921 naval education, 1939 and 1940 commands, January 1942 Casabianca appointment",C),
    ]
    bindings = {
        "coi":("0b83aa42-d805-5c8a-bf39-fdf29c36b719","Office of the Coordinator of Information"),
        "loc":("11a2ad2b-e917-5a2a-abe3-9c391b43a51a","Library of Congress"),
        "yale":("918dedde-f9d1-5db1-8304-5c218a06b9b5","Yale University"),
        "navy":("dfa80bf9-ae5a-5d14-a3dd-6a6aa87fa192","French Navy"),
    }
    orgs = [dict(supplied_organization(db,k,*values),key=P+k) for k,values in bindings.items()]
    orgs.append(dict(key=P+"ecole",canonical_name="École navale",historical_name="École navale",
                     organization_type="naval academy",sector="military",country="France",
                     normalization_notes="The 1921 academy attendance is training, not a civilian job."))
    cases = {
        31: ("Wilmarth S Lewis",451,"occupation_only_found",1,"high_confidence","completed",["Wilmarth Sheldon Lewis"],
             "The Yale finding aid and institutional biography identify the exact full name, collection, and OSS research division. The APS nomination separately documents his academic and federal advisory affiliations. NARA records the 1941 parent office of R&A, distinguishing it from the later OSS label in the finding aid.",
             "Box 451: seek the October 1941 signed appointment and the administrative order or first payroll confirming continuity across the June 1942 reorganization.",
             (), [
                 result("coi",None,"Chief, Central Current Information Division (Research and Analysis)","government_assignment","high",B,
                        "Appointment October 1941; R&A continued under OSS in June 1942","strongly_date_bounded",
                        "Yale dates Lewis’s R&A division appointment to October 1941. NARA identifies the Office of the Coordinator of Information as R&A’s parent organization then.",
                        "The Yale finding aid uses the later OSS name retrospectively. It describes a continuous position through November 1943; the individual transfer order has not been checked.",
                        ("yalepapers","rg226"),start="1941-10",end="1942-06",immediate=True),
                 result("loc","Library of Congress","Chair, Librarian’s Council","professional_affiliation","high",B,
                        "1941–1947, starting month unstated","documented_prewar",
                        "The American Philosophical Society nomination dates Lewis’s chairmanship of the Library of Congress Librarian’s Council to 1941–1947.",
                        "This is a parallel advisory affiliation; the nomination does not report payroll employment or show when it began relative to his October appointment.",
                        ("aps",),("yalepapers",),start="1941",end="1947"),
                 result("yale","Yale University","Undergraduate student","student","high",B,
                        "Class of 1918; enrollment date not stated","documented_prewar",
                        "Yale’s institutional biography and his Society nomination record his Yale graduation in 1918.",
                        "Student status predates the war appointment by decades and is not employment.",
                        ("yalehistory","aps"),end="1918",location=("New Haven","Connecticut","United States")),
             ]),
        33: ("Jean L'Herminier",451,"not_started",0,"high_confidence","requires_archival_review",["Jean L’Herminier"],
             "The December 1943 decree as identified by the French Resistance museum gives the exact name and French naval rank of capitaine de frégate; the Senate report separately documents the named submarine command. The original Allied captain filing fits, but neither source gives an OSS appointment, date or status.",
             "Box 451: compare the signed dossier with the December 1943 decree and French naval orders. Determine whether the file concerns Allied liaison rather than any appointment.",
             (), [
                 result("ecole","École navale","Naval academy student","student","high",B,
                        "Entered in 1921; date of completion not documented in the cited sources","documented_prewar",
                        "The French Resistance museum records Jean L’Herminier entering the École navale in 1921.",
                        "The documented entry establishes military education, not a civilian employer.",("decree",),("marine",),start="1921"),
                 result("navy",None,"Commanding officer, submarine Morse","military_assignment","high",B,
                        "Command documented at the declaration of war in 1939","documented_prewar",
                        "The French Resistance museum places L’Herminier in command of Morse at the declaration of war.",
                        "This pre-OSS command is documented, but no exact start or last civilian role is shown.",
                        ("decree",),("marine",)),
                 result("navy",None,"Commanding officer, submarine Sidi Ferruch","military_assignment","high",B,
                        "Assumed command in November 1940","documented_prewar",
                        "The French museum records his appointment to command Sidi Ferruch in November 1940.",
                        "A separately dated military assignment, not a civilian employer or documented OSS predecessor.",
                        ("decree",),("marine",),start="1940-11"),
                 result("navy",None,"Commanding officer, submarine Casabianca","military_assignment","high",B,
                        "Assumed command in January 1942; Senate report documents the command in December 1942","documented_prewar",
                        "The museum dates L’Herminier’s Casabianca command to January 1942, and the Senate report names him in that command in December.",
                        "The assignment began before OSS existed but continued afterward. The sources do not document an individual transfer.",
                        ("decree","senat"),("marine",),start="1942-01"),
             ]),
    }
    b = assemble(db, started, completed, docs, orgs, cases, prefix=P,
                 reviewer="Before OSS: 1941 predecessor-office chronology and documented French Navy command", page=276)
    for item in b["sources"]:
        item["access_date"] = "2026-12-01"
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
