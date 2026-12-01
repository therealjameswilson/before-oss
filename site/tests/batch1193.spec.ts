import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const page283 = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 283));

test("page 283 preserves all 46 originals and every profile has a reviewed outcome", () => {
  const all = page283();
  expect(all).toHaveLength(46);
  expect(all.flatMap(p => p.source_records.filter(r => r.pdf_page === 283))).toHaveLength(46);
  expect(all.every(p => p.research_attempt_count >= 1)).toBe(true);
  expect(all.every(p => !["in_progress", "candidate_found", "not_started"].includes(p.research_status))).toBe(true);
  const pair = all.filter(p => p.display_name === "Vincent Lossowski");
  expect(pair).toHaveLength(2);
  expect(pair[0].possible_duplicate_group).toBeTruthy();
  expect(pair[0].possible_duplicate_group).toBe(pair[1].possible_duplicate_group);
  expect(pair.filter(p => !p.claims.length)).toHaveLength(1);
});

test("the captain’s named Bronx employer retains the source spelling and separate military affiliation", async ({ page }) => {
  const p = page283().find(p => p.display_name === "Vincent Lossowski" && p.claims.length > 0)!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Burndy Engineering Company",
    organization_name_as_found: "Brundy Engineering plant",
    relationship_type: "employment",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Coast Guard", relationship_type: "military_assignment",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Burndy Engineering Company", exact: true }).first()).toBeVisible();
});

test("four distinct earlier employers are cited and later oil work is not projected backward", () => {
  const employers = new Map([
    ["Gordon Loud", "Oriental Institute of the University of Chicago"],
    ["Richard J Lougee", "Colby College"],
    ["Frank Lorimer", "American University"],
    ["Vincent Lossowski", "Burndy Engineering Company"],
  ]);
  for (const [name, employer] of employers) {
    const p = page283().find(p => p.display_name === name && p.other_pre_oss_affiliations
      .some(a => a.canonical_organization === employer))!;
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: employer, relationship_type: "employment", claim_confidence: "high",
    }));
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.other_pre_oss_affiliations.some(a => a.canonical_organization?.includes("Atlantic Refining"))).toBe(false);
  }
});
