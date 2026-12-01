import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((r) => r.pdf_page === 260));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing p. 260 entry: ${name}`);
  return p;
}

test("all page 260 rows remain complete and independent of rejected name matches", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 260))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  expect(profile("Joseph Kubachka").claims).toHaveLength(2);
  expect(profile("Joseph Kubuchka").claims).toHaveLength(0);
  const kruly = profile("George S Kruly");
  expect(kruly.research_status).toBe("conflicting_sources");
  expect(kruly.claims).toHaveLength(0);
  expect(profile("Egar M Kugler").source_records[0].indexed_first_name).toBe("Egar");
});

test("the 1942 civilian employer attaches only to the substantiated Kuch row", async ({ page }) => {
  const pair = cohort().filter((p) => p.display_name === "Virginia J Kuch");
  expect(pair).toHaveLength(2);
  expect(pair[0].person_id).not.toEqual(pair[1].person_id);
  expect(pair[0].possible_duplicate_group).toBeTruthy();
  expect(pair[0].possible_duplicate_group).toEqual(pair[1].possible_duplicate_group);
  const graded = pair.find((p) => p.source_records.some((row) => row.rank_as_indexed === "T/Sgt"))!;
  expect(graded).toBeDefined();
  expect(graded.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Linde Air Products Company", employer_name_status: "named", claim_confidence: "high" }),
  ]);
  expect(graded.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(graded.claims.every((c) => c.sources.length > 0)).toBe(true);
  expect(pair.find((p) => p !== graded)?.claims).toHaveLength(0);
  expect(graded.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Women’s Army Auxiliary Corps", claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  }));
  await page.goto(`./people/${graded.person_id}/`);
  await expect(page.getByRole("link", { name: "Linde Air Products Company", exact: true }).first()).toBeVisible();
});

test("Krush and KunJara are not counted as named civilian employees for earlier military or diplomatic service", () => {
  const k = profile("Joseph P Krush");
  expect(k.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "603rd Engineer Camouflage Battalion, Company C", relationship_type: "military_assignment" }),
  ]);
  expect(k.last_civilian_pre_service).toHaveLength(0);
  expect(k.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ role_title: "Commercial artist", canonical_organization: null }));
  const thai = profile("Kharb KunJara");
  expect(thai.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Thai Legation in Washington", relationship_type: "government_assignment" }),
  ]);
  expect(thai.last_civilian_pre_service).toHaveLength(0);
});

test("the ILO predecessor, earlier faculty appointment, and other qualified cases stay distinct", () => {
  const p = profile("Eugene M Kulischer");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "International Labour Office", relationship_type: "employment", temporal_basis: "explicit_immediate" }),
  ]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ canonical_organization: "University of Berlin", end_date: null }));
  expect(profile("Carl J Kulsrud").claims.every((c) => c.publication_status === "publish_qualified")).toBe(true);
  const e = profile("Eleanor E Krute");
  expect(e.identity_status).toBe("high_confidence");
  expect(e.claims).toHaveLength(0);
});
