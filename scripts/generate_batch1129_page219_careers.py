"""Replay five reviewed documentary cases on page 219."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1129-p219-careers-"
HUBBELL = "a7922239-92f1-5c45-938f-001c7e72e469"
SECOND = "c7f44b4c-997d-5e97-a2d6-dfd3a8343915"
HUDDLESTON = "879d7f0e-79f2-5f0d-a97f-ab34007714a5"
HUDSON = "646539a8-4980-57ff-a041-098235dad3e0"
HUET = "086cfbc9-ac66-5405-b8e5-7191e61dba78"
OUTPUT = ROOT / "research/evidence-page219-careers_batch-1129_2026-11-30.json"
IDS = {
    HUBBELL: "The OSS board report and commissioned Box 354 filing agree on the full indexed name and protected officer comparison field after standard leading-zero normalization. The 1941 radio feature independently confirms the Rockford technical post.",
    SECOND: "The ungraded Box 354 line matches the full name of the adjacent commissioned entry, but lacks a comparison field. The board report resolves the commissioned filing only; the two lines remain separate.",
    HUDDLESTON: "The University of Illinois records the distinctive full name Hale Holden Huddleston in Marketing in 1949, but gives no wartime identity link or pre-OSS enrollment date.",
    HUDSON: "The rare name and senior rank are consistent with the British officer named in wartime Gazette records and the historical account of SOE service. The U.S. filing does not explicitly state his branch, and no U.S. commission or OSS appointment is inferred.",
    HUET: "The index says French lieutenant-colonel. The French defense ministry identifies the same name and rank in the Vercors, the museum reproduces a document signed in that grade, and its OSS account documents the Allied liaison.",
}


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Boxes 354–355",
                 locator="Printed p. 219, rows 14–15, 24, 34 and 44")
    materials = (
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=14",
         "Office of Strategic Services board interviews, Allied Armies in Italy","Office of Strategic Services",
         "Hoover Institution Library & Archives","1944-05-04",
         "Printed p. 14, interview LI, Eugene A. Hubbell. Protected field omitted from project notes.",A),
        ("radio","https://www.worldradiohistory.com/Archive-Radio-News/40s/Radio-News-1941-08-R.pdf",
         "Radio News, August 1941: Police radio in the Midwest","Radio News",
         "Radio News / World Radio History","1941-08",
         "Police communications feature, Rockford paragraph and named staff; identifies Hubbell as chief",C),
        ("preserve","https://www.dupageforest.org/hubfs/News/Documents/Conservationist/conservationist-2013-fall.pdf?t=1521119206632",
         "The Conservationist, Fall 2013: McDowell Grove wartime history",
         "Forest Preserve District of DuPage County","Forest Preserve District of DuPage County","2013",
         "Camp McDowell article, paragraph on Hubbell's Rockford Police Department experience",B),
        ("illinois","https://www.trustees.uillinois.edu/trustees/minutes/1949/1949-02-17-uibot.pdf",
         "University of Illinois Board of Trustees minutes, February 17, 1949",
         "University of Illinois Board of Trustees","University of Illinois","1949-02-17",
         "Printed p. 274, degree list in Marketing; postwar, not evidence of earlier enrollment or employment",B),
        ("gazette","https://www.thegazette.co.uk/London/issue/35465/supplement/894/data.pdf",
         "Supplement to The London Gazette, 24 February 1942","War Office","The London Gazette","1942-02-24",
         "Printed p. 894, Duane Tyrell Hudson, General List; protected field omitted from project notes",A),
        ("gazette-rank","https://www.thegazette.co.uk/London/issue/37396/supplement/6187/data.pdf",
         "Supplement to The London Gazette, issue 37396","War Office","The London Gazette","1945-12",
         "Printed p. 6187, temporary colonel Duane Tyrell Hudson, General List",A),
        ("atkin","https://www.academia.edu/35641341/Section_D_for_Destruction_Forerunner_of_SOE_Appendix_2_Officers_Agents_and_Contacts_of_Section_D_of_the_Secret_Intelligence_Service",
         "Section D for Destruction: Forerunner of SOE, Appendix 2","Malcolm Atkin",
         "Pen & Sword; author-posted appendix","2017",
         "Biographical entry for Duane Tyrell Hudson; Selection Trust Group before 1935, then mining in Yugoslavia",C),
        ("huet-career","https://www.museedelaresistanceenligne.org/media.php?expo=&media=5562",
         "François Huet, dit Hervieux, chef militaire du Vercors","Guy Giraud and Philippe Huet",
         "Musée de la Résistance en ligne",None,"Contexte historique, section Carrière militaire",B),
        ("huet-signed","https://www.museedelaresistanceenligne.org/media.php?expo=&media=5581",
         "Report on Roger Guigou signed by Lieutenant-Colonel François Huet",
         "François Huet (original); Paulina Brault (catalog description)","Musée de la Résistance en ligne","1945-05-02",
         "Original signature and dated identification; Service Historique de la Défense, 16P 277221",A),
        ("huet-ministry","https://www.defense.gouv.fr/garde-nationale/actualites/maquis-du-vercors-gloire-larmes-loradour-alpin",
         "Le maquis du Vercors : la gloire et les larmes de l’Oradour alpin","French Ministry of the Armed Forces",
         "French Ministry of the Armed Forces",None,"Paragraph identifying Huet and the May 1944 lieutenant-colonel rank",B),
        ("huet-oss","https://museedelaresistanceenligne.org/media7570-Li-Operational-Group-i-Justine-dans-le-Vercors",
         "L’Operational Group Justine dans le Vercors","Guy Giraud","Musée de la Résistance en ligne",None,
         "Contexte historique, meeting between the OSS group and Huet in late June 1944",B),
    )
    sources = [index, *(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)]
    sources[1]["document_number"] = "HIA-GOODFELLOW-4-A-9-9-9"
    orgs = [
        dict(key=P+"rockford",canonical_name="Rockford Police Department",historical_name="Rockford Police Department",
             organization_type="municipal police department",sector="state_or_local_government",city="Rockford",
             state_or_region="Illinois",country="United States"),
        dict(key=P+"selection",canonical_name="Selection Trust Group",historical_name="Selection Trust Group",
             organization_type="mining group",sector="business_and_industry",
             normalization_notes="The biographical source does not identify the payroll subsidiary or link the later Zajača mine to this employment."),
        dict(key=P+"general-list",canonical_name="British Army — General List",historical_name="General List",
             organization_type="military personnel list",sector="military",country="United Kingdom"),
        dict(key=P+"grdi",canonical_name="1er Groupe de reconnaissance de division d’infanterie",
             historical_name="1er Groupe de reconnaissance de division d’infanterie",aliases=["1er GRDI"],
             organization_type="French Army reconnaissance unit",sector="military",country="France"),
        dict(key=P+"gamelin",canonical_name="French Army — Staff of General Maurice Gamelin",
             historical_name="État-major du généralissime Gamelin",
             organization_type="French military staff",sector="military",country="France"),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    def add(k,pid,org,found,role,kind,confidence,quality,statement,timing,refs,*,
            start=None,end=None,precision=None,temporal="documented_prewar",**location):
        status = "published" if confidence in {"confirmed","high"} and temporal!="temporal_relation_uncertain" else "publish_qualified"
        affiliations.append(dict(key=P+k,person_id=pid,organization_key=P+org if org else None,
                                 organization_name_as_found=found,role_title=role,relationship_type=kind,
                                 start_date=start,end_date=end,date_precision=precision,
                                 employer_name_status="named" if kind=="employment" else None,
                                 pre_oss_temporal_basis=temporal,identity_confidence="confirmed" if pid==HUBBELL else "high_confidence",
                                 claim_confidence=confidence,source_quality=quality,publication_status=status,
                                 research_notes=timing,**location))
        claims.append(dict(key=P+k+"-claim",person_id=pid,affiliation_key=P+k,
                           claim_type="occupation" if kind=="unknown" else "other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=timing,identity_match_assessment=IDS[pid],
                           temporal_assessment=timing,match_notes=IDS[pid],claim_confidence=confidence,source_quality=quality,
                           publication_status=status,sources=[dict(source_key=P+"index",support_type="context_only"),
                           *(dict(source_key=P+s,support_type="supports" if v else "context_only") for s,v in refs)]))

    add("hubbell-rockford",HUBBELL,"rockford","Rockford police department","Chief of police radio communications",
        "employment","confirmed",A,
        "A wartime OSS interview records Hubbell as the former chief of Rockford police communications; a 1941 trade journal also identifies him as chief there.",
        "The August 1941 issue dates the civilian work. The OSS interview dates his OSS entry to February 1943 and his subsequent commission to July 1943. It does not state the police job's exact end or prove no intervening employer.",
        (("board",True),("radio",True),("preserve",True)),precision="August 1941 observation; tenure endpoints unknown",
        city="Rockford",state_or_region="Illinois",country="United States")
    add("hudson-selection",HUDSON,"selection","Chester Beatty’s Selection Trust Group","Mining engineer",
        "employment","medium",C,
        "Malcolm Atkin's published appendix reports that Hudson worked for the Selection Trust Group in Canada and West Africa before moving to Yugoslavia in 1935.",
        "This earlier employment is reported by one detailed history. A subsidiary and exact dates are unverified. It is not evidence of who owned or employed him at the later Yugoslav mine, or of a transition into OSS.",
        (("atkin",True),("gazette",False)),precision="Reported before 1935; no employment endpoints")
    add("hudson-antimony",HUDSON,None,None,"Antimony mine manager","unknown","medium",C,
        "Atkin places Hudson in charge of an antimony mine at Zajača at the outbreak of WWII.",
        "The reported role predates British wartime service, but the mine operator and first OSS connection are not established. Do not classify antimony mining as petroleum work.",
        (("atkin",True),),start="1939",end="1939",precision="Observation at the outbreak of WWII",city="Zajača",country="Yugoslavia")
    add("hudson-general-list",HUDSON,"general-list","General List","Lieutenant (acting major)",
        "military_assignment","high",A,
        "The February 1942 London Gazette names Duane Tyrell Hudson as a lieutenant and acting major on the British Army General List.",
        "This records British military status before OSS existed. The 1945 Gazette records a later temporary colonel rank. Neither notice establishes when or whether Hudson formally joined OSS.",
        (("gazette",True),("gazette-rank",False)),start="1942-02-24",end="1942-02-24",
        precision="Single dated Gazette observation",country="United Kingdom")
    add("huet-gamelin",HUET,"gamelin","auprès du généralissime Gamelin","Orderly officer",
        "military_assignment","high",B,
        "The museum biography places François Huet on General Maurice Gamelin's staff as orderly officer through April 1940.",
        "The account gives the end month of this earlier French Army assignment. The museum places Huet in contact with a U.S. OSS group in June 1944; these records do not show a transfer into OSS.",
        (("huet-career",True),("huet-signed",False),("huet-oss",False)),end="1940-04",precision="End month reported; no precise start")
    add("huet-grdi",HUET,"grdi","1er GRDI","Assistant officer","military_assignment","high",B,
        "The museum chronology places Huet with the French Army's 1er GRDI in May 1940.",
        "The unit is dated years before the documented OSS liaison. The account dates his presence on May 10, not the full term, and gives no civilian employer.",
        (("huet-career",True),("huet-signed",False),("huet-ministry",False)),start="1940-05-10",end="1940-05-10",precision="Single observed service date")

    for row,box,pid,identity,status,refs,query,notes,next_step,variants in (
        (14,354,SECOND,"ambiguous","needs_identity_review",4,"Eugene A. Hubbell; Box 354 ungraded and commissioned filings, Rockford police and board report",
         "The official report directly fits the record with the matching private field. No date or direct alias link identifies the adjacent line.",
         "Compare folder labels and the personnel documents from both filings before merging or assigning the civilian role.",[]),
        (15,354,HUBBELL,"confirmed","documented_prewar_employer_found",4,"Eugene A. Hubbell; dated OSS board report, contemporary Rockford radio feature and county archive",
         "Earlier employment is verified. Do not adopt the internally inconsistent overseas arrival sequence in the board report or infer which day municipal work ended.",
         "Seek the Rockford staff roster or OSS employment form to establish the exact civilian-to-OSS sequence.",[]),
        (24,354,HUDDLESTON,"probable","needs_temporal_review",2,"Hale Holden Huddleston; wartime records, University of Illinois minutes and occupation",
         "The 1949 degree entry is not proof of pre-OSS student status or employment in marketing. The exact name is a useful lead for enrollment files.",
         "Locate the earlier enrollment or wartime employment record before assigning any status.",[]),
        (34,355,HUDSON,"high_confidence","needs_temporal_review",4,"Duane / Duane Tyrell / Bill Hudson; British General List, Selection Trust, SOE and Yugoslav mining",
         "British military standing is verified. The reported earlier Selection Trust employment is qualified and distinct from the later unnamed mine. No transfer to OSS or role in oil is established.",
         "Compare British SOE file HS 9/758/1 and the U.S. filing; seek mine ownership and personnel documents for the earlier roles.",["Duane Tyrell Hudson","Bill Hudson"]),
        (44,355,HUET,"high_confidence","needs_temporal_review",5,"François and Francois Huet, Hervieux; military career, Vercors and OSS liaison",
         "Documented French Army appointments and OSS liaison are not U.S. employment or evidence that he joined the OSS.",
         "Seek the index folder to identify the reason for filing and the earliest Allied coordination.",["François Huet","Hervieux"]),
    ):
        action = f"Review Box {box}. {next_step}"
        extra = dict(personnel_category="foreign_or_allied_military_personnel",allied_or_foreign_personnel=True,
                     commissioned_officer=True) if pid in {HUDSON,HUET} else {}
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=IDS[pid],name_variants=variants,
                           research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=action,**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 219/{row}: {query}.",query_variant_type="page219_documentary_careers",
                             attempt_number=1,started_at=DATE+"T02:32:00-05:00",completed_at=DATE+"T02:38:24-05:00",
                             outcome="source_reviewed",sources_reviewed=refs,research_notes=notes,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 219 career reviewer",sources=sources,organizations=orgs,
                affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
