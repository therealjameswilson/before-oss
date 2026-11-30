"""Replay the five source-grounded documentary reviews on page 218."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1128-p218-careers-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 218 career reviewer"
OUTPUT = ROOT / "research/evidence-page218-careers_batch-1128_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1128_page218_hoxter.csv"
PAXTON = "abc0cd6b-2b6f-5d75-8dcd-f0d5d90835ee"
GEORGE = "ded1c0de-4517-53cc-9861-72630128ac02"
QUINCY = "f6803f1f-c339-5eed-8df5-b92f45f45fc7"
HOXTER = "deb67f97-28c2-586e-bc36-762017110b4f"
HOY = "0067b8c5-ee78-5bc6-bf30-5642e00b26b1"
HOXTER_ARMY = "4c7b89de-f65c-550b-a202-271331bfaa18"
IDS = {
    PAXTON: "The distinctive full indexed name Harry Paxton Howard agrees with two contemporary author credits, but the publications do not establish an OSS appointment.",
    GEORGE: "The architectural drawings and contemporary coverage of Call It Treason identify the Washington architect George Locke Howe. The Field Artillery Journal and the obituary tie the same author to OSS. The Philadelphia architect George Howe was a different person.",
    QUINCY: "The distinctive indexed name Quincy Howe agrees with the contemporary WQXR guide and archival radio material. The radio sources do not explain the purpose of his Box 353 OSS filing.",
    HOXTER: "The Army entry carries the same protected field and distinctive name but omits the middle initial. A declassified OSS history names him in wartime reports; the institutional history uses the documented spelling Siegfried Höxter.",
    HOY: "The University of Illinois register uses the distinctive full name Harry Eugene Hoy. The retrospective career entry links the same geography specialist at Illinois and OSS, but the Michigan start and leave dates lack independent confirmation.",
}


def build():
    idx, army, _, codes = official()
    sources = [dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 352–353",
                    locator="Printed p. 218/11, /22, /24, /41 and /42; protected fields omitted"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, August 17, 1942 entry for the rare name; protected field omitted"),
               dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 171, civilian group 0-28, statisticians")]
    material = (
        ("pacific","https://pacificaffairs.ubc.ca/files/2011/07/Volume13.pdf","Pacific Affairs, volume 13: contributors and contents",
         "Institute of Pacific Relations","Pacific Affairs, University of British Columbia archive","1940",
         "Physical PDF p. 6, contributors; describes many years of journalism in China, without naming an employer",C),
        ("crisis","https://asianamericanedu.org/naacp-americans-in-concentration-camps.html","Americans in Concentration Camps: 1942 source and transcription",
         "Harry Paxton Howard (original); Asian American Education Project (transcription)","Asian American Education Project","1942-09",
         "Original byline and article citation; the byline is not employment by The Crisis",C),
        ("george-drawings","https://tile.loc.gov/storage-services/master/pnp/habshaer/va/va1200/va1240/data/va1240cap.pdf","Collier House (Reno House), Index to Photographs",
         "Historic American Buildings Survey","Library of Congress",None,
         "HABS VA-1240, reproduction captions for original 1938 architectural drawings by George Locke Howe",A),
        ("george-obit","https://www.washingtonpost.com/archive/local/1977/06/21/george-locke-howe-architect-dies/d73f99ad-7fc4-4371-97f1-e7427f76d63d/",
         "George Locke Howe, Architect, Dies","Jean Hailey","The Washington Post","1977-06-21",
         "Career paragraphs; private practice with unnamed partners, WWII OSS and author identity",C),
        ("george-fa","https://tradocfcoeccafcoepfwprod.blob.core.usgovcloudapi.net/fires-bulletin-archive/1949/SEP_OCT_1949/SEP_OCT_1949_FULL_EDITION.pdf",
         "The Field Artillery Journal, September–October 1949","Field Artillery Association","U.S. Army Fires Bulletin archive","1949-09",
         "Book review of Call It Treason; connects the author to the Seventh Army OSS detachment",C),
        ("pbs-name","https://www.archives.gov/research/guide-fed-records/groups/121.html","Records of the Public Buildings Service (RG 121)",
         "National Archives and Records Administration","National Archives and Records Administration",None,
         "Administrative history, predecessor agencies. Public Buildings Administration dates to 1939, not 1934.",A),
        ("quincy-guide","https://www.wnyc.org/story/318348-commandments-commentators/","Commandments for Commentators: September 1941 WQXR program guide excerpt",
         "WQXR Program Guide (original); New York Public Radio Archives (republication)","WNYC","1941-09",
         "Opening historical note and reproduced contributor introduction; WQXR and Simon & Schuster roles",B),
        ("quincy-luce","https://findingaids.library.nyu.edu/nyhs/ms3014_henry_luce/all","Henry R. Luce papers",
         "New-York Historical Society","New-York Historical Society / NYU Finding Aids",None,
         "Alphabetical correspondence description, excerpt of WQXR broadcast by Quincy Howe",B),
        ("hoxter-oss","https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf","OSS Secret Intelligence wartime history materials",
         "Office of Strategic Services","CIA FOIA Electronic Reading Room",None,
         "Report narrative names Siegfried Hoxter and wartime grades; separate commendation paragraph",A),
        ("hoxter-history","https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/C%20Pdf/cmhPub_45-5.pdf?ver=xNI-2R6h_ObnN-KVzHSCQQ%3D%3D",
         "Covert Legions: U.S. Army Intelligence in Germany, 1945–1949","Thomas Boghardt","U.S. Army Center of Military History",None,
         "Printed p. 406, identifies Siegfried Höxter as a former OSS officer; postwar dates not used for pre-OSS facts",B),
        ("hoxter-exile","https://gefluechtet.de/wp/2015/08/04/siegfried-hoexter/","Siegfried Höxter",
         "gefluechtet.de historical education project","gefluechtet.de","2015-08-04",
         "Career paragraph, cites Monica Kingreen, Verfolgung und Widerstand in Hessen, pp. 138–151; Montpellier and Lyon before 1941 U.S. arrival",C),
        ("hoy-register","https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister193940univ/annualregister193940univ.pdf",
         "University of Illinois Annual Register, 1939–1940","University of Illinois","University of Illinois Library","1939–1940",
         "Printed p. 33, staff entry and footnote 2; geography assistant resigns effective February 10, 1940",B),
        ("hoy-directory","https://prabook.com/web/harry_eugene.hoy/1696094","Harry Eugene Hoy, biographical career entry",
         "Prabook (biographical compilation)","Prabook",None,
         "Career sequence; context for the distinctive geography name only, not the exact Illinois grade or verified Michigan chronology","D_correlative_or_secondary"),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in material)
    orgs = [
        dict(key=P+"wqxr",canonical_name="WQXR",historical_name="WQXR",organization_type="radio station",
             sector="journalism_and_media",city="New York",state_or_region="New York",country="United States",
             normalization_notes="The wartime station and program guide are preserved; no later owner is treated as the employer."),
        dict(key=P+"simon",canonical_name="Simon & Schuster",historical_name="Simon & Schuster",organization_type="book publisher",
             sector="journalism_and_media",country="United States"),
        dict(key=P+"illinois",organization_id="190e4f75-64f8-5ea9-aac2-b620b3a8f195",canonical_name="University of Illinois",
             historical_name="University of Illinois",organization_type="university",sector="academia_and_research",
             city="Urbana",state_or_region="Illinois",country="United States"),
        dict(key=P+"lyon",canonical_name="University of Lyon",historical_name="Université de Lyon",aliases=["Université de Lyon"],
             organization_type="university",sector="academia_and_research",city="Lyon",country="France",
             normalization_notes="Do not substitute a present-day campus or infer its payroll records."),
        dict(key=P+"montpellier",canonical_name="University of Montpellier",historical_name="Université de Montpellier",
             aliases=["Université de Montpellier"],organization_type="university",sector="academia_and_research",city="Montpellier",
             country="France",normalization_notes="Earlier university affiliation; the historical appointment and pay terms are not known."),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    def add(k,pid,org,found,role,kind,day,confidence,quality,statement,timing,refs,**extra):
        typ = "occupation" if kind == "unknown" else "other_pre_oss_affiliation"
        qualified = kind == "unknown" or confidence == "medium"
        status = "publish_qualified" if qualified else "published"
        evidence = [dict(source_key=P+r,support_type="supports" if s else "context_only") for r,s in refs]
        evidence.append(dict(source_key=P+"index",support_type="context_only"))
        affiliations.append(dict(key=P+k,person_id=pid,organization_key=P+org if org else None,organization_name_as_found=found,
                                 role_title=role,relationship_type=kind,start_date=day,pre_oss_temporal_basis="documented_prewar" if pid!=HOXTER or org else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence",source_quality=quality,claim_confidence=confidence,
                                 publication_status=status,research_notes=timing,**extra))
        claims.append(dict(key=P+k+"-claim",person_id=pid,affiliation_key=P+k,claim_type=typ,claim_text=statement,
                           evidence_paraphrase=timing,identity_match_assessment=IDS[pid],temporal_assessment=timing,
                           source_quality=quality,claim_confidence=confidence,publication_status=status,match_notes=IDS[pid],sources=evidence))

    add("paxton-occupation",PAXTON,None,None,"Journalist","unknown","1940","high",C,
        "A 1940 Pacific Affairs contributors' note identifies Harry Paxton Howard as a longtime journalist in China.",
        "The contemporary biographical note dates this occupation before OSS existed but names no employer. The Crisis article records a byline, not employment. A secondary account naming China Courier and Soochow needs the original contributor notice.",
        (("pacific",True),("crisis",False)),end_date="1940",date_precision="Year of biographical observation; tenure dates unknown",country="China",occupation="Journalist")
    add("howe-architecture",GEORGE,None,None,"Architect in private practice","unknown","1938","high",A,
        "George Locke Howe drew plans for the Collier House in 1938 and later practiced architecture in Washington with partners.",
        "The original-drawing captions establish a prewar architectural project. The obituary reports local practice from 1940, but names no firm or wartime transfer. Its use of Public Buildings Administration for 1934 is not adopted as a formal agency name; NARA dates that administration from 1939.",
        (("george-drawings",True),("george-obit",True),("george-fa",False),("pbs-name",False)),
        date_precision="Dated drawing, not a continuous term; 1940 partnership practice reported",country="United States",occupation="Architect")
    add("quincy-radio",QUINCY,"wqxr","WQXR","News commentator","employment","1939-08","high",B,
        "Quincy Howe was a news commentator for WQXR from August 1939 to June 1942.",
        "The station archives reproduce a 1941 program guide and document the months. No source reviewed establishes an appointment in OSS or the station as its immediate predecessor.",
        (("quincy-guide",True),("quincy-luce",False)),end_date="1942-06",date_precision="Roster and broadcast months, not exact contract dates",
        city="New York",state_or_region="New York",country="United States",employer_name_status="named")
    add("quincy-editor",QUINCY,"simon","Simon & Schuster","Editor-in-chief","employment","1941-09","high",B,
        "The September 1941 WQXR Program Guide calls Quincy Howe editor-in-chief of Simon & Schuster.",
        "The contemporary guide records the publishing role alongside his broadcast work. It does not state when the publishing appointment began or ended.",
        (("quincy-guide",True),),end_date="1941-09",date_precision="Month of reported role only; tenure dates unknown",country="United States",employer_name_status="named")
    add("hoxter-statistician",HOXTER,None,None,"Statistician","unknown","1942-08-17","high",A,
        "Siegfried Höxter’s August 17, 1942 Army entry records the civilian occupation category statistician.",
        "The Army code dates an occupational observation, not a named employer, earlier tenure, or immediate OSS assignment.",
        (("army",True),("codes",True),("hoxter-oss",False)),end_date="1942-08-17",date_precision="Single Army-entry observation",occupation="Statistician")
    for k,n,found,location in (("montpellier","University of Montpellier","Universität Montpellier","Montpellier"),
                               ("lyon","University of Lyon","Universität Lyon","Lyon")):
        add("hoxter-"+k,HOXTER,k,found,"Academic work","professional_affiliation",None,"medium",C,
            f"A published account drawing on Monica Kingreen’s biography places Höxter at the {n} before he reached the United States in 1941.",
            "The account places the work before U.S. Army and OSS service but gives no dated appointment, exact position, pay terms or proof that this was his last civilian employer.",
            (("hoxter-exile",True),("hoxter-history",False),("hoxter-oss",False)),city=location,country="France",
            date_precision="Between WWII outbreak and 1941 U.S. arrival as reported; exact dates unknown")
    add("hoy-university",HOY,"illinois","University of Illinois","Assistant in geography","employment",None,"high",B,
        "The University of Illinois lists Harry Eugene Hoy as an assistant in geography with resignation effective February 10, 1940.",
        "The 1939–40 official register and resignation footnote establish an earlier employment record. The retrospective career summary also names later Michigan and OSS work, but no direct transfer is established by the Illinois register.",
        (("hoy-register",True),("hoy-directory",False)),end_date="1940-02-10",date_precision="Resignation date stated; exact start date unknown",
        city="Urbana",state_or_region="Illinois",country="United States",employer_name_status="named")

    for row,box,pid,status,query,action,refs,variants in (
        (11,352,PAXTON,"occupation_only_found","Harry Paxton Howard; Pacific Affairs, The Crisis, China newspaper and OSS sources",
         "Find the original author profile naming China Courier and Soochow University and the circumstances of this index filing.",2,[]),
        (22,352,GEORGE,"occupation_only_found","George L. and George Locke Howe; signed designs, District of Columbia partnerships, OSS and book credits",
         "Use dated local directories and federal staff records to identify his exact firm or office before OSS.",4,["George Locke Howe"]),
        (24,353,QUINCY,"documented_prewar_employer_found","Quincy Howe; WQXR Program Guide, Simon & Schuster, CBS and OSS",
         "Find the personnel correspondence explaining the filing before calling any radio or publishing role the immediate predecessor.",2,[]),
        (41,353,HOXTER,"needs_temporal_review","Siegfried J. Hoxter and Siegfried Höxter; protected Army card; university work in France; declassified OSS history",
         "Find original employment and Army transfer records; verify Lyon and Montpellier appointment terms before naming a final civilian employer.",5,["Siegfried Höxter"]),
        (42,353,HOY,"documented_prewar_employer_found","Harry Eugene Hoy; Illinois and Michigan staff registers, geography and OSS cartography",
         "Find the Michigan State Normal College staff roster and leave/appointment correspondence before assigning the immediate employer.",2,[]),
    ):
        action = f"Review Box {box}. {action}"
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=IDS[pid],name_variants=variants,
                           research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 218/{row}: {query}.",query_variant_type="page218_documentary_and_employer_sources",
                             attempt_number=1,started_at=DATE+"T02:04:45-05:00",completed_at=DATE+"T02:16:20-05:00",
                             outcome="source_reviewed",sources_reviewed=1+refs,research_notes=IDS[pid],next_action=action,research_agent_version=VERSION))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=orgs,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",HOXTER_ARMY,"accepted",IDS[HOXTER],REVIEWER,VERSION))
