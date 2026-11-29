"""Preserve first-review outcomes and named archival leads for the rest of p. 201."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1111-p201-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page201-closing_batch-1111_2026-11-29.json"
D = "D_correlative_or_secondary"
ERMA = "57925d3f-ec22-5b67-a59c-0e6d455e7e39"
PETER = "1afbd6c9-701a-5aba-924d-82a2f8508103"

# Each line records one reviewed archival unit. The Army cross-check compared
# names and initials against the verified file; it did not create affiliations.
# row | person | name | query family | finding / rejection | status hint | other sources
REVIEWED = """1|13051a30-2f51-5f02-9d4c-37a51314fc99|Melvin L. Hecker|Melvin L., Melvin Leroy/Louis; wartime military and work sources|This blank-identifier row and the separately numbered row are possible variants. An exact Army name sweep and a protected-field review of the other row did not establish a match. Neither filing is merged.|ambiguous|
5|ebeba6c1-56af-51a3-ae73-2efa88d60980|Tatiana Hecker|Tatiana/Tania; wartime personnel and period work|The unranked filing provides no independent location or date. Neither the name sweep nor the literature and period discovery supplied an attributable role; Tania is a search variant only.||
6|6d3b8a46-276c-5f45-8b51-c6579640b8df|Edward L. Heckert|Heckert/Hecker; Army, state indexes and wartime work|The Army sweep finds one exact Heckert name in February 1943 and two later Hecker candidates. A state birth index and later obituaries cannot select the indexed Edward L. without another wartime identifier.|ambiguous|
7|d7af85d5-b0d2-56b7-9696-d11c043f4d75|Louis G. Heckle|Heckle/Heckel; Army register and wartime officer discovery|The short field does not match a verified Army candidate. Neither the checked register extract nor period names provide a corroborating initial, appointment, or employer. Do not assign a branch or pad the field.||register
8|0e5885d6-e311-5dc8-9bc9-8aafa58f467f|Katherine E. Heckman|Katherine/Catherine; Nuremberg, State Department memorial and civilian staff records|The April 1946 dispatch and the State Department memorial name Katherine Heckman without a middle initial. The memorial identifies wartime OSS in London and names academic institutions without dates. Neither source can select this file over the separate Katherine filing or establish a role before OSS.|ambiguous|dispatch state
9|185f5d8b-7324-513a-b4dd-53bc334bddf7|Katherine Heckman|Katherine/Catherine; Nuremberg program, official memorial and Gloucester directories|The postwar dispatch and State Department memorial agree on the uninitialed name. The separate Katherine E. filing remains plausible. The reported studies are undated; the named London assignment was in OSS, not before it.|ambiguous|dispatch state
11|a0bb3e8a-4bef-5b35-8ef0-85ec25b3c773|Henry D. Heckscher|Henry D., Henry David and surname-first; directories and wartime records|The searched full-name variants do not connect this filing to a dated career. August Heckscher's independently documented teaching is not evidence about this Henry.||
13|aacc3277-b804-5bf3-baca-5c06486f3683|Clifford Reynol Hedlund|Clifford Reynol/Reynold/Reynolds and Clifford R.; wartime search and Army register|A September 1940 Army candidate matches Clifford R. and surname, but no separate identifier links that candidate to the clipped OSS name. An Earl Clifford Hedlund lead has a different given-name order.|probable|army
14|0a8caf8e-1c17-5be0-bad3-8312ae54e252|Camilla R.K. Hedrick|Camilla/Camille; R.K., R. K.; regional and wartime searches|None of the examined name and occupation leads establishes the two initials or an earlier role. The printed initials are not expanded.||
15|32a10c8a-b4d4-5d54-af0b-e0eb8abaaf63|Clyde Vernon Hedrick|Clyde Vernon and Clyde V.; local Illinois records and Army comparison|One December 1942 Army candidate has the V. initial; the other Clyde Hedrick hits have different middle initials. A full-name memorial lead does not link the Army candidate to this filing or name an employer.|probable|army
16|17247aae-0f67-59c9-9563-5a164c494dce|Harlan H. Hedrick|Harlan H., 1st Lt.; Army name sweep, flight-school and officer records|One name-only Army entry is a private in May 1942. Neither the checked cadet discovery nor the entry bridges that man to the indexed lieutenant and protected field. A later commission is possible, not verified.|probable|army
17|59c94bc0-01df-5f9d-8944-585c257cbacb|James A. Hedrick|James A., 2nd Lt.; Army and air service records|Two Army entries share James A. and the surname but neither has the printed short field. The inspected aviation memorial instead lists a James L.; preserve the grade and require a commissioning bridge.|ambiguous|army
18|8c5b1a94-f4b0-5e6a-adb4-6c36ab4e4a2a|Marga Hedrick|Marga/Margaret; Army, civilian war work and period biographies|A Margaret U. Army name lead is not a documented expansion of Marga. No earlier employer or alternate given name is attributed.||
19|f80302fc-0ad3-52a7-a91a-042c0acfb4c4|Bessie E. Heer|Bessie/E. Heer; Auxiliary and Army name discovery|One August 1943 Army record agrees on given name, initial and surname and carries an auxiliary grade. The indexed filing supplies no protected field or corroborating assignment. Do not attach a branch or the candidate's prior occupation.|probable|army
21|0816a4cb-72be-5dbd-bc0a-a8b87bd3ca54|Elizabeth Hefferman|Hefferman/Heffernan; civilian wartime, Army and institutional sources|Elizabeth R. Heffernan is a different documented spelling with an additional initial. Neither the Army variant nor institutional context establishes that the two are the same or gives the earlier employer.||
22|95c342b2-6738-54f4-9337-1125a4053aad|Richard W. Hefner|Hefner/Heffner; Army and wartime career search|Separate 1941 Hefner and 1942 Heffner candidates agree on given name and initial but not the protected field. Neither prior occupation is assigned, and the spelling is left intact.|ambiguous|army
24|ea23a960-430d-593b-803c-ae15b3118d90|Lorraine Hegenbarth|Lorraine and surname-first; census references and wartime work|The broad surname and census results are leads without a checked individual record matching this filing. No eligible Army name candidate or earlier employer was established.||
26|3c445887-b4a5-5c14-8dd4-e63904aef8c1|Emil V. Hegyi|Emil V., Emil Victor/Vilmos and Hungarian surname-first; military and period records|The available Hungarian military and period results did not establish a full-name match and earlier assignment. The short field is preserved; no branch, nationality, or translation of V. is inferred.||
27|9c1ee1a0-e611-51c1-af29-19fdaf81fea3|Marguerite M. Hegyi|Marguerite/Margaret, middle initial and regional directories|No qualifying Army name entry or period work record tied a full-name candidate to this filing. The adjacent Emil Hegyi filing does not establish a relationship, nationality, or workplace.||
29|c1e1e103-db65-519b-a534-4e6b9f2ff58c|Gordon W. Heid|Gordon W., G. W.; wartime and officer records|The checked Army name variants did not produce a candidate with the indexed initial and protected field. Surname-only histories are not proof of a duty or grade.||
32|a3b2c255-9ec3-56a3-a316-1f31308a82b1|Kurt Martin Heiden-Heime|Kurt/Curt Martin, Heiden-Heime/Heidenheim/Heidenheimer; German-language archive discovery|Heidenheim place-name and Kurt Martin given-name results do not corroborate the full hyphenated filing. Do not reconstruct a longer surname or assign a role from them.||
34|cfcfd46a-bf3c-5502-868d-17d9c8a78aaf|Robert H. Heilbrunn|Robert H., Robert Heilbrunn; occupation, financial and archival sources|Postwar investment and institutional material does not establish an identity bridge or a named earlier employer. The surname overlap with other Heilbrunn biographies is not proof.||
35|8f90b345-d888-5f74-a8e9-b7a20a854aed|Samuel Heilner|Samuel/Sam; Army entry, military and dated directory family|The October 1942 Army name match lacks the protected-field agreement; a much earlier Samuel Heilner in genealogy is not the wartime person. No job from either source is attached.|probable|army
36|1afbd6c9-701a-5aba-924d-82a2f8508103|Peter Klaus Heiman|Heiman/Heimann/Heymann; Peter K.; FOIA log, Thurston alias and official record checks|A CIA request log describes someone as Peter K. Thurston, also Peter Klaus Heimann. It records what was requested, not agency confirmation. A September 1942 Heimann name candidate and another Heiman entry are not proven file matches.|probable|army foia
37|6e5e7238-7ee3-5597-aeee-2576adba1bf5|Tugg P. Heimerl|Tugg/Tug, T. P., and contemporary directory or military discovery|The checked variants did not identify an earlier role. No initial expansion, accent, or legal given name is inferred for Tugg.||
39|9defd1e4-cc0d-5bea-9d0e-e49037865594|Patricia L. Hein|Patricia L., P. L., Hein/Heine; archival and period work|Surname hits in mid-century sources do not establish the indexed middle initial and another identifier. No corroborated dated earlier role was located.||
40|16fc0fa5-3008-5077-ad87-b7fa33d1b8a0|Olga G. Heindl|Heindl/Heindel, Olga G.; German-language and period work references|The search surfaced a namesake context and a period town directory, neither tying another identifier to the indexed Olga G. Earlier work, citizenship and role remain unestablished.||
42|57925d3f-ec22-5b67-a59c-0e6d455e7e39|Erma R. Heineman|Erma/Irma and Heineman/Heinemann; 1946 SSU and Nuremberg personnel discovery|The April 1946 dispatch names an Erma Heineman who transferred to War Department payroll earlier that year. It omits the middle initial and gives no role before OSS. This is a plausible identity lead only.|probable|dispatch
43|be780500-d283-5c43-bc44-b957f2a5a284|Henry G. Heineman|Henry G., H. G., Heineman/Heinemann; Army and wartime histories|Checked names and period occupational material do not tie an employer to the exact filing. Do not attach an alternate Heinemann career or connect him to Erma through surname alone.||
45|f0925ba1-82ec-5e12-8d87-12742cd4a4ec|Fred Heissner|Fred/Frederick/Frederic, Heissner/Heisner; Army and wartime rosters|The Army contains an uninitialed September 1942 Fred and a July 1942 Fred C. under Heissner. The index has no grade or other identifier to choose a match. No occupation or name expansion is assigned.|ambiguous|army
46|28cfac03-28ff-52d0-9ae5-2fcb0c5ffb6e|Guy Heistand|Heistand/Hiestand and Guy L.; master-sergeant and military discovery|An April 1942 Army candidate is spelled Hiestand and has an added initial. The indexed master-sergeant grade does not tie it to that private; a later college register dates a third-suffix namesake to the 1960s.|probable|army fraternity"""


def build():
    specs = (
        ("index", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
         "OSS Personnel Files from Excel", "National Archives and Records Administration",
         "National Archives and Records Administration", "2010-12-23", "Printed p. 201, Boxes 323–325", A),
        ("army", "https://catalog.archives.gov/id/1263923", "Electronic Army Serial Number Merged File, ca. 1938–1946",
         "Adjutant General's Office; National Archives and Records Administration", "National Archives and Records Administration",
         None, "ASNEF.FIN.DAT, bounded name and initial comparison; name candidates only", A),
        ("dispatch", "https://nara-media.s3.amazonaws.com/dc-metro/rg-263/785552/785552_Box5_Folder5/785552_Box5_Folder5.pdf",
         "Official dispatch 2807: transfer of former SSU employees to War Department payroll",
         "Office of U.S. Chief of Counsel, Nuremberg", "National Archives and Records Administration", "1946-04-16",
         "RG 226, Entry 146, Box 47, Tab 13, DocID 788, IN 35949; RG 263 release copy, Box 5, Folder 5", A),
        ("foia", "https://www.cia.gov/readingroom/docs/FOIA%20CASE%20LOGS-%20FY2020%5B16154976%5D.pdf",
         "CIA FOIA Case Logs, FY 2020", "Central Intelligence Agency", "CIA Reading Room", None,
         "C06871085, entry F-2020-00153, October 2019; request wording, not an identity determination", A),
        ("state", "https://upload.wikimedia.org/wikipedia/commons/b/bd/State_1983-10-_Iss_260_%28IA_sim_state-magazine_1983-10_260%29.pdf",
         "State, issue 260: Katherine Heckman memorial", "U.S. Department of State", "U.S. Department of State",
         "1983-10", "Printed pp. 85–86, London OSS service and undated university study; Internet Archive scan, Wikimedia mirror", A),
        ("register", "https://www.archives.gov/files/foia/pdf/nprc-crg-part9-508.pdf",
         "Army Register, 1946, extract in the NPRC reference guide", None, "National Archives and Records Administration",
         "1946", "Printed p. 1134 and nearby register extract; limited check only", A),
        ("fraternity", "https://akpsi.contentdm.oclc.org/digital/api/collection/p17009coll3/id/11114/download",
         "The Diary of Alpha Kappa Psi: Membership Directory", None, "Alpha Kappa Psi archives",
         None, "Printed p. 32, Guy L. Hiestand III; Western Michigan 1968 initiation", D),
    )
    sources = [dict(source(P+k, url, title, creator, repository, date, loc, q), access_date=DATE)
               for k, url, title, creator, repository, date, loc, q in specs]
    sources[0]["archival_identifier"] = "RG 226, Entry A1-224, Boxes 323–325"
    sources[2]["archival_identifier"] = "RG 226, Entry 146, Box 47, Tab 13, DocID 788"
    people, attempts, claims = [], [], []
    for line in REVIEWED.splitlines():
        row, pid, name, query, note, confidence, keys = line.split("|")
        row = int(row)
        box = 323 if row < 7 else 324 if row < 36 else 325
        action = f"Request Box {box}, p. 201/{row}; seek an individual dated job or assignment and an independent identity bridge."
        if row in (1, 8, 9):
            action += " Compare both separately indexed filings and retain both until their relationship is documented."
        if row == 36:
            action += " Check the records actually released in response to the CIA request and a dated name-change or Army document, not the request wording alone."
        if row == 42:
            action += " Compare the middle initial in the original file with the Nuremberg civilian appointment papers."
        guard = ("The evidence is an identity lead, not a settled earlier role." if confidence
                 else "The cited index remains the evidence for this filing; no independently checked earlier role is attributed.")
        people.append(dict(person_id=pid, identity_status=confidence or "unresolved", identity_evidence=guard,
                           research_status="needs_identity_review" if confidence else "requires_archival_review",
                           manual_review_required=True, archival_review_priority="high" if confidence else "medium",
                           next_action=action))
        refs = [dict(source_key=P+"index", locator_override=f"Printed p. 201/{row}, Box {box}", support_type="context_only"),
                dict(source_key=P+"army", locator_override="Bounded name, first initial and applicable protected-field comparison",
                     support_type="context_only")]
        refs.extend(dict(source_key=P+k, support_type="context_only") for k in keys.split() if k != "army")
        rejected = int(row in (6, 13, 15, 17, 18, 21, 22, 34, 35, 40, 45, 46))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 201/{row}: "{name}"; {query}.',
                             query_variant_type="page201_period_and_archive_discovery", attempt_number=1,
                             started_at=DATE+"T18:24:00-05:00", completed_at=DATE+"T18:29:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note,
                             next_action=action, research_agent_version=VERSION))
        if confidence and keys:
            # The document does name an Erma Heineman, but it does not supply the
            # middle initial necessary to assert the person's indexed identity.
            qualified = pid == ERMA
            claims.append(dict(key=P+f"lead-{row}", person_id=pid, claim_type="identity",
                               claim_text=("A possible identity lead names Erma Heineman in a 1946 dispatch."
                                           if qualified else "Unverified identity candidate requiring review."),
                               evidence_paraphrase=note, identity_match_assessment=guard,
                               temporal_assessment="No verified pre-OSS role was established by this lead.", source_quality=A,
                               claim_confidence="medium" if qualified else "low",
                               publication_status="publish_qualified" if qualified else "withheld_low_confidence",
                               match_notes=guard, sources=refs))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 201 institutional and Army discovery reviewer",
                sources=sources, organizations=[], affiliations=[], claims=claims, person_updates=people,
                research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
