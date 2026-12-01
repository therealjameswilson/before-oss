import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const page282 = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 282));

test("all page 282 originals have a recorded review and the doubtful pairs stay separate", () => {
  const cohort = page282();
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap(p => p.source_records.filter(r => r.pdf_page === 282))).toHaveLength(46);
  expect(cohort.every(p => p.research_attempt_count >= 1)).toBe(true);
  expect(cohort.every(p => !["in_progress", "candidate_found", "not_started"].includes(p.research_status))).toBe(true);
  for (const names of [["David R Longenecker", "David R Longnecker"], ["Frederick Loofbourrow", "Frederick Loofburrow"]]) {
    const pair = cohort.filter(p => names.includes(p.display_name));
    expect(pair).toHaveLength(2);
    expect(new Set(pair.map(p => p.person_id)).size).toBe(2);
    expect(pair[0].possible_duplicate_group).toBeTruthy();
    expect(pair[0].possible_duplicate_group).toBe(pair[1].possible_duplicate_group);
    expect(pair.every(p => !p.claims.length && !p.immediate_pre_oss_affiliations.length)).toBe(true);
  }
});

test("Loomis shows the Army assignment separately from school and civilian employment", async ({ page }) => {
  const p = page282().find(person => person.display_name === "William F Loomis")!;
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Camp Hale Mountain Group", relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "student",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Camp Hale Mountain Group", exact: true }).first()).toBeVisible();
});
