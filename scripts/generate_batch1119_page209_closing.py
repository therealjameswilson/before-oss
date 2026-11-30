"""Replay the 30 remaining first reviews of printed index page 209."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1119-p209-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page209-closing_batch-1119_2026-11-29.json"
D = "D_correlative_or_secondary"

# Name-only counts are leads from the pinned Army file, never career matches.
# Where the index carries only initials or a literal unusual spelling, broader
# spellings are search variants only; they are not normalized into the source.
REVIEWS = """1|881751a3-635a-572e-ad3c-8b5ff41dca32|Harry J. Hines / Harry Hines / H. J. Hines|2|ambiguous|Two Army entries match the name and initial but neither shares a usable protected match. A format-expanded value reaches a damaged row that cannot be read as Harry J. Hines. Similar Hines naval results do not resolve the identity.|-|Check the short field against the jacket and use a branch-specific record as a second identifier.
2|ea6fdfb9-6dc2-5f3e-8a6d-43ce11694298|Herbet W. Hines / Herbert W. Hines / H. W. Hines|0|unresolved|The printed forename reads Herbet. Exact Army, wartime surname and Herbert-variant searches did not link a candidate to the indexed middle initial and OSS. No spelling correction or occupation is assumed.|-|Check an original signature and the first wartime appointment before broadening to Herbert.
5|211dc99c-04c9-59c0-9d8a-16a9d6ff5f84|Martha E. Hinkley / Martha Hinkley / Martha E. Hinckley|0|unresolved|No exact Army record or date-bounded work match was verified. Hinkley and Hinckley appear in different local materials; the alternate spelling cannot resolve the unnumbered filing.|-|Find a wartime locality and an independent expanded name in Box 335.
7|f482f786-62ba-56ff-b6fa-e059a19065a0|Lewis G. Hinman Jr. / Lewis G. Hinman / Lewis Hinman|1|ambiguous|One Army name comparison without a protected field does not corroborate Junior. The 1921 professional note lacks the suffix; the same surname and initial are not enough to assign the architect's work to the indexed Junior.|acacia|Keep generations distinct and identify an independent wartime or school record explicitly using the suffix.
8|3a54eb9e-1578-5635-9cb7-07d0b46adcbf|Elmer G. Hinrichs / Elmer Hinrichs / E. G. Hinrichs|0|unresolved|The eight-character field and exact Army name did not yield a verified entry. The local service and casualty leads name other Hinrichs. Their occupations and records are not attached to this filing.|-|Check the full protected field and whether it denotes a different branch or appointment class.
9|8392cc78-b968-5a1b-8c26-7708b2b25dff|Bettina Hinton / Bettina Fitts Hinton / B. Hinton|0|unresolved|The fuller Texas name is a candidate from secondary genealogy, not a demonstrated wartime appointment or civilian employer. Exact Army and indexed archival checks did not corroborate the biography.|-|Use the original personnel jacket to confirm expanded name and obtain a dated appointment before relying on the Texas lead.
11|229a1943-0704-520c-a194-b01eb969f1c2|Virginia Hinton / V. Hinton / Virginia Hinton, OSS|0|unresolved|A published account mentions a same-name possible OSS member without giving a personnel-record citation or prior work. Same-name 1940 occupation leads lack corroborating identities. No employer, location, or family details assigned.|-|Check the appointment and earliest work in the Box 336 original rather than linking a census namesake.
13|19e7c86f-67cc-56be-8096-df03ae7fd9ac|Roselmary C. Hipps / Rosemary C. Hipps / R. C. Hipps|0|unresolved|The rendered line reads Roselmary. The plausible Rosemary search alias yields no contemporaneous linkage to that middle initial and OSS; the Army comparator supplies no exact candidate.|-|Confirm independent spelling, agency and dates from the original record before testing the Rosemary variant.
14|53d43c9e-509b-52d6-82e0-da75f4bc7def|Martin Y. Hirabayashi / Martin Hirabayashi / M. Y. Hirabayashi|0|unresolved|Later foreign-service results do not document an earlier occupation or wartime identity. The oral history for Grant Hirabayashi has a different given name and is not assigned to Martin.|densho|Locate an actual wartime personnel appointment or two independent identifiers before connecting the later career.
16|c99affa3-6bac-52dd-a9d2-b038f66f20e8|Kyo Hirano / K. Hirano / Hirano Kyo|0|unresolved|Searches in both name orders did not identify a dated wartime relationship, and no exact Army match was found. Results for unrelated archivally named Hirano individuals do not justify adding a given-name variant or nationality.|-|Obtain a documented spelling or an original-language name, then test alternate transliterations.
18|7cd2b865-a9cc-5158-8b99-a5982b03c916|Conrad G. Hirsch / Conrad Hirsch / C. G. Hirsch|0|unresolved|No exact Army name-and-initial or private comparison agreed. Contemporary mentions of other Hirsch service members and companies did not independently identify Conrad G. or his earlier work.|-|Check the original identifier format and then compare a dated branch or employment record.
19|8168c476-5557-5355-847a-094e76ba345f|James C. Hirsch / James Hirsch / J. C. Hirsch|2|ambiguous|Two official Army entries match the name and initial but neither matches the short protected index value. Similar Air Corps and civilian names cannot be assigned without a second corroborating identifier.|-|Obtain branch and another independent wartime identifier before selecting an Army candidate.
25|83199e08-89c3-5053-9575-b076e88c15d4|Walter L. Hirschfeld / Walter Hirschfeld / W. L. Hirschfeld|0|unresolved|Army name and padded protected comparisons did not resolve the filing. Newspaper, art and archive results use other Hirschfeld names. An unlinked institution cannot supply Walter L.'s occupation.|-|Confirm a service branch and expanded middle name or locality before repeating directory checks.
26|74933c13-96f7-512b-85ee-212e1d8bcb2f|Josef Hirschhorn / Joseph Hirschhorn / J. Hirschhorn|0|unresolved|A 1941 ship manifest names a Josef Hirschhorn as a contact, not as an employee or passenger independently identified with this protected field. The UCLA oral history concerns Kurt Hirschhorn, and the museum founder is differently filed. None establishes this earlier career.|ship oral|Find a signed personnel or branch record to distinguish same-name leads before assigning any work.
28|c0ff09c5-9b76-5813-98d6-9adc47e9bc19|Howard R. Hirsh / Howard Hirsh / Howard R. Hirsch|0|unresolved|The printed surname is Hirsh. The exact Army name did not resolve the identity; Hirsch and other spellings were searched without evidence of an original alternate spelling or a dated affiliation.|-|Verify the original spelling and first wartime affiliation before joining any Hirsch result.
29|08ba1091-b1bb-5533-8bc9-b654d92c09e9|Rafael D. Hirts / Rafael Hirts / R. D. Hirts|0|unresolved|No exact Army name or padded protected match was found. Wartime and occupation queries did not attest the surname variant or a dated pre-OSS role independently.|-|Check an original signature and service branch; do not infer foreign service from the spelling.
30|e5a314fa-4757-5d81-b9e5-22752680a2de|Alice M. Hiscock / Alice Hiscock / A. M. Hiscock|0|unresolved|No exact Army entry or independently linked occupation surfaced. Same-surname names in British service and family material do not verify the indexed middle initial or a role.|-|Use the jacket to establish full name and wartime locality before following either country's sources.
31|8c8d42c2-56d1-5dc5-976c-39bd4e6c1921|Troy L. Hise / Troy Hise / T. L. Hise|0|unresolved|The exact name and eight-character field gave no verified Army entry. The available wartime notices supply no independent link to a branch, civilian employer, or variant such as Hice.|-|Check whether the protected field is military and confirm its characters from the original folder.
33|b52e517e-9e56-551e-9fda-bfd602050155|Ralph T. Histed / Ralph Histed / R. T. Histed|1|ambiguous|An unlinked Army name comparison does not establish identity. National Acid Proofing's company history says a Ralph T. Histed founded it in 1952; that is not pre-OSS employment.|acid|Find wartime orders or an independent dated record to match the civilian career before researching the prewar industry.
35|6a4f6765-fd7d-56c4-a446-2036b6653e1f|Wing C Frank H. Hitch / Frank Hitch / F. H. Hitch|0|unresolved|The printed grade is retained. The Army name search yielded no hit; aviation searches supplied Hitchcock and other given names but no dated RAF or Allied appointment corroborating this name and grade.|-|Check the jacket and a wartime branch list; do not expand Wing C into a specific service without corroboration.
36|91290642-abba-536d-ab0a-146b8cf822b7|Joseph Hitch Jr. / Joseph Hitch / Joseph Delano Hitch Jr.|1|ambiguous|One broader Army candidate lacks a protected comparator or verification of Junior. A family index gives a possible expanded name but no independent OSS link or pre-OSS occupation.|-|Confirm the suffix and full name against the jacket and one independent wartime source.
37|7979e6d8-b35a-5249-9129-abfd855b58ac|Nancy S. Hitch / Nancy Hitch / N. S. Hitch|0|unresolved|A 1923 newspaper describes a Nancy Hitch as a contralto, not a dated job or someone clearly identifiable with this middle initial. Other results are differently surnamed or from the postwar period.|contralto|Find a prewar locality and identity bridge before deciding whether the music lead is relevant.
38|38b630c9-066e-5ae3-b172-8b299a62591c|Edward B. Hitchcock / Edward Hitchcock / E. B. Hitchcock|4|ambiguous|Four Army name-and-initial comparators have no protected tie to the index. Earlier Hitchcock archival papers and an occupation-government surname result do not identify this person or his employer.|-|Obtain two wartime identifiers before following one of the four Army or occupational results.
39|b0c082f7-25d4-564f-b91d-71229e8d32a0|J. J. Hitchcock / J J Hitchcock / Hitchcock J J|0|unresolved|Two initials and an administrative notation do not identify a person or prior job. Wartime records mentioning other Hitchcocks do not justify expanding either initial or interpreting the notation as a role or allegation.|-|Ask for the original personnel finding aid or jacket and an attested full name.
40|ce012572-3e51-51ba-861e-88a3c5e570db|Robert H. Hitchen / Robert Hitchen / R. H. Hitchen|0|unresolved|The exact Army name and eight-character field did not link to an entry. Search results for other Hitchen or Hitchin names do not document a branch or named workplace for Robert H.|-|Recheck the protected value and branch on the jacket before testing any surname changes.
41|aeaa52ed-5041-5a7d-9786-08a79cc18872|Capt. David C. Hite / David Hite / D. C. Hite|2|ambiguous|Two Army name-and-initial comparators do not establish a later commission or the unnumbered index identity. The adjoining David L. Hite filing has a different middle initial and remains separate.|-|Obtain commissioning orders and an independent branch or date match before evaluating an earlier career.
42|99ee5486-5bef-56f2-9b43-b439aa03ded3|David L. Hite / David Hite / D. L. Hite|3|ambiguous|Three Army name comparators do not match the protected field. The same-name clarinetist's education and service do not provide a link to this filing. Neither his college affiliation nor the nearby Captain David C. Hite is attributed.|-|Confirm two identifiers including the short service field before comparing musician, college or military records.
43|07dc57f8-086c-5b6c-9dcc-8a1199a5d6e3|Robert L. Hitt / Robert Hitt / R. L. Hitt|4|ambiguous|Four Army name-and-initial matches are unlinked to this unnumbered line. Similar Baldwin directory and aviation names did not corroborate a specific pre-OSS career.|-|Distinguish Hitt from the adjacent Hite filings and find a date and second identifier.
44|e0824de6-9f03-5223-b722-fce2f6684b43|Helen I. Hixon / Helen Hixon / H. I. Hixon|0|unresolved|No exact Army name comparison or confirmed earlier work emerged. Local indexes list Helen Hixon without the corroborating middle initial or a relationship to the OSS filing.|bedford|Find independent evidence of the full wartime name and location before evaluating local jobs.
45|f0bbcee6-816a-5843-9f1b-227ca6474219|William J. Hixson / William Hixson / W. J. Hixson|3|ambiguous|Three Army name comparators do not match the short protected value. The National Park Service identifies a different man, Walter J. Hixson, in its OSS camp history. That assignment is not William's.|nps|Compare original serial and commissioning records without conflating William with Walter J."""

MATERIALS = (
    ("acacia","https://embed-rech-01.dialog.cm/acaciahq/docs/acacia_journal_vol_15_no_3_may_1921",
     "Acacia Journal, May 1921","Acacia Fraternity","Acacia Journal", "1921-05",
     "Lewis G. Hinman architecture notice; no Junior suffix",C),
    ("densho","https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-183-transcript-1abdd35928.htm",
     "Grant Hirabayashi interview",None,"Densho Digital Archive",None,"Recorded name is Grant Hirabayashi; not Martin Y. Hirabayashi",B),
    ("ship","https://immigrantships.net/v6/1900v6/mouzinho19410902_16.html","Mouzinho manifest, September 1941",
     None,"Immigrant Ships Transcribers Guild","1941-09-02","Manifest transcription; contact name only; no address or family details reproduced",D),
    ("oral","https://ohhgp.semel.ucla.edu/people/kurt-hirschhorn/","Kurt Hirschhorn oral history",None,
     "UCLA History of Human Genetics Project",None,"Wartime recollections are by Kurt Hirschhorn, not Josef",B),
    ("acid","https://nationalacidproofing.com/about-us/","About National Acid Proofing","National Acid Proofing",
     "National Acid Proofing",None,"About Us; 1952 founding by Ralph T. Histed; postwar discovery only",B),
    ("contralto","https://www.digifind-it.com/woodbridge/data/newspapers/WoodbridgeIndependent/1923/1923-03-16.pdf",
     "Woodbridge Independent, March 16, 1923","Woodbridge Independent","Woodbridge local newspaper digitization","1923-03-16",
     "Music notice naming Nancy Hitch without middle initial; not assigned as an OSS biography",C),
    ("bedford","https://www.bedfordpahistory.com/genealogy/obits/obits-Hic-Hz.html","Obituary index: Hic–Hz",None,
     "Bedford County Historical Society",None,"Helen Hixon entry without middle initial; not an occupational source",B),
    ("nps","https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm",
     "Transforming Prince William Forest Park into Military Camps","National Park Service","National Park Service",None,
     "Section on early camp administration; Walter J. Hixson, not William J. Hixson",A),
)


def build():
    index,army,*_=official()
    sources=[dict(index,key=P+"index",access_date=DATE,locator="Printed p. 209; Boxes 335–337; protected information omitted"),
             dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; name and protected comparisons, printed p. 209")]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    people,attempts=[],[]
    for line in REVIEWS.splitlines():
        row,pid,name,hits,identity,note,checked,step=line.split("|")
        row,hits=int(row),int(hits)
        box=335 if row<=8 else 336 if row<=33 else 337
        keys=[] if checked=="-" else checked.split()
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
                           research_status="needs_identity_review" if identity=="ambiguous" else "requires_archival_review",
                           manual_review_required=True,archival_review_priority="high" if hits else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 209/{row}, Box {box}: "{name}"; wartime and earlier work, institutional '
                                        f'and official-domain discovery; {hits} unlinked Army name candidates; checked '
                                        f'{", ".join(keys) or "index and Army comparator"}.',
                             query_variant_type="page209_focused_online_and_bulk_name_comparison",attempt_number=1,
                             started_at=DATE+"T22:29:40-05:00",completed_at=DATE+"T22:38:00-05:00",
                             outcome="source_reviewed",sources_reviewed=2+len(keys),candidate_sources_rejected=len(keys),
                             rejection_reasons=note if keys else None,research_notes=note,next_action=action,research_agent_version=VERSION))
    return dict(bundle_version=VERSION,reviewer="Before OSS page 209 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
