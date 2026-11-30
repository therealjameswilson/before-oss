"""Close page 216 first reviews, preserving uncertainty and separate filings."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1126-p216-closing-"
VERSION = P + "v1"
OUTPUT = ROOT/"research/evidence-page216-closing_batch-1126_2026-11-30.json"
HORN = "9f563005-6a79-543c-896c-d1998ad57b8f"
HORNBLOWER = "5b5a58df-5dda-5a8e-85b5-dde6ad54f7d6"
HORRIGAN = "daaa8f0f-67d2-5f23-83b8-abe87a051fb6"
JACK = "a40925e9-2b02-546b-b0dd-5cfa7fb53c0e"
SAMUEL = "7ac1aba1-4a0f-5254-9967-38eb66b993a4"
HORTOS = "52c115db-4133-5cc2-b357-fc11068bcc93"

# Line, box, person, indexed form and search variants, unlinked Army name
# comparators, assessment, notes, additional sources reviewed, follow-up.
ROWS = """4|348|915b0e30-9655-5c51-8e57-e5d804bc58cb|Zora Horak / Zora Horák / Zora Horáková|0|unresolved|Accent and surname variants did not produce a distinct dated employer or a contemporary link to this filing. Other Horák and Horáková wartime records do not establish nationality or identity.|-|Confirm signed spelling and language clues in the jacket before geographic disambiguation.
5|348|03ca50b6-4b6d-5a66-938b-da09497739db|James T. Horan / James Thomas Horan / James Horan|1|ambiguous|A 1943 Army name comparator does not share a protected bridge. A separate WWI naval name and later namesake leads do not establish this indexed person's work.|-|Obtain branch and a second identifier before comparing earlier work.
6|348|e6be5d21-6334-52a6-adfe-3a1cceff5da3|John Horan / J. Horan|78|ambiguous|Many Army name results lack a unique corroborating identifier; same-name references do not give a reliable link or earlier role.|-|Find a middle name, grade, and earliest assignment in the original records.
9|348|bb6c8dd5-3aba-5f5b-a432-f2f47cffff4d|T/Sgt Ned C. Horel / Ned Carleton Horel / Ned Horel|0|ambiguous|An exact expanded-name burial lead and a much later appointment calendar do not establish pre-OSS work or confirm the protected field. Later records are not backdated.|-|Inspect the technical-sergeant file, first military orders and a dated civilian record.
10|348|0b196961-0737-5ae7-b34e-b64d2f319761|John P. Horgan / John Horgan|3|ambiguous|Three Army name comparators lack a protected link. The New York State Military Museum roster has a wartime John Horgan entry without the P initial and does not link it to OSS.|ny-roster|Check full middle name, an independent service identifier and enlistment date before transferring any code.
13|348|6776efda-8f55-5006-bb8b-b2c3a4c9ec9c|Charles W. Horn / Charles Horn|6|ambiguous|Several Army entries and other exact-name records are plausible namesakes. No service or locality bridge distinguishes them for this unnumbered filing.|-|Read the appointment jacket for initial expansion and a datable disambiguator.
16|348|be8741e6-52af-51e2-9ad6-da5bb604fc42|William T. Hornaday / William Temple Hornaday|0|probable|The Army Heritage bibliography cites wartime William T. Hornaday papers; their contents have not been obtained. The Library of Congress documents the famous conservationist's death before OSS existed. Do not attach his biography.|hornaday-aha hornaday-lc|Retrieve the military papers, biographical metadata and original Box 348 file before assigning a predecessor.
18|348|33278cc5-19c7-55dc-b599-9daa045976f6|Estelie Dorot Horne / Estelle Dorothy Horne / Estelie D. Horne|0|unresolved|The print reads Estelie and Dorot. Expanded possibilities are search strings only. No linked assignment or employer was found.|-|Read the original signature and locality without silently expanding either field.
22|349|e38f672f-a400-5b6d-a6af-accaa47ca018|Gertrude Horner / G. Horner|0|ambiguous|A 1939 school-yearbook OCR lead lacks a second identifier and was not confirmed as this person. Other-part names and wartime references do not establish employment.|-|Check the original posting and any middle name before verifying a school or employer.
23|349|2c237e4f-14a9-5bc0-a1b0-4da94b417b9e|Lucy G. Horner / Lucy Horner|0|unresolved|Exact-initial and shortened wartime searches did not yield an earlier role tied to this source line; Lucile and other namesakes are not interchangeable.|-|Establish complete name and dated place of work from the archive.
24|349|59298e70-0259-5aea-b21f-e9f0a1fca538|Peter K. Hornsby / Peter Hornsby|0|ambiguous|The Science Museum railway oral-history description gives Peter Hornsby without the middle initial. Military and clergy namesake leads do not tie the oral history to this filing.|-|Check the original signed name and locality; do not infer a British connection or railway employer.
25|349|9e19f8fa-9141-5c5f-a675-e1a3764ff3ca|Helen Hornstein / Helen Hornstien / H. Hornstein|0|ambiguous|A cemetery name and unrelated academic and governmental Hornstein entries do not establish an earlier job or tie an exact identity to this filing.|-|Use the jacket for middle name, wartime posting and a separate dated identifier.
28|349|06973f04-bbc8-5c18-9e69-f617a0c07eba|Erwin N. Horrock / Erwin Horrock / Erwin Horrocks|0|unresolved|Wartime and alternate-spelling discovery produced no linked dated role. Other Horrocks officers are not this entry on surname evidence.|-|Confirm the middle name and original spelling before matching service records.
29|349|50f4b7e1-d415-54c7-bf18-976432d593f3|Donald H. Horst / Donald Horst / Don H. Horst|1|ambiguous|One Army name comparator dates to December 1945 and lacks a protected match. Its earlier occupation is not inferred.|-|Inspect the first appointment and determine the index identifier type and wartime branch.
30|349|e58c8318-383c-532b-90b7-15108aaf23b0|Harry Horstmann / Harry Horstman|2|ambiguous|Two exact Army names correspond to separate dated entries, one post-OSS, neither with the protected match. Other-initial Horstmann veterans are not substitutes.|-|Check the original rank and posting and compare both Army candidates before assigning any role.
31|349|b95b40b2-5f62-59ef-a77f-b81feb69e7d7|Arthur J. Horton / Arthur Horton|4|ambiguous|Four Army name results lack a direct identity bridge to the indexed line; wartime search does not separate them reliably.|-|Retrieve the full middle name, prior unit or locality from the jacket.
33|349|6706d23d-e2c9-5e3a-bfc0-f2a1b1750123|Everett R. Horton / Everett Horton|0|ambiguous|A secondary naval casualty roster names Everett R. Horton; nothing reviewed independently links that entry or earlier work to this OSS filing.|-|Check the commissioning or enlistment branch, dates, and any original source cross-reference.
34|349|96aaf425-6c1b-517b-b470-cbf5bf1b7694|Herman Horton / H. Horton / Samuel Herman Horton|5|ambiguous|Five Army name comparators lack an identity bridge. Samuel Herman Horton is documented separately, but using his middle name alone cannot link this filing.|fbi-career|Compare this jacket with Samuel H. Horton and any signed service records without transferring the FBI assignment.
37|349|3e2fd7b0-b329-5aff-8e20-4f2e4f18f2d8|JaNE G Horton / Jane G. Horton / Jane Horton|0|unresolved|Index capitalization is preserved. A normalized search found no independently tied wartime appointment or earlier employer.|-|Confirm the full name, location and first OSS posting.
38|349|63d7d328-62d3-5a40-94ff-ca8f3d8063ec|Phillip C. Horton / Philip C. Horton / Phillip Horton|0|unresolved|Neither given-name spelling produced an independently connected wartime or prior role. Other initials and bare surname results were excluded.|-|Retrieve signed spelling and dated geographic or service context.
39|349|03edfb59-aa46-50ee-887e-44367c2d3bdf|Raymond E. Horton / Raymond Horton / Ray E. Horton|3|ambiguous|Three Army names lack the protected match. A Ray E. Horton naval lead could be a namesake, not established as this filing.|-|Match the original branch and protected field before using enlistment or casualty sources.
41|350|530de3ca-b2df-53f9-b126-7d0a446b18d5|S. H. Horton / S Horton / Samuel H. Horton|0|ambiguous|The initials could describe more than one person. The explicit career memo supports the full Samuel H. Horton filing, not this separately boxed initials-only record.|fbi-career|Compare original Box 350 and Box 349 jackets and any explicit index cross-reference.
45|350|b1fdd30a-0a9f-5698-8a41-9e7c1b091cd2|2nd Lt Ladislaus L. Horvath / Ladislaus Horvath / László Horváth|0|ambiguous|Historical results for Ladislaus or László Horváth do not independently match the indexed initial, grade or protected field. No overseas job or nationality is inferred.|-|Identify the branch, a verified Hungarian or English spelling and a contemporaneous service link.
46|350|c4484383-ae41-50cf-9e58-ff6755b113fa|Lawrence B. Horvath / Lawrence Horvath / Larry B. Horvath|0|unresolved|Earlier-career and military discovery did not establish a reliable link to the exact filing. Other-initial Horvath records do not establish employment.|-|Use the original jacket to verify the middle name and a wartime locality."""

MATERIALS = (
    ("fbi-career","https://www.archives.gov/files/research/jfk/releases/2023/124-90092-10008.pdf",
     "Appointment of CIA Liaison Representative to Ottawa: FBI career summary", "Federal Bureau of Investigation",
     "National Archives JFK Assassination Records Collection","1949-05-02",
     "Letter, career paragraph; January 1940 entry and December 1944 resignation to accept OSS position",A,"124-90092-10008"),
    ("fbi-memo","https://www.archives.gov/files/research/jfk/releases/2023/124-90092-10007.pdf",
     "Appointment of CIA Liaison Representative to Ottawa: FBI office memorandum","Federal Bureau of Investigation",
     "National Archives JFK Assassination Records Collection","1949-05-02",
     "Office memorandum, opening paragraph; Samuel Herman Horton, FBI to OSS",A,"124-90092-10007"),
    ("coi-notes","https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full",
     "Historical notes on the Coordinator of Information Service Command and OSS recruiting",None,
     "Hoover Institution Library & Archives",None,
     "Opening leaves; April 1942 COI service-command section, Vanderbilt and Ensign William Horrigan",B,None),
    ("blue-book","https://osssociety.org/pdfs/Behind%20the%20Lines%20Series%20Compilation.pdf",
     "Blue Book: Behind the Lines compilation",None,"The OSS Society; Blue Book digitized facsimile","1946",
     "Contributors' notes, William J. Horrigan entry; USNR lieutenant and New York attorney, dates not stated",C,None),
    ("hsca","https://www.archives.gov/files/research/jfk/releases/180-10105-10060.pdf",
     "House Select Committee source notes: summary of July 30, 1942 OSS memorandum",
     "House Select Committee on Assassinations","National Archives JFK Assassination Records Collection",None,
     "Entry for July 30, 1942, Ensign Horrigan to Commander Vanderbilt; not the original memo",B,"180-10105-10060"),
    ("greek-roster","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel roster",
     None,"OSS Operational Groups historical site",None,"Greek Operational Group, Group VII: T/4 William S. Hortos",C,None),
    ("greek-nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
     "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",None,
     "Greece section, note 238; recruitment of OSS Greek groups from 122nd Infantry Battalion",B,None),
    ("greek-commemoration","https://static1.squarespace.com/static/5ffb9dbce3802f025d89e8bb/t/666fdccec0e6732a05a9e7a6/1718607054254/The%2BGreek%2BBattalion%27s%2BValor%2BCited%2BAs%2BStatue%2BIs%2BUnveiled.pdf",
     "The Greek Battalion's Valor Cited As Statue Is Unveiled",None,"The National Herald; archival reproduction",None,
     "Published roll of Company C, 2671st Special Reconnaissance Battalion volunteers; William S. Hortos",C,None),
    ("horn-ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1941_Index-start.pdf",
     "Ithaca Directory, 1941",None,"Tompkins County Public Library","1941",
     "Churches and congregations, Lutheran Church, Rev. Edward T. Horn",C,None),
    ("horn-1938","https://www.tcpl.org/sites/default/files/content/archive/ICD_1938_Index-start.pdf",
     "Ithaca Directory, 1938",None,"Tompkins County Public Library","1938",
     "Churches and congregations, Lutheran Church, Rev. Edward T. Horn",C,None),
    ("hornaday-aha","https://www.armyheritage.org/wp-content/uploads/ref-bibs/subjects/France/WW2/French%20Resistance%20WW2.pdf",
     "French Resistance research bibliography","U.S. Army Military History Institute","Army Heritage Center Foundation",None,
     "American contacts and operations section: William T. Hornaday Papers, one box",B,None),
    ("hornaday-lc","https://findingaids.loc.gov/repositories/19/resources/5431",
     "William T. Hornaday Papers","Library of Congress Manuscript Division","Library of Congress",None,
     "Biographical note; death of conservationist in 1937, different candidate",A,None),
    ("ny-roster","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
     "27th Infantry Division men federalized in 1940, surnames H",None,"New York State Military Museum",None,
     "John Horgan, no middle initial; not a verified match",B,None),
    ("korea-docs","https://db.history.go.kr/modern/level.do?levelId=ij_012_%241exp",
     "Provisional Government of the Republic of Korea historical documents, volume 12",None,
     "National Institute of Korean History",None,"Introductory history, OSS/China staff list; Jack E. Horton, R&A",B,None),
    ("hornblower-aas","https://www.americanantiquarian.org/proceedings/44539367.pdf",
     "Henry Hornblower memorial",None,"American Antiquarian Society",None,
     "Henry Hornblower II, Peabody Foundation archaeology and graduate work before wartime interruption",B,None),
    ("hornblower-museum","https://plimoth.org/about-us/who-we-are/our-founder",
     "Our Founder: Henry Hornblower II","Plimoth Patuxet Museums","Plimoth Patuxet Museums",None,
     "Biographical overview of studies and later career; does not give OSS dates",B,None),
)

SAMUEL_ID = ("Two May 1949 FBI records give the same full name and describe the Bureau-to-OSS transition. "
             "Samuel Herman matches the given name and middle initial on the Samuel H. Horton filing. "
             "The other two Horton entries do not have enough identifiers to inherit that working identification.")
SAMUEL_TIME = ("The FBI career summary dates service as a special agent from January 15, 1940 through resignation "
               "on December 17, 1944, specifically to take an OSS position. The exact starting day at OSS is unstated.")
HORRIGAN_ID = ("The COI notes give Ensign William Horrigan as assistant to Commander Vanderbilt. The July 1942 "
               "OSS memo summary names the same ensign reporting to Vanderbilt; the Blue Book contributor note "
               "gives William J. Horrigan and the Naval Reserve lieutenant grade matching the index.")
HORRIGAN_TIME = ("The Hoover archival notes place the role in the spring 1942 discussion of the COI Service Command, "
                 "before the June establishment of OSS. They do not provide personal posting dates or establish "
                 "an intervening assignment. The 1946 contributor note does not date his civilian legal career.")
HORTOS_ID = ("The OSS Greek Group VII roster reproduces the distinctive full indexed name and T/4 grade, "
             "and the published Company C commemorative roster independently includes the same name.")
HORTOS_TIME = ("The National Park Service describes the 122nd Infantry Battalion as the recruiting source for the "
               "OSS Greek teams. The two named rolls establish his membership in that OSS cohort, but his individual "
               "transfer order and exact predecessor assignment remain unverified.")
HORN_ID = ("Two Ithaca city directories identify a Rev. Edward T. Horn as pastor. The unnumbered OSS entry lacks "
           "an independent wartime identifier; the directories do not establish that the minister and the indexed person coincide.")
HORN_TIME = ("The directories show the Ithaca pastor at the congregation in 1938 and 1941, not exact tenure or "
             "the immediate predecessor role. Terms of employment were not established.")
HORNBLOWER_ID = ("The historically attested Henry Hornblower II has the same distinctive name and suffix. "
                 "Neither the AAS memorial nor the museum expressly links him to OSS, and the Army name encoding still needs review.")
HORNBLOWER_TIME = ("The AAS memorial describes graduate history study at Harvard interrupted during the war. "
                   "It does not date first enrollment, the point of interruption or OSS entry. It puts the family brokerage role after the war.")


def build():
    index, army, *_ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 348–350",
             locator="Printed p. 216; protected fields omitted"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; exact name/initial screening, not identity linkage"),
    ]
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE,document_number=num)
                   for k,u,t,a,r,d,l,q,num in MATERIALS)
    people, attempts, affs, claims = [], [], [], []

    def review(row,box,pid,name,hits,identity,note,refs,step,*,status=None,variants=None,attempt_number=1,candidate=False):
        action=f"Review Box {box}. {step}"
        status = status or ("requires_archival_review" if identity=="unresolved" else "needs_identity_review")
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           manual_review_required=True,next_action=action,
                           archival_review_priority="high" if identity in ("ambiguous","probable") else "medium",
                           **({"name_variants":variants} if variants else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 216/{row}, Box {box}: {name}; OSS, dated occupation and variant discovery; '
                                        f'{hits} unlinked Army name comparators; extra reviewed sources: {", ".join(refs) if refs else "none"}.',
                             query_variant_type="page216_name_variants_and_documentary_review",attempt_number=attempt_number,
                             started_at=DATE+"T01:16:45-05:00",completed_at=DATE+"T01:26:15-05:00",
                             outcome="candidate_found" if candidate else "source_reviewed",sources_reviewed=2+len(refs),
                             research_notes=note,next_action=action,research_agent_version=VERSION))

    for line in ROWS.splitlines():
        row,box,pid,name,hits,identity,note,refs,step=line.split("|")
        review(row,box,pid,name,hits,identity,note,tuple(refs.split()) if refs!="-" else (),step)
    review(14,348,HORN,"Edward T. Horn / Rev. Edward T. Horn / Edward Traill Horn",0,"probable",HORN_ID+" "+HORN_TIME,
           ("horn-ithaca","horn-1938"),"Compare wartime posting and exact suffix to the Ithaca candidate.",candidate=True)
    review(17,348,HORNBLOWER,"Henry Hornblower II / Henry 2nd L Hornblower II / Harry Hornblower","one held protected",
           "probable",HORNBLOWER_ID+" "+HORNBLOWER_TIME,("hornblower-aas","hornblower-museum"),
           "Compare the original jacket, Army name encoding and wartime Harvard departure before publishing the academic lead.",
           attempt_number=2,candidate=True)
    review(27,349,HORRIGAN,"Lt. William J. Horrigan / Ensign William Horrigan / William Horrigan USNR",2,"high_confidence",
           HORRIGAN_ID+" "+HORRIGAN_TIME,("coi-notes","blue-book","hsca"),
           "Find personal transfer orders and dated civilian legal work.",status="needs_temporal_review")
    review(36,349,JACK,"Jack E. Horton / Maj. Jack E. Horton",1,"probable",
           "The National Institute of Korean History names Maj. Jack E. Horton in the OSS/China staff roster. "
           "The unlinked Army name comparator does not identify this role or establish prior work.",
           ("korea-docs",),"Seek the OSS/China orders and Army accession record before transferring the Army comparator.",candidate=True)
    review(42,349,SAMUEL,"Samuel H. Horton / Samuel Herman Horton / S. H. Horton",1,"high_confidence",SAMUEL_ID+" "+SAMUEL_TIME,
           ("fbi-career","fbi-memo"),"Verify exact first OSS day and whether either abbreviated filing is linked.",
           status="completed",variants=["Samuel Herman Horton"])
    review(43,350,HORTOS,"T/4 William S. Hortos / William Hortos / William Hortus",0,"high_confidence",
           HORTOS_ID+" "+HORTOS_TIME,("greek-roster","greek-nps","greek-commemoration"),
           "Locate a personal 122nd roster, order or dated transfer before making an immediate-predecessor claim.",
           status="needs_temporal_review")

    orgs = [
        dict(key=P+"fbi",organization_id="fff33787-0b81-5d1f-b100-de040143cdcb",
             canonical_name="Federal Bureau of Investigation",historical_name="Federal Bureau of Investigation",
             organization_type="federal law-enforcement and counterintelligence agency",sector="federal_government",
             city="Washington",state_or_region="District of Columbia",country="United States",aliases=["FBI"],
             normalization_notes="Modeled as a government assignment, not a civilian company employer."),
        dict(key=P+"coi",organization_id="ce2d4c13-e4d9-5aed-955e-38b81f3b9c75",
             canonical_name="Office of the Coordinator of Information",historical_name="Office of the Coordinator of Information",
             organization_type="federal intelligence office",sector="federal_government",
             city="Washington",state_or_region="District of Columbia",country="United States",aliases=["COI"],
             active_dates="1941-1942",
             normalization_notes="Predecessor of the Office of Strategic Services; government assignment, not a civilian employer."),
        dict(key=P+"greek",organization_id="2405baa3-705e-5fce-9a65-25d343587817",
             canonical_name="122nd Infantry Battalion (Separate)",historical_name="122nd Infantry Battalion (Separate)",
             organization_type="United States Army infantry battalion",sector="military",country="United States",
             aliases=["Greek Battalion","122nd Infantry Battalion"],
             normalization_notes="The battalion and later OSS Operational Groups remain distinct organizations. These affiliations record a qualified recruiting pathway, not civilian employment."),
    ]
    rows = (
        ("fbi",SAMUEL,"Federal Bureau of Investigation","Special agent","government_assignment",
         "1940-01-15","1944-12-17","Exact career dates in FBI letter",True,"explicit_immediate","high_confidence","confirmed",
         "published",A,SAMUEL_ID,SAMUEL_TIME,("fbi-career","fbi-memo"),(P+"fbi")),
        ("coi",HORRIGAN,"COI Service Command","Assistant to Commander Vanderbilt","government_assignment",
         None,None,"Spring 1942 context; individual posting dates unknown",False,"documented_prewar","high_confidence","high",
         "publish_qualified",B,HORRIGAN_ID,HORRIGAN_TIME,("coi-notes",),(P+"coi")),
        ("greek",HORTOS,"122nd Infantry Battalion","Probable earlier Army battalion","military_assignment",
         None,None,"1943 recruiting pathway; no personal order",False,"probable_immediate","high_confidence","medium",
         "publish_qualified",B,HORTOS_ID,HORTOS_TIME,("greek-nps","greek-roster","greek-commemoration"),(P+"greek")),
        ("ithaca",HORN,"Lutheran Church, Ithaca","Pastor","professional_affiliation",
         None,None,"Seen in 1938 and 1941 directories",False,"documented_prewar","probable","medium",
         "needs_review",C,HORN_ID,HORN_TIME,("horn-ithaca","horn-1938"),None),
        ("harvard",HORNBLOWER,"Harvard University","Graduate student in American history","student",
         None,None,"Memorial places study before wartime interruption",False,"documented_prewar","probable","medium",
         "needs_review",B,HORNBLOWER_ID,HORNBLOWER_TIME,("hornblower-aas",),None),
    )
    for key,pid,name,role,rel,start,end,precision,immediate,temporal,identity,confidence,publish,quality,ident,timing,support,org in rows:
        full=P+key+"-role"
        affs.append(dict(key=full,person_id=pid,organization_name_as_found=name,role_title=role,relationship_type=rel,
                         start_date=start,end_date=end,date_precision=precision,immediate_pre_oss=immediate,
                         last_civilian_pre_service=False,pre_oss_temporal_basis=temporal,identity_confidence=identity,
                         claim_confidence=confidence,publication_status=publish,source_quality=quality,
                         research_notes=timing,**({"organization_key":org} if org else {})))
        context = {"coi":("blue-book","hsca"),"harvard":("hornblower-museum",)}.get(key,())
        refs=[dict(source_key=P+k,support_type="supports" if k in support else "context_only") for k in (*support,*context,"index")]
        claims.append(dict(key=full+"-claim",person_id=pid,affiliation_key=full,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=f"{role} — {name}.",evidence_paraphrase=timing,identity_match_assessment=ident,
                           temporal_assessment=timing,source_quality=quality,claim_confidence=confidence,
                           publication_status=publish,match_notes=ident,sources=refs))

    return dict(bundle_version=VERSION,reviewer="Before OSS page 216 closing reviewer",sources=sources,
                organizations=orgs,person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
