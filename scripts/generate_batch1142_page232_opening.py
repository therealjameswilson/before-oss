"""Replay the opening documentary reviews for printed page 232."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1142-p232-opening-"
OUTPUT = ROOT / "research/evidence-page232-opening_batch-1142_2026-11-30.json"
EDGAR = "9f417c70-101e-5c04-ba73-5b3bef9ffe53"
ELLSWORTH = "a9fedce4-1e40-578b-90a8-22f52f61a577"
BOOK = "https://api.pageplace.de/preview/DT0400.9783110651058_A39774397/preview-9783110651058_A39774397.pdf"


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 375–376",
             locator="Printed p. 232, rows 33 and 39"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; Army entry dated February 15, 1943"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; enlistment records and fields"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 171; civilian occupation 050"),
    ]
    docs = (
        ("chicago","https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.ENJOHNSON",
         "Guide to the Edgar N. Johnson Papers 1930–1966",None,
         "Hanna Holborn Gray Special Collections Research Center, University of Chicago Library",None,
         "ICU.SPCL.ENJOHNSON; biographical note, CV in Box 1 Folder 4 and wartime letters in Boxes 1–2",B),
        ("breunig",BOOK,"Five Months in Berlin: Letters of Edgar N. Johnson from Occupied Germany",
         "Werner Breunig (biographical essay); Werner Breunig and Jürgen Wetzel (editors)",
         "De Gruyter Oldenbourg","2020","Biographical sketch, printed pp. 7 and 11–14; edition preview",C),
        ("army-history","https://www.army.mil/article/269664/100_year_old_wwii_veteran_receives_special_forces_honor",
         "100-year-old WWII veteran receives special forces honor","Sgt. Dominique Cox",
         "United States Army","2023-09","Biography and ceremony account; identifies Army medic and volunteering into OSS",A),
        ("us asoc","https://mail.arsof-history.org/articles/24feb_ensuring_relevance_page_1.html",
         "Ensuring Relevance: The U.S. Army Special Operations Command (USASOC) History Office in 2023",None,
         "U.S. Army Special Operations Command History Office","2024-02",
         "Fulfillment of the Inform and Inspire Mission section; historian records interview and corroborates OSS Operational Groups service",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in docs)
    edgar_identity=("The index prints Dr. Edgar N. Johnson. Chicago's archival guide establishes the exact name, history doctorate, "
                    "Nebraska faculty appointment, and wartime OSS service. Breunig ties the same named historian to the university "
                    "bulletin and wartime appointment records in multiple archives.")
    ellsworth_identity=("The exact, nonshared protected field matches an Army entry under the full indexed name. "
                        "Four Army entries use the uninitialed spelling, so the name alone is not decisive. "
                        "The matched entry's Michigan residence and birth-year code agree with the official Army biography's "
                        "Michigan and age evidence, and that biography independently identifies his OSS service.")
    subjects = (
        (33,375,EDGAR,"verified_employer_found",edgar_identity,["Edgar Nathaniel Johnson"],
         "Edgar N. Johnson, Edgar Nathaniel Johnson; University of Chicago finding aid, university appointment and OSS recruitment chronology.",
         "The dated Nebraska-to-OSS move is established, and the scholarly biography cites earlier teaching at Madison and Culver.",
         "Use the Box 375 appointment papers and University of Nebraska bulletin to confirm the effective dates of the wartime leave; do not treat leave as permanent separation.",3),
        (39,376,ELLSWORTH,"requires_archival_review",ellsworth_identity,["Ellsworth Al Johnson"],
         "Ellsworth Johnson; exact protected-field and same-name Army comparisons, official OSS biography, medic service and Army-entry civilian category.",
         "Official reporting identifies an Army medic who volunteered for OSS; the Army entry separately supplies civilian laboratory work.",
         "Review Box 376 or the recorded Army history interview for his medic unit, transfer date and the name of the civilian laboratory, if documented.",6),
    )
    people, attempts = [], []
    for row,box,pid,status,identity,variants,query,findings,next_action,count in subjects:
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,name_variants=variants,
                           research_status=status,manual_review_required=True,archival_review_priority="medium",
                           next_action=next_action,**(dict(personnel_category="enlisted_army_personnel",commissioned_officer=False)
                           if pid==ELLSWORTH else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T06:29:00-05:00",completed_at=DATE+"T06:34:00-05:00",
                             query_text=f"Printed p. 232/{row}, Box {box}: {query}",query_variant_type="documentary_predecessor_review",
                             outcome="source_reviewed",sources_reviewed=count,research_notes=findings,
                             rejection_reasons=("The Madison post was a short visit, not the employer Johnson left for OSS." if pid==EDGAR else
                                                 "No named civilian laboratory or earlier medic station was identified."),
                             next_action=next_action,research_agent_version=P+"v1"))

    org_list = (
        ("nebraska","db6e6f2e-8d60-5f32-bc93-a45a1a056348","University of Nebraska","University of Nebraska","university",
         "academia_and_research","Lincoln","Nebraska",["University of Nebraska-Lincoln"],"Historical name remains the public employer wording."),
        ("wisconsin","4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4","University of Wisconsin-Madison","University of Wisconsin","university",
         "academia_and_research","Madison","Wisconsin",["University of Wisconsin","UW-Madison"],"Historical name is preserved alongside the modern campus name."),
        ("culver",None,"Culver Military Academy","Culver Military Academy","private school",
         "academia_and_research","Culver","Indiana",[],"This is service as a civilian teacher, not military rank."),
        ("us-army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army","U.S. Army","military service",
         "military",None,None,[],"Canonical Army service branch; specific medic unit is not established."),
    )
    organizations=[dict(key=P+k,canonical_name=name,historical_name=historical,organization_type=kind,sector=sector,
                        city=city,state_or_region=region,country="United States",aliases=aliases,normalization_notes=notes,
                        **({"organization_id":oid} if oid else {}))
                   for k,oid,name,historical,kind,sector,city,region,aliases,notes in org_list]
    candidates = (
        ("nebraska",EDGAR,"University of Nebraska","Professor of history","Historian","employment","1931-09","1943-02-20",
         "Faculty appointment start month; end denotes wartime release, not resignation",
         True,"high",C,"explicit_immediate",
         "The Nebraska faculty appointment began in September 1931. Johnson became a full professor in 1942 "
         "and was released effective February 20, 1943 to work for the OSS.",
         "The wartime release date in the biography is based on the university bulletin; it is not an exact OSS payroll start date.",
         [ref("breunig",locator_override="Physical pp. 17 and 19 (printed pp. 11, 13, and notes 25, 36–37)"),
          ref("chicago",locator_override="Biographical note; 1931 appointment and OSS work from 1943")]),
        ("wisconsin",EDGAR,"University of Wisconsin","Visiting professor of European history","Historian","employment","1939-09","1940-02",
         "Start and end months",False,"high",C,"documented_prewar",
         "Johnson taught as a visiting professor in Madison for one semester.",
         "The visiting appointment ran September 1939 to February 1940; it is distinct from Nebraska's 1943 wartime release.",
         [ref("breunig",locator_override="Physical p. 19 (printed p. 13, note 35)"),ref("chicago",support_type="context_only")]),
        ("culver",EDGAR,"Culver Military Academy","Teacher of European history","Teacher","employment","1922-09","1924-06",
         "Start and end months",False,"high",C,"documented_prewar",
         "Johnson taught European history at Culver Military Academy after his undergraduate studies.",
         "The biographical sketch dates the teaching to September 1922–June 1924; the military name of the school does not make it an assignment.",
         [ref("breunig",locator_override="Physical p. 13 (printed p. 7; identifies the private school and teaching dates)"),
          ref("chicago",support_type="context_only")]),
        ("us-army",ELLSWORTH,"Army","Army medic","Medic","military_assignment",None,None,
         "Army entry February 1943; medic appointment and OSS transfer dates not stated",True,"high",A,"explicit_immediate",
         "Ellsworth Johnson was serving as an Army medic when he volunteered for OSS.",
         "The official biography explicitly places his Army medic role at volunteering and then describes OSS training. "
         "The earlier medic unit, grade at volunteering, and precise dates are not stated.",
         [ref("army-history",locator_override="Biography paragraphs 2–6; role at volunteering"),
          ref("us asoc",support_type="context_only"),ref("army",support_type="context_only")]),
        ("lab",ELLSWORTH,None,"Laboratory technician or assistant","Laboratory technician or assistant","unknown","1943-02-15",None,
         "Army-entry observation; not job start",False,"medium",A,"temporal_relation_uncertain",
         "The February 1943 Army entry records a civilian laboratory technician or assistant category.",
         "The record supplies neither the workplace nor the dates of employment. The civilian category does not identify the service unit "
         "or imply that the medic assignment began at enlistment.",
         [ref("army"),ref("tech"),ref("codes"),ref("army-history",support_type="context_only")]),
    )
    affiliations,claims=[],[]
    for tag,pid,as_found,role,occupation,kind,start,end,precision,immediate,confidence,quality,temporal,statement,limits,refs in candidates:
        key=P+tag+"-affiliation"
        ident,loc=(edgar_identity,"Printed p. 232/33, Box 375") if pid==EDGAR else (ellsworth_identity,"Printed p. 232/39, Box 376")
        pub="publish_qualified" if confidence=="medium" else "published"
        affiliations.append(dict(key=key,person_id=pid,organization_name_as_found=as_found,role_title=role,occupation=occupation,
                                 relationship_type=kind,start_date=start,end_date=end,date_precision=precision,
                                 immediate_pre_oss=immediate,last_civilian_pre_service=False,pre_oss_temporal_basis=temporal,
                                 identity_confidence="high_confidence",claim_confidence=confidence,source_quality=quality,
                                 publication_status=pub,research_notes=limits,
                                 **({"organization_key":P+tag} if as_found else {})))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_text=statement,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "occupation" if tag=="lab" else "other_pre_oss_affiliation",
                           evidence_paraphrase=statement,identity_match_assessment=ident,temporal_assessment=limits,match_notes=ident,
                           claim_confidence=confidence,source_quality=quality,publication_status=pub,
                           sources=refs+[ref("index",support_type="context_only",locator_override=loc)]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 232 documentary reviewer",sources=sources,organizations=organizations,
                affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
