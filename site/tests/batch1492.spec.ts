import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const person = (name: string): PersonProfile =>
  (JSON.parse(readPeopleSnapshotText()) as PersonProfile[]).find(p => p.display_name === name)!;

test("Sudasna's two schools remain student affiliations; no oil company is attributed", async ({ page }) => {
  const p = person("Piscot Sudasna");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Miami University", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "University of Wisconsin", relationship_type: "student" }),
  ]));
  expect(p.other_pre_oss_affiliations.every(a => !["employment", "self_employment"].includes(a.relationship_type))).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/id/14221/"]').first()).toBeVisible();
  await page.goto("./oil-companies/");
  await expect(page.locator("main")).not.toContainText("Sudasna");
});

test("Suhling's immediate Army posting is separate from the earlier tobacco company", async ({ page }) => {
  const p = person("William G Suhling");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "8th Evacuation Hospital", relationship_type: "military_assignment",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Suhling & Co., Inc.", relationship_type: "employment", claim_confidence: "high",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="Hanshill_2011_FINAL_NR_nomination"]').first()).toBeVisible();
});

test("the other Sugahara filing does not inherit Kay's customs brokerage", async ({ page }) => {
  const kay = person("Kay K Sugahara"), other = person("Kelichi K Sugahara");
  expect(kay.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    relationship_type: "self_employment", end_date: null,
  }));
  expect(other.last_civilian_pre_service).toHaveLength(0);
  expect(other.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${other.person_id}/`);
  await expect(page.locator("h1")).toContainText("Kelichi K Sugahara");
});
