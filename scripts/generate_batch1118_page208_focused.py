"""Replay three archival career and identity reviews on printed page 208."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1118-p208-focused-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page208-focused_batch-1118_2026-11-29.json"
HERB = "a54f0dd8-9722-57dc-8099-c9534ce6e916"
LOVERING = "74e556b4-ddc6-564f-bfda-f06a5537500d"
MARGARET = "aaa2ecfa-b5c4-53bf-b917-8bc0666115e6"
HERB_ID = ("The university's collection names the distinctive Herb Hilscher and explicitly links his journalism to OSS service. "
           "The National Register bibliography independently expands his name to Herbert H. Hilscher in a 1940 Alaska publication. "
           "The published history also names Herbert Hilscher as an Alaskan journalist working with OSS.")
LOVERING_ID = ("The printed index reads Lorering. The ambulance research database explicitly cross-references that unusual "
               "index spelling to Lovering Hill, and archival sources independently corroborate the distinctive full name and "
               "two successive periods of American Field Service work in France. The original OSS jacket still needs review.")
MARGARET_ID = ("The Getty finding aid identifies an OSS member named Margaret Hill and names her studies and excavation "
               "experience. The indexed entry has neither a middle initial nor a protected comparator; the Getty person's "
               "history is a candidate, not a confirmed match to this filing.")

MATERIALS = (
    ("hilscher-papers","https://archives.consortiumlibrary.org/collections/specialcollections/hmc-1001/",
     "Herb Hilscher papers","Arlene Schmuland; updated by Mariecris Gatlabayan","University of Alaska Anchorage, Consortium Library",
     None,"HMC-1001, biographical note; exact employers and separate OSS service",B),
    ("alaska-byline","https://npgallery.nps.gov/GetAsset/adad0bda-9d93-46d8-aa75-671c6558e8da",
     "Government Hill Federal Housing Historic District: National Register registration form",None,"National Park Service",
     None,"Section 9, Hilscher, Herbert H., Alaska Life Magazine, August 1940, pp. 3 and 11",B),
    ("wartime-history","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf",
     "Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley","Praeger; World Radio History reproduction",
     "1989","North Pacific chapter: Hilscher named as an Alaskan journalist and OSS staff member; no exact OSS entry date",C),
    ("afs-history","https://the-afs-archive.org/files/item/AFSwiththeFrenchArmies.pdf","Friends of France: The American Field Service in France, 1939–1940",
     None,"Archives of the American Field Service and AFS Intercultural Programs",None,
     "PDF image 17, opening of The American Field Service in France, 1939–1940: Hill's legal practice and leadership",B),
    ("afs-letters","https://www.afsroots.org/all/story/library/4-ww2/Geller2/ww2dox3.html",
     "Elements of the American Field Service Archives of World War II: Box and folder lists","Larry D. Geller","American Field Service archive finding aid",
     None,"RG 2, Subgroup I, Paris Headquarters correspondence, Box 1, folders 1–5, and Box 2, folder 14",B),
    ("afs-renewal","https://afs.org/2017/03/30/julian-allen-lifelong-volunteer-man-of-mystery/",
     "Julian Allen: Lifelong Volunteer, Man of Mystery",None,"AFS Intercultural Programs",
     "2017-03-30","Section on renewed American Field Service in 1939; Lovering Hill coordinating in Paris",B),
    ("afs-research","https://www.researchgate.net/publication/408305605_Database_for_Volunteer_Ambulance_Units_in_the_Battle_of_France_1940",
     "Database for Volunteer Ambulance Units in the Battle of France 1940",None,"ResearchGate; author-supplied research database",
     "2026","Printed p. 242, Hill, Lovering; explicit cross-reference to OSS index spelling Lorering Hill","D_correlative_or_secondary"),
    ("frus","https://history.state.gov/historicaldocuments/frus1936v03/d13",
     "Foreign Relations of the United States, 1936, Volume III, Document 13",None,"U.S. Department of State, Office of the Historian",
     "1936","Report on the appointment to the Egyptian Mixed Courts; note 1 identifies the lawyer as Lovering Hill",A),
    ("getty","https://www.getty.edu/research/collections/static/pdf/910130.pdf",
     "Finding aid: Otto Wittmann papers relating to the Art Looting Investigation Unit",
     None,"Getty Research Institute",None,"Collection 910130, Biographical/Historical Note; Margaret Hill candidate, not linked to Box 334",B),
)


def build():
    index,army,*_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,locator="Printed p. 208, Boxes 334–335; protected information omitted"),
               dict(army,key=P+"army",access_date=DATE,locator="Official name comparisons for p. 208; protected information omitted")]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    organizations = [
        dict(key=P+"hearst",organization_id="90bde774-72dd-531c-ab8c-0251ee834578",canonical_name="Hearst newspapers",
             historical_name="Hearst group of newspapers",aliases=["Hearst group"],sector="journalism_and_media",
             organization_type="newspaper group",country="United States",
             normalization_notes="The source's collective historical wording is preserved; no individual newspaper is inferred."),
        dict(key=P+"lake",canonical_name="Lake Washington Shipyards",historical_name="Lake Washington Shipyards",
             sector="business_and_industry",organization_type="shipbuilding company",state_or_region="Washington",country="United States"),
        dict(key=P+"afs",organization_id="393fb75c-520a-5a51-91d6-0df0f0983f58",canonical_name="American Field Service",
             historical_name="American Field Service",aliases=["AFS","American Field Service ambulance corps"],
             sector="labor_nonprofit_and_religion",organization_type="volunteer ambulance service",country="United States",
             active_dates="1914-present; wartime ambulance service before later educational mission",
             normalization_notes="Paul Ullman's relationship is recorded as volunteering, not employment."),
    ]
    people,attempts,affs,claims = [],[],[],[]

    def ref(k,locator=None,how="context_only"):
        return dict(source_key=P+k,locator_override=locator,support_type=how)

    def refs(row,*support,context=()):
        return [ref("index",f"Printed p. 208/{row}, Box {334 if row<=25 else 335}"),ref("army"),
                *(ref(k,how="supports") for k in support),*(ref(k) for k in context)]

    def review(row,pid,names,status,who,identity,note,step,evidence,**extra):
        action = f"Review Box {334 if row<=25 else 335}. {step}"
        people.append(dict(person_id=pid,identity_status=who,identity_evidence=identity,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high",**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 208/{row}: "{names}"; exact name, OSS, archive and occupation checks; '
                                        f'reviewed {", ".join(r["source_key"].removeprefix(P) for r in evidence)}.',
                             query_variant_type="page208_focused_wartime_and_civilian_history",attempt_number=1,
                             started_at=DATE+"T22:05:00-05:00",completed_at=DATE+"T22:09:14-05:00",
                             outcome="source_reviewed",sources_reviewed=len(evidence),research_notes=note,next_action=action,
                             research_agent_version=VERSION))

    def claim(key,pid,kind,statement,note,identity,timing,evidence,q=B,confidence="high",pub="published",link=None):
        claims.append(dict(key=P+key,person_id=pid,affiliation_key=link,claim_type=kind,claim_text=statement,
                           evidence_paraphrase=note,identity_match_assessment=identity,temporal_assessment=timing,
                           source_quality=q,claim_confidence=confidence,publication_status=pub,match_notes=identity,sources=evidence))

    def role(key,pid,organization,as_found,title,relation,day,precision,basis,who,identity,statement,timing,evidence,
             q=B,confidence="high",pub="published",**extra):
        link = P+key
        affs.append(dict(key=link,person_id=pid,organization_key=P+organization if organization else None,
                         organization_name_as_found=as_found,role_title=title,relationship_type=relation,
                         start_date=day,date_precision=precision,pre_oss_temporal_basis=basis,
                         identity_confidence=who,source_quality=q,claim_confidence=confidence,publication_status=pub,
                         research_notes=timing,**extra))
        claim(key+"-claim",pid,"occupation" if relation=="unknown" else "other_pre_oss_affiliation",statement,timing,
              identity,timing,evidence,q,confidence,pub,link)

    hrefs = refs(28,"hilscher-papers","alaska-byline",context=("wartime-history",))
    review(28,HERB,"Herbert H. Hilscher / Herb Hilscher","documented_prewar_employer_found","high_confidence",HERB_ID,
           "The collection guide records Hearst work upon his return in 1938 and shipyard editorship during 1942. "
           "The 1940 Alaska Life byline corroborates the full name but does not establish a staff job at that magazine.",
           "Confirm the exact Hearst title and masthead dates, and look for the dated OSS appointment.",
           hrefs,name_variants=["Herb Hilscher"])
    role("hilscher-hearst",HERB,"hearst","Hearst newspaper corporation","Newspaper work; title not stated","employment",
         "1938","Year of joining as reported in the finding aid","documented_prewar","high_confidence",HERB_ID,
         "Herbert H. Hilscher went to work for Hearst's newspaper organization upon returning to the United States in 1938.",
         "The finding aid identifies the employer, but no newspaper title, payroll interval, or last-civilian-employer claim.",
         hrefs,country="United States")
    role("hilscher-shipyard",HERB,"lake","Lake Washington Shipyards","Editor, On the Ways","professional_affiliation",
         "1942","One calendar-year observation; tenure not asserted","temporal_relation_uncertain","high_confidence",HERB_ID,
         "Herbert Hilscher edited the Lake Washington Shipyards employee newspaper On the Ways in 1942.",
         "The collection guide records the editorship and later wartime service without giving a payroll arrangement or an exact transition date.",
         hrefs,pub="publish_qualified",state_or_region="Washington",country="United States")

    lrefs = refs(4,"afs-letters","afs-history","afs-renewal","afs-research","frus")
    review(4,LOVERING,"Lorering Hill / Lovering Hill","requires_archival_review","high_confidence",LOVERING_ID,
           "American Field Service records document volunteer organization in Paris in 1939–40; a State Department record "
           "documents legal practice in 1936. No firm is named in the direct government evidence and neither role is established as immediately prior to OSS.",
           "Compare the OSS jacket to the contemporary records and seek a dated law-firm or last civilian role.",
           lrefs,name_variants=["Lovering Hill"])
    role("hill-afs",LOVERING,"afs","American Field Service","Volunteer administrator and head of French ambulance sections","volunteer",
         "1939","1939–1940 activity documented; date of departure is not asserted","documented_prewar","high_confidence",LOVERING_ID,
         "Lovering Hill helped reorganize the American Field Service in Paris in 1939 and headed its ambulance sections in France.",
         "The finding aid and institutional accounts establish pre-OSS volunteer coordination rather than civilian employment.",
         lrefs,city="Paris",country="France")
    role("hill-law",LOVERING,None,None,"Lawyer","unknown","1936","Dated 1936 diplomatic reference; tenure not asserted",
         "documented_prewar","high_confidence",LOVERING_ID,
         "A 1936 State Department dispatch identifies Lovering Hill as a lawyer practicing in Paris.",
         "The dispatch records his occupation and location, not the firm, salary, or appointment to the post for which he was recommended.",
         [ref("index","Printed p. 208/4, Box 334"),ref("afs-research"),ref("frus",how="supports"),ref("afs-history",how="supports")],
         A,occupation="Lawyer",city="Paris",country="France")

    mrefs = refs(5,context=("getty",))
    review(5,MARGARET,"Margaret Hill / Margaret Hill Wittmann","needs_identity_review","probable",MARGARET_ID,
           "The account of an OSS member with an identical name is a specific lead, but the official Army name search also returned unrelated or unlinked candidates. "
           "The research did not assign Radcliffe or the archaeology organization as an employer.",
           "Check the original jacket for her wartime office and an independent identifier before linking the Getty biography.",mrefs)
    claim("margaret-lead",MARGARET,"identity","The Getty finding aid identifies a possible match for this Margaret Hill filing.",
          "The finding aid identifies an OSS member of this name. The link to this Box 334 index line is not confirmed.",
          MARGARET_ID,"No dated pre-OSS affiliation published on this evidence alone.",mrefs,confidence="medium",pub="publish_qualified")
    return dict(bundle_version=VERSION,reviewer="Before OSS page 208 focused archival reviewer",sources=sources,organizations=organizations,
                person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
