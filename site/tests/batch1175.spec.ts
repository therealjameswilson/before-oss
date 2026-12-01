import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 265));
function profile(name: string) {
  const p = profiles().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing indexed entry: ${name}`);
  return p;
}

test("all page 265 entries are reviewed and possible duplicate histories stay separate", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 265))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const [a, b] of [
    ["John C. E. Lane", "John L Lane"],
    ["Robert A Lane", "Robert A. Lane Jr."],
    ["Robert P Lang", "Robert E Lang"],
    ["Clinton Langhead", "Clinton B Laughead Jr."],
  ]) {
    const first = profile(a);
    const second = profile(b);
    expect(first.person_id).not.toBe(second.person_id);
    expect(first.possible_duplicate_group).toBeTruthy();
    expect(first.possible_duplicate_group).toBe(second.possible_duplicate_group);
  }
  expect(profile("Clinton Langhead").research_status).toBe("conflicting_sources");
  expect(profile("Clinton Langhead").claims).toHaveLength(0);
  expect(profile("Virginia Lane").claims).toHaveLength(0);
  expect(profile("Jettie Mae B Lankford").claims).toHaveLength(0);
  expect(profile("Ernest Lannebere").claims).toHaveLength(0);
});

test("Langeland's maritime role and Army assignment are documented without assigning a civilian paymaster", async ({ page }) => {
  const p = profile("Borge O Langeland");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Norwegian Merchant Marine", relationship_type: "professional_affiliation", role_title: "Second mate and ship radio operator, M/S Grenanger" }),
    expect.objectContaining({ canonical_organization: "99th Infantry Battalion (Separate), U.S. Army", relationship_type: "military_assignment" }),
  ]));
  expect(p.claims[0].sources.length).toBeGreaterThan(1);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Norwegian Merchant Marine", exact: true }).first()).toBeVisible();
});

test("teaching is separate from study and Army codes do not become employers", () => {
  const langsam = profile("Walter C Langsam");
  expect(langsam.last_civilian_pre_service).toHaveLength(0);
  expect(langsam.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Union College", relationship_type: "employment", start_date: "1938" }),
    expect.objectContaining({ canonical_organization: "Columbia University", relationship_type: "employment", end_date: "1938" }),
    expect.objectContaining({ canonical_organization: "Columbia University", relationship_type: "student", end_date: "1930" }),
  ]));
  expect(profile("Bertrand W Langer").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "student" }));
  expect(profile("Robert P Lang").claims[0].claim_confidence).toBe("medium");
  expect(profile("Robert E Lang").claims).toHaveLength(0);
});
