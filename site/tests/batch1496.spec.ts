import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Joseph Sweeney's November accession belongs to one filing only", async ({ page }) => {
  const profiles = people().filter(p => p.display_name === "Joseph M Sweeney" &&
    p.source_records.some(r => r.pdf_page === 457));
  expect(profiles).toHaveLength(2);
  const dated = profiles.find(p => p.identity_status === "high_confidence")!;
  const other = profiles.find(p => p.person_id !== dated.person_id)!;
  expect(dated.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    start_date: "1942-11-07",
    canonical_organization: "United States Army",
    relationship_type: "military_assignment",
  }));
  expect(dated.other_pre_oss_affiliations).not.toContainEqual(expect.objectContaining({
    end_date: "1942-07-11",
  }));
  expect(other.other_pre_oss_affiliations).toHaveLength(0);
  for (const p of profiles) {
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("h1")).toContainText("Joseph M Sweeney");
  }
});

test("West Point attendance is distinct from Swank's Army assignment", async ({ page }) => {
  const p = people().find(x => x.display_name === "Lawrence E Swank")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Military Academy",
    relationship_type: "student",
    end_date: "1943-06",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("June 1943");
  await expect(page.locator('a[href*="2014_15_Men_s_Tennis_Guide"]').first()).toBeVisible();
});

test("Swedloff's unlinked radio and Signal Corps leads stay out of publication", async ({ page }) => {
  const p = people().find(x => x.display_name === "Bernard Swedloff")!;
  expect(p.identity_status).toBe("probable");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Bernard Swedloff");
  await expect(page.getByText("Graduation roster entry (candidate)", { exact: true })).toHaveCount(0);
});
