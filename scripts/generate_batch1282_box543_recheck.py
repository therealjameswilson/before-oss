"""Recheck Box 543: dated news work, military chronology and unresolved folds."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD, EARLIER

DATE = "2026-12-02"  # Local research date.
BOX = 543
OUT = ROOT / f"research/evidence-box543-recheck_batch-1282_{DATE}.json"
NEWS = "ef8f9192-943e-5396-a904-62ba002b9beb"
COI = "7717ee63-f94b-59b6-a06e-5b0f44350338"
OFF = "567ed37c-b0f6-55ab-b481-eee672f82a16"
OWI = "c48b74b9-1a67-5480-bb47-8dd73d10abf4"
LOC = "https://findingaids.loc.gov/repositories/19/resources/2691"
FRUS = "https://history.state.gov/historicaldocuments/frus1941v05/d784"
ENTRY210 = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=96"
NARA_COI = ("https://text-message.blogs.archives.gov/2021/07/08/"
            "william-j-donovan-and-the-establishment-of-the-office-of-the-coordinator-of-information-july-1940-july-1941/")
AHF = "https://ahf.nuclearmuseum.org/ahf/profile/john-francis-moynahan/"
SHD = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_M.pdf#page=1117"
SHD_MOUZON = "https://museedelaresistanceenligne.org/doc/pdf/ressource_source/229.pdf"
WIWI = "https://www.ventduport.com/passages-r%C3%A9seaux/"

CASES = {
    (332,28): Case("Cleo C Mouser",(0,0,0),"unresolved",ARCHIVE,
        "The printed SC 3/c is a naval grade clue. The Army's seven-digit comparison gave no result and does not test the Navy register. Same-name naval and cemetery searches did not establish this filing's identity.",
        "Request the signed full name, Navy muster station and earlier assignment or civilian work; if Navy, compare the HQ enlisted naval range.",("hq",)),
    (332,29): Case("Leonidas Mousetis",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army surname/given-name record exists. The comparison with the shortened officer field gives no hit; an obituary index and Greek spelling variants do not bridge enlistment and commission.",
        "Request the first commission or earlier enlisted-to-officer link, and orders establishing branch and posting before OSS.",("hq",)),
    (332,31): Case("Fernand F Mousis",(0,0,0),"ambiguous",IDENTITY,
        "The French Resistance inventory has an uncommon first and last name and a matching second forename initial, Fernand François Alfred Mousis. It does not identify the indexed lieutenant or establish a prior job. Other French officer names with similar spelling are not this match.",
        "Compare the French GR 16 P dossier and the Box 543 jacket for a signed name, service, rank, and date before linking. Do not assume U.S. or French branch from Lt.",("shd","hq")),
    (332,32): Case("Gaston Mousis",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Gaston with no printed rank. The earlier French prisoner-of-war candidate and surnames shared with Fernand do not establish a wartime identity or organization for this row.",
        "Pull at 230/86/37/02, not /03. Read the signed name and branch or civilian forms before using a French candidate."),
    (332,34): Case("Chris G Moustakis",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Moustakis, Chris G, with no printed rank. Christos and related spellings are search variants only, with no independent wartime identity and work record.",
        "Find the signed full name or contemporary transliteration and employment or service before first OSS posting."),
    (332,35): Case("Therese Mouzon",(0,0,0),"high_confidence",ARCHIVE,
        "The French resistance inventory and the Wi-Wi network account corroborate the previously documented Thérèse André variant. The 1943 account dates activity inside an OSS-linked resistance network, not earlier employment or the sequence of recruitment.",
        "Read the dated association or employment sections in Box 543 and the French dossier. Do not assign a civilian job based on 1943 network activity.",("mouzon","wiwi")),
    (332,37): Case("Betty J Mowery",(0,0,0),"unresolved",ARCHIVE,
        "The original gives Betty J and no grade. Elizabeth, Mowry and civilian-employment searches did not establish a namesake's identity or earlier work.",
        "Request full name and alternate surname, and the signed earliest federal or other appointment or prior civilian employment."),
    (332,43): Case("Orval H Mowser",(0,0,0),"unresolved",ARCHIVE,
        "The original gives Orval H Mowser, not Mouser. Later directory and similar-name results did not supply an OSS connection or dated predecessor job.",
        "Read the signed name and wartime appointment and look for a named previous employer. Do not attach the separate Cleo Mouser row."),
    (332,46): Case("Leon L Moye",(1,0,0),"ambiguous",IDENTITY,
        "A literal Army entry agrees on L, but the shortened officer field returned no hit. The name-band lead cannot establish branch transition, unit or earlier work.",
        "Find the commission and earlier branch chronology or a unique signed reference for the Army lead.",("hq",)),
    (333,2): Case("Jean S Moyer",(0,0,0),"unresolved",ARCHIVE,
        "The original gives Jean S with no grade. Contemporary and later Moyer namesakes do not establish a wartime identity or dated prior employer.",
        "Request signed given and middle names or alternate surname and earliest appointment; test prior-employer evidence only after identity is established."),
    (333,5): Case("Dorothy M Moyingan",(0,0,0),"unresolved",ARCHIVE,
        "The original prints Moyingan. Similar spellings and same given-name leads do not link this row to an earlier organization; Moynihan is not an index correction.",
        "Pull at 230/86/37/02. Compare signed spelling and earlier job or documented alias before attaching another filing."),
    (333,6): Case("James F Moyles",(0,0,0),"unresolved",ARCHIVE,
        "Neither comparison-only padding nor literal Army names yielded a match; later or graves-register exact-name leads are not an independently linked identity.",
        "Obtain signed full middle name and branch or civilian status and the earliest posting or workplace.",("hq",)),
    (333,8): Case("Mary A Moynihan",(0,0,1),"unresolved",ARCHIVE,
        "The source prints Caf-2 and middle initial A. The only literal Army-name record has another middle initial; directory results do not independently identify this civilian record.",
        "Request original full name, any alternate surname, and civil-service appointment and earlier employment."),
}
EXACT = {
    (332,36): ("Chin M Mow",(1,1,1),"220741","957",174,"1941-07-22",
               "Laundering, cleaning, dyeing or pressing apparel and other articles","unknown"),
    (332,45): ("James T Moy",(2,0,1),"120444","992",304,"1944-04-12","Student","student"),
    (333,4): ("Carl J Moyes",(1,0,2),"031142","736",174,"1942-11-03",
              "Chauffeur or bus, taxi, truck or tractor driver","unknown"),
}
DOCUMENTARY = {(332,42): (0,0,0), (333,7): (0,0,0)}
SHORT = {(332,28),(332,29),(332,46),(333,6)}


def validate_baseline(db, archive):
    keyset=CASES.keys()|EXACT.keys()|DOCUMENTARY.keys()
    flagged={(r["source_page"],r["source_row_number"]) for r in
             audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if flagged!=keyset:
        raise ValueError("Recheck the one-log Box 543 selection.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,332,333,True,True)["rows"]
            if (r["page"],r["row"]) in flagged}
    if fields.keys()!=EXACT.keys()|SHORT:
        raise ValueError("Recheck eligible Army comparison fields.")
    for k,r in fields.items():
        basis="seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit"
        actual=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
                for h in r["matches"]]
        expected=[("name_agrees",*EXACT[k][2:4],"enlistment")] if k in EXACT else []
        if r["shared_identifier"] or r["comparison_basis"]!=basis or actual!=expected:
            raise ValueError(f"Recheck the exact or comparison-only field at {k}.")
    names=[((p,r),l,f,m) for p,r,l,f,m in db.execute("""
        SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial FROM source_records
        WHERE box_number=?""",(BOX,)) if (p,r) in flagged]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        counts,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name-band input.")
    for k,c in counts.items():
        expected=CASES[k].counts if k in CASES else EXACT[k][1] if k in EXACT else DOCUMENTARY[k]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck the Army name band at {k}.")


def page_cases(db,page,started,completed):
    p=f"b1282-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,28 if page==332 else 2,BOX),locator=f"Printed p. {page}; box 543 selected names and categories checked"),
        dict(army,key=p+"army",locator="Pinned extract; exact eligible references and literal name bands; protected values withheld"),
        dict(tech,key=p+"tech",locator="Images 44–46; entry date and civilian occupation field"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; use the applicable confirmed service and grade surname range; not an individual card",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI established July 1941; OSS established June 13, 1942",A),
    ]
    for img in sorted({a[4] for k,a in EXACT.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"Physical PDF image {img}; civilian categories visually reviewed"))
    prior=5 if page==332 else 1
    cases={r:(c.name,BOX,OLD,prior,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,_,_,_,img,day,label,kind) in EXACT.items():
        if pg!=page:
            continue
        before=day<"1942-06-13"
        note=(f"The full name and nonshared numeric field agree with the {day} Army entry. "
              "The civilian classification names neither an employer nor a school.")
        claim=result(None,None,f"{label} (Army civilian category)",kind,"medium",A,f"Recorded on {day}",
                     "documented_prewar" if before else "temporal_relation_uncertain",
                     f"{name}'s matched Army entry records the civilian category {label.lower()} on {day}.",
                     ("Recorded before formal OSS establishment, but after COI began. Work dates and first OSS role remain unknown."
                      if before else "The entry dates the recording, not work, school attendance or the first OSS posting."),
                     ("army",f"code-{img}"),("tech","timeline"))
        todo="identify school, enrollment dates and first posting." if kind=="student" else "find the signed named employer, exact duties and first posting."
        cases[r]=(name,BOX,OLD,prior,"high_confidence",OCCUPATION,None,note,f"Box {BOX}: {todo}",
                  ("army","tech",f"code-{img}"),[claim])
    if page==332:
        orgs,more,case=mowrer(db,p)
        docs.extend(more)
        docs.extend([
            source(p+"shd",SHD,"Dossiers individuels de résistants, GR 16 P (M)","Service historique de la Défense",
                   "Musée de la Résistance en ligne",None,"Image 1117, Mousis, Fernand François Alfred; candidate, not an OSS linkage",A),
            source(p+"mouzon",SHD_MOUZON,"Dossiers individuels d’agents des réseaux, GR 28 P 11","Service historique de la Défense",
                   "Musée de la Résistance en ligne",None,"GR 28 P 11 / 79, dossier 26484; André / Mouzon, Thérèse",A),
            source(p+"wiwi",WIWI,"Le réseau Wiwi de l’OSS 1943–1944",None,"Vent du Port",None,
                   "June–September 1943 chronology; specific wartime network context, not named civilian employment",C),
        ])
        cases[42]=case
    else:
        orgs,more,case=moynahan(db,p)
        docs.extend(more)
        cases[7]=case
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 543 evidence recheck")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        a.update(query_text=f"{cases[r][0]}: printed row, official filing and source-specific name, earlier employment and chronology review.",
                 query_variant_type="single_log_disposition_manual_revisit")
        if k in CASES or k in EXACT:
            band=CASES[k].counts if k in CASES else EXACT[k][1]
            a.update(research_notes=f"Literal Army name band: {sum(band)} records, not identified people.",
                     rejection_reasons=cases[r][7])
    return out


def mowrer(db,p):
    docs=[
        dict(source(p+"loc",LOC,"Edgar Ansel Mowrer and Lilian T. Mowrer Papers","Manuscript Division staff",
                    "Library of Congress",None,"Biographical Note (Edgar), 1914, 1933–40, 1942 and 1942–43; Scope and Contents for 1944 resignation papers",A),
             archival_identifier="MSS33803"),
        source(p+"frus",FRUS,"Mr. Owen Lattimore to Mr. Lauchlin Currie","Owen Lattimore","U.S. Department of State, Office of the Historian",
               "1941-11-02","Foreign Relations of the United States, 1941, The Far East, Vol. V, doc. 784, footnote 27: newspaper affiliation",A),
        dict(source(p+"mission",ENTRY210,"Records of the Office of Strategic Services, Entry 210: Washington Registry",
                    "National Archives and Records Administration","National Archives and Records Administration",None,
                    "Physical PDF image 96; report of Edgar Ansel Mowrer to William J. Donovan, December 3, 1941",A),
             archival_identifier="RG 226, Entry 210, WN#13146"),
        source(p+"donovan",NARA_COI,"William J. Donovan and the Establishment of the Office of the Coordinator of Information, July 1940–July 1941",
               None,"National Archives and Records Administration","2021-07-08",
               "Coauthorship with Donovan and date of COI establishment; does not date an individual OSS appointment",B),
        dict(source(p+"reorg","https://www.archives.gov/research/foreign-policy/related-records/rg-208",
                    "Records of the Office of War Information (RG 208)",None,"National Archives and Records Administration",None,
                    "Opening agency history: Executive Order 9182, June 13, 1942, transferred the Office of Facts and Figures functions into OWI",A),
             archival_identifier="RG 208, Executive Order 9182"),
    ]
    orgs=[existing_org(db,p+k,id_) for k,id_ in (("news",NEWS),("coi",COI),("off",OFF),("owi",OWI))]
    roles=[
        result("news","Chicago Daily News","War correspondent","employment","confirmed",A,
               "Documented in 1914 and again on November 2, 1941; continuous tenure not claimed","documented_prewar",
               "The Library of Congress identifies Mowrer as a Chicago Daily News war correspondent in 1914; a November 1941 State Department telegram again identifies him as a correspondent for that newspaper.",
               "Two dated observations are not a claim about uninterrupted employment, exact end date, or an immediate handoff to OSS.",
               ("loc","frus"),("donovan",),field="named"),
        result("news","Chicago Daily News","Paris bureau head","employment","confirmed",A,
               "1933–1940","documented_prewar",
               "The Library of Congress dates Mowrer's leadership of the Paris bureau of the Chicago Daily News to 1933–1940.",
               "These are bureau-assignment dates, not the end of his newspaper employment; the 1941 telegram separately identifies him with the same newspaper.",
               ("loc",),("frus",),field="named",start="1933",end="1940",location=("Paris",None,"France")),
        result("coi","Coordinator of Information","Far East fact-finding report to William Donovan","government_assignment","medium",A,
               "Autumn 1941 mission; final report dated December 3, 1941","documented_prewar",
               "The Washington Registry finding aid identifies Mowrer's December 3, 1941 report to Donovan about a Far East mission that autumn, during Donovan's tenure as Coordinator of Information.",
               "This is evidence of a specific reporting assignment. It does not establish his payroll status, a permanent COI title, or an OSS transfer. The November telegram separately identifies his newspaper role.",
               ("mission","donovan"),("frus","timeline")),
        result("off","U.S. Office of Facts and Figures","Deputy director","government_assignment","high",A,
               "1942, before the June 13 consolidation; exact appointment/end dates unknown","documented_prewar",
               "The Library of Congress lists Mowrer as deputy director of the Office of Facts and Figures in 1942. NARA dates the consolidation of that office into OWI to June 13.",
               "The agency chronology bounds the predecessor office; it does not identify this person's exact change of assignment or first OSS date.",
               ("loc","reorg"),("timeline",),start="1942",end="1942"),
        result("owi","U.S. Office of War Information","Deputy director","government_assignment","medium",A,
               "Deputy-director entry 1942–1943; finding aid separately mentions 1944 resignation records","temporal_relation_uncertain",
               "The Library of Congress chronology gives an Office of War Information deputy-director role in 1942–1943.",
               "The collection also lists resignation papers in 1944; the role dates need not equal the date agency employment ended. OWI began the same day as formal OSS, so sequence relative to his individual OSS filing remains unproved.",
               ("loc",),("reorg","timeline"),start="1942",end="1943"),
    ]
    return orgs,docs,(
        "Edgar A Mowrer",BOX,OLD,5,"high_confidence",EARLIER,None,
        "The rare exact initialized name and WAE index grade align with the manuscript archive, a contemporary State Department telegram, and an OSS finding aid tying the expanded name to Donovan. The newspaper roles are established; his appointment to OSS is not dated.",
        "Box 543: read the WAE engagement papers and first appointment; compare the dates of newspaper work, the special assignment, and the two federal posts before selecting a last civilian or immediate affiliation.",
        ("loc","frus","mission","reorg"),roles)


def moynahan(db,p):
    docs=[
        source(p+"moynahan",AHF,"John Francis Moynahan","Atomic Heritage Foundation staff",
               "National Museum of Nuclear Science & History / Atomic Heritage Foundation",None,
               "Biography and timeline: May 25, 1942 active-duty call, World War II Army Air Forces and OSS; no civilian employer",B),
    ]
    orgs=[existing_org(db,p+"army-org",ARMY_ID)]
    roles=[
        result("army-org","Army","Called to active duty","military_assignment","high",B,
               "May 25, 1942; exact unit and end date unknown","documented_prewar",
               "The institutional chronology dates John Francis Moynahan's call to active duty to May 25, 1942 and records subsequent wartime Army Air Forces and OSS service.",
               "The call precedes formal OSS creation. The source does not specify his unit on the call date, the first OSS posting, or which unit preceded OSS.",
               ("moynahan",),("timeline",),start="1942-05-25"),
    ]
    return orgs,docs,(
        "John F Moynahan",BOX,OLD,1,"high_confidence",ARCHIVE,None,
        "The existing high-confidence identity is supported by the expanded matching name and explicitly stated Army Air Forces and OSS chronology. The dated active-duty call adds earlier history; the Newark reporter namesake lacks an independent bridge.",
        "Box 543: obtain signed employer, May 1942 unit and first OSS orders; keep Boston College as education. Do not infer an earlier public-relations employer from the Manhattan Engineer District or postwar consulting.",
        ("moynahan",),roles)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    validate_baseline(db,archive)
    left,right=(page_cases(db,p,started,completed) for p in (332,333))
    left["bundle_version"]="b1282-box543-v1"
    for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[k].extend(right[k])
    return left


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
