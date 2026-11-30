"""Replay the individual reviews and unresolved case dispositions on page 231."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1141-p231-closing-"
OUTPUT = ROOT / "research/evidence-page231-closing_batch-1141_2026-11-30.json"
U, M, Q = "unresolved", "ambiguous", "probable"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"

ROWS = (
    (1,373,"d526af0c-d359-513a-bd00-684bd765baec",Q,I,
     "Charles O Jenssen, Charles Jenssen and Jensen; Norwegian group and earlier military rosters",
     "The Denver roster names Charles O. Jenssen in the 99th Infantry Battalion, Company B. Unlike the individually corroborated Norwegian Operational Group cases, this sparse index line has no grade or protected field, and the other roster does not independently bridge the filing or date the transition.",
     "Compare the signed file and a dated 99th Battalion or other Army posting before publishing the roster match.",("denver","norso")),
    (2,373,"720b5106-72a9-51e3-97ef-eecc3b8bdbdd",U,R,
     "Mate Jercinovic, Jerčinović and Matej; Yugoslav and wartime archival discovery",
     "The regional surname and First World War matches do not support a dated Second World War role for this indexed name. The unaccented spelling is not silently corrected.",
     "Locate a signed name with original-language spelling, recruiting office and wartime organization.",()),
    (3,373,"f06b23e3-e840-5dd2-946f-46aa6c88ea9e",M,I,
     "John R Jerome, John Jerome; Army protected-field crosscheck, wartime general orders and city-directory discovery",
     "No exact Army field hit. Infantry and directory candidates do not corroborate the middle name and protected field together.",
     "Check the original field and signed name against a dated posting and a prior-work form.",("army",)),
    (4,373,"ef670ec4-5dcb-5c96-9c9c-073b337f623d",U,R,
     "Pyllis J Jerup, Phyllis J Jerup, and Jerup/Jørup; WWII archives and occupational discovery",
     "The printed name is P y l l i s without h. Maritime and surname results are not individual evidence and do not verify either search variant.",
     "Obtain the signed name, relevant country or recruiting center, and dated prior work.",()),
    (8,373,"f34e1c3e-615d-5166-90f5-b77f5325a41a",M,I,
     "Henning Jessen-Schmi, Jessen-Schmid and Jessen-Schmidt; Danish resistance and declassified U.S. material",
     "The printed surname ends at Schmi. North Schleswig intelligence histories and later declassified document discovery did not establish the full original surname and a dated pre-OSS workplace.",
     "Read the original signature and verify any German- or Danish-language posting, dates, and corresponding organization before expanding the surname.",()),
    (9,373,"7e67b15f-bd26-5e1e-9a0c-dad8bb8c03b6",M,I,
     "William A Jessup and William Jessup; Navy casualty index, local archives and prior-work searches",
     "The Naval and local-history namesake leads do not establish both the signed middle name and a dated link to this filing. No Navy assignment or occupation is assigned.",
     "Verify full name and service branch or recruiting locality; compare a dated assignment and intake chronology.",()),
    (10,373,"f8788dc0-e06f-5c0d-87db-ad0d1cffa5c1",M,I,
     "Mary M Jeter and Mary Jeter; federal wartime employment and city-directory discovery",
     "The 1947 Asheville directory lead could not be inspected through the public route checked; a postwar listing alone would not establish an earlier workplace. Other same-name finds do not corroborate the indexed initial and a wartime office.",
     "Find the signed middle name and recruiting locality and use them to access a dated prewar directory or prior-work form.",()),
    (11,373,"5dd3f402-a16d-5ee6-bb11-0d1f57bb531e",M,I,
     "John Jett; period civilian or military namesakes; compare both indexed John Jett rows",
     "No identifying field is printed here. The adjacent numbered record is separate; neither adjacency nor the widely shared name permits transferring a namesake's occupation.",
     "Compare both signed Box 373 covers and require at least two period corroborators before merging or linking a biography.",()),
    (12,373,"df80bdcc-85be-54c3-9c07-8f49b7bbc031",M,I,
     "John Jett; exact protected-field, veteran and historical newspaper crosschecks; compare unnumbered entry",
     "No exact Army field hit. Public service and newspaper candidates lack an independently joined protected identifier. No evidence merges this record with the unnumbered entry.",
     "Confirm the type and value of the printed field in the cover and compare a dated military or civilian record.",("army",)),
    (14,373,"e7744921-928b-51a1-addf-789376eb33e8",M,I,
     "Gust Jevas, Gustave Jevas and Gus Jevas; period records and 36th Division association discovery",
     "The numbered Gust Jevas has an accepted Army observation. The unnumbered record cannot borrow it. The later association names are not independently bridged to this cover.",
     "Compare the two original signatures and an independent service or recruiting detail; do not merge on the name.",()),
    (16,373,"d4005e2f-b4ba-59aa-85e0-dfe895e3d5ef",M,I,
     "Lloyd H Jewell and Lloyd Jewell; exact Army field, service records and civilian occupation discovery",
     "No exact Army field hit. Later regional and memorial results do not tie the H. initial to the indexed wartime record.",
     "Read the signed middle name and field type and seek the date and locality of the initial posting.",("army",)),
    (17,373,"1d15dfe5-75ee-5ad3-ba38-7b9c60f541f3",M,I,
     "Robert C Jewett and Robert Jewett; exact Army field, wartime Navy and cemetery-register leads",
     "No exact Army field hit. Neither same-name veteran nor contemporary locality leads establish both the identity and the previous employer. Later property data were not used.",
     "Verify full signed name and field type, then locate a dated military record or recruiting locality.",("army",)),
    (18,373,"8339891d-3842-553a-80dd-88957044f9ca",M,I,
     "Major Frank B Jex, Frank Jex; optional padded Army comparison, period press and professional biographies",
     "No optional padded Army hit. The local wartime newspaper lead was not available to inspect in the public copy checked, and later professional references do not verify this indexed major or date the previous work.",
     "Recover the officer field and service branch, locate the period press item by issue and page, and seek dated orders.",("army",)),
    (19,373,"d96f2b91-94c4-55f9-bafe-875fc9877c52",M,I,
     "Karel Jezek, Karel Ježek and Charles Jezek; Czech veteran and municipal wartime sources",
     "The Czech legionnaire register confirms a name-compatible candidate from its own records, not a connection to OSS. Czech regional sources also show same-name possibilities. No nationality, date or assignment is transferred.",
     "Obtain signed original spelling and at least two independent wartime identifiers before comparing Czech service records.",("czech",)),
    (23,373,"c9500576-9523-51ef-b0f1-154554e3456d",M,I,
     "Robert Jiminez and Robert Jimenez; distinction from Manuel and Michael; U.S. combat citations and federal wartime archives",
     "A combat-award name and other intelligence-register results do not link an uninitialed Robert Jiminez to the OSS filing. The spelling and the full name remain unverified beyond the index.",
     "Check the signed name and wartime recruiting locality or field, then compare the original citation with a second independent corroborator.",()),
    (24,373,"2877c702-6e7e-58ce-85b1-1a837d1666d7",M,I,
     "Carlos F Jiminez-Torres, Jimínez Torres and Jiménez Torres; period Spanish and U.S. records",
     "The six-character field was not an exact Army comparison. Spanish official-register hits and broader variant leads do not tie the signed names to this filing.",
     "Verify both signed surnames, the middle initial and the meaning of the printed field before choosing U.S. or regional records.",()),
    (25,373,"173e3233-b8dd-5098-8b7f-d46f621ba962",Q,I,
     "George P Jindela and George Jindela; 1945 QST in-service discovery and later radio lists",
     "The period magazine lead could not be opened through the accessible routes checked. Later amateur radio records cannot identify a wartime employer, even if the distinctive name proves to be the same.",
     "Locate the printed magazine entry by issue and page and compare the signed intake or service dates; separate amateur radio from paid work.",()),
    (28,374,"c718a0c4-8b97-54e9-8e95-c83be7d438ec",U,R,
     "Chang M Joe, Chang Joe, and possible name-order variants; WWII Asian and American records",
     "Searches yielded unlinked names, not a wartime individual or workplace. Similar nearby Joe entries establish neither kinship nor an alias.",
     "Recover original-language spelling, name order and recruiting locality from the file before broadening regional research.",()),
    (30,374,"ab8d7eb1-52e0-5f84-b4e7-ff76027f8d70",M,I,
     "Harry C Joe and Harry Joe; exact Army protected-field, contemporary papers and wartime directories",
     "No exact Army field hit. Wartime community directories and service lists do not corroborate the C. initial and protected field together.",
     "Read the original field and signed middle name, then identify an independent dated service or employer record.",("army",)),
    (31,374,"5cd6737a-0d5e-5195-8749-15ef7015428f",Q,T,
     "Gloria T Joehren, Gloria Joehren, Gloria T Lynch; federal employment, obituary and period Washington records",
     "A published obituary gives the same distinctive birth surname and T. initial and identifies government work in Washington after business college. It dates neither that work nor the subsequent Wisconsin transfer, and does not name the Washington agency or connect it to the OSS filing.",
     "Check Box 374 for the signed name, agency, and dates. Seek a dated federal personnel or institutional record before publishing the civilian work or a name variant.",("gloria",)),
    (33,374,"ebbaa3cb-8283-527e-a7f9-ac5b1daab7c1",M,I,
     "Eilert J Johannesen and Johannessen; Norwegian wartime seafarers and official archival variants",
     "The Norwegian register's Eilert Brochmann and Harald Eilert entries do not verify the printed J. initial. The nearby uninitialed Eilert Johannessen remains a separate filing.",
     "Compare original signatures and a dated vessel or recruiting record with the J. name before linking either individual.",("brochmann","hellenes")),
    (35,374,"e6698717-99d9-5680-9cfb-10a8eb7d9ec9",M,I,
     "Eilert Johannessen and Johannesen; Norwegian wartime merchant fleet register and ship histories",
     "Eilert Brochmann Johannessen and Harald Eilert Hellenes Johannessen are individually documented namesakes, not verified identities for this line. No dated OSS bridge supports transferring seafaring work.",
     "Check signed given and middle names, recruiting locality, and wartime ship or unit before attributing merchant service.",("brochmann","hellenes")),
    (36,374,"0abadfa1-1206-57f8-859c-c6cf7f589c05",M,I,
     "Conrad Johannnesen, Conrad Johannesen and Konrad Johannessen; Norwegian archives and merchant-fleet searches",
     "The index has three consecutive n's. The simplified variants are search aids; partial fleet and genealogy hits do not confirm an exact individual or a previous occupation.",
     "Confirm spelling and country from the original signature and obtain an independently dated vessel, unit or civilian work record.",()),
    (37,374,"79a4f5fd-673a-53cb-a095-bf26b29ac5ba",Q,I,
     "T/3 Fred J Johansen and Fred Johnson; Norwegian Operational Group, battalion and museum memorial rosters",
     "The Norwegian-group compilation has Fred J. Johansen at a different grade; a museum roster names a T/3 Fred Johnson. No dated promotion, signed alias or individual battalion order bridges the two. The separate Fred J. Johanson Army observation is not used.",
     "Compare signed alternate spellings, grade changes, and any preceding dated battalion order in the Box 374 file.",("norso","vester","denver")),
    (38,374,"63ce2758-728c-574c-a7f4-396c89f670ed",U,R,
     "Fred W Johansen and Fred Johansen; wartime Army, Naval and institutional records",
     "The shorter-name appearances do not supply a W. expansion or identifying wartime record. No work history or OSS group is borrowed from the separate Fred J. entries.",
     "Find the full signed middle name, date of entry and recruiting locality before comparing other Fred Johansen names.",()),
    (39,374,"b882c39f-a6c8-51e3-9c8c-83f3577e1120",M,I,
     "Hans R Johansen, Hans Johansen and Hans Johanson; wartime Norwegian and American archive discovery",
     "The war and maritime searches do not independently corroborate the R. initial and dated recruitment. Wider Norwegian surname or OSS group references cannot establish a battalion assignment.",
     "Obtain the signed middle name, locality and a dated unit or employer; require multiple details for this name.",()),
    (43,374,"77571ee0-d73e-5995-99b8-3b1fa5b77599",M,I,
     "Elsie J Johanson, Elsie Johanson, and Johansson; period institutional and Swedish-language search",
     "Bibliographical and press discoveries are not linked to the signed J. name or an OSS-era role. Neither Swedish nationality nor civilian status follows from the given name or surname.",
     "Find the signed middle name, country or recruiting locality and a separately dated institutional relationship.",()),
    (46,374,"daac7187-c129-5292-8c9f-c25f0bd2435d",U,R,
     "Printed Bin M Johari, M Johari bin, and Johari; Malaya WWII archival and occupation discovery",
     "Recent names and broad wartime regional listings do not identify this individual. Name order or a patronymic particle cannot be established from the printed fields alone.",
     "Read the original signature or recruiting form to distinguish name components and identify the country, unit or prior role.",()),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 373–374",
             locator="Printed p. 231, individual row and box"),
        dict(army, key=P+"army", access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; exact no-hits and separately labeled optional padded no-hit"),
    ]
    metadata = (
        ("denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf",
         "Members of the 10th Mountain Division","Denver Public Library, Western History Collection",
         "Denver Public Library",None,"Alphabetical roster includes the separate 99th Infantry Battalion",B),
        ("norso","https://ossog.info/norway/norso_01.html","Norwegian Operational Group personnel","Art Frizzell",
         "Office of Strategic Services Operational Groups archive",None,"Named group roster; variant and grade comparison only",C),
        ("vester","https://vesterheim.org/norwegian-special-operations-group-percy-red/",
         "Norwegian Special Operations Group – Percy Red",None,"Vesterheim Norwegian-American Museum",None,
         "Named dedication roster, including T/3 Fred Johnson",B),
        ("czech","https://www.csol.cz/legionar/41381/","Karel Ježek","Czechoslovak Legionary Community",
         "Československá obec legionářská",None,"Legionnaire entry no. 41381, not linked to the OSS filing",B),
        ("gloria","https://www.legacy.com/us/obituaries/name/gloria-lynch-obituary?pid=178627188",
         "Gloria Lynch obituary",None,"Schneider Funeral Directors via Legacy", "2011-06",
         "Biographical paragraph; federal employment undated and affiliation with the OSS not stated",C),
        ("brochmann","https://krigsseilerregisteret.no/sjofolk/243119","Eilert Brochmann Johannessen",
         "Krigsseilerregisteret","ARKIVET Peace and Human Rights Centre",None,
         "Individual seafarer record 243119; namesake lead only",B),
        ("hellenes","https://krigsseilerregisteret.no/en/sjofolk/361076","Harald Eilert Hellenes Johannessen",
         "Krigsseilerregisteret","ARKIVET Peace and Human Rights Centre",None,
         "Individual seafarer record 361076; namesake lead only",B),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in metadata)
    people, attempts = [], []
    for row, box, pid, identity, status, query, note, step, refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
                           next_action=action, manual_review_required=True, archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=14 if row == 23 else 2,
                             started_at=DATE+"T06:10:00-05:00", completed_at=DATE+"T06:28:00-05:00",
                             query_text=f"Printed p. 231/{row}: {query}.", query_variant_type="page231_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result", sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note, next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 231 closing reviewer", sources=sources,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
