import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Suker's dated officer training uses class 72-43 and remains earlier military service", async ({ page }) => {
  const p = people().find(x => x.display_name === "Orman Suker")!;
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "U.S. Army Field Artillery Officer Candidate School",
    relationship_type: "military_assignment", claim_confidence: "high",
    start_date: "1943-04-15", end_date: "1943-07-07",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href$="_a.pdf#page=117"]').first()).toBeVisible();
  await expect(page.locator('a[href$="2025a.pdf#page=894"]').first()).toBeVisible();
});

test("three John L Sullivan filings remain separate and unresolved", async ({ page }) => {
  const rows = people().filter(x => x.display_name === "John L Sullivan");
  expect(rows).toHaveLength(3);
  expect(new Set(rows.map(p => p.person_id)).size).toBe(3);
  for (const p of rows) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    await expect(page.locator("h1")).toContainText("John L Sullivan");
  }
});

test("1946 enlistments cannot become pre-OSS affiliations", async ({ page }) => {
  const profiles = people();
  for (const name of ["Boyd Sullivan", "Leo E Sullivan"]) {
    const p = profiles.find(x => x.display_name === name)!;
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  }
});
