"""Complete individual first-pass reviews on printed page 239."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1149-p239-close-"
OUT = ROOT / "research/evidence-page239-closing_batch-1149_2026-11-30.json"
I, T, R = "needs_identity_review", "needs_temporal_review", "requires_archival_review"
KALIFF = "55dc83d7-dd22-54bb-8e4c-5f1951491799"
KALOUDES = "3c43a2ea-7f83-5c38-94f8-bfc35f98a3f5"
CASES = (
    (1,387,"e8417e7d-8e77-5f3d-b2b9-7b93cf1a5783","ambiguous",I,"Myron Kahn; Kahn, Myron; Sy Myron Kahn separately; wartime diaries, Army and workplaces",
     "The exact printed field did not match the Army file. Four Army name-led candidates have different fields. A published wartime diary gives Sy as an additional given name; it does not identify the protected index field. No diary or civilian occupation is assigned.",
     "Verify signed full name and field type, then compare a dated workplace or unit record.",("army","kahn")),
    (3,387,"8700b346-0e82-5d39-bf49-400ce65ae152","probable",I,"Clarence Kailin; Clarence S. Kailin; Spanish Civil War roster, radio directories, Truax and OSS",
     "The Wisconsin Veterans Museum interview and the period radio directory refer to a named Madison radio enthusiast and Spanish Civil War volunteer. A later profile describes wartime training work. No found order links the unnumbered OSS filing to this chronology; neither a hobby license nor military field training is a verified prior employer here.",
     "Confirm locality and signature in the OSS intake, then date any confirmed radio job with a payroll or duty record.",("kailin-oral","kailin-radio","kailin-press")),
    (5,387,"73fc6d7e-3f1a-520d-a672-04e8ec1d009a","unresolved",R,"Minnie R. Kaiser; Minnie Kaiser; Minna and Minnie Kayser as search forms; official, press and 1940 directory discovery",
     "The rendered indexed R. is not negotiable. Period directories and the Gordonville historical exhibit lead to same-name people without a corroborating R. or an OSS appointment. Nothing establishes employer, nationality or a role at OSS.",
     "Obtain the signed R. expansion and recruitment locality before checking period civil-service and commercial directories.",("minnie",)),
    (6,387,"57882661-3fc5-587f-8c46-2cb478b86a63","unresolved",R,"Stuart B. Kaiser; Stuart Kaiser; Stewart as search spelling; federal, military and prewar occupation discovery",
     "The unnumbered row clearly reads Stuart B. The checked official discovery results and later business namesakes do not give the signed initial, relevant dates or an OSS link. No compatible name was found in the Army scan.",
     "Verify the signed middle name and first appointment, then search period registries in the documented locality.",("army",)),
    (8,387,"4768a4f2-2832-5871-b63a-825944b41cb5","unresolved",R,"Edward C. Kajer; Edward Kajer; Kayer as search spelling; Army, military archives and earlier work",
     "The exact Army field comparison and name screen had no hit. Later armed-forces lists and surname leads do not link Edward C. to the index or a workplace. The original C. and surname are preserved.",
     "Check the field label, signed C. expansion and first dated service appointment.",("army",)),
    (9,387,"bb7b1c4d-234a-54e8-9074-0c01c6a27e76","probable",I,"Leroy Kajiwara; LeRoy Kajiwara; UC, California period press, New York Tozai Club, federal wartime discovery",
     "California period press identifies a university student and the Pacific Citizen identifies a later New York community officer using the exact name. The wartime club description and Densho material do not link the unnumbered OSS row to that person or establish paid work.",
     "Find dates and location in the original personnel intake, then verify the candidate's institutional records or documented work.",("kajiwara-1935","kajiwara-1942","kajiwara-densho")),
    (10,387,"12ab0714-c637-5042-af69-c68c0670870f","unresolved",R,"John F. Kalalo; John Kalalo; Kalalo, John F.; U.S. and Philippine archive, wartime occupation",
     "The Army name screen had no compatible result, and official or period material found through surname discovery concerns other forenames, including a distinct Pedro Kalalo. The initial and identity are not inferred from geography or surname.",
     "Use the original signed first and middle names and service jurisdiction to select the matching register.",("army",)),
    (15,388,"bdc3667f-3163-5ad7-a904-8dc73df0ffc6","ambiguous",I,"James Kalexatos; Kalexatos, James; James K. Alexatos as comparison only; both index images and Denver roster",
     "The original index prints Kalexatos here (Box 388) and Alexatos, James K., T-5 on p. 5 (Box 9). The shared field and Denver roster strongly support a filing-variant lead but no independently attributable document gives the Kalexatos spelling. The protected field has no exact hit in this Army data series. The Box 9 already-documented work is not counted again.",
     "Compare signed names and documents in Boxes 388 and 9 before resolving the two filings; retain both printed rows.",("index5","denver","army")),
    (17,388,"f02ec85b-72ee-526d-8fc1-9ad245a4c9af","ambiguous",I,"Mary P. Kaleyias; Mary Kaleyias; Maria Kaleyias as variant; government staffing and period workplace sources",
     "A civil index names a Mary Kaleyias without P. It gives no historical job or agency match. The other indexed Kaleyias names provide no evidence of kinship, an employer or a shared file; the three entrants are kept separate.",
     "Read the original signed P. expansion and dated personal work record; do not borrow a service history from adjacent rows.",("mary",)),
    (19,388,"aeef533e-caa8-5c81-a622-7311b32fe2af","ambiguous",I,"Anthony J. Kali; Anthony Kali; Army, original identifier format and prewar jobs",
     "The nine-character printed field falls outside the exact eight-digit and optional seven-digit comparisons. There are two compatible Anthony J. Kali Army rows with distinct fields and dates. No break, shortening or interpretation of the indexed field is adopted, and neither civilian code is assigned.",
     "Inspect the original field type, signed initial and service dates before evaluating the two Army candidates.",("army",)),
    (20,388,"fe2d6714-e48a-5595-9711-3f83c363d10c","ambiguous",I,"Medard K. Kalich; Medard K. Kalick separately; Medard Kenneth Kalick; original images, WWII and Muscatine local records",
     "The original really prints Kalich and K. with a short protected field. Optional padding gave no hit. The Army record spells Kalick with K., and the Musser library index expands Medard Kenneth under Kalick. Those sources support investigating a variant but do not directly connect the Kalich serial, grade or folder. No occupation is transferred.",
     "Compare both original signed applications in Box 388 and identify the field type; leave records and spelling distinct until a bridge is found.",("army","musser")),
    (21,388,"8322d59a-4df9-5aee-ac75-dd5b526b2116","ambiguous",I,"Lieutenant Medard Kalick; Medard Kenneth Kalick; Medard K. Kalich as separate comparison; Army and local press",
     "The original Kalick row prints Lieutenant and has no initial or field. A same-surname Army entry uses Medard K. and a local newspaper index has Medard Kenneth Kalick. Neither ties the printed Lieutenant filing to a dated appointment or resolves the adjacent Kalich spelling. No military grade conversion or civilian occupation is adopted.",
     "Compare the signed names and dated commission in Box 388 with an independent historical service record.",("army","musser")),
    (22,388,KALIFF,"high_confidence",T,"Mendel S. Kaliff; Mendel Mickey Kaliff; Army commission, San Antonio university records and Kaliff Insurance history",
     "The distinctive exact initialized name, wartime Army officer status and reported OSS assignment agree across the index and the trade obituary. A March 1943 St. Mary's University paper names Mendel S. Kaliff as a former student in service; the company dates his insurance work to after the war. Retellings of the same obituary are not independent confirmations of the transfer.",
     "Get the initial Army commission, date of OSS orders and period transcripts. Do not label the family firm an earlier employer.",("kaliff-trade","kaliff-paper","kaliff-company","army")),
    (27,388,"e364e6c0-7081-5468-bc71-abba0432ec2f","unresolved",R,"V. J. Kallesjain; V J Kallesjain; Kallesjain, V.; surname variants and wartime personnel",
     "The rendered entry shows two initials and Pvt with no protected field. Search results did not identify a corroborated full name, service or work; the grade is not enough to infer a branch or nationality.",
     "Read both signed given names, original surname and dated service record or employment declaration.",()),
    (29,388,"e42c8c20-62c7-5a15-bf47-9dd6553dee4f","probable",I,"Signy Kallicott; Signy Callicott; Maryland university records, federal personnel and wartime occupation",
     "The June 1947 University of Maryland commencement program names Signy Kallicott among master's candidates. The program concerns a postwar credential and does not itself link the unnumbered OSS row or document earlier paid work.",
     "Obtain the original full name and recruiting locality, then check dated education and work records independently.",("signy",)),
    (31,388,"84eb197c-8010-5b69-8674-38ef3d3478f4","ambiguous",I,"Hans Kallman; Hans Kallmann; federal and German employment and university discovery",
     "Different names and careers appear under Kallmann. The claimant in the printed row has neither a middle initial, grade nor protected field to resolve these candidates. The broad Army history search did not give a verified named item; the graphic-arts lead is not an employer.",
     "Check the signed middle name, wartime location and dated appointment before comparing named German or U.S. records.",()),
    (33,388,"cbe1ea2d-7b59-56a0-895a-4ee6640a2692","unresolved",R,"Lydia A. Kalmanek; Lydia Kalmanek; Kalmanék and Kalmanec only as search variants; wartime civil service and employment",
     "No authoritative search tied the distinctive printed surname and A. to a dated OSS posting or workplace. The Army name screen found no candidate. No correction, marriage name or nationality is inferred.",
     "Use the signed A. expansion and enlistment or hiring locality before another wartime-directory search.",("army",)),
    (36,388,KALOUDES,"high_confidence",T,"George Kaloudes; Kaloudos as archival rendering; OSS Greece, recruiting report and prior work",
     "Two official releases name George Kaloudes in the same Greek Desk context. The report forwarded in February 1945 recounts the recruiting contact as arising from access to a boat he used. That narrative does not identify a maritime employer, fishing occupation, naval grade or source of income. A later similarly named historian or craftsperson is not assigned.",
     "Examine the original intake declaration and any dated port or work register. Do not infer that possessing or using a boat was paid employment.",("corfu","greekdesk")),
    (37,389,"3461a35c-8f28-5a17-bac8-06f27b2e6987","unresolved",R,"Elouise L. Kaltenbach; Elouise Kaltenbach; Eloise as search variant; official and period workplace search",
     "The original Elouise with L. is legible. Variant searches and the Army screen produced no corroborated wartime identity. The name remains distinct from similarly spelled families or records without a matching first name.",
     "Verify the signed given-name spelling and L. expansion, plus first appointment or prewar work locality.",("army",)),
    (38,409,"d7843b7f-7599-5d7f-99e2-f734a638fccd","unresolved",R,"Kalxon; literal asterisk; exact spelling; official finding aids and period discovery",
     "The filing prints Kalxon, an asterisk for the given field and the note no first n. There is no independently verified expansion, rank or corroborated identifier, and the asterisk does not establish that the surname is a code name.",
     "Request Box 409 specifically and read its folder label and signed documents; do not infer a first name or change the surname.",()),
    (41,389,"bf5582ea-d049-5ce7-b526-5bda1ac322d7","probable",I,"Satoru Kamikawa; Kamikawa, Satoru; WRA occupational inventory, period camp newspaper and OSS records",
     "A 1943 War Relocation Authority inventory and historical press references identify an exact-name lead at Manzanar. Neither independently connects that person to the unnumbered OSS entry; employment from the inventory or reporting at the camp is not attributed here.",
     "Compare the signed original name, dated recruitment locality and a corroborating identifier before assigning either of the occupational leads.",("wra","kamikawa-press")),
    (42,389,"fb7829cc-0e4f-5bf4-96e7-19266b5190ff","ambiguous",I,"Chester J. Kaminski; Chester Kaminski; original short field; Army and civilian directories",
     "Optional padding yielded no exact hit. Six Army candidates with a compatible first name and surname have different fields, including multiple J. entries. Contemporary and later same-name notices do not establish which one this file represents. No home address or later private material is relevant.",
     "Use the original seven-character field label, signed J. expansion and dated appointment before interpreting the Army candidates.",("army",)),
    (43,389,"08e4e75d-ac61-573b-981a-d93803faaa16","ambiguous",I,"John Kaminski; John Kamiński; wartime Army, official and contemporary work",
     "The index supplies no initial or protected field. The Army name screen returned 81 compatible name records and other groups contain many unrelated John Kaminski entries. Neither a broad dated match nor the modern surname variant distinguishes the filing.",
     "Find a signed middle name, wartime locality or duty unit and corroborate a second historical identifier before selecting any employer.",("army",)),
)


def src(tag,url,title,creator,publisher,date,locator,quality):
    return source(P+tag,url,title,creator,publisher,date,locator,quality)


def documents():
    idx, army, *_ = official()
    return [
        dict(idx,key=P+"index",stable_url=idx["stable_url"].split("#")[0]+"#page=239",locator="Printed p. 239; individual rows as noted"),
        dict(idx,key=P+"index5",stable_url=idx["stable_url"].split("#")[0]+"#page=5",locator="Printed p. 5/29, Box 9, James K. Alexatos"),
        dict(army,key=P+"army",locator="Pinned Army records; exact and separately labeled name-led comparisons, fields withheld"),
        src("kahn","https://ci.nii.ac.jp/ncid/BA2346236X","Between Tedium and Terror: A Soldier's World War II Diary, 1943–45",
            "Sy Myron Kahn","University of Illinois Press; bibliographic record via CiNii","1993","Byline distinguishes added given name; not an indexed-field match",B),
        src("kailin-oral","https://wisvetsmuseum.com/wp-content/uploads/2020/12/Kailin-Clarence_OH456.pdf","Oral History Interview with Clarence Kailin",
            "Clarence Kailin, interviewed by Mark D. Van Ells","Wisconsin Veterans Museum","1994","OH 456; radio and Spanish Civil War account, no first OSS appointment",B),
        src("kailin-radio","https://leehite.org/callbooks/Spring_1936_Radio_Amateur_Callbook.pdf","Radio Amateur Call Book Magazine, Spring 1936",
            None,"Radio Amateur Call Book","1936","Madison callbook entry for Clarence Kailin; hobby license context only",C),
        src("kailin-press","https://isthmus.com/archive/from-the-archives/unrepentant-red-clarence-kailin-looks-back-on-a-lifetime-of-fighting-the-good-fight/",
            "Unrepentant Red: Clarence Kailin looks back on a lifetime of fighting the good fight","Esty Dinur","Isthmus","2009-10-26","Reprint of 2001 profile; reports wartime radio training, no direct index link",C),
        src("minnie","https://lutheranmuseum.com/2025/04/15/another-minnie-kaiser/","Another Minnie Kaiser",None,"Lutheran Heritage Center & Museum","2025-04-15","Gordonville 1940 census discussion; not a documented M. R. identity match",B),
        src("kajiwara-1935","https://digicoll.lib.berkeley.edu/record/114419/files/jan_19350831.pdf","The Japanese American News, August 31, 1935",None,
            "The Japanese American News via UC Berkeley Library","1935-08-31","University enrollment item naming Leroy Kajiwara; not employment or OSS linkage",C),
        src("kajiwara-1942","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2306_Jul_09_1942.pdf","Pacific Citizen, July 9, 1942",None,
            "Pacific Citizen","1942-07-09","Printed p. 8, election of LeRoy Kajiwara to the Tozai Club; not a payroll record",C),
        src("kajiwara-densho","https://ddr.densho.org/ddr-ajah-6-67/","Leroy Kajiwara standing in field","Alameda Japanese American History Project",
            "Densho Digital Repository",None,"Item ddr-ajah-6-67; California identity lead",B),
        src("denver","https://history.denverlibrary.org/sites/history/files/10th%20Mountain%20Division%20Name%20Index%20%281%29.pdf","10th Mountain Division Name Index",
            "Denver Public Library","Denver Public Library",None,"PDF image 9, Alexatos James K.; protective field comparison only",B),
        src("mary","https://msa.maryland.gov/megafile/msa/stagsere/se100/se151/000000/000032/pdf/mdsa_se151_32.pdf","Maryland death index, 2004",None,
            "Maryland State Archives","2004","Name-only Mary Kaleyias entry, no P. expansion or historical work record",A),
        src("musser","https://musserpubliclibrary.org/local-history-genealogy/birth-marriage-death-index/?pg=K","Muscatine newspaper vital-record index, K",
            "Musser Public Library","Musser Public Library",None,"Kalick, Medard Kenneth; newspaper locator, not the personnel or commission record",B),
        src("kaliff-trade","https://amusementtoday.com/backissues/AT-April-2016-LoRes.pdf","Mendel S. Kaliff obituary",None,"Amusement Today","2016-04",
            "Printed p. 29, commissioning and subsequent OSS assignment; the insurance work began after wartime service",C),
        src("kaliff-paper","https://texashistory.unt.edu/ark:/67531/metapth842205/m1/4/","The Rattler, March 19, 1943",
            "St. Mary's University Ex-Students Association","St. Mary's University via The Portal to Texas History","1943-03-19",
            "Printed p. 4, Mendel S. Kaliff in ex-students in service list; specific unit or employer not stated",C),
        src("kaliff-company","https://kaliff.com/history","History","Kaliff Insurance","Kaliff Insurance",None,"Company states Mendel entered after World War II",B),
        src("signy","https://archive.hshsl.umaryland.edu/bitstream/10713/3875/1/1938-1948.pdf","University of Maryland commencement programs, 1938–1948",
            "University of Maryland","University of Maryland, Baltimore Digital Archive","1947-06-07","June 1947 program; Graduate School, Master of Arts candidate Signy Kallicott",B),
        src("corfu","https://www.elia.org.gr/userfiles/pdf_archieve/1945%202-2045%20Ionian%20Islands%2C%20Corfu%2C%20Erikoussa%2C%20Othon%CE%BFi%2C%20EDES%2C%20EAM-ELAS%2C%20Guerrillas%2C%20Metaxas%2C%20British%2C%20Ekonomou%2C%20%5B48%20pgs%5D%20226-210-WN7690.pdf",
            "Field Report from Major Oliver: Ionian Islands", "OSS Greek Desk","National Archives RG 226, Hellenic Literary and Historical Archive scan",
            "1945-02-20","RG 226, Entry 210, WN 7690, forwarding memo and printed report pp. 10–11",A),
        src("greekdesk","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100060006-2.pdf","Greek Desk field narrative",
            "Office of Strategic Services","CIA FOIA Electronic Reading Room",None,"CIA-RDP13X00001R000100060006-2, printed p. 38, name in wartime reporting context",A),
        src("wra","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01311/pdfa/01311-00023.pdf","War Relocation Authority occupational inventory, 1942–1943",
            "War Relocation Authority","Minnesota Historical Society", "1943-02-08","Printed inventory p. 44, Satoru Kamikawa candidate; personal fields omitted",A),
        src("kamikawa-press","https://discovernikkei.org/en/journal/2020/1/28/yochi-ukita/","Yochi Ukita historical account",
            None,"Discover Nikkei, Japanese American National Museum","2020-01-28","Historical recollection mentions a same-named reporter; candidate is not attributed to OSS",C),
    ]


def build():
    docs = documents()
    keys = {s["key"] for s in docs}
    org = dict(key=P+"army-service",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",canonical_name="United States Army",
               historical_name="U.S. Army",organization_type="military service",sector="military",country="United States")
    people, attempts, claims = [], [], []
    for row,box,pid,identity,status,query,note,step,refs in CASES:
        action = f"Review Box {box}. {step}"
        reviewed = tuple(dict.fromkeys(("index",*refs)))
        assert all(P+k in keys for k in reviewed)
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T10:02:00-05:00",completed_at=DATE+"T10:13:00-05:00",
                             query_text=f"p. 239/{row}, Box {box}: {query}. Index, targeted federal and period work discovery.",
                             query_variant_type="dated_record_or_case_level_referral",outcome="source_reviewed",sources_reviewed=len(reviewed),
                             research_notes=note+" Consulted: "+", ".join(P+k for k in reviewed)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    notes = {pid:note for _,_,pid,_,_,_,note,*_ in CASES}
    kaliff_time = ("The obituary says Army commissioning and subsequent OSS assignment. The original sequence and unit transfer dates are unknown; "
                   "the March 1943 notice corroborates service by then, not the exact branch or commission. The family company's own chronology places his employment there after the war.")
    aff = dict(key=P+"kaliff-army",person_id=KALIFF,organization_key=org["key"],organization_name_as_found="U.S. Army",
               relationship_type="military_assignment",role_title="Commissioned officer (reported before OSS assignment)",
               date_precision="Wartime sequence reported; transfer date not known",pre_oss_temporal_basis="probable_immediate",
               identity_confidence="high_confidence",claim_confidence="medium",source_quality=C,publication_status="publish_qualified",
               research_notes=kaliff_time)
    for pid,tag,text,timing,kind,quality,confidence,support,context in (
        (KALIFF,"kaliff-army-claim","A trade obituary reports that Mendel S. Kaliff was commissioned in the U.S. Army and subsequently assigned to OSS.",
         kaliff_time,"other_pre_oss_affiliation",C,"medium",("kaliff-trade",),("kaliff-paper","kaliff-company")),
        (KALOUDES,"kaloudes-recruitment","An OSS Greek Desk field report connects George Kaloudes's recruitment to contact over the use of his boat.",
         "The recruiting narrative concerns how they met; it does not identify any pre-OSS job, payroll employer or military branch.","identity",A,"high",("corfu",),("greekdesk",)),
    ):
        claims.append(dict(key=P+tag,person_id=pid,affiliation_key=aff["key"] if pid==KALIFF else None,
                           claim_type=kind,claim_text=text,evidence_paraphrase=text,identity_match_assessment=notes[pid],
                           match_notes=notes[pid],temporal_assessment=timing,claim_confidence=confidence,
                           publication_status="published" if confidence=="high" else "publish_qualified",source_quality=quality,
                           sources=[dict(source_key=P+s,support_type="supports") for s in support]+
                           [dict(source_key=P+s,support_type="context_only") for s in ("index",*context)]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 239 closing reviewer",
                sources=[dict(s,access_date=DATE) for s in docs],organizations=[org],affiliations=[aff],
                claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
