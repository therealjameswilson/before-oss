import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 285));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("all 46 original rows have an outcome without transferring work between filings", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 285))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count >= 1)).toBe(true);
  expect(cohort().every(p => !["in_progress", "candidate_found", "not_started"].includes(p.research_status))).toBe(true);
  for (const [a, b] of [["John P Luciani", "Michael Luciano"], ["Helen Ludwig", "Helen N Ludwig"]]) {
    expect(named(a).person_id).not.toBe(named(b).person_id);
    expect(named(a).claims).toHaveLength(0);
    expect(named(b).claims).toHaveLength(0);
  }
  for (const n of ["Lintard C Luke", "Hilmer Lundbeck Jr.", "Alvin E Lundquist"]) {
    expect(named(n).claims).toHaveLength(0);
    expect(named(n).archival_file.reviewed).toBe(false);
  }
});

test("Lunning’s last civilian employer, earlier department and Harvard studies remain separate", async ({ page }) => {
  const p = named("Just Lunning");
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Georg Jensen, Inc. (New York)", relationship_type: "employment", claim_confidence: "high",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "New York State Department of Labor", relationship_type: "employment",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard Law School", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Georg Jensen, Inc. (New York)", exact: true }).first()).toBeVisible();
});

test("Luckingham’s WTIC employment is not his military assignment or a proved last job", async ({ page }) => {
  const p = named("Ruel M Luckingham");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "WTIC (Hartford)", relationship_type: "employment",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "118th Observation Squadron, Connecticut National Guard", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "WTIC (Hartford)", exact: true }).first()).toBeVisible();
});
