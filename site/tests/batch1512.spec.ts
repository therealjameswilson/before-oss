import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(s => s.box === "776"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Ethel Thornbury's paid assistantship and later Barnard title are separate roles", async ({ page }) => {
  const p = person("Ethel M Thornbury");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      relationship_type: "employment", role_title: "Assistant in English", start_date: "1921", end_date: "1922",
      claim_confidence: "high",
    }),
    expect.objectContaining({
      canonical_organization: "Barnard College", role_title: "visiting associate professor of English", end_date: "1941",
    }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("resignation in 1943");
  await expect(page.locator('a[href*="asset.library.wisc.edu"]').first()).toBeVisible();
});

test("Gordon Thorigal's Reserve status does not establish exact dates or an immediate transfer", async ({ page }) => {
  const p = person("Gordon P Thorigal");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.research_status).toBe("needs_temporal_review");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      relationship_type: "military_assignment", temporal_basis: "probable_immediate",
      start_date: null, end_date: null, claim_confidence: "medium",
    }),
  ]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("probable");
  await expect(page.locator('a[href*="media.defense.gov"]').first()).toBeVisible();
});

test("Reginald Thorlin's academy resignation and dated rank do not imply graduation or a predecessor", async ({ page }) => {
  const p = person("Reginald Thorlin");
  expect(p.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "student", end_date: "1937-03-15" }),
  ]);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("February 1944");
  await expect(page.locator('a[href*="digitalcollections.hoover.org"]').first()).toBeVisible();
});

test("the mismatching James Thomson card gives no occupation, and two other Thorntons stay separate", async ({ page }) => {
  const james = person("James C Thomson");
  expect(james.research_status).toBe("conflicting_sources");
  expect(james.other_pre_oss_affiliations).toHaveLength(0);
  const george = person("George Thornton");
  const georgeD = person("George D Thornton");
  expect(george.person_id).not.toBe(georgeD.person_id);
  expect(george.name_variants).toContain("George C Thornton");
  expect(george.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", canonical_organization: null, end_date: null,
  }));
  expect(georgeD.other_pre_oss_affiliations).not.toContainEqual(expect.objectContaining({ relationship_type: "student" }));
  await page.goto(`./people/${james.person_id}/`);
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("HOM O");
});
