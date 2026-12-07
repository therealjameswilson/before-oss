import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const onPage = (page: number) => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === page));

test("pages 152 and 444 preserve each original and record a first attempt", () => {
  for (const page of [152, 444]) {
    const profiles = onPage(page);
    expect(profiles.flatMap(p => p.source_records.filter(r => r.pdf_page === page))).toHaveLength(46);
    expect(profiles.every(p => p.research_attempt_count > 0)).toBe(true);
  }
  const both = onPage(444).filter(p => p.display_name === "Roger S Starr");
  expect(new Set(both.map(p => p.person_id)).size).toBe(2);
  expect(both.map(p => p.claims.length)).toEqual([0, 0]);
});

test("the home page distinguishes full first-pass coverage from historical completion", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByText("Every active profile has a recorded research attempt.", { exact: false })).toBeVisible();
  await expect(page.getByText("The directory is complete; the historical research is not.", { exact: true })).toBeVisible();
});

test("George Starr’s named manufacturer is an earlier affiliation, not an immediate transfer", async ({ page }) => {
  const george = onPage(444).find(p => p.display_name === "George R Starr")!;
  expect(george.commissioned_officer).toBe(true);
  expect(george.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Mavor and Coulson Ltd", employer_name_status: "named", claim_confidence: "high",
  }));
  expect(george.last_civilian_pre_service).toHaveLength(0);
  expect(george.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${george.person_id}/`);
  await expect(page.getByRole("heading", { name: "George R Starr", exact: true, level: 1 })).toBeVisible();
});

test("Joshua Starr’s work and studies remain distinct from his OSS and military entry", () => {
  const joshua = onPage(444).find(p => p.display_name === "Joshua Starr")!;
  const confidence = joshua.identity_status === "high_confidence" ? "high" : "medium";
  expect(joshua.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "American School of Oriental Research (Jerusalem)",
    relationship_type: "student", claim_confidence: confidence,
  }));
  for (const org of ["American Jewish Congress", "Conference on Jewish Relations"]) {
    expect(joshua.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: org, relationship_type: "employment", claim_confidence: confidence,
    }));
  }
  expect(joshua.last_civilian_pre_service).toHaveLength(0);
  expect(joshua.immediate_pre_oss_affiliations).toHaveLength(0);
});
