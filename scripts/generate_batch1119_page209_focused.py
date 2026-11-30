"""Replay the Hinks civilian-to-Navy sequence and Hirsch identity review."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE

P = "b1119-p209-focused-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page209-focused_batch-1119_2026-11-29.json"
HINKS = "a1686f4b-3340-5fe5-9a51-a852a6fd1554"
RHODA = "0c7e0466-c875-5198-b0f6-b7c5c3930b4b"
HJELTNESS = "dca06f3e-aa8e-5e7b-bb5f-9a952012ab52"
HINKS_ID = ("The exact full name and Naval lieutenant commander grade agree with the index and the September 1942 trade notice. "
            "The U.S. Official Register lists Kenneth W. Hinks with the OSS Planning Staff, and a wartime OSS letter corroborates the name and service.")
RHODA_ID = ("Ann Todd's archival study expressly identifies a Washington OSS liaison by the exact distinctive name Rhoda K. Hirsch. "
            "The article establishes wartime identity, not a prior employer or a start date.")
HJELT_ID = ("The Army historical article gives the same distinctive full name and middle initial, identifies Hjeltness by the rank "
            "of captain in the OSS, and is corroborated by the exact-name military roster held by Denver Public Library.")

MATERIALS = (
    ("hinks-notice","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-09-07-BC.pdf",
     "Broadcasting, September 7, 1942","Broadcasting","World Radio History",
     "1942-09-07","Hinks Commissioned; named employer and Naval lieutenant commander commission",C),
    ("hinks-accounts","https://www.worldradiohistory.com/Archive-BC/BC-1937/1937-07-01-BC.pdf",
     "Broadcasting, July 1, 1937","Broadcasting","World Radio History",
     "1937-07-01","Radio Advertisers, Orange Crush entry; Hinks places advertising for the account at JWT",C),
    ("hinks-register","https://www.govinfo.gov/content/pkg/GOVPUB-CS1-3497893fa707a7a3803ce15b4ac4e6ad/pdf/GOVPUB-CS1-3497893fa707a7a3803ce15b4ac4e6ad.pdf",
     "Official Register of the United States, 1945","United States Civil Service Commission","Government Publishing Office",
     "1945","Printed p. 301, Office of Strategic Services, Planning Staff; Kenneth W. Hinks",A),
    ("hinks-letter","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100410005-4.pdf",
     "Office of Strategic Services memorandum to Commander Kenneth W. Hinks","Office of Strategic Services","CIA Reading Room",
     "1945-03-12","CIA-RDP13X00001R000100410005-4, March 12, 1945 memorandum; addressee used only for identity",A),
    ("rhoda-study","https://www.usmcu.edu/Portals/218/MCUJ_SpecialIssue_Gender_2018_web_1.pdf?ver=HA9aM5Xpu3kvg-nFoMhcCA%3D%3D",
     "Rumors, Lies, and Fake Radio Broadcasts: One Woman’s Pioneering Efforts in Psychological Warfare","Ann Todd",
     "Marine Corps University Journal, Gender Integration special issue","2018","Article starts on p. 65; notes, OSS liaison name",C),
    ("hjel-army","https://arsof-history.org/articles/v11n1_skokoski_page_1.html",
     "Skokoski's Journey","U.S. Army Special Operations Command History Office","Veritas",None,
     "Paragraph identifying Captain Melvin J. Hjeltness by full name with OSS in 1944; identity and date only",A),
    ("hjel-roster","https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf",
     "Members of the 10th Mountain Division",None,"Denver Public Library, 10th Mountain Division Resource Center",None,
     "PDF image 411, Hjeltness, Melvin J., 99TH INF; no individual service dates in this roster",A),
)


def build():
    index,army,*_=official()
    sources=[
        dict(index,key=P+"index",access_date=DATE,locator="Printed p. 209/6 and 21; Box 335 and Box 336"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, exact-name and protected comparison for printed p. 209"),
    ]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    organizations=[
        dict(key=P+"jwt",organization_id="f8d2cc18-f679-5448-ac45-9b3702b40376",canonical_name="J. Walter Thompson Co.",
             historical_name="J. Walter Thompson Co.",aliases=["J. Walter Thompson","JWT"],organization_type="advertising agency",
             sector="advertising_and_public_relations",city="New York",state_or_region="New York",country="United States",
             normalization_notes="The historical agency name is preserved; no modern successor is substituted."),
        dict(key=P+"navy",organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d",canonical_name="United States Navy",
             historical_name="United States Navy",aliases=["U.S. Navy","Navy"],organization_type="military service",
             sector="military",country="United States",active_dates="1794-present",
             normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation."),
        dict(key=P+"99inf",canonical_name="99th Infantry (U.S. Army)",historical_name="99TH INF",
             organization_type="military unit",sector="military",country="United States",
             normalization_notes="The roster abbreviates the unit name and supplies no subunit or service dates on this line."),
    ]
    people,attempts,affs,claims=[],[],[],[]

    def ref(k,how="context_only",loc=None):
        return dict(source_key=P+k,locator_override=loc,support_type=how)

    def review(row,pid,name,status,identity,note,refs,step,**extra):
        next_action=f"Review Box {335 if row==6 else 336 if row==21 else 337}. {step}"
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,research_status=status,
                           manual_review_required=True,archival_review_priority="high",next_action=next_action,**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 209/{row}: "{name}"; wartime service, prior employer, and dated sources.',
                             query_variant_type="page209_focused_archive_and_trade_review",attempt_number=1,
                             started_at=DATE+"T22:29:40-05:00",completed_at=DATE+("T22:36:04-05:00" if row==46 else "T22:33:30-05:00"),
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note,next_action=next_action,
                             research_agent_version=VERSION))

    def claim(k,pid,kind,statement,note,identity,refs,q=C,pub="published",link=None):
        claims.append(dict(key=P+k,person_id=pid,claim_type=kind,claim_text=statement,affiliation_key=link,evidence_paraphrase=note,
                           identity_match_assessment=identity,temporal_assessment=note,source_quality=q,claim_confidence="high",
                           publication_status=pub,match_notes=identity,sources=refs))

    hrefs=[ref("index",loc="Printed p. 209/6, Box 335; Lt Comd"),ref("hinks-notice","supports"),
           ref("hinks-accounts","supports"),ref("hinks-register","supports"),ref("hinks-letter","supports")]
    hnote=("The September 1942 notice names Hinks as vice president and account executive of the Chicago office while reporting his Naval commission. "
           "The wartime register and memorandum confirm the later OSS connection without dating his transfer.")
    review(6,HINKS,"Kenneth W. Hinks","verified_employer_found",HINKS_ID,hnote,hrefs,
           "Find dated Navy orders and the first OSS appointment; do not infer the last Navy station.",
           personnel_category="commissioned_naval_officer",commissioned_officer=True)
    for key,org,label,title,relation,day,precision,basis,statement,note,last,where in (
        ("hinks-jwt","jwt","J. Walter Thompson Co., Chicago","Vice president and account executive","employment","1937-07",
         "Account executive documented in 1937; vice presidency in September 1942; hiring and end dates not asserted",
         "strongly_date_bounded","Kenneth W. Hinks was a vice president and account executive at J. Walter Thompson Co. in Chicago when his Navy commission was reported in 1942.",
         "The contemporary trade notice names his civilian employer at the point of commissioning. No intermediate employer was found; the precise last workday and later OSS entry date are unknown.",
         True,dict(city="Chicago",state_or_region="Illinois",country="United States")),
        ("hinks-navy","navy","Navy","Lieutenant commander; first active assignment unverified","military_assignment","1942-09",
         "Commission publicly reported September 1942; exact effective day unknown",
         "temporal_relation_uncertain","A September 1942 notice reports Hinks's U.S. Navy commission as lieutenant commander before his documented 1945 OSS service.",
         "The trade notice documents the commission, not the precise Navy transfer or duration before his first OSS assignment.",
         False,dict(country="United States")),
    ):
        link=P+key
        pub="publish_qualified" if basis=="temporal_relation_uncertain" else "published"
        affs.append(dict(key=link,person_id=HINKS,organization_key=P+org,organization_name_as_found=label,role_title=title,
                         relationship_type=relation,start_date=day,date_precision=precision,pre_oss_temporal_basis=basis,
                         last_civilian_pre_service=last,identity_confidence="high_confidence",claim_confidence="high",source_quality=C,
                         publication_status=pub,research_notes=note,**where))
        claim(key+"-claim",HINKS,"last_civilian_pre_service" if last else "other_pre_oss_affiliation",
              statement,note,HINKS_ID,hrefs,pub=pub,link=link)

    rrefs=[ref("index",loc="Printed p. 209/21, Box 336"),ref("army"),ref("rhoda-study","supports")]
    rnote="The identified OSS role is wartime context. Neither the historical article nor the official Army comparison establishes earlier employment."
    review(21,RHODA,"Rhoda K. Hirsch","requires_archival_review",RHODA_ID,rnote,rrefs,
           "Find her appointment date and civilian-payroll history in a personnel record or earlier employer archive.")
    claim("rhoda-identity",RHODA,"identity","An archival study identifies Rhoda K. Hirsch as a wartime OSS liaison in Washington.",
          rnote,RHODA_ID,rrefs,pub="publish_qualified")
    mrefs=[ref("index",loc="Printed p. 209/46, Box 337"),ref("hjel-army","supports"),ref("hjel-roster","supports")]
    mnote="The military roster supplies the abbreviated unit and the Army history dates OSS service in 1944; neither establishes when the 99th assignment began or ended."
    review(46,HJELTNESS,"Melvin J. Hjeltness","needs_temporal_review",HJELT_ID,mnote,mrefs,
           "Check the 99th's dated rolls and the OSS jacket for transfer chronology and civilian employment.",
           personnel_category="commissioned_army_officer",commissioned_officer=True)
    link=P+"hjel-99inf"
    affs.append(dict(key=link,person_id=HJELTNESS,organization_key=P+"99inf",organization_name_as_found="99TH INF",
                     role_title="Army service in rostered unit",relationship_type="military_assignment",
                     date_precision="Wartime roster only; individual dates unknown",
                     pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",claim_confidence="high",
                     source_quality=A,publication_status="publish_qualified",research_notes=mnote,country="United States"))
    claim("hjel-99inf-claim",HJELTNESS,"other_pre_oss_affiliation",
          "A military roster lists Melvin J. Hjeltness with the 99th Infantry; it does not establish the assignment's sequence relative to OSS.",
          mnote,HJELT_ID,mrefs,A,pub="publish_qualified",link=link)
    return dict(bundle_version=VERSION,reviewer="Before OSS page 209 focused archive and career reviewer",sources=sources,
                organizations=organizations,person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
